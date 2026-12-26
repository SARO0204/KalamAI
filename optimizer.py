"""Mixed-integer water and resource allocation for farm plots."""

from typing import Optional, TypedDict

import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, milp


REQUIRED_COLUMNS = (
    "Plot Name",
    "Crop",
    "Area_Acres",
    "Water_Need_Liters",
    "Stress_Risk_0_to_1",
    "Expected_Yield_Value_INR",
    "Min_Water_Liters",
)


class OptimizationResult(TypedDict):
    success: bool
    allocation_df: pd.DataFrame
    total_water_used: float
    water_utilization_pct: float
    total_yield_protected_inr: float
    total_cost_inr: float
    water_saved_vs_unoptimized: float
    summary: str


def _validate_nonnegative_finite(value: float, name: str) -> float:
    try:
        validated = float(value)
    except (TypeError, ValueError) as error:
        raise ValueError(f"{name} must be a finite non-negative number.") from error
    if not np.isfinite(validated) or validated < 0:
        raise ValueError(f"{name} must be a finite non-negative number.")
    return validated


def _numeric_column(plots_df: pd.DataFrame, name: str) -> np.ndarray:
    try:
        values = pd.to_numeric(plots_df[name], errors="raise").to_numpy(dtype=float)
    except (TypeError, ValueError) as error:
        raise ValueError(f"{name} must contain finite numeric values.") from error
    if not np.all(np.isfinite(values)):
        raise ValueError(f"{name} must contain finite numeric values.")
    return values


def _validate_plot_data(plots_df: pd.DataFrame) -> dict[str, np.ndarray]:
    missing_columns = [name for name in REQUIRED_COLUMNS if name not in plots_df]
    if missing_columns:
        raise ValueError(
            f"plots_df is missing required columns: {', '.join(missing_columns)}"
        )

    water_need = _numeric_column(plots_df, "Water_Need_Liters")
    minimum_water = _numeric_column(plots_df, "Min_Water_Liters")
    stress_risk = _numeric_column(plots_df, "Stress_Risk_0_to_1")
    expected_yield = _numeric_column(plots_df, "Expected_Yield_Value_INR")

    if np.any(water_need < 0) or np.any(minimum_water < 0):
        raise ValueError("Water needs and minimum water must be non-negative.")
    if np.any(minimum_water > water_need):
        raise ValueError("Minimum water cannot exceed a plot's water need.")
    if np.any((stress_risk < 0) | (stress_risk > 1)):
        raise ValueError("Stress risk values must be between 0 and 1.")
    if np.any(expected_yield < 0):
        raise ValueError("Expected yield values must be non-negative.")

    return {
        "water_need": water_need,
        "minimum_water": minimum_water,
        "stress_risk": stress_risk,
        "expected_yield": expected_yield,
    }


def _solve_milp(
    water_need: np.ndarray,
    minimum_water: np.ndarray,
    stress_risk: np.ndarray,
    expected_yield: np.ndarray,
    available_water_liters: float,
    available_budget_inr: float,
    water_cost_per_liter: float,
) -> Optional[np.ndarray]:
    plot_count = len(water_need)
    variable_count = plot_count * 2
    objective = np.zeros(variable_count, dtype=float)
    weighted_yield_per_liter = np.divide(
        expected_yield * (1.0 + 0.35 * stress_risk),
        water_need,
        out=np.zeros_like(expected_yield),
        where=water_need > 0,
    )
    objective[plot_count:] = -weighted_yield_per_liter

    constraint_matrix = np.zeros((plot_count * 2 + 2, variable_count), dtype=float)
    lower_constraints = np.full(plot_count * 2 + 2, -np.inf, dtype=float)
    upper_constraints = np.full(plot_count * 2 + 2, np.inf, dtype=float)
    for index in range(plot_count):
        water_index = plot_count + index
        constraint_matrix[index, index] = -water_need[index]
        constraint_matrix[index, water_index] = 1.0
        upper_constraints[index] = 0.0

        minimum_row = plot_count + index
        constraint_matrix[minimum_row, index] = -minimum_water[index]
        constraint_matrix[minimum_row, water_index] = 1.0
        lower_constraints[minimum_row] = 0.0

    water_limit_row = plot_count * 2
    constraint_matrix[water_limit_row, plot_count:] = 1.0
    upper_constraints[water_limit_row] = available_water_liters

    budget_limit_row = water_limit_row + 1
    constraint_matrix[budget_limit_row, plot_count:] = water_cost_per_liter
    upper_constraints[budget_limit_row] = available_budget_inr

    lower_bounds = np.zeros(variable_count, dtype=float)
    upper_bounds = np.concatenate((np.ones(plot_count), water_need))
    integrality = np.concatenate(
        (np.ones(plot_count, dtype=int), np.zeros(plot_count, dtype=int))
    )

    try:
        result = milp(
            c=objective,
            integrality=integrality,
            bounds=Bounds(lower_bounds, upper_bounds),
            constraints=LinearConstraint(
                constraint_matrix,
                lower_constraints,
                upper_constraints,
            ),
        )
    except (ValueError, RuntimeError):
        return None

    if (
        not result.success
        or result.x is None
        or not np.all(np.isfinite(result.x))
    ):
        return None

    selected = result.x[:plot_count] >= 0.5
    allocation = np.where(selected, result.x[plot_count:], 0.0)
    tolerance = 1e-5
    if (
        np.any(allocation < -tolerance)
        or np.any(allocation - water_need > tolerance)
        or np.any(allocation[selected] + tolerance < minimum_water[selected])
        or np.sum(allocation) > available_water_liters + tolerance
        or np.sum(allocation) * water_cost_per_liter
        > available_budget_inr + tolerance
    ):
        return None
    return np.clip(allocation, 0.0, water_need)


