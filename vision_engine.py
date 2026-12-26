"""CPU-friendly leaf image quality checks and stress hotspot analysis."""

import json
import logging
import os
import re
from io import BytesIO
from pathlib import Path
from typing import Any, Literal, Optional, TypedDict, Union

import cv2
import numpy as np
from PIL import Image

from remedy_library import DiseaseCard, match_remedy


ImageInput = Union[str, Path, bytes, Image.Image]
MAX_PROCESSING_WIDTH = 640
GEMINI_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash",
]
GEMINI_TIMEOUT_MS = 15_000
ONNX_MODEL_PATH = (
    Path(__file__).resolve().parent / "models" / "plantdoc_model.onnx"
)
ONNX_CLASSES_PATH = (
    Path(__file__).resolve().parent / "models" / "plantdoc_classes.json"
)
LOGGER = logging.getLogger(__name__)
_ONNX_NET: Any | None = None
_ONNX_CLASS_LABELS: list[str] | None = None
_ONNX_LOAD_ATTEMPTED = False


class LeafAnalysisResult(TypedDict):
    blur_score: float
    brightness: float
    qa_passed: bool
    qa_notes: str
    healthy_pct: float
    chlorosis_pct: float
    necrosis_pct: float
    severity_score: float
    status: str
    annotated_image: Image.Image
    summary: str
    remedy: DiseaseCard
    crop: str
    detected_plant: str
    detected_crop: str
    detected_disease: str
    disease_name: str
    confidence_pct: Optional[float]
    classifier_available: bool
    analysis_source: str


def _predict_with_onnx(
    pil_image: Image.Image,
    crop: str = "Auto-Detect (AI)",
) -> tuple[str, float] | None:
    """Run cached PlantDoc ONNX inference on the CPU without downloading assets."""
    global _ONNX_CLASS_LABELS, _ONNX_LOAD_ATTEMPTED, _ONNX_NET

    if not _ONNX_LOAD_ATTEMPTED:
        _ONNX_LOAD_ATTEMPTED = True
        if not ONNX_MODEL_PATH.is_file() or not ONNX_CLASSES_PATH.is_file():
            LOGGER.warning(
                "PlantDoc ONNX model or class labels are missing; using HSV analysis"
            )
            return None
        try:
            class_labels = json.loads(ONNX_CLASSES_PATH.read_text(encoding="utf-8"))
            if (
                not isinstance(class_labels, list)
                or not class_labels
                or any(
                    not isinstance(label, str) or not label.strip()
                    for label in class_labels
                )
            ):
                raise ValueError(
                    "PlantDoc class labels must be a non-empty string list"
                )
            _ONNX_NET = cv2.dnn.readNetFromONNX(str(ONNX_MODEL_PATH))
            _ONNX_NET.setPreferableBackend(cv2.dnn.DNN_BACKEND_OPENCV)
            _ONNX_CLASS_LABELS = class_labels
        except Exception as error:
            LOGGER.warning(
                "PlantDoc ONNX model unavailable; using HSV analysis: %s", error
            )
            _ONNX_NET = None
            _ONNX_CLASS_LABELS = None
            return None

    if _ONNX_NET is None or _ONNX_CLASS_LABELS is None:
        return None

    try:
        image = pil_image.convert("RGB")
        width, height = image.size
        if width <= height:
            resized_width = 256
            resized_height = max(256, int(256 * height / width))
        else:
            resized_height = 256
            resized_width = max(256, int(256 * width / height))
        image = image.resize(
            (resized_width, resized_height),
            Image.Resampling.BILINEAR,
        )
        left = int(round((resized_width - 224) / 2))
        top = int(round((resized_height - 224) / 2))
        image = image.crop((left, top, left + 224, top + 224))
        pixels = np.asarray(image, dtype=np.float32) / 255.0
        mean = np.asarray([0.485, 0.456, 0.406], dtype=np.float32)
        std = np.asarray([0.229, 0.224, 0.225], dtype=np.float32)
        blob = np.transpose((pixels - mean) / std, (2, 0, 1))[None, ...]
        blob = np.ascontiguousarray(blob, dtype=np.float32)
        _ONNX_NET.setInput(blob)
        logits = np.asarray(_ONNX_NET.forward()[0], dtype=np.float32).reshape(-1)
        if (
            logits.size != len(_ONNX_CLASS_LABELS)
            or not np.all(np.isfinite(logits))
        ):
            raise ValueError("PlantDoc model output does not match its class labels")
        stable_logits = logits.astype(np.float64) - float(np.max(logits))
        probabilities = np.exp(stable_logits)
        probabilities /= probabilities.sum()
        selected_crop = crop.strip().casefold()
        if selected_crop not in {"", "auto-detect (ai)", "general"}:
            matching_indices = [
                index
                for index, label in enumerate(_ONNX_CLASS_LABELS)
                if _parse_plantdoc_label(label)[0].casefold() == selected_crop
            ]
            if not matching_indices:
                LOGGER.info(
                    "PlantDoc has no classes for selected crop %r; using HSV analysis",
                    crop,
                )
                return None
            matching_probabilities = probabilities[matching_indices]
            matching_probabilities /= matching_probabilities.sum()
            top_match_index = int(np.argmax(matching_probabilities))
            top_index = matching_indices[top_match_index]
            confidence_pct = float(matching_probabilities[top_match_index] * 100.0)
        else:
            top_index = int(np.argmax(probabilities))
            confidence_pct = float(probabilities[top_index] * 100.0)
        return (
            _ONNX_CLASS_LABELS[top_index].strip(),
            confidence_pct,
        )
    except Exception as error:
        LOGGER.warning("PlantDoc ONNX inference failed; using HSV analysis: %s", error)
        return None


