"""Generate local sample images, audio, and farm plot data for demos."""

from pathlib import Path
from typing import Tuple

import numpy as np
import pandas as pd
import soundfile as sf
from PIL import Image, ImageDraw


SAMPLE_ASSETS_DIR = Path(__file__).with_name("sample_assets")
SAMPLE_RATE = 16_000
AUDIO_DURATION_SECONDS = 4
IMAGE_SIZE = 400


def _leaf_point(u: float, v: float) -> Tuple[float, float]:
    """Map normalized leaf coordinates to image coordinates."""
    center = IMAGE_SIZE / 2
    angle = -0.32
    across = u * 105
    along = v * 170
    return (
        float(center + across * np.cos(angle) - along * np.sin(angle)),
        float(center + across * np.sin(angle) + along * np.cos(angle)),
    )


def _make_leaf(stressed: bool, seed: int) -> Image.Image:
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:IMAGE_SIZE, 0:IMAGE_SIZE]
    center = IMAGE_SIZE / 2
    angle = -0.32
    dx = x - center
    dy = y - center
    across = (dx * np.cos(angle) + dy * np.sin(angle)) / 105
    along = (-dx * np.sin(angle) + dy * np.cos(angle)) / 170
    half_width = np.sqrt(np.clip(1 - along**2, 0, 1)) * (
        0.88 - 0.18 * np.abs(along)
    )
    leaf_mask = (np.abs(along) <= 1) & (np.abs(across) <= half_width)

    background = np.empty((IMAGE_SIZE, IMAGE_SIZE, 3), dtype=np.float32)
    background[:, :, 0] = 224
    background[:, :, 1] = 232
    background[:, :, 2] = 218
    background += rng.normal(0, 2.2, background.shape)

    texture = rng.normal(0, 8 if stressed else 5, (IMAGE_SIZE, IMAGE_SIZE))
    green = np.empty_like(background)
    green[:, :, 0] = 38 + texture * 0.65
    green[:, :, 1] = 135 + texture
    green[:, :, 2] = 45 + texture * 0.55

    if stressed:
        chlorosis = (
            (np.abs(along - 0.18) < 0.19) & (np.abs(across) < half_width * 0.78)
        ) | (
            (np.abs(along + 0.48) < 0.12)
            & (np.abs(across + 0.28) < half_width * 0.48)
        )
        green[chlorosis, 0] = 178 + texture[chlorosis] * 0.25
        green[chlorosis, 1] = 166 + texture[chlorosis] * 0.25
        green[chlorosis, 2] = 48 + texture[chlorosis] * 0.15

    background[leaf_mask] = green[leaf_mask]
    image = Image.fromarray(np.uint8(np.clip(background, 0, 255)))
    draw = ImageDraw.Draw(image)

    def draw_leaf_line(
        points: list[Tuple[float, float]],
        fill: Tuple[int, int, int],
        width: int,
    ) -> None:
        draw.line([_leaf_point(u, v) for u, v in points], fill=fill, width=width)

    draw_leaf_line(
        [(0, -0.99), (0, -0.55), (0, 0), (0, 0.55), (0, 0.99)],
        (179, 203, 91),
        3,
    )
    for v in np.linspace(-0.78, 0.72, 7):
        side = 1 if int((v + 1) * 10) % 2 == 0 else -1
        draw_leaf_line(
            [
                (0, float(v)),
                (side * 0.32, float(v - 0.12)),
                (side * 0.58, float(v - 0.22)),
            ],
            (115, 181, 75),
            2,
        )
        draw_leaf_line(
            [
                (0, float(v)),
                (-side * 0.32, float(v - 0.12)),
                (-side * 0.58, float(v - 0.22)),
            ],
            (115, 181, 75),
            2,
        )

    if stressed:
        for _ in range(24):
            v = float(rng.uniform(-0.82, 0.82))
            u = float(rng.uniform(-0.58, 0.58))
            if abs(u) > 0.88 * np.sqrt(max(0.0, 1 - v * v)):
                continue
            px, py = _leaf_point(u, v)
            radius = int(rng.integers(3, 9))
            color = (112, 73, 31) if rng.random() < 0.65 else (205, 167, 54)
            draw.ellipse(
                (px - radius, py - radius, px + radius, py + radius),
                fill=color,
                outline=(91, 66, 35),
            )

    return image