def _greedy_allocation(
    water_need: np.ndarray,
    minimum_water: np.ndarray,
    stress_risk: np.ndarray,
    expected_yield: np.ndarray,
    available_water_liters: float,
    available_budget_inr: float,
    water_cost_per_liter: float,
) -> np.ndarray:
    water_capacity = available_water_liters
    if water_cost_per_liter > 0:
        water_capacity = min(
            water_capacity,
            available_budget_inr / water_cost_per_liter,
        )

    yield_per_liter = np.divide(
        expected_yield * (1.0 + 0.35 * stress_risk),
        water_need,
        out=np.zeros_like(expected_yield),
        where=water_need > 0,
    )
    priority_order = np.argsort(-yield_per_liter, kind="stable")
    allocation = np.zeros_like(water_need)
    remaining_water = water_capacity
    for index in priority_order:
        if remaining_water < minimum_water[index]:
            continue
        amount = min(water_need[index], remaining_water)
        if amount < minimum_water[index]:
            continue
        allocation[index] = amount
        remaining_water -= amount
    return allocation


def optimize_farm_resources(
    plots_df: pd.DataFrame,
    available_water_liters: float,
    available_budget_inr: float,
    water_cost_per_1000L: float = 15.0,
) -> OptimizationResult:
    """Maximize stress-weighted protected yield under water and budget limits."""
    water = _validate_nonnegative_finite(
        available_water_liters, "available_water_liters"
    )
    budget = _validate_nonnegative_finite(
        available_budget_inr, "available_budget_inr"
    )
    water_cost = _validate_nonnegative_finite(
        water_cost_per_1000L, "water_cost_per_1000L"
    )
    cost_per_liter = water_cost / 1_000.0
    plot_values = _validate_plot_data(plots_df)
    water_need = plot_values["water_need"]
    minimum_water = plot_values["minimum_water"]
    stress_risk = plot_values["stress_risk"]
    expected_yield = plot_values["expected_yield"]

    used_milp = True
    if len(plots_df) == 0:
        allocations = np.zeros(0, dtype=float)
    else:
        allocations = _solve_milp(
            water_need,
            minimum_water,
            stress_risk,
            expected_yield,
            water,
            budget,
            cost_per_liter,
        )
        if allocations is None:
            used_milp = False
            allocations = _greedy_allocation(
                water_need,
                minimum_water,
                stress_risk,
                expected_yield,
                water,
                budget,
                cost_per_liter,
            )

    allocation_df = plots_df.copy()
    fulfillment_pct = np.divide(
        allocations * 100.0,
        water_need,
        out=np.zeros_like(allocations),
        where=water_need > 0,
    )
    projected_yield = np.divide(
        allocations * expected_yield,
        water_need,
        out=np.zeros_like(allocations),
        where=water_need > 0,
    )
    allocation_df["Selected"] = np.where(allocations > 1e-9, "Yes", "No")
    allocation_df["Allocated_Water_Liters"] = allocations
    allocation_df["Fulfillment_Pct"] = fulfillment_pct
    allocation_df["Projected_Yield_Saved_INR"] = projected_yield
    allocation_df["Irrigation_Cost_INR"] = allocations * cost_per_liter

    total_water_used = float(np.sum(allocations))
    total_yield_protected = float(np.sum(projected_yield))
    total_cost = float(total_water_used * cost_per_liter)
    water_utilization_pct = (
        min(100.0, total_water_used / water * 100.0) if water > 0 else 0.0
    )
    water_saved = max(0.0, float(np.sum(water_need) - total_water_used))
    total_selected = int(np.count_nonzero(allocations > 1e-9))
    summary = (
        f"{'MILP optimization' if used_milp else 'Greedy fallback'} allocated "
        f"{total_water_used:,.0f} L across {total_selected} of {len(plots_df)} plots, "
        f"protecting INR {total_yield_protected:,.0f} in projected yield and saving "
        f"{water_saved:,.0f} L versus full demand."
    )

    return {
        "success": used_milp,
        "allocation_df": allocation_df,
        "total_water_used": total_water_used,
        "water_utilization_pct": float(water_utilization_pct),
        "total_yield_protected_inr": total_yield_protected,
        "total_cost_inr": total_cost,
        "water_saved_vs_unoptimized": water_saved,
        "summary": summary,
    }


if __name__ == "__main__":
    from demo_data import get_sample_plots

    sample_plots = get_sample_plots()
    water_demand = float(sample_plots["Water_Need_Liters"].sum())
    available_water = water_demand * 0.6
    result = optimize_farm_resources(
        sample_plots,
        available_water_liters=available_water,
        available_budget_inr=available_water * 15.0 / 1_000.0,
    )
    print(result["allocation_df"].to_string(index=False))
    print(f"\nSuccess: {result['success']}")
    print(f"Total water used: {result['total_water_used']:,.0f} L")
    print(f"Water utilization: {result['water_utilization_pct']:.1f}%")
    print(f"Yield protected: INR {result['total_yield_protected_inr']:,.0f}")
    print(f"Irrigation cost: INR {result['total_cost_inr']:,.2f}")
    print(f"Water saved: {result['water_saved_vs_unoptimized']:,.0f} L")
    print(result["summary"])