def _parse_plantdoc_label(label: str) -> tuple[str, str, bool]:
    """Return the crop, readable PlantDoc label, and whether it is a healthy class."""
    readable_label = " ".join(label.replace("_", " ").split())
    normalized = readable_label.casefold()
    crop_names = (
        ("bell pepper", "Bell pepper"),
        ("soyabean", "Soyabean"),
        ("strawberry", "Strawberry"),
        ("blueberry", "Blueberry"),
        ("raspberry", "Raspberry"),
        ("apple", "Apple"),
        ("cherry", "Cherry"),
        ("corn", "Corn"),
        ("peach", "Peach"),
        ("potato", "Potato"),
        ("squash", "Squash"),
        ("tomato", "Tomato"),
        ("grape", "Grape"),
    )
    for crop_prefix, crop_name in crop_names:
        if normalized == crop_prefix or normalized.startswith(crop_prefix + " "):
            suffix = normalized[len(crop_prefix):].strip()
            return crop_name, readable_label, suffix in {
                "leaf",
                "healthy",
                "healthy leaf",
            }
    return "General", readable_label, normalized.endswith(" healthy")


def _load_rgb_image(image_input: ImageInput) -> np.ndarray:
    if isinstance(image_input, Image.Image):
        image = image_input.convert("RGB")
    elif isinstance(image_input, bytes):
        with Image.open(BytesIO(image_input)) as opened_image:
            image = opened_image.convert("RGB")
    elif isinstance(image_input, (str, Path)):
        with Image.open(image_input) as opened_image:
            image = opened_image.convert("RGB")
    else:
        raise TypeError("image_input must be a file path, bytes, or PIL Image")
    return np.asarray(image)


def _resize_for_processing(rgb_image: np.ndarray) -> np.ndarray:
    height, width = rgb_image.shape[:2]
    if width <= MAX_PROCESSING_WIDTH:
        return rgb_image
    scaled_height = max(1, round(height * MAX_PROCESSING_WIDTH / width))
    return cv2.resize(
        rgb_image,
        (MAX_PROCESSING_WIDTH, scaled_height),
        interpolation=cv2.INTER_AREA,
    )


def _largest_component(mask: np.ndarray) -> np.ndarray:
    count, labels, stats, _ = cv2.connectedComponentsWithStats(
        np.uint8(mask), connectivity=8
    )
    if count <= 1:
        return mask
    largest_label = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    return labels == largest_label


