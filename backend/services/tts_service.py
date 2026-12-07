"""Gemini text-to-speech for clip title voice-overs.

The user's own Gemini API key is passed in per request and is never stored or logged.
Results are cached on disk by (model, voice, text), so the same title never costs quota twice.
"""
import base64
import hashlib
import io
import math
import os
import re
import struct
import wave
from pathlib import Path
from typing import List, Optional, Tuple

from backend.config import TEMP_DIR, logger

TTS_CACHE_DIR = TEMP_DIR / "tts_cache"
MAX_TTS_CHARS = 400
DEFAULT_TTS_MODEL = "gemini-3.8-flash-tts"
INTERACTIONS_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"

# Prebuilt Gemini voices (the API has no endpoint that lists them).
GEMINI_VOICES: List[str] = [
    "Zephyr", "Puck", "Charon", "Kore", "Fenrir", "Leda", "Orus", "Aoede",
    "Callirrhoe", "Autonoe", "Enceladus", "Iapetus", "Umbriel", "Algieba",
    "Despina", "Erinome", "Algenib", "Rasalgethi", "Laomedeia", "Achernar",
    "Alnilam", "Schedar", "Gacrux", "Pulcherrima", "Achird", "Zubenelgenubi",
    "Vindemiatrix", "Sadachbia", "Sadaltager", "Sulafat",
]
FALLBACK_MODELS: List[str] = [
    "gemini-3.8-flash-tts",
    "gemini-3.8-flash-lite-tts",
]


# Speaking styles. "auto" sends no instruction: the model reads the tone from the text itself.
TTS_STYLES = {
    "auto": "",
    "neutral": "in a clear, neutral voice",
    "excited": "energetic, excited and fast-paced",
    "dramatic": "dramatic, tense and slow, with weight on key words",
    "calm": "calm, soft and soothing",
}


# "auto" voice: picked from the speaking style. Keep in step with src/constants/ttsVoices.ts.
AUTO_VOICE = "auto"
AUTO_VOICE_BY_STYLE = {
    "auto": "Kore",
    "neutral": "Kore",
    "excited": "Puck",
    "dramatic": "Charon",
    "calm": "Sulafat",
}


# Language of the text, so the voice reads it the way a native speaker would. Keep in step with src/constants/ttsVoices.ts.
_ID_WORDS = set("yang dan di ke dari ini itu untuk dengan tidak tak pada adalah akan saya aku kamu kita mereka ada bisa karena jadi juga sudah belum apa kenapa mengapa bagaimana gimana banget nggak gak ga orang cara rahasia kalau jika atau saat ketika lebih sangat semua hanya bukan lagi sama dia kami anda".split())
_EN_WORDS = set("the and of to is are was you your this that these why how what with for from not they we it be have has will can in on at as but or if when who which just more all about".split())
LANGUAGE_NAMES = {"id": "Indonesian", "en": "English"}


def detect_language(text: str) -> Optional[str]:
    """'id' or 'en' when the words give a clear signal, otherwise None (no hint is sent)."""
    words = re.findall(r"[a-zA-Z']+", (text or "").lower())
    idn = sum(1 for w in words if w in _ID_WORDS)
    eng = sum(1 for w in words if w in _EN_WORDS)
    if idn == eng:
        return None
    return "id" if idn > eng else "en"


def resolve_voice(voice: str, style: str) -> str:
    if voice == AUTO_VOICE:
        return AUTO_VOICE_BY_STYLE.get(style, "Kore")
    return voice if voice in GEMINI_VOICES else "Kore"


class TTSError(Exception):
    """A user-facing TTS failure. `code` is stable so the UI can pick a friendly message."""

    def __init__(self, code: str, message: str, http_status: int = 400):
        super().__init__(message)
        self.code = code
        self.message = message
        self.http_status = http_status


def is_safe_cache_path(path: str) -> bool:
    try:
        p = Path(path).resolve()
        return p.is_file() and p.is_relative_to(TTS_CACHE_DIR.resolve())
    except Exception:
        return False


def _cache_path(model: str, voice: str, text: str, style: str = "auto") -> Path:
    digest = hashlib.sha256(f"{model}\n{voice}\n{style}\n{text}".encode("utf-8")).hexdigest()[:32]
    return TTS_CACHE_DIR / f"tts_{digest}.wav"


