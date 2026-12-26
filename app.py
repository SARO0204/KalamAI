"""Plantix-style multilingual Streamlit application for KalamAI."""

import base64
import hashlib
import html
import math
import sqlite3
from io import BytesIO
from typing import Any

import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
from PIL import Image, UnidentifiedImageError

from i18n import t


st.set_page_config(
    page_title="KalamAI — Hybrid Crop Doctor (Online + Offline)",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    :root {
        color-scheme: light;
        --kalamai-emerald: #157347;
        --kalamai-deep: #0F5132;
        --kalamai-ink: #173327;
        --kalamai-muted: #52665B;
        --kalamai-border: #D7E4DB;
        --kalamai-bg: #F7FAF8;
    }
    html, body, [data-testid="stAppViewContainer"] {
        background: #F7FAF8;
        color: #173327;
    }
    header[data-testid="stHeader"],
    div[data-testid="stToolbar"],
    div[data-testid="stDecoration"],
    #MainMenu,
    .stDeployButton,
    footer {
        display: none !important;
        visibility: hidden !important;
        height: 0 !important;
    }
    .block-container,
    section.main > div.block-container {
        max-width: 1500px;
        padding-top: 1rem;
        padding-bottom: 2.5rem;
    }
    h1, h2, h3 { color: #173327; letter-spacing: -0.025em; }
    p, li, label, small { color: #263D31; }
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: #FFFFFF;
        border: 1px solid #D7E4DB !important;
        border-radius: 14px !important;
        box-shadow: 0 5px 18px rgba(15, 81, 50, 0.055);
    }
    div.stButton > button,
    div[data-testid="stFormSubmitButton"] > button,
    div.stDownloadButton > button {
        min-height: 2.65rem;
        border-radius: 0.7rem !important;
        font-weight: 750 !important;
        background: #157347 !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        border: 2px solid #0F5132 !important;
        transition: background-color 120ms ease, border-color 120ms ease;
    }
    div.stButton > button:hover,
    div[data-testid="stFormSubmitButton"] > button:hover,
    div.stDownloadButton > button:hover {
        background: #0F5132 !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        border-color: #063B23 !important;
    }
    div.stButton > button[kind="secondary"] {
        background: #FFFFFF !important;
        color: #0F5132 !important;
        -webkit-text-fill-color: #0F5132 !important;
        border: 2px solid #157347 !important;
    }
    div.stButton > button[kind="secondary"]:hover {
        background: #E7F3EB !important;
        color: #0F5132 !important;
        -webkit-text-fill-color: #0F5132 !important;
        border-color: #0F5132 !important;
    }
    div.stButton > button:focus-visible,
    div[data-testid="stFormSubmitButton"] > button:focus-visible {
        outline: 3px solid #E5A900 !important;
        outline-offset: 2px;
    }
    .kalamai-brand {
        font-size: 1.42rem;
        font-weight: 850;
        color: #0F5132 !important;
        -webkit-text-fill-color: #0F5132 !important;
        white-space: nowrap !important;
        line-height: 1.2;
        margin: 0;
    }
    .kalamai-brand-row {
        display: flex !important;
        flex-direction: row !important;
        align-items: center !important;
        flex-wrap: nowrap !important;
        gap: 0.5rem !important;
        white-space: nowrap;
    }
    .kalamai-offline {
        display: inline-flex;
        align-items: center;
        border-radius: 999px;
        padding: 0.23rem 0.55rem;
        color: #FFFFFF;
        background: #0F5132;
        border: 1px solid #063B23;
        font-size: 0.73rem;
        font-weight: 800;
        white-space: nowrap !important;
    }
    .kalamai-hero {
        color: #FFFFFF;
        background: linear-gradient(120deg, #0F5132 0%, #157347 62%, #258657 100%);
        border: 1px solid #0F5132;
        border-radius: 16px;
        padding: 1.55rem;
        min-height: 18rem;
        box-sizing: border-box;
        margin-bottom: 18px !important;
    }
    .kalamai-hero h1, .kalamai-hero h2, .kalamai-hero p { color: #FFFFFF; }
    .kalamai-hero p { line-height: 1.6; }
    .kalamai-feature {
        border: 1px solid #D7E4DB;
        border-radius: 14px;
        padding: 1rem;
        background: #FFFFFF;
        color: #1B2A22;
    }
    .hero-side-card {
        display: flex;
        flex-direction: column;
        justify-content: flex-start;
        height: 100%;
        min-height: 18rem;
        box-sizing: border-box;
    }
    .kalamai-feature strong {
        display: block;
        color: #0F5132 !important;
        -webkit-text-fill-color: #0F5132 !important;
        font-size: 1.15rem;
        margin-bottom: 0.5rem;
    }
    .kalamai-feature p { color: #1B2A22 !important; }
    .kalamai-step, .kalamai-advantage, .kalamai-stat {
        padding: 1rem;
        background: #FFFFFF;
        border: 1px solid #D7E4DB;
        border-radius: 14px;
        box-shadow: 0 4px 14px rgba(15,81,50,0.05);
    }
    .step-card, .stat-card, .why-card {
        display: flex;
        flex-direction: column;
        justify-content: flex-start;
        height: 100%;
        box-sizing: border-box;
    }
    .step-card { min-height: 175px; }
    .stat-card { min-height: 105px; }
    .why-card { min-height: 145px; }
    .stat-card.home-impact-stat {
        height: 100% !important;
        min-height: 115px !important;
        display: flex !important;
        flex-direction: column !important;
        justify-content: center !important;
        margin-top: 18px !important;
    }
    [data-testid="stHorizontalBlock"]:has(.home-impact-stat) {
        align-items: stretch !important;
    }
    [data-testid="stHorizontalBlock"]:has(.home-impact-stat) > [data-testid="stColumn"],
    [data-testid="stHorizontalBlock"]:has(.home-impact-stat) > [data-testid="column"] {
        display: flex !important;
        align-items: stretch !important;
    }
    .home-impact-stat .kalamai-stat-label {
        color: #14532d !important;
        font-size: 1.05rem !important;
        font-weight: 700 !important;
    }
    .st-key-top_nav_row button {
        font-size: 0.88rem !important;
        white-space: nowrap !important;
        overflow: visible !important;
        text-overflow: clip !important;
    }
    .st-key-top_nav_row { margin-top: -0.5rem !important; }
    .kalamai-step-number { color: #157347; font-size: 0.85rem; font-weight: 850; }
    .kalamai-step strong, .kalamai-advantage strong { display: block; color: #0F5132; margin: 0.35rem 0; }
    .kalamai-stat-value { color: #0F5132; font-size: 1.55rem; font-weight: 850; }
    .kalamai-stat-label { color: #52665B; font-size: 0.88rem; font-weight: 650; }
    .kalamai-stat-subtitle {
        color: #52665B;
        font-size: 0.85rem;
        font-weight: 500;
        line-height: 1.35;
        margin-top: 6px;
    }
    .kalamai-stat-subtitle:empty { display: none; }
    .kalamai-section-label { color: #157347; font-size: 0.78rem; font-weight: 850; letter-spacing: 0.08em; text-transform: uppercase; }
    .kalamai-status-card {
        padding: 1.15rem 1.35rem;
        border-radius: 14px;
        margin: 0.5rem 0 1rem;
        border: 2px solid rgba(0,0,0,0.12);
        font-size: clamp(1.2rem, 3vw, 1.65rem);
        line-height: 1.4;
        font-weight: 850;
    }
    .kalamai-status-card small { display: block; color: inherit; font-size: 0.9rem; font-weight: 650; margin-top: 0.25rem; }
    .kalamai-treatment {
        border-radius: 12px;
        padding: 0.9rem 1rem;
        margin: 0.45rem 0;
        border: 1px solid #C8D9CE;
        color: #173327;
        line-height: 1.6;
        background: #FFFFFF;
    }
    .kalamai-treatment-organic { background: #EDF8F0; border-color: #B8DCC2; }
    .kalamai-treatment-chemical { background: #F0F6FA; border-color: #BDD2E0; }
    .kalamai-treatment-prevention { background: #FFF8E8; border-color: #E9D79E; }
    .kalamai-library-card { color: #173327; font-size: 0.95rem; line-height: 1.6; }
    .kalamai-safety-note {
        color: #34483C;
        background: #FFF8E8;
        border-left: 4px solid #B78100;
        padding: 0.7rem 0.85rem;
        border-radius: 6px;
        font-size: 0.88rem;
        line-height: 1.5;
    }
    [data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #D7E4DB;
        border-radius: 12px;
        padding: 0.75rem;
        box-shadow: 0 3px 12px rgba(15,81,50,0.04);
    }
    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div {
        background: #FFFFFF;
        border-color: #A9C1B1;
    }
    div[data-baseweb="select"],
    div[data-baseweb="select"] * {
        color: #0F5132 !important;
        -webkit-text-fill-color: #0F5132 !important;
    }
    div[data-baseweb="select"] > div { background: #FFFFFF !important; }
    div[data-baseweb="popover"] [role="option"] {
        color: #0F5132 !important;
        background: #FFFFFF !important;
    }
    [data-testid="stDataFrame"], [data-testid="stTable"] { border-radius: 12px; overflow: hidden; }
    hr { border-color: #D7E4DB; }
    @media (max-width: 900px) {
        .block-container { padding-left: 1rem; padding-right: 1rem; }
        .kalamai-brand { font-size: 1.2rem; }
        .kalamai-offline { font-size: 0.66rem; }
        .st-key-top_nav_row {
            overflow-x: auto;
            padding-bottom: 0.35rem;
        }
        .st-key-top_nav_row [data-testid="stHorizontalBlock"] {
            flex-wrap: nowrap !important;
            min-width: max-content;
        }
        .st-key-top_nav_row [data-testid="column"] {
            flex: 0 0 9.5rem !important;
            min-width: 9.5rem !important;
        }
        .st-key-top_nav_row button { font-size: 0.78rem !important; }
    }
    @media (max-width: 600px) {
        .kalamai-hero { padding: 1rem; }
    }
    @media (max-width: 1024px) {
        .block-container,
        section.main > div.block-container {
            padding-left: 1.2rem !important;
            padding-right: 1.2rem !important;
            overflow-x: hidden !important;
        }
        .st-key-top_nav_row {
            width: 100%;
            overflow-x: hidden !important;
        }
        .st-key-top_nav_row [data-testid="stHorizontalBlock"] {
            display: grid !important;
            grid-template-columns: repeat(3, minmax(0, 1fr)) !important;
            gap: 0.5rem !important;
            width: 100% !important;
            min-width: 0 !important;
        }
        .st-key-top_nav_row [data-testid="stColumn"],
        .st-key-top_nav_row [data-testid="column"] {
            width: 100% !important;
            min-width: 0 !important;
            flex: none !important;
        }
        .st-key-top_nav_row button {
            width: 100% !important;
            font-size: 0.85rem !important;
            padding: 0.45rem 0.4rem !important;
            white-space: nowrap !important;
            overflow: hidden !important;
            text-overflow: ellipsis !important;
        }
        .kalamai-hero h1 {
            font-size: clamp(1.65rem, 3.5vw, 2.15rem) !important;
        }
    }
    @media (max-width: 640px) {
        .block-container,
        section.main > div.block-container {
            padding: 0.75rem 0.75rem 2rem 0.75rem !important;
            overflow-x: hidden !important;
        }
        section.main .block-container [data-testid="stHorizontalBlock"]:has(.kalamai-brand-row) {
            display: flex !important;
            flex-direction: column !important;
            align-items: stretch !important;
            gap: 0.5rem !important;
        }
        section.main .block-container [data-testid="stHorizontalBlock"]:has(.kalamai-brand-row) > [data-testid="column"] {
            width: 100% !important;
            max-width: 100% !important;
            min-width: 0 !important;
            flex: 1 1 100% !important;
        }
        .kalamai-brand-row {
            display: flex !important;
            flex-direction: row !important;
            align-items: center !important;
            flex-wrap: nowrap !important;
            gap: 0.5rem !important;
            width: 100%;
            white-space: nowrap !important;
            margin-bottom: 0.2rem !important;
        }
        .kalamai-brand,
        .kalamai-offline {
            max-width: 100%;
            white-space: nowrap !important;
        }
        .kalamai-offline {
            font-size: 0.68rem !important;
            padding: 0.16rem 0.5rem !important;
            line-height: 1.2 !important;
        }
        .st-key-top_nav_row {
            width: 100%;
            overflow-x: hidden !important;
        }
        .st-key-top_nav_row [data-testid="stHorizontalBlock"] {
            display: grid !important;
            grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
            gap: 0.45rem !important;
            width: 100% !important;
            min-width: 0 !important;
        }
        .st-key-top_nav_row [data-testid="stColumn"],
        .st-key-top_nav_row [data-testid="column"] {
            width: 100% !important;
            min-width: 0 !important;
            flex: none !important;
        }
        .st-key-top_nav_row button {
            width: 100% !important;
            min-height: 42px !important;
            max-width: 100% !important;
            font-size: 0.82rem !important;
        }
        .kalamai-hero {
            padding: 1.25rem !important;
        }
        .kalamai-hero h1 {
            font-size: 1.55rem !important;
            line-height: 1.25 !important;
        }
        .step-card,
        .stat-card,
        .why-card,
        .hero-side-card {
            min-height: auto !important;
            margin-bottom: 0.75rem;
        }
        [data-testid="stPlotlyChart"],
        .js-plotly-plot,
        .plot-container,
        [data-testid="stCameraInput"],
        [data-testid="stAudioInput"],
        [data-testid="stFileUploader"],
        [data-testid="stAudio"],
        audio,
        button,
        div[data-baseweb="select"] {
            max-width: 100% !important;
            box-sizing: border-box !important;
        }
        [data-testid="stPlotlyChart"],
        [data-testid="stCameraInput"],
        [data-testid="stAudioInput"],
        [data-testid="stFileUploader"],
        [data-testid="stAudio"],
        audio {
            width: 100% !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def initialize_resources() -> Any:
    import db
    from demo_data import ensure_sample_assets

    db.init_db()
    ensure_sample_assets()
    return db


try:
    db = initialize_resources()
except (OSError, RuntimeError, sqlite3.Error) as error:
    st.error(f"KalamAI could not initialize its local database or sample assets: {error}")
    st.stop()


PAGE_IDS = ("home", "doctor", "library", "audio", "water", "advisory")
PAGE_SLUGS = {
    "home": "home",
    "doctor": "crop-doctor",
    "library": "disease-library",
    "audio": "pest-audio",
    "water": "water-optimizer",
    "advisory": "advisory-logs",
}
PAGE_IDS_BY_SLUG = {slug: page_id for page_id, slug in PAGE_SLUGS.items()}
PAGE_TRANSLATIONS = (
    "nav_home",
    "nav_crop_doctor",
    "nav_library",
    "nav_pest_audio",
    "nav_water_opt",
    "nav_advisory",
)
CROPS = (
    "Cabbage",
    "Paddy (Rice)",
    "Banana",
    "Cotton",
    "Groundnut",
    "Tomato",
    "Potato",
    "Corn",
    "Grape",
    "Apple",
    "Bell Pepper",
    "Squash",
    "General",
)
CROP_TRANSLATION_KEYS = {
    "Banana": "crop_banana",
    "Cotton": "crop_cotton",
    "Groundnut": "crop_groundnut",
    "Tomato": "crop_tomato",
    "General": "crop_general",
}
CROP_FILTERS = ("All", "Paddy", "Tomato", "Banana", "Cotton", "Groundnut")
LANGUAGE_LABELS = {"English": "en", "தமிழ்": "ta", "हिन्दी": "hi"}
LANGUAGE_NAMES = {code: label for label, code in LANGUAGE_LABELS.items()}
ADVISORY_LANGUAGE_NAMES = {"en": "English", "ta": "Tamil", "hi": "Hindi"}
query_page = st.query_params.get("page")
selected_page = (
    PAGE_IDS_BY_SLUG.get(query_page, "home")
    if isinstance(query_page, str)
    else "home"
)
st.session_state["page"] = selected_page
selected_slug = PAGE_SLUGS[selected_page]
if query_page != selected_slug:
    st.query_params["page"] = selected_slug
if "language_label" not in st.session_state:
    old_language = st.session_state.get("language", "en")
    st.session_state["language_label"] = LANGUAGE_NAMES.get(old_language, "English")


def _text(key: str, language: str) -> str:
    return t(key, language)


def _localized_radio(
    state_key: str,
    prompt: str,
    labels: dict[str, str],
    default_value: str,
    language: str,
) -> str:
    widget_key = f"{state_key}_{language}"
    current_value = st.session_state.get(state_key, default_value)
    st.session_state[widget_key] = labels.get(current_value, labels[default_value])
    selected_label = st.radio(
        prompt,
        tuple(labels.values()),
        horizontal=True,
        key=widget_key,
        on_change=_sync_localized_choice,
        args=(state_key, widget_key, {label: value for value, label in labels.items()}),
    )
    selected_value = next(
        value for value, label in labels.items() if label == selected_label
    )
    st.session_state[state_key] = selected_value
    return selected_value


def _localized_selectbox(
    state_key: str,
    prompt: str,
    labels: dict[str, str],
    default_value: str,
    language: str,
) -> str:
    widget_key = f"{state_key}_{language}"
    current_value = st.session_state.get(state_key, default_value)
    st.session_state[widget_key] = labels.get(current_value, labels[default_value])
    selected_label = st.selectbox(
        prompt,
        tuple(labels.values()),
        key=widget_key,
        on_change=_sync_localized_choice,
        args=(state_key, widget_key, {label: value for value, label in labels.items()}),
    )
    selected_value = next(
        value for value, label in labels.items() if label == selected_label
    )
    st.session_state[state_key] = selected_value
    return selected_value


def _sync_localized_choice(
    state_key: str,
    widget_key: str,
    reverse_labels: dict[str, str],
) -> None:
    st.session_state[state_key] = reverse_labels[st.session_state[widget_key]]


def _set_page(page: str) -> None:
    st.session_state["page"] = page
    st.query_params["page"] = PAGE_SLUGS[page]


def _render_header() -> str:
    language = LANGUAGE_LABELS[st.session_state["language_label"]]
    col_brand, col_lang = st.columns(
        [6.8, 1.2],
        vertical_alignment="center",
    )
    with col_brand:
        st.markdown(
            '<div class="kalamai-brand-row">'
            f'<span class="kalamai-brand">🌿 {html.escape(_text("app_name", language))}</span>'
            f'<span class="kalamai-offline">{html.escape(_text("offline_short", language))}</span>'
            "</div>",
            unsafe_allow_html=True,
        )
    with col_lang:
        selected_language_label = st.selectbox(
            "Language",
            tuple(LANGUAGE_LABELS),
            key="language_label",
            label_visibility="collapsed",
            width="stretch",
        )
    language = LANGUAGE_LABELS[selected_language_label]
    st.session_state["language"] = language
    st.session_state["advisory_language"] = ADVISORY_LANGUAGE_NAMES[language]

    with st.container(key="top_nav_row"):
        nav_columns = st.columns(6, gap="small")
        for column, page_id, translation_key in zip(
            nav_columns, PAGE_IDS, PAGE_TRANSLATIONS
        ):
            with column:
                icon = ("🏠", "📸", "💊", "🎙️", "💧", "🗣️")[PAGE_IDS.index(page_id)]
                st.button(
                    f"{icon} {_text(translation_key, language)}",
                    key=f"top_nav_{page_id}",
                    type="secondary",
                    use_container_width=True,
                    on_click=_set_page,
                    args=(page_id,),
                )
    st.divider()
    return language


def _metric_card(
    label: str,
    value: str,
    note: str = "",
    extra_class: str = "",
) -> None:
    value_markup = (
        f'<div class="kalamai-stat-value">{html.escape(value)}</div>'
        if value
        else ""
    )
    st.markdown(
        f'<div class="kalamai-stat stat-card {extra_class}">'
        f'<div class="kalamai-stat-label">{html.escape(label)}</div>'
        f"{value_markup}"
        f'<div class="kalamai-stat-subtitle">{html.escape(note)}</div>'
        "</div>",
        unsafe_allow_html=True,
    )


def _input_signature(data: bytes, extra: str = "") -> str:
    return hashlib.sha256(data + extra.encode("utf-8")).hexdigest()


def _log_scan(
    plot_name: str,
    modality: str,
    status: str,
    severity_score: float,
    summary: str,
) -> None:
    try:
        db.log_scan(plot_name, modality, status, severity_score, summary)
    except sqlite3.Error as error:
        st.warning(f"Analysis completed, but its scan log could not be saved: {error}")


def _plotly_template() -> str:
    return "plotly_white"


def _severity_gauge(score: float, title: str, language: str) -> go.Figure:
    figure = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=max(0.0, min(100.0, float(score))),
            number={"suffix": " / 100"},
            title={"text": title},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "#157347"},
                "steps": [
                    {"range": [0, 15], "color": "#D9F2E3"},
                    {"range": [15, 35], "color": "#FFF1C2"},
                    {"range": [35, 100], "color": "#F6D6D2"},
                ],
                "threshold": {
                    "line": {"color": "#A32920", "width": 3},
                    "thickness": 0.8,
                    "value": max(0.0, min(100.0, float(score))),
                },
            },
        )
    )
    figure.update_layout(
        template=_plotly_template(),
        height=260,
        margin={"l": 25, "r": 25, "t": 55, "b": 10},
        paper_bgcolor="#FFFFFF",
        font={"color": "#173327"},
    )
    return figure


def render_voice_button(text: str, lang: str) -> None:
    """Render offline browser speech controls in the selected language."""
    if not text.strip():
        return
    voice_language = {"ta": "ta-IN", "hi": "hi-IN", "en": "en-IN"}.get(lang, "en-IN")
    encoded_text = base64.b64encode(text.encode("utf-8")).decode("ascii")
    component_id = hashlib.sha256(
        f"{lang}:{text}".encode("utf-8")
    ).hexdigest()[:10]
    listen_label = _text("listen_voice_btn", lang)
    stop_label = _text("stop_voice_btn", lang)
    component_html = f"""
    <!doctype html>
    <html lang="{html.escape(lang)}">
    <head>
      <meta charset="utf-8">
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <style>
        body {{ margin: 0; font-family: sans-serif; }}
        .controls {{ display: flex; flex-wrap: wrap; gap: 0.6rem; align-items: center; }}
        button {{
          min-height: 46px; padding: 0.65rem 1rem; border-radius: 0.7rem;
          border: 2px solid #0F5132; background: #157347; color: #FFFFFF;
          font-size: 1rem; font-weight: 750; cursor: pointer;
        }}
        button:hover, button:focus-visible {{ background: #0F5132; outline: 3px solid #E5A900; }}
        #stop-{component_id} {{ background: #33443A; border-color: #1C2E23; }}
        #voice-status-{component_id} {{ font-size: 0.88rem; color: #263D31; }}
      </style>
    </head>
    <body>
      <div class="controls">
        <button id="speak-{component_id}" type="button">{html.escape(listen_label)}</button>
        <button id="stop-{component_id}" type="button">{html.escape(stop_label)}</button>
        <span id="voice-status-{component_id}" role="status" aria-live="polite"></span>
      </div>
      <script>
        (function () {{
          const bytes = Uint8Array.from(atob("{encoded_text}"), c => c.charCodeAt(0));
          const spokenText = new TextDecoder("utf-8").decode(bytes);
          const synthesis = window.speechSynthesis;
          const speakButton = document.getElementById("speak-{component_id}");
          const stopButton = document.getElementById("stop-{component_id}");
          const status = document.getElementById("voice-status-{component_id}");
          const requestedLanguage = "{voice_language}";
          let stopped = false;
          speakButton.addEventListener("click", function () {{
            if (!synthesis || !window.SpeechSynthesisUtterance) {{
              status.textContent = "Speech playback is unavailable in this browser.";
              return;
            }}
            stopped = false;
            synthesis.cancel();
            const utterance = new SpeechSynthesisUtterance(spokenText);
            const voices = synthesis.getVoices();
            const prefix = requestedLanguage.slice(0, 2).toLowerCase();
            const preferred = voices.find(v => v.lang.toLowerCase().replace("_", "-") === requestedLanguage.toLowerCase())
              || voices.find(v => v.lang.toLowerCase().startsWith(prefix + "-"))
              || voices.find(v => v.lang.toLowerCase() === "en-in")
              || voices.find(v => v.default)
              || voices[0];
            utterance.lang = preferred ? preferred.lang : requestedLanguage;
            if (preferred) utterance.voice = preferred;
            utterance.rate = 0.92;
            utterance.onerror = function (event) {{
              if (!stopped && event.error !== "canceled" && event.error !== "interrupted")
                status.textContent = "Speech playback could not start.";
            }};
            synthesis.speak(utterance);
            status.textContent = "";
          }});
          stopButton.addEventListener("click", function () {{
            stopped = true;
            if (synthesis) synthesis.cancel();
            status.textContent = "";
          }});
        }})();
      </script>
    </body>
    </html>
    """
    components.html(component_html, height=68, scrolling=False)


def _localized(card: dict[str, Any], field: str, language: str) -> str:
    localized = card.get(field, {})
    if not isinstance(localized, dict):
        return ""
    return str(localized.get(language) or localized.get("en") or "")


def _traffic_light(
    score: float,
    modality: str,
    language: str,
    detail: str = "",
) -> tuple[str, str, str]:
    threshold_caution = 15 if modality == "vision" else 35
    threshold_action = 35 if modality == "vision" else 65
    if score >= threshold_action:
        label, background, foreground = (
            _text("status_action", language),
            "#DC3545",
            "#FFFFFF",
        )
    elif score >= threshold_caution:
        label, background, foreground = (
            _text("status_caution", language),
            "#FFC107",
            "#1F2328",
        )
    else:
        label, background, foreground = (
            _text("status_safe", language),
            "#198754",
            "#FFFFFF",
        )
    st.markdown(
        '<div class="kalamai-status-card" role="status" aria-live="polite" '
        f'style="background:{background};color:{foreground};">'
        f"{html.escape(label)}"
        + (
            f'<small>{html.escape(detail)}</small>'
            if detail
            else ""
        )
        + "</div>",
        unsafe_allow_html=True,
    )
    return label, background, foreground


def _clear_vision_input() -> None:
    for key in ("vision_input_bytes", "vision_input_name", "vision_result_signature"):
        st.session_state.pop(key, None)
    st.session_state.pop("vision_res", None)


def _vision_number(result: dict[str, Any], key: str, default: float = 0.0) -> float:
    try:
        number = float(result.get(key, default))
    except (OverflowError, TypeError, ValueError):
        return default
    return number if math.isfinite(number) else default


def _vision_result(result: dict[str, Any], image: Image.Image, language: str) -> None:
    status = str(result.get("status") or "")
    score = _vision_number(result, "severity_score")
    _traffic_light(score, "vision", language)

    remedy = result.get("remedy")
    if not isinstance(remedy, dict):
        from remedy_library import match_remedy

        remedy = match_remedy(
            status=status,
            chlorosis_pct=_vision_number(result, "chlorosis_pct"),
            necrosis_pct=_vision_number(result, "necrosis_pct"),
            crop=str(result.get("crop") or "General"),
            detected_crop=str(result.get("detected_crop") or ""),
            detected_disease=str(result.get("detected_disease") or ""),
        )
    raw_confidence = result.get("confidence_pct")
    confidence_value = (
        f"{float(raw_confidence):.0f}%"
        if isinstance(raw_confidence, (int, float))
        and not isinstance(raw_confidence, bool)
        and math.isfinite(float(raw_confidence))
        else "—"
    )
    analysis_source = str(
        result.get("analysis_source") or "🟢 Offline Local Engine"
    )
    st.markdown(
        '<div style="display:inline-flex;align-items:center;gap:.4rem;'
        'margin:.2rem 0 .6rem;padding:.35rem .7rem;border:1px solid #0F5132;'
        'border-radius:999px;background:#E7F3EB;color:#0F5132;font-weight:750;">'
        f"{html.escape(_text('analysis_source', language))}: "
        f"{html.escape(analysis_source)}</div>",
        unsafe_allow_html=True,
    )
    plant_col, disease_col, confidence_col = st.columns(3)
    plant_col.metric(
        f"🌱 {_text('detected_plant', language)}",
        str(
            result.get("detected_plant")
            or result.get("detected_crop")
            or result.get("crop")
            or "—"
        ),
    )
    disease_col.metric(
        _text("predicted_disease", language),
        str(
            result.get("detected_disease")
            or result.get("disease_name")
            or _text("classifier_fallback", language)
        ),
    )
    confidence_col.metric(_text("confidence_pct", language), confidence_value)
    st.markdown(f"### 🌿 {_text('diagnosis_result', language)}")
    st.markdown(f"## {html.escape(_localized(remedy, 'name', language))}")
    st.markdown(
        f"**{_text('symptoms', language)}**  \n"
        f"{html.escape(_localized(remedy, 'symptoms', language))}"
    )

    organic = _localized(remedy, "organic_treatment", language)
    chemical = _localized(remedy, "chemical_treatment", language)
    prevention = _localized(remedy, "prevention", language)
    st.markdown(
        '<div class="kalamai-treatment kalamai-treatment-organic">'
        f"<strong>🌿 {_text('organic_treatment', language)}</strong><br>"
        f"{html.escape(organic)}</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="kalamai-treatment kalamai-treatment-chemical">'
        f"<strong>🧪 {_text('chemical_treatment', language)}</strong><br>"
        f"{html.escape(chemical)}</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="kalamai-safety-note">{html.escape(_text("treatment_safety", language))}</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="kalamai-treatment kalamai-treatment-prevention">'
        f"<strong>🛡️ {_text('prevention_tips', language)}</strong><br>"
        f"{html.escape(prevention)}</div>",
        unsafe_allow_html=True,
    )
    voice_text = "\n".join(
        (
            _text("diagnosis_result", language),
            _localized(remedy, "name", language),
            _text("organic_treatment", language) + ". " + organic,
            _text("prevention_tips", language) + ". " + prevention,
        )
    )
    render_voice_button(voice_text, language)


def _crop_doctor(language: str) -> None:
    st.title(f"📸 {_text('doctor_title', language)}")
    st.caption(_text("doctor_intro", language))
    crop_labels = {
        "Auto-Detect (AI)": _text("crop_auto_detect", language),
        **{
            crop: (
                _text(CROP_TRANSLATION_KEYS[crop], language)
                if crop in CROP_TRANSLATION_KEYS
                else crop
            )
            for crop in CROPS
        },
    }
    selected_crop = _localized_selectbox(
        "vision_crop",
        _text("select_crop", language),
        crop_labels,
        "Auto-Detect (AI)",
        language,
    )
    source_names = {
        "camera": _text("camera_option", language),
        "upload": _text("upload_option", language),
        "samples": _text("samples_option", language),
    }
    source = _localized_radio(
        "vision_source",
        _text("input_method", language),
        source_names,
        "camera",
        language,
    )
    if st.session_state.get("vision_active_source") != source:
        _clear_vision_input()
        st.session_state["vision_active_source"] = source

    if source == "camera":
        camera_image = st.camera_input(
            _text("take_photo", language),
            key="vision_camera_input",
        )
        if camera_image is not None:
            data = camera_image.getvalue()
            if data != st.session_state.get("vision_input_bytes"):
                st.session_state.pop("vision_res", None)
            st.session_state["vision_input_bytes"] = data
            st.session_state["vision_input_name"] = _text("take_photo", language)
    elif source == "upload":
        uploaded_image = st.file_uploader(
            _text("upload_photo", language),
            type=("jpg", "jpeg", "png", "webp"),
            key="vision_file_input",
        )
        if uploaded_image is not None:
            data = uploaded_image.getvalue()
            if data != st.session_state.get("vision_input_bytes"):
                st.session_state.pop("vision_res", None)
            st.session_state["vision_input_bytes"] = data
            st.session_state["vision_input_name"] = uploaded_image.name
    else:
        healthy_col, stressed_col = st.columns(2)
        healthy_clicked = healthy_col.button(
            _text("healthy_sample", language), key="vision_healthy_sample"
        )
        stressed_clicked = stressed_col.button(
            _text("stressed_sample", language), key="vision_stressed_sample"
        )
        if healthy_clicked or stressed_clicked:
            from demo_data import SAMPLE_ASSETS_DIR

            sample_name = (
                "healthy_leaf.jpg" if healthy_clicked else "stressed_leaf.jpg"
            )
            try:
                sample_bytes = (SAMPLE_ASSETS_DIR / sample_name).read_bytes()
            except OSError as error:
                st.error(f"Analysis error: {error}")
                return
            if sample_bytes != st.session_state.get("vision_input_bytes"):
                st.session_state.pop("vision_res", None)
            st.session_state["vision_input_bytes"] = sample_bytes
            st.session_state["vision_input_name"] = sample_name

    image_bytes = st.session_state.get("vision_input_bytes")
    if not image_bytes:
        st.info(_text("choose_photo", language))
        return
    if not isinstance(image_bytes, (bytes, bytearray, memoryview)):
        st.error("Analysis error: the selected image data is invalid.")
        return
    image_bytes = bytes(image_bytes)
    try:
        preview = Image.open(BytesIO(image_bytes)).convert("RGB")
    except (UnidentifiedImageError, OSError, TypeError, ValueError) as error:
        st.error(f"{_text('photo_error', language)}: {error}")
        return

    image_name = str(
        st.session_state.get("vision_input_name") or _text("preview", language)
    )
    st.markdown(f"**{_text('preview', language)} · {html.escape(image_name)}**")
    st.image(preview, width="stretch")
    plot_name = "Demo Farm Plot"
    signature = _input_signature(image_bytes, f"{selected_crop}|{language}")
    if st.button(_text("analyze_leaf", language), key="analyze_leaf"):
        st.session_state.pop("vision_res", None)
        st.session_state.pop("vision_result_signature", None)
        try:
            with st.spinner(_text("analyze_leaf", language)):
                from vision_engine import analyze_leaf_image

                result = analyze_leaf_image(
                    preview,
                    crop=selected_crop,
                    lang=language,
                )
            if not isinstance(result, dict):
                raise TypeError("Vision analysis returned an invalid result.")
            st.session_state["vision_res"] = result
            st.session_state["vision_result_signature"] = signature
            _log_scan(
                plot_name,
                "Leaf Image",
                str(result.get("status") or ""),
                _vision_number(result, "severity_score"),
                str(result.get("summary") or ""),
            )
            st.success(_text("analysis_completed", language))
        except Exception as error:
            st.error(f"Analysis error: {error}")

    result = st.session_state.get("vision_res")
    if not isinstance(result, dict):
        return
    if st.session_state.get("vision_result_signature") != signature:
        st.session_state.pop("vision_res", None)
        st.session_state.pop("vision_result_signature", None)
        st.info(_text("input_changed", language))
        return
    _vision_result(result, preview, language)


def _disease_library(language: str) -> None:
    st.title(f"💊 {_text('library_title', language)}")
    st.caption(_text("library_intro", language))
    crop_labels = {
        "All": _text("all_crops", language),
        **{
            crop: _text(f"crop_{crop.casefold()}", language)
            for crop in CROP_FILTERS[1:]
        },
    }
    crop_filter = _localized_selectbox(
        "library_crop_filter",
        _text("crop_filter", language),
        crop_labels,
        "All",
        language,
    )
    from remedy_library import get_all_diseases

    cards = get_all_diseases(crop_filter)
    if not cards:
        st.info(_text("no_library_cards", language))
        return
    columns = st.columns(2, gap="large")
    for index, card in enumerate(cards):
        with columns[index % 2]:
            title = _localized(card, "name", language)
            with st.expander(f"🌱 {title}", expanded=False):
                st.markdown(
                    f'<div class="kalamai-library-card">'
                    f"<strong>{_text('symptoms', language)}</strong><br>"
                    f"{html.escape(_localized(card, 'symptoms', language))}"
                    "</div>",
                    unsafe_allow_html=True,
                )
                for field, label, box_class, icon in (
                    (
                        "organic_treatment",
                        _text("organic_treatment", language),
                        "kalamai-treatment-organic",
                        "🌿",
                    ),
                    (
                        "chemical_treatment",
                        _text("chemical_treatment", language),
                        "kalamai-treatment-chemical",
                        "🧪",
                    ),
                    (
                        "prevention",
                        _text("prevention_tips", language),
                        "kalamai-treatment-prevention",
                        "🛡️",
                    ),
                ):
                    st.markdown(
                        f'<div class="kalamai-treatment {box_class}">'
                        f"<strong>{icon} {label}</strong><br>"
                        f"{html.escape(_localized(card, field, language))}</div>",
                        unsafe_allow_html=True,
                    )
                st.markdown(
                    f'<div class="kalamai-safety-note">{html.escape(_text("treatment_safety", language))}</div>',
                    unsafe_allow_html=True,
                )
                spoken_text = "\n".join(
                    (
                        title,
                        _text("symptoms", language) + ". "
                        + _localized(card, "symptoms", language),
                        _text("organic_treatment", language) + ". "
                        + _localized(card, "organic_treatment", language),
                        _text("prevention_tips", language) + ". "
                        + _localized(card, "prevention", language),
                    )
                )
                render_voice_button(spoken_text, language)


def _clear_audio_input() -> None:
    for key in ("audio_input_bytes", "audio_input_name"):
        st.session_state.pop(key, None)
    st.session_state.pop("audio_res", None)
    st.session_state.pop("audio_result_signature", None)


def _pest_audio(language: str) -> None:
    st.title(f"🎙️ {_text('pest_title', language)}")
    st.caption(_text("pest_intro", language))
    source_names = {
        "record": _text("record_option", language),
        "upload": _text("audio_upload_option", language),
        "samples": _text("audio_samples_option", language),
    }
    source = _localized_radio(
        "audio_source",
        _text("audio_input_method", language),
        source_names,
        "record",
        language,
    )
    if st.session_state.get("audio_active_source") != source:
        _clear_audio_input()
        st.session_state["audio_active_source"] = source

    if source == "record":
        if hasattr(st, "audio_input"):
            recording = st.audio_input(
                _text("record_audio", language),
                key="audio_recording_input",
            )
        else:
            recording = st.file_uploader(
                _text("record_audio", language),
                type=("wav",),
                key="audio_recording_fallback",
            )
        if recording is not None:
            data = recording.getvalue()
            if data != st.session_state.get("audio_input_bytes"):
                st.session_state.pop("audio_res", None)
            st.session_state["audio_input_bytes"] = data
            st.session_state["audio_input_name"] = _text("record_audio", language)
    elif source == "upload":
        uploaded_audio = st.file_uploader(
            _text("upload_option", language),
            type=("wav", "mp3", "ogg", "flac"),
            key="audio_file_input",
        )
        if uploaded_audio is not None:
            data = uploaded_audio.getvalue()
            if data != st.session_state.get("audio_input_bytes"):
                st.session_state.pop("audio_res", None)
            st.session_state["audio_input_bytes"] = data
            st.session_state["audio_input_name"] = uploaded_audio.name
    else:
        pollinator_col, pest_col = st.columns(2)
        pollinator_clicked = pollinator_col.button(
            _text("pollinator_sample", language), key="audio_pollinator_sample"
        )
        pest_clicked = pest_col.button(
            _text("pest_sample", language), key="audio_pest_sample"
        )
        if pollinator_clicked or pest_clicked:
            from demo_data import SAMPLE_ASSETS_DIR

            sample_name = (
                "pollinator_farm.wav"
                if pollinator_clicked
                else "pest_outbreak.wav"
            )
            sample_bytes = (SAMPLE_ASSETS_DIR / sample_name).read_bytes()
            if sample_bytes != st.session_state.get("audio_input_bytes"):
                st.session_state.pop("audio_res", None)
            st.session_state["audio_input_bytes"] = sample_bytes
            st.session_state["audio_input_name"] = sample_name

    audio_bytes = st.session_state.get("audio_input_bytes")
    if not audio_bytes:
        st.info(_text("choose_audio", language))
        return
    st.markdown(
        f"**{_text('audio_preview', language)} · "
        f"{html.escape(st.session_state.get('audio_input_name', ''))}**"
    )
    st.audio(audio_bytes)
    plot_name = "Demo Farm Plot"
    signature = _input_signature(audio_bytes)
    if st.button(_text("analyze_audio", language), key="analyze_audio"):
        try:
            from audio_engine import analyze_audio

            with st.spinner(_text("analyze_audio", language)):
                result = analyze_audio(audio_bytes, lang=language)
            if not isinstance(result, dict):
                raise TypeError("Audio analysis returned an invalid result.")
        except Exception as error:
            st.error(f"Analysis error: {error}")
        else:
            st.session_state["audio_res"] = result
            st.session_state["audio_result_signature"] = signature
            _log_scan(
                plot_name,
                "Farm Audio",
                str(result.get("status") or ""),
                float(result.get("severity_score") or 0.0),
                str(result.get("summary") or ""),
            )
            st.success(_text("analysis_completed", language))
    result = st.session_state.get("audio_res")
    if not isinstance(result, dict):
        return
    if st.session_state.get("audio_result_signature") != signature:
        st.info(_text("input_changed", language))
        return
    score = float(result.get("severity_score") or 0.0)
    detected_sound = str(result.get("detected_sound") or _text("audio_summary", language))
    analysis_source = str(
        result.get("analysis_source") or "🟢 Offline Audio Engine"
    )
    raw_confidence = result.get("confidence_pct")
    confidence_value = (
        f"{float(raw_confidence):.0f}%"
        if isinstance(raw_confidence, (int, float))
        and not isinstance(raw_confidence, bool)
        and math.isfinite(float(raw_confidence))
        else "—"
    )
    st.markdown(
        '<div style="display:inline-flex;align-items:center;gap:.4rem;'
        'margin:.2rem 0 .6rem;padding:.35rem .7rem;border:1px solid #0F5132;'
        'border-radius:999px;background:#E7F3EB;color:#0F5132;font-weight:750;">'
        f"{html.escape(_text('analysis_source', language))}: "
        f"{html.escape(analysis_source)}</div>",
        unsafe_allow_html=True,
    )
    sound_col, confidence_col = st.columns(2)
    sound_col.metric(_text("detected_sound", language), detected_sound)
    confidence_col.metric(_text("confidence_pct", language), confidence_value)
    if result.get("is_valid_farm_audio") is False:
        st.warning(
            f"⚠️ {detected_sound} · "
            f"{str(result.get('explanation') or '')} "
            f"{str(result.get('recommended_action') or '')}"
        )
        status_label = str(result.get("status") or "Invalid Audio (Non-Farm)")
    else:
        status_label, _, _ = _traffic_light(score, "audio", language)
        st.caption(
            f"**{str(result.get('status') or status_label)}** · "
            f"{str(result.get('explanation') or result.get('summary') or '')}"
        )
        if result.get("recommended_action"):
            st.info(str(result["recommended_action"]))
    render_voice_button(
        "\n".join(
            (
                _text("audio_voice_result", language).format(
                    status=status_label,
                    score=score,
                ),
                str(result.get("explanation") or ""),
                str(result.get("recommended_action") or ""),
            )
        ),
        language,
    )


def _water_optimizer(language: str) -> None:
    st.title(f"💧 {_text('water_title', language)}")
    st.caption(_text("water_intro", language))
    from demo_data import get_sample_plots

    import pandas as pd

    if "optimizer_seed_plots" not in st.session_state:
        st.session_state["optimizer_seed_plots"] = get_sample_plots()
    column_labels = {
        "Plot Name": _text("column_plot_name", language),
        "Crop": _text("column_crop", language),
        "Area_Acres": _text("column_area", language),
        "Water_Need_Liters": _text("column_water_need", language),
        "Stress_Risk_0_to_1": _text("column_stress_risk", language),
        "Expected_Yield_Value_INR": _text("column_yield", language),
        "Min_Water_Liters": _text("column_min_water", language),
    }
    plots_df = st.data_editor(
        st.session_state["optimizer_seed_plots"],
        num_rows="dynamic",
        width="stretch",
        key="optimizer_editor",
        hide_index=True,
        column_config=column_labels,
    )
    if "Water_Need_Liters" in plots_df:
        numeric_demand = pd.to_numeric(
            plots_df["Water_Need_Liters"], errors="coerce"
        )
        numeric_demand = numeric_demand.replace(
            [float("inf"), float("-inf")], 0
        ).fillna(0).clip(lower=0)
        total_demand = float(numeric_demand.sum())
    else:
        total_demand = 0.0
    water_max = max(
        1_000,
        int(math.ceil(max(total_demand, 1_000) / 1_000) * 2_000),
    )
    water_max = max(
        water_max, int(st.session_state.get("available_water_slider", 0))
    )
    default_water = min(
        water_max,
        max(0, int(round(total_demand * 0.6 / 1_000) * 1_000)),
    )
    available_water = st.slider(
        _text("available_water", language),
        min_value=0,
        max_value=water_max,
        value=default_water,
        step=1_000,
        key="available_water_slider",
    )
    estimated_cost = total_demand * 15.0 / 1_000.0
    budget_max = max(
        100,
        int(math.ceil(max(estimated_cost, 100) * 2 / 25) * 25),
    )
    budget_max = max(
        budget_max,
        int(st.session_state.get("irrigation_budget_slider", 0)),
    )
    default_budget = min(
        budget_max,
        int(round(available_water * 15 / 1_000 / 25) * 25),
    )
    available_budget = st.slider(
        _text("available_budget", language),
        min_value=0,
        max_value=budget_max,
        value=default_budget,
        step=25,
        key="irrigation_budget_slider",
    )
    st.caption(_text("cost_note", language))
    signature = hashlib.sha256(
        repr(
            (
                plots_df.to_dict(orient="records"),
                available_water,
                available_budget,
            )
        ).encode("utf-8")
    ).hexdigest()
    if st.button(_text("optimize", language), key="optimize_allocation"):
        try:
            from optimizer import optimize_farm_resources

            result = optimize_farm_resources(
                plots_df,
                available_water_liters=available_water,
                available_budget_inr=available_budget,
            )
        except (ImportError, TypeError, ValueError, RuntimeError) as error:
            st.error(f"{_text('analysis_failed', language)}: {error}")
        else:
            st.session_state["opt_res"] = result
            st.session_state["optimizer_signature"] = signature
            log_status = "MILP Optimal" if result["success"] else "Greedy Fallback"
            _log_scan(
                "Farm Portfolio",
                "Water Optimization",
                log_status,
                0.0,
                result["summary"],
            )
            st.success(_text("analysis_completed", language))
    result = st.session_state.get("opt_res")
    if not result:
        return
    if st.session_state.get("optimizer_signature") != signature:
        st.info(_text("optimize_again", language))
        return
    if not result["success"]:
        st.warning(_text("greedy_fallback", language))
    cards = st.columns(4)
    card_data = (
        (_text("water_used", language), f"{result['total_water_used']:,.0f} L"),
        (_text("water_saved", language), f"{result['water_saved_vs_unoptimized']:,.0f} L"),
        (_text("protected_yield", language), f"₹{result['total_yield_protected_inr']:,.0f}"),
        (_text("total_cost", language), f"₹{result['total_cost_inr']:,.2f}"),
    )
    for column, (label, value) in zip(cards, card_data):
        with column:
            _metric_card(label, value)
    allocation_df = result["allocation_df"]
    chart = go.Figure()
    chart.add_bar(
        x=allocation_df["Plot Name"],
        y=allocation_df["Water_Need_Liters"],
        name=_text("water_needed", language),
        marker_color="#A8C5B3",
    )
    chart.add_bar(
        x=allocation_df["Plot Name"],
        y=allocation_df["Allocated_Water_Liters"],
        name=_text("water_allocated", language),
        marker_color="#157347",
    )
    chart.update_layout(
        template=_plotly_template(),
        barmode="group",
        title=_text("water_chart", language),
        xaxis_title=_text("plot_col", language),
        yaxis_title=_text("water_liters", language),
        legend={"orientation": "h", "y": 1.12},
        height=390,
        margin={"l": 45, "r": 20, "t": 75, "b": 70},
        paper_bgcolor="#FFFFFF",
        font={"color": "#173327"},
    )
    st.plotly_chart(
        chart,
        width="stretch",
        config={"displayModeBar": False},
    )
    st.markdown(f"### {_text('allocation_table', language)}")
    allocation_labels = {
        **column_labels,
        "Selected": _text("column_selected", language),
        "Allocated_Water_Liters": _text("column_allocated_water", language),
        "Fulfillment_Pct": _text("column_fulfillment", language),
        "Projected_Yield_Saved_INR": _text("column_yield_saved", language),
        "Irrigation_Cost_INR": _text("column_irrigation_cost", language),
    }
    st.dataframe(
        allocation_df.rename(columns=allocation_labels),
        width="stretch",
        hide_index=True,
    )
    selected_count = int(
        allocation_df["Allocated_Water_Liters"].gt(1e-9).sum()
    )
    method = _text(
        "optimizer_milp" if result["success"] else "optimizer_greedy",
        language,
    )
    st.info(
        _text("optimizer_result_summary", language).format(
            method=method,
            water=result["total_water_used"],
            selected=selected_count,
            plots=len(allocation_df),
            yield_value=result["total_yield_protected_inr"],
            saved=result["water_saved_vs_unoptimized"],
        )
    )


def _field_advisory(language: str) -> None:
    st.title(f"🗣️ {_text('advisory_title', language)}")
    st.caption(_text("advisory_intro", language))
    if st.button(_text("generate_brief", language), key="generate_brief"):
        try:
            from advisory import generate_field_brief

            brief = generate_field_brief(
                vision_res=st.session_state.get("vision_res")
                or st.session_state.get("simple_vision_res"),
                audio_res=st.session_state.get("audio_res")
                or st.session_state.get("simple_audio_res"),
                opt_res=st.session_state.get("opt_res"),
                language=ADVISORY_LANGUAGE_NAMES[language],
            )
        except (ImportError, TypeError, ValueError, RuntimeError) as error:
            st.error(f"{_text('analysis_failed', language)}: {error}")
        else:
            st.session_state["field_brief"] = brief
    brief = st.session_state.get("field_brief")
    if isinstance(brief, dict) and brief.get("brief"):
        brief_text = str(brief.get("brief") or "")
        st.caption(
            f"{_text('qa_source', language)}: "
            f"{str(brief.get('source') or '🟢 Offline Advisory Engine')} · "
            f"{str(brief.get('language') or ADVISORY_LANGUAGE_NAMES[language])}"
        )
        st.markdown(brief_text)
        render_voice_button(brief_text, language)
    st.divider()
    st.subheader(_text("farmer_qa", language))
    with st.form("farmer_question_form", clear_on_submit=True):
        question = st.text_input(
            _text("question_label", language),
            placeholder=_text("question_placeholder", language),
        )
        submitted = st.form_submit_button(_text("ask_button", language))
    if submitted:
        if not question.strip():
            st.warning(_text("enter_question", language))
        else:
            try:
                from advisory import answer_farmer_question

                cached_brief = st.session_state.get("field_brief")
                context_summary = (
                    str(cached_brief.get("brief") or "")
                    if isinstance(cached_brief, dict)
                    else ""
                )
                answer = answer_farmer_question(
                    question,
                    context_summary=context_summary,
                    language=ADVISORY_LANGUAGE_NAMES[language],
                    vision_res=st.session_state.get("vision_res")
                    or st.session_state.get("simple_vision_res"),
                    audio_res=st.session_state.get("audio_res")
                    or st.session_state.get("simple_audio_res"),
                    opt_res=st.session_state.get("opt_res"),
                )
                if not isinstance(answer, dict):
                    raise TypeError("Farmer Q&A returned an invalid answer.")
                latest_answer = {
                    "question": question.strip(),
                    "answer": str(answer.get("answer") or ""),
                    "source": str(
                        answer.get("source") or "🟢 Offline Advisory Engine"
                    ),
                }
            except Exception as error:
                st.error(f"{_text('analysis_failed', language)}: {error}")
            else:
                st.session_state["farmer_qa_latest"] = latest_answer
                history = st.session_state.get("farmer_qa_history")
                if not isinstance(history, list):
                    history = []
                    st.session_state["farmer_qa_history"] = history
                history.append(latest_answer)

    latest_answer = st.session_state.get("farmer_qa_latest")
    if isinstance(latest_answer, dict) and latest_answer.get("answer"):
        with st.container(border=True):
            st.markdown(
                f"**{_text('you_asked', language)}:** "
                f"{str(latest_answer.get('question') or '')}"
            )
            st.caption(
                f"{_text('qa_source', language)}: "
                f"{str(latest_answer.get('source') or '🟢 Offline Advisory Engine')}"
            )
            st.write(str(latest_answer.get("answer") or ""))
    history = st.session_state.get("farmer_qa_history", [])
    if not isinstance(history, list):
        history = []
    if (
        isinstance(latest_answer, dict)
        and history
        and history[-1] == latest_answer
    ):
        history = history[:-1]
    for item in reversed(history):
        if not isinstance(item, dict):
            continue
        with st.container(border=True):
            st.markdown(
                f"**{_text('you_asked', language)}:** "
                f"{str(item.get('question') or '')}"
            )
            st.caption(
                f"{_text('qa_source', language)}: "
                f"{str(item.get('source') or '🟢 Offline Advisory Engine')}"
            )
            st.write(str(item.get("answer") or ""))
    st.divider()
    st.subheader(_text("recent_logs", language))
    if st.button(_text("clear_logs", language), key="clear_logs"):
        try:
            db.clear_logs()
        except sqlite3.Error as error:
            st.error(f"{_text('analysis_failed', language)}: {error}")
        else:
            st.success(_text("logs_cleared", language))
    try:
        logs = db.get_recent_logs()
    except sqlite3.Error as error:
        st.error(f"{_text('analysis_failed', language)}: {error}")
    else:
        if logs.empty:
            st.info(_text("empty_logs", language))
        else:
            log_columns = {
                "id": _text("log_id", language),
                "timestamp": _text("log_timestamp", language),
                "plot_name": _text("log_plot", language),
                "modality": _text("log_modality", language),
                "status": _text("log_status", language),
                "severity_score": _text("log_severity", language),
                "summary": _text("log_summary", language),
            }
            st.dataframe(
                logs.rename(columns=log_columns),
                width="stretch",
                hide_index=True,
            )


def _home(language: str) -> None:
    with st.container(border=True):
        hero_col, feature_col = st.columns([2.1, 1], vertical_alignment="center")
        with hero_col:
            st.markdown(
                f'<section class="kalamai-hero">'
                f'<div class="kalamai-section-label" style="color:#D3F4DE">'
                f"{html.escape(_text('home_feature_badge', language))}</div>"
                f"<h1>{html.escape(_text('hero_title', language))}</h1>"
                f"<p>{html.escape(_text('hero_subtitle', language))}</p>"
                "</section>",
                unsafe_allow_html=True,
            )
            cta_col, library_col = st.columns(2)
            with cta_col:
                st.button(
                    _text("cta_diagnose", language),
                    key="home_diagnose",
                    use_container_width=True,
                    on_click=_set_page,
                    args=("doctor",),
                )
            with library_col:
                st.button(
                    _text("cta_library", language),
                    key="home_library",
                    type="secondary",
                    use_container_width=True,
                    on_click=_set_page,
                    args=("library",),
                )
        with feature_col:
            st.markdown(
                '<div class="kalamai-feature hero-side-card">'
                f"<strong>🌱 {html.escape(_text('home_feature_title', language))}</strong>"
                f"<p>{html.escape(_text('home_feature_body', language))}</p>"
                '<div style="font-size:2rem">🍃 🎙️ 💧</div>'
                "</div>",
                unsafe_allow_html=True,
            )
    st.subheader(_text("how_it_works_title", language))
    steps = (
        ("step1_title", "step1_desc"),
        ("step2_title", "step2_desc"),
        ("step3_title", "step3_desc"),
    )
    step_cols = st.columns(3, gap="medium")
    for index, (column, (title_key, description_key)) in enumerate(
        zip(step_cols, steps), 1
    ):
        with column:
            st.markdown(
                '<div class="kalamai-step step-card">'
                f'<div class="kalamai-step-number">0{index}</div>'
                f"<strong>{html.escape(_text(title_key, language))}</strong>"
                f"<div>{html.escape(_text(description_key, language))}</div>"
                "</div>",
                unsafe_allow_html=True,
            )
    stats = (
        ("stat_diagnosis", "stat_diagnosis_subtitle"),
        ("stat_offline", "stat_offline_subtitle"),
        ("stat_languages", "stat_languages_subtitle"),
        ("stat_engine", "stat_engine_subtitle"),
    )
    stat_cols = st.columns(4, gap="small")
    for column, (label_key, subtitle_key) in zip(stat_cols, stats):
        with column:
            _metric_card(
                _text(label_key, language),
                "",
                note=_text(subtitle_key, language),
                extra_class="home-impact-stat",
            )
    st.subheader(_text("advantage_title", language))
    advantages = (
        ("advantage_offline", "advantage_offline_desc", "👨‍🌾"),
        ("advantage_audio", "advantage_audio_desc", "🎙️"),
        ("advantage_water", "advantage_water_desc", "💧"),
    )
    advantage_cols = st.columns(3, gap="medium")
    for column, (title_key, description_key, icon) in zip(
        advantage_cols, advantages
    ):
        with column:
            st.markdown(
                '<div class="kalamai-advantage why-card">'
                f"<strong>{icon} {html.escape(_text(title_key, language))}</strong>"
                f"<div>{html.escape(_text(description_key, language))}</div>"
                "</div>",
                unsafe_allow_html=True,
            )


language = _render_header()
selected_page = st.session_state["page"]
if selected_page == "home":
    _home(language)
elif selected_page == "doctor":
    _crop_doctor(language)
elif selected_page == "library":
    _disease_library(language)
elif selected_page == "audio":
    _pest_audio(language)
elif selected_page == "water":
    _water_optimizer(language)
else:
    _field_advisory(language)