def _detect_interior_holes(
    leaf_mask: np.ndarray,
    hue: np.ndarray,
    saturation: np.ndarray,
    value: np.ndarray,
) -> tuple[np.ndarray, float]:
    """Find background-like gaps enclosed by the segmented leaf silhouette."""
    hole_mask = np.zeros(leaf_mask.shape, dtype=bool)
    contours, _ = cv2.findContours(
        np.uint8(leaf_mask),
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE,
    )
    if not contours:
        return hole_mask, 0.0

    silhouette = np.zeros(leaf_mask.shape, dtype=np.uint8)
    cv2.drawContours(silhouette, contours, -1, 1, thickness=cv2.FILLED)
    enclosed_gaps = (silhouette > 0) & ~leaf_mask
    background_like = (
        (value <= 45)
        | ((saturation <= 30) & (value >= 60))
        | ((hue >= 100) & (hue <= 140) & (saturation >= 45))
    )
    candidates = cv2.morphologyEx(
        np.uint8(enclosed_gaps & background_like),
        cv2.MORPH_OPEN,
        np.ones((3, 3), dtype=np.uint8),
    )
    component_count, labels, stats, _ = cv2.connectedComponentsWithStats(
        candidates,
        connectivity=8,
    )
    for component in range(1, component_count):
        if stats[component, cv2.CC_STAT_AREA] >= 9:
            hole_mask |= labels == component

    silhouette_area = int(np.count_nonzero(silhouette))
    hole_pct = (
        100.0 * np.count_nonzero(hole_mask) / silhouette_area
        if silhouette_area
        else 0.0
    )
    return hole_mask, float(hole_pct)


def _status_for_severity(severity_score: float) -> str:
    if severity_score < 15:
        return "Healthy"
    if severity_score < 35:
        return "Mild Stress"
    if severity_score <= 60:
        return "Moderate Stress"
    return "Severe Stress / Blight Risk"


def _qa_notes(blur_score: float, brightness: float) -> tuple[bool, str]:
    issues = []
    if blur_score < 50.0:
        issues.append("slightly blurry")
    if brightness < 45:
        issues.append("too dark")
    elif brightness > 225:
        issues.append("overexposed")

    if not issues:
        return True, "Image quality is good for diagnostics."
    if len(issues) == 2:
        issue_text = f"{issues[0]} and {issues[1]}"
    else:
        issue_text = issues[0]
    if brightness < 45:
        advice = "retake in brighter, steady light."
    elif brightness > 225:
        advice = "retake in softer, steady light."
    else:
        advice = "retake in steady light."
    return False, f"Image is {issue_text}; {advice}"


def _gemini_api_keys() -> list[str]:
    api_keys: list[str] = []
    placeholder_markers = (
        "placeholder",
        "paste_your_",
        "your_gemini_api_key",
        "your_api_key",
        "replace_me",
        "changeme",
    )

    def add_keys(value: object, split_string: bool = False) -> None:
        if isinstance(value, str):
            candidates = value.split(",") if split_string else [value]
        elif isinstance(value, (list, tuple)):
            candidates = value
        else:
            return
        for candidate in candidates:
            if not isinstance(candidate, str):
                continue
            api_key = candidate.strip()
            normalized = api_key.casefold()
            if (
                not api_key
                or any(marker in normalized for marker in placeholder_markers)
            ):
                continue
            if api_key not in api_keys:
                api_keys.append(api_key)

    try:
        import streamlit as st
    except Exception:
        st = None

    add_keys(os.getenv("GEMINI_API_KEYS", ""), split_string=True)
    if st is not None:
        try:
            add_keys(st.secrets.get("GEMINI_API_KEYS", ""), split_string=True)
        except Exception:
            pass
    add_keys(os.getenv("GEMINI_API_KEY", ""))
    if st is not None:
        try:
            add_keys(st.secrets.get("GEMINI_API_KEY", ""))
        except Exception:
            pass
    return api_keys


