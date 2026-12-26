"""CPU-friendly acoustic triage for farm pollinator and pest audio."""

import hashlib
import json
import logging
from io import BytesIO
from pathlib import Path
from typing import BinaryIO, NotRequired, Optional, TypedDict, Union

import librosa
import numpy as np
import soundfile as sf

AudioInput = Union[str, Path, bytes, BinaryIO, np.ndarray]
SAMPLE_RATE = 16_000
MAX_DURATION_SECONDS = 15.0
MAX_GEMINI_DURATION_SECONDS = 12.0
N_FFT = 2_048
HOP_LENGTH = 512
N_MELS = 64
AUDIO_GEMINI_MODELS = [
    "gemini-3.8-flash",
    "gemini-3.5-flash-lite",
]
LOGGER = logging.getLogger(__name__)


class AudioAnalysisResult(TypedDict):
    duration_sec: float
    sample_rate: int
    pollinator_band_pct: float
    ambient_band_pct: float
    pest_band_pct: float
    dominant_freq_hz: float
    pulse_activity: float
    severity_score: float
    status: str
    spectrogram_db: np.ndarray
    times: np.ndarray
    freqs: np.ndarray
    summary: str
    detected_sound: NotRequired[str]
    is_valid_farm_audio: NotRequired[bool]
    confidence_pct: NotRequired[Optional[int]]
    explanation: NotRequired[str]
    recommended_action: NotRequired[str]
    analysis_source: NotRequired[str]
    dsp_status: NotRequired[str]
    dsp_severity_score: NotRequired[float]


_AUDIO_ANALYSIS_CACHE: dict[tuple[str, str], AudioAnalysisResult] = {}


def _raw_audio_bytes(audio_input: AudioInput) -> bytes:
    if isinstance(audio_input, bytes):
        return audio_input
    if isinstance(audio_input, (str, Path)):
        return Path(audio_input).read_bytes()
    if isinstance(audio_input, np.ndarray):
        return np.asarray(audio_input).tobytes()
    if hasattr(audio_input, "read"):
        source = audio_input
        previous_position = source.tell() if hasattr(source, "tell") else None
        if hasattr(source, "seek"):
            source.seek(0)
        raw_bytes = source.read()
        if previous_position is not None and hasattr(source, "seek"):
            source.seek(previous_position)
        if not isinstance(raw_bytes, bytes):
            raise TypeError("Audio file-like objects must return bytes.")
        return raw_bytes
    raise TypeError(
        "audio_input must be a file path, bytes, or a readable file-like object"
    )


def _audio_mime_type(raw_bytes: bytes, audio_input: AudioInput) -> str:
    suffix = (
        Path(audio_input).suffix.lower()
        if isinstance(audio_input, (str, Path))
        else Path(str(getattr(audio_input, "name", ""))).suffix.lower()
    )
    suffix_mime_types = {
        ".aac": "audio/aac",
        ".flac": "audio/flac",
        ".m4a": "audio/mp4",
        ".mp3": "audio/mpeg",
        ".oga": "audio/ogg",
        ".ogg": "audio/ogg",
        ".wav": "audio/wav",
        ".webm": "audio/webm",
    }
    if suffix in suffix_mime_types:
        return suffix_mime_types[suffix]
    if raw_bytes.startswith(b"OggS"):
        return "audio/ogg"
    if raw_bytes.startswith((b"ID3", b"\xff\xfb", b"\xff\xf3", b"\xff\xf2")):
        return "audio/mpeg"
    if raw_bytes.startswith((b"RIFF", b"RF64")):
        return "audio/wav"
    return "audio/wav"


def _load_mono_audio(audio_input: AudioInput) -> np.ndarray:
    if isinstance(audio_input, np.ndarray):
        audio = np.asarray(audio_input, dtype=np.float32)
    else:
        if isinstance(audio_input, bytes):
            source: Union[str, Path, BinaryIO] = BytesIO(audio_input)
        elif isinstance(audio_input, (str, Path)):
            source: Union[str, Path, BinaryIO] = audio_input
        elif hasattr(audio_input, "read"):
            source = audio_input
            if hasattr(source, "seek"):
                source.seek(0)
        else:
            raise TypeError(
                "audio_input must be a file path, bytes, or a readable file-like object"
            )
        audio, _ = librosa.load(
            source,
            sr=SAMPLE_RATE,
            mono=True,
            duration=MAX_DURATION_SECONDS,
        )
    audio = np.asarray(audio, dtype=np.float32)
    if audio.size == 0:
        raise ValueError("Audio input contains no samples.")
    return audio


