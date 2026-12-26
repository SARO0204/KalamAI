"""Farmer-friendly multilingual field briefs with an offline advisory fallback."""

import json
import logging
import math
import os
import re
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeoutError
from functools import lru_cache
from threading import Lock
from time import monotonic
from typing import Any, Mapping, Optional, TypedDict

import requests
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from agri_kb import AGRI_KB
from remedy_library import DISEASE_LIBRARY


DEFAULT_LANGUAGE = "Bilingual (Tamil + English)"
API_TIMEOUT_SECONDS = 12
GEMINI_QA_TIMEOUT_SECONDS = 12.0
GEMINI_QA_TIMEOUT_MS = 15_000
LOGGER = logging.getLogger(__name__)
_GEMINI_CONFIG_LOCK = Lock()
_WORKING_GEMINI_CONFIG: tuple[str, str] | None = None


class FieldBriefResult(TypedDict):
    brief: str
    source: str
    language: str


class FarmerAnswerResult(TypedDict):
    answer: str
    source: str


def _setting(name: str, default: str = "") -> str:
    value = os.getenv(name)
    if value and value.strip():
        return value.strip()
    try:
        import streamlit as st

        secret_value = st.secrets.get(name, default)
    except Exception:
        return default
    return str(secret_value).strip() if secret_value else default


def _normalise_language(language: str) -> str:
    normalized = language.strip().casefold()
    if normalized in {"english", "en"}:
        return "English"
    if normalized in {"tamil", "ta"}:
        return "Tamil"
    if normalized in {"hindi", "hi"}:
        return "Hindi"
    if normalized in {
        "bilingual",
        "bilingual (tamil + english)",
        "tamil + english",
    }:
        return DEFAULT_LANGUAGE
    return DEFAULT_LANGUAGE


def _pair(english: str, tamil: str, language: str) -> str:
    if language == "English":
        return english
    if language == "Tamil":
        return tamil
    return f"{english}\n{tamil}"