def _gemini_diagnosis(
    image: Image.Image,
    crop: str,
    lang: str,
) -> dict[str, Any] | None:
    api_keys = _gemini_api_keys()
    if not api_keys:
        return None

    language_name = {"en": "English", "ta": "Tamil", "hi": "Hindi"}.get(
        lang, "English"
    )
    prompt = (
        "You are a careful Indian crop-health agronomist. Inspect the attached "
        f"plant image. The farmer-selected crop is {crop!r}; use it as a hint, "
        "but identify the actual plant even if it is any other crop or ornamental "
        "plant. Return exactly one JSON object with these keys and no markdown: "
        '{"detected_crop":"English plant/crop name",'
        '"disease_name":"standard English disease/pest damage/nutrient issue or Healthy",'
        '"confidence_pct":0,"severity_score":0,'
        '"status":"Healthy|Mild Stress|Moderate Stress|Severe Stress / Blight Risk",'
        '"symptoms":"...","organic_treatment":"...",'
        '"chemical_treatment":"...","prevention":"..."}. '
        "confidence_pct must be an integer from 0 to 100, severity_score a "
        "number from 0 to 100, and status exactly one of the listed choices. "
        f"Write symptoms and all advice naturally in {language_name}. Give "
        "practical Indian farming steps. Mention chemical dosage only when "
        "reliable for that crop; require a currently registered product, label "
        "rate, protective equipment, and pre-harvest interval. If uncertain, say "
        "to confirm locally before spraying; never invent a diagnosis or dosage."
    )

    try:
        from google import genai
    except Exception as error:
        LOGGER.warning(
            "Gemini vision unavailable; using the offline diagnosis: %s", error
        )
        return None

    string_fields = (
        "detected_crop",
        "disease_name",
        "status",
        "symptoms",
        "organic_treatment",
        "chemical_treatment",
        "prevention",
    )
    for key_index, api_key in enumerate(api_keys, start=1):
        try:
            client = genai.Client(
                api_key=api_key,
                http_options={
                    "timeout": GEMINI_TIMEOUT_MS,
                    "retry_options": {"attempts": 1},
                },
            )
        except Exception as error:
            LOGGER.warning(
                "Gemini vision key %d/%d could not initialize; trying the next key: %s",
                key_index,
                len(api_keys),
                error,
            )
            continue
        for model_index, model_name in enumerate(GEMINI_MODELS, start=1):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=[prompt, image],
                    config={"response_mime_type": "application/json"},
                )
                payload = json.loads(response.text or "")
                if not isinstance(payload, dict) or any(
                    not isinstance(payload.get(field), str)
                    for field in string_fields
                ):
                    raise ValueError("Gemini returned invalid diagnosis field types")
                raw_confidence = payload.get("confidence_pct")
                raw_severity = payload.get("severity_score")
                if (
                    isinstance(raw_confidence, bool)
                    or not isinstance(raw_confidence, (int, float))
                    or isinstance(raw_severity, bool)
                    or not isinstance(raw_severity, (int, float))
                ):
                    raise ValueError("Gemini returned non-numeric diagnosis scores")
                detected_crop = payload["detected_crop"].strip()
                disease_name = payload["disease_name"].strip()
                confidence_pct = int(round(raw_confidence))
                severity_score = float(raw_severity)
                status = payload["status"].strip()
                text_fields = {
                    field: payload[field].strip()
                    for field in string_fields
                    if field not in {"detected_crop", "disease_name", "status"}
                }
                if (
                    not detected_crop
                    or not disease_name
                    or not all(text_fields.values())
                    or not 0 <= confidence_pct <= 100
                    or not np.isfinite(severity_score)
                    or not 0 <= severity_score <= 100
                    or status
                    not in {
                        "Healthy",
                        "Mild Stress",
                        "Moderate Stress",
                        "Severe Stress / Blight Risk",
                    }
                ):
                    raise ValueError(
                        "Gemini returned incomplete or invalid diagnosis JSON"
                    )
                return {
                    "detected_crop": detected_crop,
                    "disease_name": disease_name,
                    "confidence_pct": confidence_pct,
                    "severity_score": severity_score,
                    "status": status,
                    **text_fields,
                }
            except Exception as error:
                LOGGER.warning(
                    "Gemini vision model %s failed for key %d/%d "
                    "(model %d/%d); trying the next model or key: %s",
                    model_name,
                    key_index,
                    len(api_keys),
                    model_index,
                    len(GEMINI_MODELS),
                    error,
                )
    return None