def _prepare_compact_wav(audio_bytes: AudioInput) -> bytes:
    """Decode, trim, and encode a compact 16 kHz mono PCM WAV for Gemini."""
    audio = _load_mono_audio(audio_bytes)
    max_samples = int(MAX_GEMINI_DURATION_SECONDS * SAMPLE_RATE)
    audio = np.asarray(audio[:max_samples], dtype=np.float32)
    output = BytesIO()
    sf.write(
        output,
        audio,
        SAMPLE_RATE,
        format="WAV",
        subtype="PCM_16",
    )
    return output.getvalue()


def _classify(
    severity_score: float,
    pollinator_band_pct: float,
    ambient_band_pct: float,
    pest_band_pct: float,
) -> str:
    if (
        pollinator_band_pct > ambient_band_pct
        and pollinator_band_pct > pest_band_pct
        and severity_score < 25
    ):
        return "Healthy Pollinator Activity"
    if severity_score < 35:
        return "Ambient / Low Activity"
    if severity_score <= 65:
        return "Moderate Pest Risk"
    return "High Pest Outbreak Risk"


def _offline_sound_result(result: AudioAnalysisResult) -> dict[str, object]:
    if result["status"] == "Healthy Pollinator Activity":
        detected_sound = "Insect Wingbeat / Buzzing"
        action = "Continue monitoring the crop; pollinator-like activity is present."
    elif result["status"] == "High Pest Outbreak Risk":
        detected_sound = "Insect Stridulation / Pest Activity"
        action = "Inspect stems and leaf undersides to confirm pest activity before treatment."
    elif result["status"] == "Moderate Pest Risk":
        detected_sound = "Possible Insect Activity"
        action = "Resample near affected plants and scout the crop before choosing a control."
    else:
        detected_sound = "Quiet Farm Ambience"
        action = "No strong pest-band signal was detected; continue routine field scouting."
    return {
        "detected_sound": detected_sound,
        "is_valid_farm_audio": True,
        "confidence_pct": None,
        "explanation": result["summary"],
        "recommended_action": action,
        "analysis_source": "🟢 Offline Audio Engine",
    }