def _make_pollinator_audio() -> np.ndarray:
    rng = np.random.default_rng(31)
    sample_count = SAMPLE_RATE * AUDIO_DURATION_SECONDS
    times = np.arange(sample_count, dtype=np.float32) / SAMPLE_RATE
    buzz = (
        np.sin(2 * np.pi * 285 * times)
        + 0.42 * np.sin(2 * np.pi * 420 * times + 0.4)
        + 0.18 * np.sin(2 * np.pi * 215 * times + 1.1)
    )
    modulation = 0.52 + 0.32 * np.sin(2 * np.pi * 7 * times) ** 2
    wind = rng.normal(0, 0.12, sample_count)
    wind = np.convolve(wind, np.ones(96, dtype=np.float32) / 96, mode="same")
    return np.asarray(0.22 * buzz * modulation + 0.45 * wind, dtype=np.float32)


def _make_pest_audio() -> np.ndarray:
    rng = np.random.default_rng(47)
    sample_count = SAMPLE_RATE * AUDIO_DURATION_SECONDS
    times = np.arange(sample_count, dtype=np.float32) / SAMPLE_RATE
    pulse_rate = 8.0
    pulse_phase = (times * pulse_rate) % 1.0
    pulse_envelope = np.exp(-8 * pulse_phase) * (pulse_phase < 0.72)
    chirp_frequency = 4_700 + 1_200 * np.sin(2 * np.pi * 0.7 * times)
    phase = 2 * np.pi * np.cumsum(chirp_frequency) / SAMPLE_RATE
    stridulation = np.sin(phase) + 0.35 * np.sin(2 * phase + 0.2)
    noise = rng.normal(0, 0.035, sample_count)
    return np.asarray(0.38 * stridulation * pulse_envelope + noise, dtype=np.float32)


def ensure_sample_assets() -> None:
    """Create the sample image and audio files when they are missing."""
    SAMPLE_ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    image_assets = (
        ("healthy_leaf.jpg", False, 101),
        ("stressed_leaf.jpg", True, 202),
    )
    for filename, stressed, seed in image_assets:
        image_path = SAMPLE_ASSETS_DIR / filename
        if not image_path.exists():
            _make_leaf(stressed, seed).save(image_path, format="JPEG", quality=92)

    audio_assets = (
        ("pollinator_farm.wav", _make_pollinator_audio),
        ("pest_outbreak.wav", _make_pest_audio),
    )
    for filename, make_audio in audio_assets:
        audio_path = SAMPLE_ASSETS_DIR / filename
        if not audio_path.exists():
            sf.write(audio_path, make_audio(), SAMPLE_RATE, subtype="PCM_16")


def get_sample_plots() -> pd.DataFrame:
    """Return five illustrative Tamil Nadu farm plots for demo optimization."""
    return pd.DataFrame(
        [
            {
                "Plot Name": "Kaveri Delta Rice",
                "Crop": "Paddy",
                "Area_Acres": 3.2,
                "Water_Need_Liters": 48_000,
                "Stress_Risk_0_to_1": 0.28,
                "Expected_Yield_Value_INR": 192_000,
                "Min_Water_Liters": 31_000,
            },
            {
                "Plot Name": "Madurai Groundnut",
                "Crop": "Groundnut",
                "Area_Acres": 2.1,
                "Water_Need_Liters": 18_000,
                "Stress_Risk_0_to_1": 0.42,
                "Expected_Yield_Value_INR": 126_000,
                "Min_Water_Liters": 11_000,
            },
            {
                "Plot Name": "Salem Millet Field",
                "Crop": "Pearl millet",
                "Area_Acres": 2.8,
                "Water_Need_Liters": 15_500,
                "Stress_Risk_0_to_1": 0.19,
                "Expected_Yield_Value_INR": 140_000,
                "Min_Water_Liters": 9_000,
            },
            {
                "Plot Name": "Coimbatore Cotton",
                "Crop": "Cotton",
                "Area_Acres": 1.7,
                "Water_Need_Liters": 22_000,
                "Stress_Risk_0_to_1": 0.63,
                "Expected_Yield_Value_INR": 153_000,
                "Min_Water_Liters": 14_000,
            },
            {
                "Plot Name": "Dindigul Banana",
                "Crop": "Banana",
                "Area_Acres": 1.4,
                "Water_Need_Liters": 35_000,
                "Stress_Risk_0_to_1": 0.51,
                "Expected_Yield_Value_INR": 210_000,
                "Min_Water_Liters": 24_000,
            },
        ]
    )