def _gemini_remedy(payload: dict[str, Any], crop: str) -> DiseaseCard:
    disease_name = str(payload["disease_name"])
    condition_text = (
        disease_name
        + " "
        + str(payload["symptoms"])
        + " "
        + str(payload["status"])
    ).casefold()
    condition_type: Literal["healthy", "chlorosis", "necrosis"]
    if disease_name.casefold() == "healthy" or payload["status"] == "Healthy":
        condition_type = "healthy"
    elif any(
        term in condition_text
        for term in ("yellow", "chlorosis", "nutrient", "மஞ்சள்", "पीला", "पोषक")
    ):
        condition_type = "chlorosis"
    else:
        condition_type = "necrosis"

    def localized(value: str) -> dict[str, str]:
        return {code: value for code in ("en", "ta", "hi")}

    return {
        "id": "gemini_vision_diagnosis",
        "crop": crop,
        "condition_type": condition_type,
        "name": localized(disease_name),
        "symptoms": localized(str(payload["symptoms"])),
        "organic_treatment": localized(str(payload["organic_treatment"])),
        "chemical_treatment": localized(str(payload["chemical_treatment"])),
        "prevention": localized(str(payload["prevention"])),
    }


def analyze_leaf_image(
    image_input: ImageInput,
    crop: str = "Auto-Detect (AI)",
    lang: str = "en",
) -> LeafAnalysisResult:
    """Assess image quality and estimate visible leaf stress from an image."""
    auto_detect_crop = crop.strip().casefold() == "auto-detect (ai)"
    rgb_image = _load_rgb_image(image_input)
    grayscale = cv2.cvtColor(rgb_image, cv2.COLOR_RGB2GRAY)
    blur_score = float(cv2.Laplacian(grayscale, cv2.CV_64F).var())
    brightness = float(np.mean(grayscale))
    qa_passed, qa_notes = _qa_notes(blur_score, brightness)

    processing_rgb = _resize_for_processing(rgb_image)
    hsv_image = cv2.cvtColor(processing_rgb, cv2.COLOR_RGB2HSV)
    hue, saturation, value = cv2.split(hsv_image)

    green_pixels = (
        (hue >= 30) & (hue <= 90) & (saturation >= 45) & (value >= 35)
    )
    chlorosis_pixels = (
        (hue >= 12) & (hue <= 38) & (saturation >= 25) & (value >= 65)
    )
    necrosis_pixels = (
        (hue <= 28) & (saturation >= 35) & (value <= 155)
    ) | ((saturation >= 25) & (value <= 55))

    leaf_pixels = (
        ((hue >= 20) & (hue <= 100) & (saturation >= 25) & (value >= 25))
        | ((hue <= 20) & (saturation >= 35) & (value >= 30))
        | ((hue >= 12) & (hue <= 38) & (saturation >= 20) & (value >= 65))
    )
    kernel = np.ones((5, 5), dtype=np.uint8)
    leaf_pixels = cv2.morphologyEx(
        np.uint8(leaf_pixels), cv2.MORPH_CLOSE, kernel, iterations=1
    )
    leaf_pixels = cv2.morphologyEx(
        leaf_pixels, cv2.MORPH_OPEN, kernel, iterations=1
    ).astype(bool)
    leaf_mask = _largest_component(leaf_pixels)
    chewing_hole_mask, chewing_hole_pct = _detect_interior_holes(
        leaf_mask,
        hue,
        saturation,
        value,
    )

    necrosis_mask = necrosis_pixels & leaf_mask
    chlorosis_mask = chlorosis_pixels & leaf_mask & ~necrosis_mask
    healthy_mask = green_pixels & leaf_mask & ~necrosis_mask & ~chlorosis_mask
    leaf_area = int(np.count_nonzero(leaf_mask))
    if leaf_area:
        healthy_pct = 100.0 * np.count_nonzero(healthy_mask) / leaf_area
        chlorosis_pct = 100.0 * np.count_nonzero(chlorosis_mask) / leaf_area
        necrosis_pct = 100.0 * np.count_nonzero(necrosis_mask) / leaf_area
    else:
        healthy_pct = 0.0
        chlorosis_pct = 0.0
        necrosis_pct = 0.0

    severity_score = min(100.0, chlorosis_pct * 0.6 + necrosis_pct * 1.5)
    local_summary = (
        f"{_status_for_severity(severity_score)}: {severity_score:.1f}/100 severity, "
        f"with {chlorosis_pct:.1f}% chlorosis and {necrosis_pct:.1f}% necrosis "
        "within the segmented leaf area."
        if leaf_area
        else "No leaf pixels were detected; retake the image with the leaf clearly framed."
    )
    gemini_result = _gemini_diagnosis(
        Image.fromarray(rgb_image),
        crop,
        lang,
    )
    chewing_damage_detected = False
    if gemini_result is not None:
        detected_crop = gemini_result["detected_crop"]
        detected_disease = gemini_result["disease_name"]
        disease_name = detected_disease
        confidence_pct: Optional[float] = float(gemini_result["confidence_pct"])
        severity_score = gemini_result["severity_score"]
        status = gemini_result["status"]
        matched_remedy = _gemini_remedy(gemini_result, detected_crop)
        classifier_available = True
        analysis_source = "✨ Gemini Vision AI"
        summary = (
            f"{detected_crop}: {disease_name} — "
            f"{severity_score:.1f}/100 severity."
        )
    else:
        onnx_prediction = _predict_with_onnx(
            Image.fromarray(rgb_image),
            crop=crop,
        )
        if onnx_prediction is not None:
            predicted_label, onnx_confidence = onnx_prediction
            _, _, healthy_class = _parse_plantdoc_label(predicted_label)
            if onnx_confidence < 55.0 or (
                healthy_class and severity_score >= 25.0
            ):
                LOGGER.info(
                    "PlantDoc prediction rejected by confidence/HSV sanity check "
                    "(confidence %.1f%%, HSV severity %.1f); using HSV diagnosis",
                    onnx_confidence,
                    severity_score,
                )
                onnx_prediction = None
        if onnx_prediction is not None:
            predicted_label, confidence_pct = onnx_prediction
            detected_crop, detected_disease, healthy_class = _parse_plantdoc_label(
                predicted_label
            )
            disease_name = detected_disease
            classifier_available = True
            trusted_healthy = (
                healthy_class
                and confidence_pct > 70.0
                and severity_score < 15.0
            )
            if trusted_healthy:
                severity_score = min(severity_score, 14.9)
            elif not healthy_class:
                minimum_severity = 15.0
                if confidence_pct >= 70.0:
                    minimum_severity = 35.1
                if confidence_pct >= 90.0:
                    minimum_severity = 60.1
                severity_score = max(severity_score, minimum_severity)
            status = _status_for_severity(severity_score)
            if trusted_healthy:
                remedy_prediction = "Healthy"
            elif healthy_class:
                remedy_prediction = None
            else:
                remedy_prediction = detected_disease
            matched_remedy = match_remedy(
                status=status,
                chlorosis_pct=chlorosis_pct,
                necrosis_pct=necrosis_pct,
                crop=detected_crop,
                detected_crop=detected_crop,
                detected_disease=remedy_prediction,
            )
            analysis_source = "🧠 Offline PlantDoc ONNX Model"
            summary = (
                f"{detected_crop}: {disease_name} "
                f"({confidence_pct:.0f}% confidence) — "
                f"{severity_score:.1f}/100 severity."
            )
        else:
            detected_crop = crop if not auto_detect_crop else "General"
            classifier_available = False
            confidence_pct = None
            analysis_source = "🟢 Offline Local Engine"
            chewing_damage_detected = (
                chewing_hole_pct >= 1.5 and chlorosis_pct < 15.0
            )
            if chewing_damage_detected:
                severity_score = max(severity_score, 15.0)
                status = _status_for_severity(severity_score)
                detected_disease = "Chewing Pest / Caterpillar Damage"
                disease_name = detected_disease
                matched_remedy = match_remedy(
                    status=status,
                    chlorosis_pct=chlorosis_pct,
                    necrosis_pct=necrosis_pct,
                    crop=detected_crop,
                    detected_crop=detected_crop,
                    detected_disease=detected_disease,
                )
                summary = (
                    f"{detected_crop}: {detected_disease}; "
                    f"{chewing_hole_pct:.1f}% interior hole area detected."
                )
            else:
                status = _status_for_severity(severity_score)
                matched_remedy = match_remedy(
                    status=status,
                    chlorosis_pct=chlorosis_pct,
                    necrosis_pct=necrosis_pct,
                    crop=detected_crop,
                    detected_crop=detected_crop,
                )
                detected_disease = matched_remedy["name"]["en"]
                disease_name = detected_disease
                summary = local_summary

    hotspots = chlorosis_mask | necrosis_mask
    if chewing_damage_detected:
        hotspots |= chewing_hole_mask
    highlighted_rgb = processing_rgb.copy()
    if np.any(hotspots):
        red_overlay = np.zeros_like(highlighted_rgb)
        red_overlay[:, :] = (255, 0, 0)
        blended = cv2.addWeighted(highlighted_rgb, 0.62, red_overlay, 0.38, 0)
        highlighted_rgb[hotspots] = blended[hotspots]
        contours, _ = cv2.findContours(
            np.uint8(hotspots), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )
        cv2.drawContours(highlighted_rgb, contours, -1, (255, 0, 0), 2)

    return {
        "blur_score": blur_score,
        "brightness": brightness,
        "qa_passed": qa_passed,
        "qa_notes": qa_notes,
        "healthy_pct": float(healthy_pct),
        "chlorosis_pct": float(chlorosis_pct),
        "necrosis_pct": float(necrosis_pct),
        "severity_score": float(severity_score),
        "status": status,
        "annotated_image": Image.fromarray(highlighted_rgb),
        "summary": summary,
        "remedy": matched_remedy,
        "crop": crop,
        "detected_plant": (
            crop
            if not auto_detect_crop
            and analysis_source != "✨ Gemini Vision AI"
            else detected_crop
        ),
        "detected_crop": detected_crop,
        "detected_disease": detected_disease,
        "disease_name": disease_name,
        "confidence_pct": confidence_pct,
        "classifier_available": classifier_available,
        "analysis_source": analysis_source,
    }