def _gemini_audio_diagnosis(
    audio_bytes: bytes,
    mime_type: str,
    lang: str,
    acoustic_metrics: AudioAnalysisResult | None,
) -> dict[str, object] | None:
    try:
        from vision_engine import (
            GEMINI_TIMEOUT_MS,
            _gemini_api_keys,
        )
    except Exception as error:
        LOGGER.warning("Gemini audio configuration unavailable: %s", error)
        return None
    try:
        api_keys = _gemini_api_keys()
    except Exception as error:
        LOGGER.warning("Gemini audio key loading failed: %s", error)
        return None
    if not api_keys:
        return None

    language_name = {"en": "English", "ta": "Tamil", "hi": "Hindi"}.get(
        lang, "English"
    )
    if acoustic_metrics is None:
        acoustic_hints = "Local DSP metrics are unavailable because audio decoding failed. "
    else:
        acoustic_hints = (
            "Local DSP acoustic hints (supporting evidence, not definitive labels): "
            f"dominant frequency {acoustic_metrics['dominant_freq_hz']:.1f} Hz; "
            f"pollinator-band energy {acoustic_metrics['pollinator_band_pct']:.1f}%; "
            f"ambient-band energy {acoustic_metrics['ambient_band_pct']:.1f}%; "
            f"pest-band energy {acoustic_metrics['pest_band_pct']:.1f}%; "
            f"pulse/activity level {acoustic_metrics['pulse_activity']:.2f} on a 0-1 scale; "
            f"overall local pest severity {acoustic_metrics['severity_score']:.1f}/100."
        )
    prompt = (
        "Analyze this short audio recording for farm relevance and crop pest sounds. "
        f"{acoustic_hints} "
        "Return exactly one JSON object, no markdown, with keys: "
        '{"detected_sound":"specific sound label",'
        '"is_valid_farm_audio":true,'
        '"status":"Safe|Moderate Pest Risk|High Pest Risk|Invalid Audio (Non-Farm)",'
        '"confidence_pct":0,"explanation":"1-2 concise sentences",'
        '"recommended_action":"practical farmer advice"}. '
        "Use status Invalid Audio (Non-Farm) and is_valid_farm_audio false for "
        "human voice/speech, music, or clearly non-farm noise. Otherwise choose "
        "Safe, Moderate Pest Risk, or High Pest Risk. Treat acoustic cues as "
        "screening evidence, not a confirmed pest identification. Classify insects "
        "from the audible sound pattern and dominant-frequency hint, not from label "
        "frequency or a default guess: rhythmic chirping/clicking or clear "
        "high-pitched stridulation above 4.5 kHz -> "
        '"Grasshopper / Cricket Chirping"; continuous loud droning/buzzing in the '
        '2-5 kHz range -> "Cicada Buzzing"; soft wingbeat/hum -> '
        '"Flying Insect / Moth"; repetitive scraping/crunching -> '
        '"Stem Borer / Chewing Pest". Never default to cicada or mosquito without '
        "the matching sound pattern. If clear insect chirping, buzzing, "
        "stridulation, grasshopper/cricket activity, or chewing is heard, "
        "status MUST be Moderate Pest Risk or High Pest Risk, never Safe. Use Safe "
        "only for quiet farm ambience, wind, or birds with no insect activity. "
        "Write explanation and recommended_action in "
        f"{language_name}. If the recording is not farm audio, politely ask the "
        "user to record near the crop or stem."
    )
    try:
        from google import genai
        from google.genai import types

        audio_part = types.Part.from_bytes(data=audio_bytes, mime_type=mime_type)
    except Exception as error:
        LOGGER.warning("Gemini audio unavailable; using offline DSP: %s", error)
        return None

    required_text_fields = (
        "detected_sound",
        "status",
        "explanation",
        "recommended_action",
    )
    allowed_statuses = {
        "Safe",
        "Moderate Pest Risk",
        "High Pest Risk",
        "Invalid Audio (Non-Farm)",
    }
    for api_key in api_keys:
        try:
            client = genai.Client(
                api_key=api_key,
                http_options={
                    "timeout": GEMINI_TIMEOUT_MS,
                    "retry_options": {"attempts": 1},
                },
            )
        except Exception as error:
            LOGGER.warning("Gemini audio client setup failed: %s", error)
            continue
        for model_name in AUDIO_GEMINI_MODELS:
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=[prompt, audio_part],
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.0,
                    ),
                )
                payload = json.loads(response.text or "")
                if not isinstance(payload, dict) or any(
                    not isinstance(payload.get(field), str)
                    for field in required_text_fields
                ):
                    raise ValueError("Gemini returned invalid audio diagnosis fields")
                if not isinstance(payload.get("is_valid_farm_audio"), bool):
                    raise ValueError("Gemini returned an invalid farm-audio flag")
                raw_confidence = payload.get("confidence_pct")
                if (
                    isinstance(raw_confidence, bool)
                    or not isinstance(raw_confidence, (int, float))
                    or not 0 <= raw_confidence <= 100
                ):
                    raise ValueError("Gemini returned an invalid confidence score")
                detected_sound = payload["detected_sound"].strip()
                status = payload["status"].strip()
                explanation = payload["explanation"].strip()
                recommended_action = payload["recommended_action"].strip()
                is_valid_farm_audio = payload["is_valid_farm_audio"]
                sound_key = detected_sound.casefold()
                non_farm_cues = (
                    "human speech",
                    "speech",
                    "human voice",
                    "music",
                    "non-farm",
                    "non farm",
                    "traffic",
                    "machinery",
                )
                insect_cues = (
                    "insect",
                    "cicada",
                    "cricket",
                    "grasshopper",
                    "katydid",
                    "stridulation",
                    "chewing",
                    "buzzing",
                    "chirping",
                    "stem borer",
                    "flying insect",
                    "swarm",
                )
                if status == "Invalid Audio (Non-Farm)" or any(
                    cue in sound_key for cue in non_farm_cues
                ):
                    is_valid_farm_audio = False
                    status = "Invalid Audio (Non-Farm)"
                elif not is_valid_farm_audio:
                    status = "Invalid Audio (Non-Farm)"
                elif any(cue in sound_key for cue in insect_cues) and status == "Safe":
                    status = "High Pest Risk" if (
                        acoustic_metrics is not None
                        and acoustic_metrics["severity_score"] > 65
                    ) else "Moderate Pest Risk"
                if (
                    not detected_sound
                    or not explanation
                    or not recommended_action
                    or status not in allowed_statuses
                    or (
                        is_valid_farm_audio
                        and status == "Invalid Audio (Non-Farm)"
                    )
                    or (
                        not is_valid_farm_audio
                        and status != "Invalid Audio (Non-Farm)"
                    )
                ):
                    raise ValueError("Gemini returned inconsistent audio diagnosis")
                return {
                    "detected_sound": detected_sound,
                    "is_valid_farm_audio": is_valid_farm_audio,
                    "status": status,
                    "confidence_pct": int(round(raw_confidence)),
                    "explanation": explanation,
                    "recommended_action": recommended_action,
                    "analysis_source": "✨ Gemini Audio AI",
                }
            except Exception as error:
                LOGGER.warning("Gemini audio model %s failed: %s", model_name, error)
    return None