def _write_wav(path: Path, pcm: bytes, rate: int) -> None:
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)


def wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / float(w.getframerate() or 1)


def _mock_pcm(rate: int = 24000, seconds: float = 1.2) -> bytes:
    """Test tone for the 'mock' key, same convention the app uses for analysis."""
    n = int(rate * seconds)
    return b"".join(struct.pack("<h", int(9000 * math.sin(2 * math.pi * 440 * i / rate))) for i in range(n))


def _map_http_error(status: int, body_text: str) -> TTSError:
    low = (body_text or "").lower()
    if status in (401, 403) or "api key not valid" in low or "api_key_invalid" in low:
        return TTSError("invalid_key", "Gemini rejected the API key.", 401)
    if status == 429 or "quota" in low or "resource_exhausted" in low:
        return TTSError("quota", "The Gemini quota is used up.", 429)
    if status == 404 or "is not found" in low or "not supported" in low:
        return TTSError("model_unavailable", "This voice model is not available for your key.", 404)
    if status >= 500:
        return TTSError("server", "Gemini is having trouble right now.", 502)
    return TTSError("bad_request", "Gemini could not read this text.", 400)


def _extract_audio(data: dict) -> Optional[bytes]:
    for step in data.get("steps", []) or []:
        for item in step.get("content", []) or []:
            if item.get("type") == "audio" and item.get("data"):
                return base64.b64decode(item["data"])
    return None


def synthesize(text: str, voice: str, model: str, api_key: Optional[str], style: str = "auto") -> Tuple[Path, bool]:
    """Return (wav_path, from_cache). Raises TTSError. The key is never logged."""
    text = (text or "").strip()
    if not text:
        raise TTSError("empty", "There is no text to read.", 400)
    if len(text) > MAX_TTS_CHARS:
        raise TTSError("too_long", f"The text is longer than {MAX_TTS_CHARS} characters.", 400)
    style = style if style in TTS_STYLES else "auto"
    voice = resolve_voice(voice, style)
    model = (model or DEFAULT_TTS_MODEL).strip()
    if "/" in model:
        model = model.split("/")[-1]
    if model not in FALLBACK_MODELS:
        model = DEFAULT_TTS_MODEL

    TTS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    style = style if style in TTS_STYLES else "auto"
    lang = detect_language(text)
    out = _cache_path(model, voice, text, f"{style}|{lang or ''}")
    if out.exists() and out.stat().st_size > 100:
        return out, True

    key = (api_key or os.environ.get("GEMINI_API_KEY") or "").strip()
    if not key:
        raise TTSError("no_key", "Add your Gemini API key first.", 401)

    if key.lower() == "mock":
        _write_wav(out, _mock_pcm(), 24000)
        return out, False

    import httpx

    text_item = {"type": "text", "text": text}
    instruction = ", ".join(p for p in (TTS_STYLES[style], f"speaking natural {LANGUAGE_NAMES[lang]}" if lang else "") if p)
    if instruction:
        text_item["annotations"] = [{"type": "speech_metadata", "style": instruction}]
    body = {
        "model": model,
        "input": [{"type": "user_input", "content": [text_item]}],
        "response_format": {"type": "audio"},
        "generation_config": {"speech_config": [{"voice": voice}]},
    }
    try:
        resp = httpx.post(
            INTERACTIONS_URL,
            json=body,
            headers={"x-goog-api-key": key, "Content-Type": "application/json"},
            timeout=60.0,
        )
    except httpx.TransportError as exc:
        logger.warning(f"TTS network error ({type(exc).__name__})")
        raise TTSError("network", "Could not reach Gemini. Check the internet connection.", 503)

    if resp.status_code != 200:
        mapped = _map_http_error(resp.status_code, resp.text)
        logger.warning(f"TTS failed (HTTP {resp.status_code}, {mapped.code})")
        raise mapped

    try:
        audio = _extract_audio(resp.json())
    except Exception:
        audio = None
    if not audio:
        raise TTSError("empty_audio", "Gemini returned no audio.", 502)
    if audio[:4] == b"RIFF":
        out.write_bytes(audio)
    else:
        _write_wav(out, audio, 24000)
    return out, False


def list_tts_models(api_key: Optional[str]) -> List[str]:
    """The single-speaker TTS models documented for the Gemini API."""
    return list(FALLBACK_MODELS)