def _number(result: Optional[Mapping[str, object]], key: str) -> Optional[float]:
    if result is None:
        return None
    try:
        value = float(result[key])
    except (KeyError, TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


def _result_text(result: Optional[Mapping[str, object]], key: str) -> str:
    if result is None:
        return ""
    value = result.get(key)
    return value.strip() if isinstance(value, str) else ""


def _risk_level(
    vision_res: Optional[Mapping[str, object]],
    audio_res: Optional[Mapping[str, object]],
) -> str:
    vision_score = _number(vision_res, "severity_score") or 0.0
    audio_score = _number(audio_res, "severity_score") or 0.0
    vision_status = _result_text(vision_res, "status").casefold()
    audio_status = _result_text(audio_res, "status").casefold()

    if (
        vision_score > 60
        or audio_score > 65
        or "severe" in vision_status
        or "high pest" in audio_status
        or "outbreak" in audio_status
    ):
        return "high"
    if (
        vision_score >= 15
        or audio_score >= 35
        or "mild stress" in vision_status
        or "moderate" in vision_status
        or "moderate" in audio_status
    ):
        return "moderate"
    return "low"


def _risk_labels(risk: str) -> tuple[str, str]:
    if risk == "high":
        return "High Risk", "அதிக ஆபத்து"
    if risk == "moderate":
        return "Moderate Risk", "மிதமான ஆபத்து"
    return "Low Risk", "குறைந்த ஆபத்து"


def _selected_allocations(
    opt_res: Optional[Mapping[str, object]],
) -> list[tuple[str, float, float]]:
    if opt_res is None:
        return []
    allocation_df = opt_res.get("allocation_df")
    iterrows = getattr(allocation_df, "iterrows", None)
    if not callable(iterrows):
        return []

    selected: list[tuple[str, float, float]] = []
    for _, row in iterrows():
        if str(row.get("Selected", "")).casefold() != "yes":
            continue
        try:
            amount = float(row.get("Allocated_Water_Liters", 0))
            fulfillment = float(row.get("Fulfillment_Pct", 0))
        except (TypeError, ValueError):
            continue
        if not math.isfinite(amount) or not math.isfinite(fulfillment):
            continue
        selected.append(
            (str(row.get("Plot Name", "Farm plot")), amount, fulfillment)
        )
    return selected


def _brief_sections(
    vision_res: Optional[Mapping[str, object]],
    audio_res: Optional[Mapping[str, object]],
    opt_res: Optional[Mapping[str, object]],
    language: str,
) -> str:
    risk = _risk_level(vision_res, audio_res)
    risk_english, risk_tamil = _risk_labels(risk)
    status_details: list[str] = [
        _pair(
            f"Overall field alert: {risk_english}.",
            f"வயலின் மொத்த எச்சரிக்கை: {risk_tamil}.",
            language,
        )
    ]

    vision_score = _number(vision_res, "severity_score")
    chlorosis_pct = _number(vision_res, "chlorosis_pct")
    necrosis_pct = _number(vision_res, "necrosis_pct")
    if vision_res is not None:
        if vision_score is not None:
            vision_metrics_en = []
            vision_metrics_ta = []
            if chlorosis_pct is not None:
                vision_metrics_en.append(f"chlorosis {chlorosis_pct:.1f}%")
                vision_metrics_ta.append(f"மஞ்சள் பாதிப்பு {chlorosis_pct:.1f}%")
            if necrosis_pct is not None:
                vision_metrics_en.append(f"necrosis {necrosis_pct:.1f}%")
                vision_metrics_ta.append(f"கருமை/திசு சேதம் {necrosis_pct:.1f}%")
            vision_detail_en = (
                f" ({', '.join(vision_metrics_en)})" if vision_metrics_en else ""
            )
            vision_detail_ta = (
                f" ({', '.join(vision_metrics_ta)})" if vision_metrics_ta else ""
            )
            status_details.append(
                _pair(
                    f"Leaf stress severity: {vision_score:.1f}/100"
                    f"{vision_detail_en}.",
                    f"இலை அழுத்தம்: {vision_score:.1f}/100"
                    f"{vision_detail_ta}.",
                    language,
                )
            )
        blur_score = _number(vision_res, "blur_score")
        brightness = _number(vision_res, "brightness")
        if blur_score is not None or brightness is not None:
            qa_metrics_en = []
            qa_metrics_ta = []
            if blur_score is not None:
                qa_metrics_en.append(f"blur score {blur_score:.1f}")
                qa_metrics_ta.append(f"மங்கல் மதிப்பெண் {blur_score:.1f}")
            if brightness is not None:
                qa_metrics_en.append(f"brightness {brightness:.1f}/255")
                qa_metrics_ta.append(f"ஒளிர்வு {brightness:.1f}/255")
            status_details.append(
                _pair(
                    "Image QA: " + ", ".join(qa_metrics_en) + ".",
                    "படத் தரம்: " + ", ".join(qa_metrics_ta) + ".",
                    language,
                )
            )
        qa_notes = _result_text(vision_res, "qa_notes")
        if vision_res.get("qa_passed") is False and qa_notes:
            status_details.append(
                _pair(
                    f"Image check: {qa_notes}",
                    "படத் தரம்: நோயறிதலை உறுதிப்படுத்த தெளிவான படத்தை மீண்டும் எடுக்கவும்.",
                    language,
                )
            )

    audio_score = _number(audio_res, "severity_score")
    pest_pct = _number(audio_res, "pest_band_pct")
    pulse_activity = _number(audio_res, "pulse_activity")
    pollinator_pct = _number(audio_res, "pollinator_band_pct")
    ambient_pct = _number(audio_res, "ambient_band_pct")
    dominant_freq = _number(audio_res, "dominant_freq_hz")
    if audio_res is not None:
        if audio_score is not None:
            audio_metrics_en = []
            audio_metrics_ta = []
            for value, english_label, tamil_label in (
                (pollinator_pct, "pollinator band", "மகரந்தச் சேர்க்கையாளர் அதிர்வெண்"),
                (ambient_pct, "ambient band", "சுற்றுப்புற அதிர்வெண்"),
                (pest_pct, "pest band", "பூச்சி அதிர்வெண்"),
            ):
                if value is not None:
                    audio_metrics_en.append(f"{english_label} {value:.1f}%")
                    audio_metrics_ta.append(f"{tamil_label} {value:.1f}%")
            if pulse_activity is not None:
                audio_metrics_en.append(f"pulse activity {pulse_activity:.2f}")
                audio_metrics_ta.append(f"துடிப்பு செயல்பாடு {pulse_activity:.2f}")
            if dominant_freq is not None:
                audio_metrics_en.append(f"dominant frequency {dominant_freq:.0f} Hz")
                audio_metrics_ta.append(f"முதன்மை அதிர்வெண் {dominant_freq:.0f} Hz")
            audio_detail_en = (
                "; " + ", ".join(audio_metrics_en) if audio_metrics_en else ""
            )
            audio_detail_ta = (
                "; " + ", ".join(audio_metrics_ta) if audio_metrics_ta else ""
            )
            status_details.append(
                _pair(
                    f"Acoustic pest triage: {audio_score:.1f}/100 risk"
                    f"{audio_detail_en}.",
                    f"ஒலி அடிப்படையிலான பூச்சி மதிப்பீடு: "
                    f"{audio_score:.1f}/100{audio_detail_ta}.",
                    language,
                )
            )

    if vision_res is None and audio_res is None:
        status_details.append(
            _pair(
                "No diagnostic measurements were provided; confirm field conditions by scouting.",
                "நோயறிதல் அளவீடுகள் இல்லை; வயலில் நேரடியாகச் சென்று பயிர்களைப் பரிசோதிக்கவும்.",
                language,
            )
        )

    actions: list[tuple[str, str]] = []
    qa_failed = vision_res is not None and vision_res.get("qa_passed") is False
    leaf_status = _result_text(vision_res, "status").casefold()
    leaf_stressed = (
        (vision_score is not None and vision_score >= 15)
        or "stress" in leaf_status
        or "blight" in leaf_status
        or (chlorosis_pct or 0) + (necrosis_pct or 0) >= 5
    )
    if qa_failed:
        actions.append(
            (
                "Retake a sharp leaf photo in even natural light before acting on the image diagnosis.",
                "பட நோயறிதலின் அடிப்படையில் செயல்படுவதற்கு முன், இயற்கையான ஒளியில் தெளிவான இலைப் படத்தை மீண்டும் எடுக்கவும்.",
            )
        )
    elif leaf_stressed:
        actions.append(
            (
                "Remove only leaves with widespread lesions, carry them out of the plot, and clean pruning tools between plants.",
                "பரவலான புள்ளிகள் உள்ள இலைகளை மட்டும் அகற்றி வயலுக்கு வெளியே எடுத்துச் செல்லுங்கள்; செடிகளுக்கு இடையில் கத்தரிக்கும் கருவிகளைச் சுத்தம் செய்யுங்கள்.",
            )
        )
    else:
        actions.append(
            (
                "Scout about 10 plants per plot today, checking both sides of leaves and noting any new symptoms.",
                "இன்று ஒவ்வொரு நிலத்திலும் சுமார் 10 செடிகளைப் பார்த்து, இலைகளின் இருபுறத்தையும் சோதித்து புதிய அறிகுறிகளைக் குறித்துக்கொள்ளுங்கள்.",
            )
        )

    audio_status = _result_text(audio_res, "status").casefold()
    audio_risk = audio_score or 0.0
    if audio_risk >= 35 or "moderate pest" in audio_status or "outbreak" in audio_status:
        actions.append(
            (
                "Confirm the sound alert by checking stems and leaf undersides at dusk; hand-remove visible egg masses or larvae and use crop-specific pheromone traps.",
                "ஒலி எச்சரிக்கையை உறுதிப்படுத்த மாலை நேரத்தில் தண்டுகளையும் இலை அடிப்புறத்தையும் பாருங்கள்; தெரியும் முட்டைக் கூட்டங்கள் அல்லது புழுக்களை கையால் அகற்றி, பயிருக்கு ஏற்ற பெரோமோன் பொறிகளைப் பயன்படுத்துங்கள்.",
            )
        )
    elif (
        "pollinator" in audio_status
        or (
            pollinator_pct is not None
            and pollinator_pct > (pest_pct or 0.0)
            and audio_risk < 25
        )
    ):
        actions.append(
            (
                "Protect pollinators: avoid broad-spectrum sprays on flowering crops and keep flowering field edges undisturbed.",
                "மகரந்தச் சேர்க்கையாளர்களைப் பாதுகாக்க, பூக்கும் பயிர்களில் பரந்த தாக்கமுள்ள தெளிப்புகளைத் தவிர்த்து வயல் ஓரப் பூச்செடிகளைப் பாதுகாக்கவும்.",
            )
        )
    else:
        actions.append(
            (
                "Check the crop again tomorrow at dawn; use hand removal or a crop-specific trap if pests are confirmed.",
                "பூச்சிகள் உறுதியானால் கையால் அகற்றவும் அல்லது பயிருக்கு ஏற்ற பொறியைப் பயன்படுத்தவும்; நாளை விடியற்காலையில் மீண்டும் பரிசோதிக்கவும்.",
            )
        )

    actions.append(
        (
            "Apply a light layer of dry crop-residue mulch around root zones, keeping it clear of stems to reduce evaporation.",
            "ஆவியாதலைக் குறைக்க வேர்களைச் சுற்றி உலர்ந்த பயிர் எச்சங்களை மெல்லிய அடுக்காகப் பரப்பி, தண்டுகளிலிருந்து விலக்கி வைக்கவும்.",
        )
    )

    water_details: list[str] = []
    if opt_res is not None:
        total_water = _number(opt_res, "total_water_used")
        total_cost = _number(opt_res, "total_cost_inr")
        yield_protected = _number(opt_res, "total_yield_protected_inr")
        water_saved = _number(opt_res, "water_saved_vs_unoptimized")
        utilization = _number(opt_res, "water_utilization_pct")
        if total_water is not None:
            water_details.append(
                _pair(
                    f"The plan allocates {total_water:,.0f} L "
                    f"({utilization or 0:.1f}% of available water).",
                    f"திட்டத்தில் {total_water:,.0f} லிட்டர் நீர் "
                    f"ஒதுக்கப்பட்டுள்ளது (கிடைக்கும் நீரில் {utilization or 0:.1f}%).",
                    language,
                )
            )
        if total_cost is not None or yield_protected is not None or water_saved is not None:
            en_parts = []
            ta_parts = []
            if total_cost is not None:
                en_parts.append(f"an irrigation cost of INR {total_cost:,.0f}")
                ta_parts.append(f"பாசனச் செலவு INR {total_cost:,.0f}")
            if yield_protected is not None:
                en_parts.append(
                    f"projected yield protection of INR {yield_protected:,.0f}"
                )
                ta_parts.append(f"பாதுகாக்கப்படும் மதிப்பிடப்பட்ட மகசூல் INR {yield_protected:,.0f}")
            if water_saved is not None:
                en_parts.append(f"water savings of {water_saved:,.0f} L")
                ta_parts.append(f"சேமிக்கப்படும் நீர் {water_saved:,.0f} லிட்டர்")
            water_details.append(
                _pair(
                    "The plan estimates " + ", ".join(en_parts) + ".",
                    "திட்டம் " + ", ".join(ta_parts) + " என மதிப்பிடுகிறது.",
                    language,
                )
            )

        selected = _selected_allocations(opt_res)
        for plot_name, amount, fulfillment in selected[:3]:
            water_details.append(
                _pair(
                    f"Prioritize {plot_name}: {amount:,.0f} L "
                    f"({fulfillment:.0f}% of its need).",
                    f"{plot_name} நிலத்திற்கு முன்னுரிமை: {amount:,.0f} லிட்டர் "
                    f"(தேவையின் {fulfillment:.0f}%).",
                    language,
                )
            )
        if opt_res.get("success") is False:
            water_details.append(
                _pair(
                    "The optimizer used a greedy fallback; verify the allocation against current field conditions.",
                    "மாற்று எளிய கணக்கீடு பயன்படுத்தப்பட்டது; தற்போதைய வயல் நிலையைப் பார்த்து நீர் ஒதுக்கீட்டைச் சரிபார்க்கவும்.",
                    language,
                )
            )
        if not water_details:
            water_details.append(
                _pair(
                    "Use targeted watering at the root zone and avoid irrigation during the hottest hours.",
                    "வேர்ப் பகுதியில் தேவையான அளவு மட்டும் நீர் விடுங்கள்; அதிக வெப்ப நேரத்தில் பாசனத்தைத் தவிர்க்கவும்.",
                    language,
                )
            )
    else:
        water_details.append(
            _pair(
                "Water at the root zone in the cool morning, check soil moisture first, and use mulch to reduce evaporation.",
                "குளிர்ந்த காலை நேரத்தில் வேர்ப் பகுதியில் நீர் விடுங்கள்; முதலில் மண்ணின் ஈரத்தைச் சரிபார்த்து, ஆவியாதலைக் குறைக்க மூடாக்கைப் பயன்படுத்துங்கள்.",
                language,
            )
        )

    if language == "English":
        section_titles = (
            "Status Alert",
            "Immediate Action Today",
            "Water & Resource Advice",
        )
    elif language == "Tamil":
        section_titles = (
            "நிலை எச்சரிக்கை",
            "இன்றே செய்ய வேண்டியவை",
            "நீர் மற்றும் வள ஆலோசனை",
        )
    else:
        section_titles = (
            "Status Alert / நிலை எச்சரிக்கை",
            "Immediate Action Today / இன்றே செய்ய வேண்டியவை",
            "Water & Resource Advice / நீர் மற்றும் வள ஆலோசனை",
        )
    section_contents = (
        status_details,
        [_pair(english, tamil, language) for english, tamil in actions[:3]],
        water_details,
    )
    sections = []
    for title, contents in zip(section_titles, section_contents):
        sections.append(
            title
            + "\n"
            + "\n".join(
                f"{index}. {content}"
                for index, content in enumerate(contents, 1)
            )
        )
    return "\n\n".join(sections)


def _brief_sections_hindi(
    vision_res: Optional[Mapping[str, object]],
    audio_res: Optional[Mapping[str, object]],
    opt_res: Optional[Mapping[str, object]],
) -> str:
    risk = _risk_level(vision_res, audio_res)
    risk_label = {
        "high": "उच्च जोखिम",
        "moderate": "मध्यम जोखिम",
        "low": "कम जोखिम",
    }[risk]
    status_details = [f"खेत की स्थिति: {risk_label}।"]

    vision_score = _number(vision_res, "severity_score")
    chlorosis_pct = _number(vision_res, "chlorosis_pct")
    necrosis_pct = _number(vision_res, "necrosis_pct")
    if vision_res is not None:
        if vision_score is not None:
            findings = []
            if chlorosis_pct is not None:
                findings.append(f"पीलापन {chlorosis_pct:.1f}%")
            if necrosis_pct is not None:
                findings.append(f"ऊतक क्षति {necrosis_pct:.1f}%")
            detail = f" ({', '.join(findings)})" if findings else ""
            status_details.append(
                f"पत्ती पर तनाव: {vision_score:.1f}/100{detail}।"
            )
        if vision_res.get("qa_passed") is False:
            status_details.append(
                "तस्वीर साफ़ रोशनी में दोबारा लें; धुंधली तस्वीर पर उपचार तय न करें।"
            )

    audio_score = _number(audio_res, "severity_score")
    pest_pct = _number(audio_res, "pest_band_pct")
    pulse_activity = _number(audio_res, "pulse_activity")
    if audio_res is not None and audio_score is not None:
        audio_details = []
        if pest_pct is not None:
            audio_details.append(f"कीट आवृत्ति {pest_pct:.1f}%")
        if pulse_activity is not None:
            audio_details.append(f"धड़कन गतिविधि {pulse_activity:.2f}")
        suffix = f" ({', '.join(audio_details)})" if audio_details else ""
        status_details.append(
            f"आवाज़ से कीट जोखिम संकेत: {audio_score:.1f}/100{suffix}। "
            "इसे खेत में देखकर पुष्टि करें।"
        )
    if vision_res is None and audio_res is None:
        status_details.append(
            "जाँच के आँकड़े उपलब्ध नहीं हैं; खेत में फसल को देखकर स्थिति जाँचें।"
        )

    actions = []
    leaf_status = _result_text(vision_res, "status").casefold()
    leaf_stressed = (
        (vision_score is not None and vision_score >= 15)
        or "stress" in leaf_status
        or "blight" in leaf_status
        or (chlorosis_pct or 0) + (necrosis_pct or 0) >= 5
    )
    if vision_res is not None and vision_res.get("qa_passed") is False:
        actions.append(
            "कार्रवाई से पहले पत्ती की साफ़ तस्वीर समान प्राकृतिक रोशनी में दोबारा लें।"
        )
    elif leaf_stressed:
        actions.append(
            "बहुत प्रभावित पत्तियाँ हटाकर खेत से बाहर रखें और पौधों के बीच औज़ार साफ़ करें।"
        )
    else:
        actions.append(
            "आज हर खेत से लगभग 10 पौधे देखें; पत्तियों के दोनों ओर नए लक्षण जाँचें।"
        )

    audio_status = _result_text(audio_res, "status").casefold()
    if (audio_score or 0.0) >= 35 or "moderate pest" in audio_status or "outbreak" in audio_status:
        actions.append(
            "शाम को तने और पत्तियों के नीचे जाँचें; दिखने वाले अंडे या इल्लियाँ हाथ से हटाएँ और सही फसल वाला फेरोमोन ट्रैप लगाएँ।"
        )
    elif audio_res is not None and (
        "pollinator" in audio_status
        or ((audio_score or 0.0) < 25 and (pest_pct or 0.0) < 20)
    ):
        actions.append(
            "फूलों के समय तेज़ असर वाले छिड़काव से बचें और खेत की फूलों वाली मेड़ सुरक्षित रखें।"
        )
    elif audio_res is not None:
        actions.append(
            "कीट की पुष्टि के लिए सुबह या शाम फिर जाँचें; पुष्टि होने पर हाथ से हटाएँ या सही ट्रैप लगाएँ।"
        )
    actions.append(
        "जड़ों के पास सूखी फसल-अवशेष की हल्की परत रखें, तने से दूर रखकर पानी का वाष्पीकरण घटाएँ।"
    )

    water_details = []
    if opt_res is not None:
        total_water = _number(opt_res, "total_water_used")
        utilization = _number(opt_res, "water_utilization_pct")
        total_cost = _number(opt_res, "total_cost_inr")
        yield_protected = _number(opt_res, "total_yield_protected_inr")
        water_saved = _number(opt_res, "water_saved_vs_unoptimized")
        if total_water is not None:
            water_details.append(
                f"योजना में {total_water:,.0f} लीटर पानी लगेगा "
                f"(उपलब्ध पानी का {utilization or 0:.1f}%)।"
            )
        if total_cost is not None or yield_protected is not None or water_saved is not None:
            estimates = []
            if total_cost is not None:
                estimates.append(f"सिंचाई लागत INR {total_cost:,.0f}")
            if yield_protected is not None:
                estimates.append(f"अनुमानित उपज सुरक्षा INR {yield_protected:,.0f}")
            if water_saved is not None:
                estimates.append(f"पानी की बचत {water_saved:,.0f} लीटर")
            water_details.append("अनुमान: " + ", ".join(estimates) + "।")
        for plot_name, amount, fulfillment in _selected_allocations(opt_res)[:3]:
            water_details.append(
                f"{plot_name} को प्राथमिकता दें: {amount:,.0f} लीटर "
                f"(ज़रूरत का {fulfillment:.0f}%)।"
            )
        if opt_res.get("success") is False:
            water_details.append(
                "सरल वैकल्पिक गणना इस्तेमाल हुई है; खेत की मौजूदा स्थिति से आवंटन मिलाएँ।"
            )
        if not water_details:
            water_details.append(
                "जड़ों में लक्षित सिंचाई करें और दोपहर की तेज़ गर्मी में पानी देने से बचें।"
            )
    else:
        water_details.append(
            "ठंडी सुबह जड़ों में पानी दें, पहले मिट्टी की नमी जाँचें और वाष्पीकरण घटाने के लिए मल्च रखें।"
        )

    sections = (
        ("स्थिति चेतावनी", status_details),
        ("आज के तुरंत कदम", actions[:3]),
        ("पानी और संसाधन सलाह", water_details),
    )
    return "\n\n".join(
        title
        + "\n"
        + "\n".join(
            f"{index}. {content}" for index, content in enumerate(contents, 1)
        )
        for title, contents in sections
    )


def _call_adaption(messages: list[dict[str, str]]) -> Optional[str]:
    api_key = _setting("ADAPTION_API_KEY")
    if not api_key:
        return None
    api_url = _setting("ADAPTION_API_URL")
    if not api_url:
        return None
    model = _setting("ADAPTION_MODEL")
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload: dict[str, object] = {
        "messages": messages,
        "temperature": 0.4,
    }
    if model:
        payload["model"] = model

    try:
        response = requests.post(
            api_url,
            headers=headers,
            json=payload,
            timeout=API_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        response_data = response.json()
        content = response_data["choices"][0]["message"]["content"]
        if not isinstance(content, str) or not content.strip():
            return None
        return content.strip()
    except (
        requests.RequestException,
        ValueError,
        TypeError,
        KeyError,
        IndexError,
        AttributeError,
    ):
        return None


def _call_gemini(
    prompt: str,
    config: Any = None,
    deadline: float | None = None,
) -> Optional[str]:
    try:
        from google import genai
        from vision_engine import (
            GEMINI_MODELS,
            _gemini_api_keys,
        )

        api_keys = _gemini_api_keys()
    except Exception as error:
        print(f"[KalamAI Advisory] Gemini setup failed: {error}")
        LOGGER.warning("Gemini advisory unavailable; using offline advice: %s", error)
        return None
    if not api_keys:
        return None

    with _GEMINI_CONFIG_LOCK:
        cached_config = _WORKING_GEMINI_CONFIG
    candidates: list[tuple[str, str]] = []
    if (
        cached_config
        and cached_config[0] in api_keys
        and cached_config[1] in GEMINI_MODELS
    ):
        candidates.append(cached_config)
    candidates.extend(
        (api_key, model_name)
        for api_key in api_keys
        for model_name in GEMINI_MODELS
        if (api_key, model_name) not in candidates
    )
    clients: dict[str, Any] = {}
    for api_key, model_name in candidates:
        if deadline is not None and monotonic() >= deadline:
            return None
        try:
            client = clients.get(api_key)
            if client is None:
                client = genai.Client(
                    api_key=api_key,
                    http_options={
                        "timeout": GEMINI_QA_TIMEOUT_MS,
                        "retry_options": {"attempts": 1},
                    },
                )
                clients[api_key] = client
            request_options: dict[str, Any] = {
                "model": model_name,
                "contents": prompt,
            }
            if config is not None:
                request_options["config"] = config
            response = client.models.generate_content(**request_options)
            answer = response.text
            if isinstance(answer, str) and answer.strip():
                _remember_working_gemini_config(api_key, model_name)
                return answer.strip()
            raise ValueError("Gemini returned an empty advisory response")
        except Exception as error:
            _clear_working_gemini_config((api_key, model_name))
            LOGGER.warning(
                "Gemini advisory model %s failed; trying the next model or key: %s",
                model_name,
                error,
            )
            print(f"[Advisory Gemini Error] {model_name}: {error}")
    return None


def _remember_working_gemini_config(api_key: str, model_name: str) -> None:
    global _WORKING_GEMINI_CONFIG
    with _GEMINI_CONFIG_LOCK:
        _WORKING_GEMINI_CONFIG = (api_key, model_name)


def _clear_working_gemini_config(config: tuple[str, str] | None) -> None:
    global _WORKING_GEMINI_CONFIG
    if config is None:
        return
    with _GEMINI_CONFIG_LOCK:
        if _WORKING_GEMINI_CONFIG == config:
            _WORKING_GEMINI_CONFIG = None


def _generate_gemini_qa_answer(
    prompt: str,
    deadline: float,
) -> Optional[str]:
    try:
        from google.genai import types
    except Exception as error:
        print(f"[KalamAI Advisory] Gemini setup failed: {error}")
        LOGGER.warning("Gemini Q&A unavailable; using offline advice: %s", error)
        return None

    if monotonic() >= deadline:
        return None
    return _call_gemini(
        prompt,
        config=types.GenerateContentConfig(
            max_output_tokens=250,
            temperature=0.3,
        ),
        deadline=deadline,
    )


def _call_gemini_for_question(prompt: str) -> Optional[str]:
    try:
        from vision_engine import _gemini_api_keys

        if not _gemini_api_keys():
            return None
    except Exception as error:
        print(f"[Advisory Gemini Error] key loading failed: {error}")
        return None
    with _GEMINI_CONFIG_LOCK:
        cached_config = _WORKING_GEMINI_CONFIG
    deadline = monotonic() + GEMINI_QA_TIMEOUT_SECONDS
    executor: ThreadPoolExecutor | None = None
    try:
        executor = ThreadPoolExecutor(max_workers=1)
        future = executor.submit(
            _generate_gemini_qa_answer,
            prompt,
            deadline,
        )
        return future.result(timeout=12.0)
    except FutureTimeoutError:
        future.cancel()
        _clear_working_gemini_config(cached_config)
        print("[KalamAI Advisory] Gemini Q&A timed out after 12.0 seconds")
        LOGGER.warning("Gemini Q&A exceeded twelve seconds; using offline advice")
        return None
    except Exception as error:
        LOGGER.warning("Gemini Q&A failed; using offline advice: %s", error)
        return None
    finally:
        if executor is not None:
            executor.shutdown(wait=False, cancel_futures=True)


def _gemini_scan_context(
    vision_res: Optional[Mapping[str, object]],
    audio_res: Optional[Mapping[str, object]],
    opt_res: Optional[Mapping[str, object]],
) -> dict[str, object]:
    context: dict[str, object] = {}
    if vision_res is not None:
        vision_context = {
            key: vision_res[key]
            for key in (
                "crop",
                "detected_crop",
                "disease_name",
                "detected_disease",
                "status",
                "severity_score",
                "confidence_pct",
                "chlorosis_pct",
                "necrosis_pct",
                "summary",
            )
            if key in vision_res and vision_res[key] is not None
        }
        remedy = vision_res.get("remedy")
        if isinstance(remedy, Mapping):
            remedy_name = remedy.get("name")
            if isinstance(remedy_name, Mapping):
                vision_context["remedy_name"] = dict(remedy_name)
        context["leaf_vision"] = vision_context
    if audio_res is not None:
        context["acoustic_triage"] = {
            key: audio_res[key]
            for key in (
                "status",
                "severity_score",
                "summary",
                "dominant_freq_hz",
                "pulse_activity",
                "pest_band_pct",
            )
            if key in audio_res and audio_res[key] is not None
        }
    if opt_res is not None:
        context["water_allocation"] = {
            key: opt_res[key]
            for key in (
                "summary",
                "total_water_used",
                "water_saved_vs_unoptimized",
                "total_yield_protected_inr",
                "total_cost_inr",
            )
            if key in opt_res and opt_res[key] is not None
        }
    return context


def generate_field_brief(
    vision_res: Optional[Mapping[str, object]] = None,
    audio_res: Optional[Mapping[str, object]] = None,
    opt_res: Optional[Mapping[str, object]] = None,
    language: str = DEFAULT_LANGUAGE,
) -> FieldBriefResult:
    """Create a practical multilingual brief from available field diagnostics."""
    selected_language = _normalise_language(language)
    if selected_language == "Hindi":
        offline_brief = _brief_sections_hindi(vision_res, audio_res, opt_res)
    else:
        offline_brief = _brief_sections(
            vision_res,
            audio_res,
            opt_res,
            selected_language,
        )
    scan_context = json.dumps(
        _gemini_scan_context(vision_res, audio_res, opt_res),
        ensure_ascii=False,
        default=str,
    )
    prompt = (
        "You are an experienced, careful Indian agronomist. Create a concise, "
        f"practical bullet-point action plan in {selected_language}. Use exactly "
        "these sections (translate headings naturally when not English): "
        "Immediate Action Today; Organic/Safe Medicine; Water & Prevention. "
        "Use the structured findings and verified offline draft below. Do not "
        "invent crop measurements, diagnoses, or water allocations. Treat acoustic "
        "pest triage as a signal that must be confirmed in the field. Give safe "
        "Indian agricultural guidance; for chemicals, require a crop-registered "
        "product, current label dose, protective equipment, and pre-harvest interval. "
        "Keep the plan short and usable by a farmer.\n\n"
        f"Structured field results:\n{scan_context}\n\n"
        f"Verified offline draft:\n{offline_brief}"
    )
    api_brief = _call_gemini(prompt)
    return {
        "brief": api_brief or offline_brief,
        "source": (
            "✨ Gemini Agri-AI"
            if api_brief
            else "🟢 Offline Advisory Engine"
        ),
        "language": selected_language,
    }


def _offline_answer(question: str, context_summary: str, language: str) -> str:
    if language == "Hindi":
        return _offline_answer_hindi(question, context_summary)
    normalized_question = question.casefold()
    context = context_summary.strip()[:3_000]

    if any(word in normalized_question for word in ("தண்ணீர்", "நீர்", "பாசனம்", "water", "irrigat")):
        english = (
            "Check soil moisture before irrigating, then water slowly at the root zone "
            "in the cool morning and mulch to reduce evaporation. Use the plot-level "
            "allocation in your field plan for exact litres."
        )
        tamil = (
            "பாசனத்திற்கு முன் மண்ணின் ஈரத்தைச் சரிபார்த்து, குளிர்ந்த காலை நேரத்தில் "
            "வேர்ப் பகுதியில் மெதுவாக நீர் விடுங்கள்; ஆவியாதலைக் குறைக்க மூடாக்கைப் "
            "பயன்படுத்துங்கள். துல்லியமான லிட்டர் அளவுக்கு வயல் திட்டத்தின் நில வாரியான "
            "ஒதுக்கீட்டைப் பின்பற்றுங்கள்."
        )
    elif any(
        word in normalized_question
        for word in ("blight", "fungus", "disease", "leaf", "இலை", "கருகல்", "நோய்")
    ):
        english = (
            "For suspected leaf blight, remove heavily affected leaves and take them "
            "out of the field, clean tools between plants, avoid wetting foliage, and "
            "improve spacing for airflow. Confirm the cause before applying any treatment."
        )
        tamil = (
            "இலைக் கருகல் எனச் சந்தேகித்தால், அதிகம் பாதிக்கப்பட்ட இலைகளை அகற்றி "
            "வயலுக்கு வெளியே எடுத்துச் செல்லுங்கள்; செடிகளுக்கு இடையில் கருவிகளைச் "
            "சுத்தம் செய்து, இலைகளை நனைக்கும் பாசனத்தைத் தவிர்த்து காற்றோட்டம் ஏற்படுத்துங்கள். "
            "எந்தச் சிகிச்சைக்கும் முன் காரணத்தை உறுதிப்படுத்துங்கள்."
        )
    elif any(
        word in normalized_question
        for word in ("pest", "insect", "worm", "caterpillar", "பூச்சி", "புழு")
    ):
        english = (
            "Inspect leaf undersides and stems at dawn or dusk, hand-remove visible "
            "egg masses or larvae, and use a trap specific to the confirmed crop pest. "
            "Avoid broad-spectrum sprays, especially while crops are flowering."
        )
        tamil = (
            "விடியற்காலையிலோ மாலையிலோ இலை அடிப்புறத்தையும் தண்டுகளையும் பாருங்கள்; "
            "தெரியும் முட்டைக் கூட்டங்கள் அல்லது புழுக்களை கையால் அகற்றி, உறுதிப்படுத்திய "
            "பூச்சிக்கேற்ற பொறியைப் பயன்படுத்துங்கள். குறிப்பாக பயிர் பூக்கும் போது "
            "பரந்த தாக்கமுள்ள தெளிப்புகளைத் தவிர்க்கவும்."
        )
    elif any(
        word in normalized_question
        for word in ("pollinator", "bee", "pollination", "தேனீ", "மகரந்த")
    ):
        english = (
            "Keep flowering field margins intact and avoid broad-spectrum sprays during "
            "flowering; if treatment is essential, confirm the pest and choose a "
            "targeted option with local agricultural guidance."
        )
        tamil = (
            "வயல் ஓரப் பூக்கும் செடிகளைப் பாதுகாத்து, பூக்கும் காலத்தில் பரந்த தாக்கமுள்ள "
            "தெளிப்புகளைத் தவிர்க்கவும்; சிகிச்சை அவசியமெனில் பூச்சியை உறுதிப்படுத்தி "
            "உள்ளூர் வேளாண் ஆலோசனையுடன் குறிப்பிட்ட முறையைத் தேர்ந்தெடுக்கவும்."
        )
    elif any(
        word in normalized_question
        for word in ("soil", "fertilizer", "compost", "மண்", "உரம்")
    ):
        english = (
            "Use mature compost in small, soil-test-informed amounts, keep crop residues "
            "as surface mulch where disease risk is low, and avoid applying fertilizer "
            "to dry or waterlogged soil."
        )
        tamil = (
            "மண் பரிசோதனைக்கு ஏற்ப நன்கு மக்கிய உரத்தைச் சிறிதளவு பயன்படுத்துங்கள்; "
            "நோய் அபாயம் குறைந்த இடங்களில் பயிர் எச்சங்களை மேற்பரப்பு மூடாக்காக வையுங்கள்; "
            "மிக வறண்ட அல்லது நீர் தேங்கிய மண்ணில் உரமிட வேண்டாம்."
        )
    else:
        english = (
            "Scout a few plants across the plot and note the crop, affected plant part, "
            "how quickly symptoms are spreading, and recent irrigation or weather. "
            "Share those details for a more specific recommendation."
        )
        tamil = (
            "வயலின் பல பகுதிகளில் சில செடிகளைப் பார்த்து, பயிர் பெயர், பாதிக்கப்பட்ட "
            "பகுதி, அறிகுறி பரவும் வேகம், சமீபத்திய பாசனம் அல்லது வானிலை ஆகியவற்றைக் "
            "குறித்துக்கொள்ளுங்கள். மேலும் குறிப்பான ஆலோசனைக்கு இத்தகவல்களைப் பகிருங்கள்."
        )

    if context:
        english += f"\nField context: {context}"
        tamil += f"\nவயல் விவரம்: {context}"
    return _pair(english, tamil, language)


def _offline_answer_hindi(question: str, context_summary: str) -> str:
    normalized_question = question.casefold()
    if any(word in normalized_question for word in ("पानी", "सिंचाई", "water", "irrigat")):
        answer = (
            "सिंचाई से पहले मिट्टी की नमी जाँचें। ठंडी सुबह जड़ों के पास धीरे-धीरे पानी दें "
            "और वाष्पीकरण घटाने के लिए मल्च रखें। सही लीटर मात्रा के लिए खेत की योजना में "
            "दिए गए प्लॉट-वार आवंटन का पालन करें।"
        )
    elif any(
        word in normalized_question
        for word in ("blight", "fungus", "disease", "leaf", "पत्ती", "रोग", "झुलसा")
    ):
        answer = (
            "पत्ती झुलसा होने का संदेह हो तो बहुत प्रभावित पत्तियाँ हटाकर खेत से बाहर रखें, "
            "पौधों के बीच औज़ार साफ़ करें, पत्तियाँ भिगोने से बचें और हवा के लिए उचित दूरी रखें। "
            "कोई उपचार करने से पहले कारण की पुष्टि करें।"
        )
    elif any(
        word in normalized_question
        for word in ("pest", "insect", "worm", "कीट", "इल्ली", "कृमि")
    ):
        answer = (
            "सुबह या शाम पत्तियों के नीचे और तनों की जाँच करें। दिखने वाले अंडों या इल्लियों "
            "को हाथ से हटाएँ और पुष्टि किए गए कीट के लिए सही ट्रैप लगाएँ। फूल आने पर तेज़ "
            "असर वाले छिड़काव से बचें।"
        )
    elif any(
        word in normalized_question
        for word in ("pollinator", "bee", "pollination", "मधुमक्खी", "परागण")
    ):
        answer = (
            "फूलों वाली खेत-मेड़ों को सुरक्षित रखें और फूल आने के समय तेज़ असर वाले छिड़काव "
            "से बचें। उपचार ज़रूरी हो तो कीट की पुष्टि कर स्थानीय कृषि सलाह से लक्षित उपाय चुनें।"
        )
    elif any(
        word in normalized_question
        for word in ("soil", "fertilizer", "compost", "मिट्टी", "खाद", "उर्वरक")
    ):
        answer = (
            "मिट्टी की जाँच के अनुसार थोड़ी मात्रा में अच्छी तरह सड़ी खाद दें। जहाँ रोग का "
            "जोखिम कम हो वहाँ फसल-अवशेष को मल्च रखें; बहुत सूखी या पानी भरी मिट्टी में खाद न डालें।"
        )
    else:
        answer = (
            "खेत के अलग-अलग हिस्सों में कुछ पौधे देखें। फसल, प्रभावित भाग, लक्षण कितनी जल्दी "
            "फैल रहे हैं और हाल की सिंचाई या मौसम लिखें; अधिक सटीक सलाह के लिए ये जानकारी साझा करें।"
        )
    context = context_summary.strip()[:3_000]
    if context:
        answer += f"\nखेत की जानकारी: {context}"
    return answer


@lru_cache(maxsize=1)
def _offline_search_index():
    references: list[tuple[str, int]] = []
    documents: list[str] = []
    entry_terms: list[set[str]] = []

    for index, entry in enumerate(AGRI_KB):
        question = entry.get("question") or entry["id"].replace("_", " ")
        tags = entry.get("tags", [])
        keywords = entry["keywords"]
        entry_terms.append(
            _query_terms(
                " ".join(
                    [entry["id"].replace("_", " "), question, *tags, *keywords]
                )
            )
        )
        documents.append(
            " ".join(
                [
                    question,
                    *tags,
                    *keywords,
                ]
            )
        )
        references.append(("kb", index))

    for index, card in enumerate(DISEASE_LIBRARY):
        card_text = [card["id"].replace("_", " "), card["crop"], card["condition_type"]]
        card_text.extend(card["name"].values())
        card_text.extend(card["symptoms"].values())
        entry_terms.append(_query_terms(" ".join(card_text)))
        documents.append(" ".join(card_text))
        references.append(("remedy", index))

    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        lowercase=True,
        sublinear_tf=True,
        stop_words="english",
    )
    document_matrix = vectorizer.fit_transform(documents)
    return vectorizer, document_matrix, references, entry_terms


_GENERIC_QUERY_TERMS = {
    "a",
    "about",
    "are",
    "crop",
    "crops",
    "disease",
    "diseases",
    "do",
    "for",
    "in",
    "is",
    "of",
    "plant",
    "plants",
    "pest",
    "pests",
    "present",
    "the",
    "what",
    "which",
}


def _query_terms(text: str) -> set[str]:
    tokens = re.findall(r"[\w]+", text.casefold())
    normalized = {
        {"plants": "plant", "crops": "crop", "diseases": "disease"}.get(
            token, token
        )
        for token in tokens
    }
    return normalized


def _offline_intent_boosts(question: str) -> dict[str, float]:
    terms = _query_terms(question)
    boosts: dict[str, float] = {}
    if "pest" in terms and ("disease" in terms or "borne" in terms or "vector" in terms):
        boosts["pest_and_pest_borne_diseases"] = 0.75
    if (
        "disease" in terms
        and "plant" in terms
        and bool(terms & {"type", "types", "kind", "kinds"})
    ):
        boosts["plant_disease_types"] = 0.75
    if terms & {"blight", "spot", "spots", "lesion", "lesions"} and terms & {
        "organic",
        "neem",
        "trichoderma",
        "baking",
        "fungal",
    }:
        boosts["organic_leaf_blight_spot_management"] = 0.35
    if terms & {"scout", "scouting", "ipm", "threshold"}:
        boosts["integrated_pest_management_scouting"] = 0.35
    return boosts


def _mapping_string(result: Optional[Mapping[str, object]], key: str) -> str:
    if result is None:
        return ""
    value = result.get(key)
    return str(value).strip() if isinstance(value, (str, int, float)) else ""


def _active_field_context(
    context_summary: str,
    vision_res: Optional[Mapping[str, object]],
    audio_res: Optional[Mapping[str, object]],
    opt_res: Optional[Mapping[str, object]],
) -> tuple[str, str, list[dict[str, str]]]:
    details: list[str] = []
    search_terms: list[str] = []
    facts: list[dict[str, str]] = []
    has_current_result = any(
        result is not None for result in (vision_res, audio_res, opt_res)
    )

    if vision_res is not None:
        crop = (
            _mapping_string(vision_res, "detected_crop")
            or _mapping_string(vision_res, "crop")
        )
        disease = _mapping_string(vision_res, "detected_disease")
        remedy = vision_res.get("remedy")
        remedy_names: list[str] = []
        if isinstance(remedy, Mapping):
            names = remedy.get("name")
            if isinstance(names, Mapping):
                remedy_names = [
                    str(names.get(code, "")).strip()
                    for code in ("en", "ta", "hi")
                    if names.get(code)
                ]
        if not disease and remedy_names:
            disease = remedy_names[0]
        status = _mapping_string(vision_res, "status")
        severity = _number(vision_res, "severity_score")
        vision_detail = (
            f"Leaf scan: crop {crop or 'unknown'}; "
            f"finding {disease or 'not classified'}; status {status or 'unknown'}"
        )
        if severity is not None:
            vision_detail += f"; severity {severity:.1f}/100"
        details.append(vision_detail + ".")
        search_terms.extend([crop, disease, status, *remedy_names])
        facts.append(
            {
                "type": "vision",
                "crop": crop,
                "disease": disease,
                "status": status,
            }
        )

    if audio_res is not None:
        status = _mapping_string(audio_res, "status")
        severity = _number(audio_res, "severity_score")
        audio_detail = (
            f"Acoustic triage: signal status {status or 'unknown'}; "
            "confirm suspected pests by inspecting the field"
        )
        if severity is not None:
            audio_detail += f"; risk score {severity:.1f}/100"
        details.append(audio_detail + ".")
        search_terms.extend(
            [status, _mapping_string(audio_res, "summary"), "pest insect field sound"]
        )
        facts.append({"type": "audio", "status": status})

    if opt_res is not None:
        optimizer_summary = _mapping_string(opt_res, "summary")
        water_used = _number(opt_res, "total_water_used")
        water_saved = _number(opt_res, "water_saved_vs_unoptimized")
        if optimizer_summary:
            details.append(f"Water allocation: {optimizer_summary}")
        else:
            water_detail = "Water allocation"
            if water_used is not None:
                water_detail += f"; allocated {water_used:.0f} litres"
            if water_saved is not None:
                water_detail += f"; saved {water_saved:.0f} litres"
            details.append(water_detail + ".")
        search_terms.extend(
            [
                optimizer_summary,
                "irrigation water allocation drip drought",
            ]
        )
        facts.append(
            {
                "type": "water",
                "water_used": f"{water_used:.0f}" if water_used is not None else "",
                "water_saved": f"{water_saved:.0f}" if water_saved is not None else "",
            }
        )

    if not has_current_result and context_summary.strip():
        summary = context_summary.strip()[:3_000]
        details.append(summary)
        search_terms.append(summary)

    return "\n".join(details)[:3_000], " ".join(search_terms), facts


def _is_ambiguous_follow_up(question: str) -> bool:
    normalized = question.casefold()
    if re.search(r"\b(?:this|that|it|these|those)\b", normalized):
        return True
    return any(
        term in normalized
        for term in (
            "idha",
            "itha",
            "idhai",
            "ithai",
            "ithu",
            "ithuku",
            "epdi sari",
            "இதை",
            "இதற்கு",
            "இதனை",
            "இது",
            "कैसे ठीक",
            "इसे",
            "इसका",
            "इस समस्या",
            "अब क्या",
        )
    )


def _localized_answer(texts: Mapping[str, str], language: str) -> str:
    if language == "English":
        return texts.get("en", "")
    if language == "Tamil":
        return texts.get("ta") or texts.get("en", "")
    if language == "Hindi":
        return texts.get("hi") or texts.get("en", "")
    return f"English:\n{texts.get('en', '')}\n\nதமிழ்:\n{texts.get('ta') or texts.get('en', '')}"


def _render_search_result(
    reference: tuple[str, int],
    language: str,
) -> str:
    kind, index = reference
    if kind == "kb":
        return _localized_answer(AGRI_KB[index]["answer"], language)

    card = DISEASE_LIBRARY[index]
    if language == "English":
        code = "en"
        headings = ("Symptoms", "Organic care", "Treatment option", "Prevention")
    elif language == "Tamil":
        code = "ta"
        headings = ("அறிகுறிகள்", "இயற்கை பராமரிப்பு", "சிகிச்சை வழி", "தடுப்பு")
    elif language == "Hindi":
        code = "hi"
        headings = ("लक्षण", "जैविक देखभाल", "उपचार विकल्प", "बचाव")
    else:
        english = _render_search_result(reference, "English")
        tamil = _render_search_result(reference, "Tamil")
        return f"{english}\n\nதமிழ்:\n{tamil}"

    fields = ("symptoms", "organic_treatment", "chemical_treatment", "prevention")
    lines = [card["name"].get(code) or card["name"]["en"]]
    for heading, field in zip(headings, fields):
        lines.append(f"{heading}: {card[field].get(code) or card[field]['en']}")
    return "\n".join(lines)


def _context_prefix(
    facts: list[dict[str, str]],
    language: str,
) -> str:
    if not facts:
        return ""
    lines: list[str] = []
    for fact in facts:
        if fact["type"] == "vision":
            if language == "Tamil":
                lines.append(
                    f"உங்கள் சமீபத்திய இலைப் பரிசோதனை: {fact['crop'] or 'பயிர் தெரியவில்லை'}; "
                    f"கண்டறிந்த நிலை {fact['disease'] or 'குறிப்பில்லை'}; "
                    f"முடிவு {fact['status'] or 'தெரியவில்லை'}."
                )
            elif language == "Hindi":
                lines.append(
                    f"आपकी हाल की पत्ती जाँच: {fact['crop'] or 'फसल अज्ञात'}; "
                    f"पहचानी गई समस्या {fact['disease'] or 'उपलब्ध नहीं'}; "
                    f"स्थिति {fact['status'] or 'अज्ञात'}।"
                )
            else:
                lines.append(
                    f"Current leaf scan: {fact['crop'] or 'crop unknown'}; "
                    f"finding {fact['disease'] or 'not classified'}; "
                    f"status {fact['status'] or 'unknown'}."
                )
        elif fact["type"] == "audio":
            status = fact["status"] or "unknown"
            if language == "Tamil":
                lines.append(
                    f"வயல் ஒலி சோதனை: {status}; பூச்சி உள்ளதா என வயலில் உறுதிப்படுத்துங்கள்."
                )
            elif language == "Hindi":
                lines.append(
                    f"खेत की आवाज़ जाँच: {status}; कीट की पुष्टि खेत में करें।"
                )
            else:
                lines.append(
                    f"Farm sound check: {status}; confirm any suspected pest in the field."
                )
        elif fact["type"] == "water":
            if language == "Tamil":
                lines.append(
                    f"நீர் ஒதுக்கீடு: {fact['water_used'] or '—'} லிட்டர் பயன்படுத்த திட்டம், "
                    f"{fact['water_saved'] or '—'} லிட்டர் சேமிப்பு."
                )
            elif language == "Hindi":
                lines.append(
                    f"पानी आवंटन: {fact['water_used'] or '—'} लीटर उपयोग, "
                    f"{fact['water_saved'] or '—'} लीटर बचत।"
                )
            else:
                lines.append(
                    f"Water allocation: {fact['water_used'] or '—'} L used, "
                    f"{fact['water_saved'] or '—'} L saved."
                )
    return "\n".join(lines)


def _question_mentions_context(
    question: str,
    facts: list[dict[str, str]],
) -> bool:
    normalized = question.casefold()
    for fact in facts:
        if fact["type"] == "vision":
            for value in (fact.get("crop", ""), fact.get("disease", "")):
                if value and len(value) >= 3 and value.casefold() in normalized:
                    return True
        elif fact["type"] == "audio" and any(
            term in normalized
            for term in ("pest", "insect", "sound", "audio", "பூச்சி", "कीट")
        ):
            return True
        elif fact["type"] == "water" and any(
            term in normalized
            for term in ("water", "irrig", "litre", "லிட்டர்", "பாசனம்", "पानी", "सिंचाई")
        ):
            return True
    return False


def _tfidf_offline_answer(
    question: str,
    context_summary: str,
    language: str,
    vision_res: Optional[Mapping[str, object]] = None,
    audio_res: Optional[Mapping[str, object]] = None,
    opt_res: Optional[Mapping[str, object]] = None,
) -> tuple[str, str]:
    context_text, context_terms, facts = _active_field_context(
        context_summary,
        vision_res,
        audio_res,
        opt_res,
    )
    vectorizer, document_matrix, references, entry_terms = _offline_search_index()
    question_text = question.strip()[:2_000]
    query_tokens = _query_terms(question_text)
    specific_tokens = query_tokens - _GENERIC_QUERY_TERMS
    intent_boosts = _offline_intent_boosts(question_text)
    if not specific_tokens and not intent_boosts:
        return _offline_answer(question, context_text, language), ""

    question_vector = vectorizer.transform([question_text])
    question_scores = cosine_similarity(question_vector, document_matrix).ravel()
    question_best_score = float(question_scores.max()) if question_scores.size else 0.0
    use_context = bool(context_terms) and (
        _is_ambiguous_follow_up(question_text) or question_best_score < 0.12
    )
    search_text = (
        f"{question_text} {context_terms}" if use_context else question_text
    )
    search_vector = vectorizer.transform([search_text])
    scores = cosine_similarity(search_vector, document_matrix).ravel()
    if not scores.size:
        return _offline_answer(question, context_text, language), ""

    for index, (kind, item_index) in enumerate(references):
        matching_terms = specific_tokens & entry_terms[index]
        if matching_terms:
            scores[index] += min(0.30, 0.075 * len(matching_terms))
        if kind == "kb":
            scores[index] += intent_boosts.get(AGRI_KB[item_index]["id"], 0.0)

    best_index = int(scores.argmax())
    if float(scores[best_index]) < 0.12:
        return _offline_answer(question, context_text, language), ""

    answer = _render_search_result(references[best_index], language)
    if use_context or _question_mentions_context(question_text, facts):
        prefix = _context_prefix(facts, language)
        if not prefix and context_text:
            if language == "Tamil":
                prefix = f"வயல் விவரம்:\n{context_text[:600]}"
            elif language == "Hindi":
                prefix = f"खेत की जानकारी:\n{context_text[:600]}"
            else:
                prefix = f"Field context:\n{context_text[:600]}"
        if prefix:
            answer = f"{prefix}\n\n{answer}"
    return answer, context_text


def answer_farmer_question(
    question: str,
    context_summary: str = "",
    language: str = DEFAULT_LANGUAGE,
    vision_res: Optional[Mapping[str, object]] = None,
    audio_res: Optional[Mapping[str, object]] = None,
    opt_res: Optional[Mapping[str, object]] = None,
) -> FarmerAnswerResult:
    """Answer with offline TF-IDF retrieval, optionally enhanced by Gemini."""
    selected_language = _normalise_language(language)
    offline_answer, active_context = _tfidf_offline_answer(
        question,
        context_summary,
        selected_language,
        vision_res,
        audio_res,
        opt_res,
    )
    scan_context = json.dumps(
        _gemini_scan_context(vision_res, audio_res, opt_res),
        ensure_ascii=False,
        default=str,
    )
    effective_context = active_context or context_summary[:3_000]
    prompt = (
        "You are KalamAI, a careful Indian agricultural advisor. Answer the "
        "farmer's question directly with clear, practical steps, in "
        f"{selected_language}. Use the latest scan context where relevant. "
        "Cover any crop or plant, disease, pest, safe dosage, organic remedy, "
        "fertilizer, or irrigation question accurately. Do not invent measurements "
        "or chemical rates. For pesticides and fertilizers, advise only products "
        "registered for the crop and state, follow the current label, protective "
        "equipment, and pre-harvest interval, and recommend local confirmation "
        "when diagnosis is uncertain. Acoustic alerts are not confirmed pest IDs. "
        "Answer with 3-4 concise, practical bullet points in the selected language, "
        "suitable for a farmer.\n\n"
        f"Farmer question:\n{question[:2_000]}\n\n"
        f"Current structured field results:\n{scan_context}\n\n"
        f"Field context summary:\n{effective_context[:3_000]}"
    )
    api_answer = _call_gemini_for_question(prompt)
    return {
        "answer": api_answer or offline_answer,
        "source": (
            "✨ Gemini Agri-AI"
            if api_answer
            else "🟢 Offline Advisory Engine"
        ),
    }


if __name__ == "__main__":
    sample_vision = {
        "severity_score": 72.4,
        "status": "Severe Stress / Blight Risk",
        "chlorosis_pct": 24.1,
        "necrosis_pct": 18.6,
        "qa_passed": True,
    }
    sample_audio = {
        "severity_score": 78.2,
        "status": "High Pest Outbreak Risk",
        "pest_band_pct": 92.7,
        "ambient_band_pct": 5.2,
        "pulse_activity": 0.74,
        "pollinator_band_pct": 2.1,
        "dominant_freq_hz": 5_891,
    }
    sample_optimizer = {
        "success": True,
        "total_water_used": 12_000,
        "water_utilization_pct": 60.0,
        "total_yield_protected_inr": 45_000,
        "total_cost_inr": 180.0,
        "water_saved_vs_unoptimized": 8_000,
    }
    sample_brief = generate_field_brief(
        vision_res=sample_vision,
        audio_res=sample_audio,
        opt_res=sample_optimizer,
        language=DEFAULT_LANGUAGE,
    )
    print(sample_brief["brief"])