def analyze_audio(
    audio_input: AudioInput,
    lang: str = "en",
) -> AudioAnalysisResult:
    """Run local farm-audio DSP, then optionally enrich it with Gemini."""
    raw_bytes = _raw_audio_bytes(audio_input)
    cache_key = (hashlib.sha256(raw_bytes).hexdigest(), lang)
    cached_result = _AUDIO_ANALYSIS_CACHE.get(cache_key)
    if cached_result is not None:
        return dict(cached_result)

    mime_type = _audio_mime_type(raw_bytes, audio_input)
    try:
        audio = _load_mono_audio(audio_input)
    except Exception as error:
        LOGGER.warning("Audio decoding failed; trying original audio with Gemini: %s", error)
        result: AudioAnalysisResult = {
            "duration_sec": 0.0,
            "sample_rate": SAMPLE_RATE,
            "pollinator_band_pct": 0.0,
            "ambient_band_pct": 0.0,
            "pest_band_pct": 0.0,
            "dominant_freq_hz": 0.0,
            "pulse_activity": 0.0,
            "severity_score": 0.0,
            "status": "Ambient / Low Activity",
            "spectrogram_db": np.full((N_MELS, 1), -80.0, dtype=np.float32),
            "times": np.asarray([0.0]),
            "freqs": librosa.mel_frequencies(
                n_mels=N_MELS,
                fmin=0,
                fmax=SAMPLE_RATE / 2,
            ),
            "summary": "Audio decoding failed; offline spectral analysis is unavailable.",
        }
        result.update(_offline_sound_result(result))
        gemini_result = _gemini_audio_diagnosis(raw_bytes, mime_type, lang, None)
    else:
        result = analyze_farm_audio(audio)
        result.update(_offline_sound_result(result))
        try:
            compact_wav = _prepare_compact_wav(audio)
            gemini_result = _gemini_audio_diagnosis(
                compact_wav,
                "audio/wav",
                lang,
                result,
            )
        except Exception as error:
            LOGGER.warning("Audio preparation failed; using offline DSP: %s", error)
            gemini_result = None
    if gemini_result is not None:
        local_status = result["status"]
        local_severity_score = result["severity_score"]
        result.update(gemini_result)
        result["dsp_status"] = local_status
        result["dsp_severity_score"] = local_severity_score
        if not gemini_result["is_valid_farm_audio"]:
            result["severity_score"] = 0.0
        elif gemini_result["status"] == "Safe":
            result["severity_score"] = min(float(result["severity_score"]), 34.9)
        elif gemini_result["status"] == "Moderate Pest Risk":
            result["severity_score"] = max(35.0, min(65.0, float(result["severity_score"])))
        else:
            result["severity_score"] = max(65.1, float(result["severity_score"]))
    _AUDIO_ANALYSIS_CACHE[cache_key] = dict(result)
    return result