if __name__ == "__main__":
    from demo_data import SAMPLE_ASSETS_DIR, ensure_sample_assets

    ensure_sample_assets()
    samples = (
        ("healthy_leaf.jpg", "Paddy"),
        ("stressed_leaf.jpg", "Tomato"),
    )
    for sample_name, crop in samples:
        sample_path = SAMPLE_ASSETS_DIR / sample_name
        result = analyze_leaf_image(sample_path, crop=crop)
        remedy = result["remedy"]
        for treatment in ("organic_treatment", "chemical_treatment"):
            assert all(
                isinstance(remedy[treatment].get(language), str)
                and remedy[treatment][language].strip()
                for language in ("en", "ta", "hi")
            ), f"{sample_name} remedy has incomplete {treatment} translations"
        print(
            f"{sample_name}: status={result['status']}, "
            f"crop={result['crop']}, detected={result['detected_crop']} / "
            f"{result['detected_disease'] or 'OpenCV HSV fallback'}, "
            f"confidence={result['confidence_pct']}, "
            f"source={result['analysis_source']}, "
            f"remedy={remedy['name']['en']}, "
            f"severity={result['severity_score']:.1f}, "
            f"healthy={result['healthy_pct']:.1f}%, "
            f"chlorosis={result['chlorosis_pct']:.1f}%, "
            f"necrosis={result['necrosis_pct']:.1f}%, "
            f"QA={'passed' if result['qa_passed'] else result['qa_notes']}"
        )