def analyze_farm_audio(audio_input: AudioInput) -> AudioAnalysisResult:
    """Analyze up to 15 seconds of mono farm audio for pest-risk indicators."""
    audio = _load_mono_audio(audio_input)
    duration_sec = float(audio.size / SAMPLE_RATE)

    stft = librosa.stft(audio, n_fft=N_FFT, hop_length=HOP_LENGTH)
    power_spectrogram = np.square(np.abs(stft)).astype(np.float32)
    frequency_bins = librosa.fft_frequencies(sr=SAMPLE_RATE, n_fft=N_FFT)

    band_masks = {
        "pollinator": (frequency_bins >= 150) & (frequency_bins < 600),
        "ambient": (frequency_bins >= 600) & (frequency_bins < 3_000),
        "pest": (frequency_bins >= 3_000) & (frequency_bins <= 7_500),
    }
    band_energies = {
        band: float(np.sum(power_spectrogram[mask]))
        for band, mask in band_masks.items()
    }
    total_band_energy = sum(band_energies.values())
    if total_band_energy > 0:
        pollinator_band_pct = 100.0 * band_energies["pollinator"] / total_band_energy
        ambient_band_pct = 100.0 * band_energies["ambient"] / total_band_energy
        pest_band_pct = 100.0 * band_energies["pest"] / total_band_energy
    else:
        pollinator_band_pct = 0.0
        ambient_band_pct = 0.0
        pest_band_pct = 0.0

    mean_power = np.mean(power_spectrogram, axis=1)
    nonzero_frequency_bins = frequency_bins > 0
    if np.any(nonzero_frequency_bins) and np.any(mean_power[nonzero_frequency_bins]):
        peak_index = int(np.argmax(mean_power[nonzero_frequency_bins]))
        dominant_freq_hz = float(frequency_bins[nonzero_frequency_bins][peak_index])
    else:
        dominant_freq_hz = 0.0

    pest_frame_energy = np.mean(
        power_spectrogram[band_masks["pest"], :], axis=0
    )
    pest_envelope = np.sqrt(pest_frame_energy)
    envelope_mean = float(np.mean(pest_envelope))
    if envelope_mean > 0:
        coefficient_of_variation = float(np.std(pest_envelope) / envelope_mean)
        pulse_activity = coefficient_of_variation / (1 + coefficient_of_variation)
    else:
        pulse_activity = 0.0
    pulse_activity = float(np.clip(pulse_activity, 0.0, 1.0))

    severity_score = float(
        np.clip(pest_band_pct * 0.75 + pulse_activity * 25.0, 0.0, 100.0)
    )
    status = _classify(
        severity_score,
        pollinator_band_pct,
        ambient_band_pct,
        pest_band_pct,
    )

    mel_power = librosa.feature.melspectrogram(
        S=power_spectrogram,
        sr=SAMPLE_RATE,
        n_fft=N_FFT,
        n_mels=N_MELS,
        fmin=0,
        fmax=SAMPLE_RATE / 2,
    )
    spectrogram_db = librosa.power_to_db(mel_power, ref=np.max).astype(np.float32)
    frame_indices = np.arange(spectrogram_db.shape[1])
    times = librosa.frames_to_time(
        frame_indices,
        sr=SAMPLE_RATE,
        hop_length=HOP_LENGTH,
    )
    freqs = librosa.mel_frequencies(
        n_mels=N_MELS,
        fmin=0,
        fmax=SAMPLE_RATE / 2,
    )

    summary = (
        f"{status}: pest-band energy is {pest_band_pct:.1f}% with "
        f"{pulse_activity:.2f} pulse activity and a dominant frequency of "
        f"{dominant_freq_hz:.0f} Hz."
    )
    return {
        "duration_sec": duration_sec,
        "sample_rate": SAMPLE_RATE,
        "pollinator_band_pct": float(pollinator_band_pct),
        "ambient_band_pct": float(ambient_band_pct),
        "pest_band_pct": float(pest_band_pct),
        "dominant_freq_hz": dominant_freq_hz,
        "pulse_activity": pulse_activity,
        "severity_score": severity_score,
        "status": status,
        "spectrogram_db": spectrogram_db,
        "times": np.asarray(times),
        "freqs": np.asarray(freqs),
        "summary": summary,
    }


if __name__ == "__main__":
    from demo_data import SAMPLE_ASSETS_DIR, ensure_sample_assets

    ensure_sample_assets()
    for sample_name in ("pollinator_farm.wav", "pest_outbreak.wav"):
        sample_path = SAMPLE_ASSETS_DIR / sample_name
        result = analyze_farm_audio(sample_path)
        print(
            f"{sample_name}: status={result['status']}, "
            f"severity={result['severity_score']:.1f}, "
            f"pollinator={result['pollinator_band_pct']:.1f}%, "
            f"ambient={result['ambient_band_pct']:.1f}%, "
            f"pest={result['pest_band_pct']:.1f}%, "
            f"dominant={result['dominant_freq_hz']:.0f} Hz, "
            f"pulse_activity={result['pulse_activity']:.2f}"
        )
