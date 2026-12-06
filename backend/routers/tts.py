import asyncio
import json
import uuid
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, File, Form, Header, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse, Response
from pydantic import BaseModel

from backend.config import TEMP_DIR, logger
from backend.services.tts_service import (
    DEFAULT_TTS_MODEL,
    GEMINI_VOICES,
    TTS_STYLES,
    MAX_TTS_CHARS,
    TTSError,
    is_safe_cache_path,
    list_tts_models,
    synthesize,
    wav_duration,
)
from backend.video.voiceover import mix_voiceover

router = APIRouter(tags=["TTS"])


class SpeechRequest(BaseModel):
    text: str
    voice: str = "Kore"
    model: str = DEFAULT_TTS_MODEL
    style: str = "auto"


@router.get("/api/tts/options")
async def tts_options(x_gemini_api_key: Optional[str] = Header(None, alias="X-Gemini-API-Key")):
    models = await asyncio.to_thread(list_tts_models, x_gemini_api_key)
    return {"voices": GEMINI_VOICES, "models": models, "styles": list(TTS_STYLES.keys()), "max_chars": MAX_TTS_CHARS}


@router.post("/api/tts/speech")
async def tts_speech(req: SpeechRequest, x_gemini_api_key: Optional[str] = Header(None, alias="X-Gemini-API-Key")):
    try:
        path, cached = await asyncio.to_thread(synthesize, req.text, req.voice, req.model, x_gemini_api_key, req.style)
    except TTSError as e:
        return JSONResponse(status_code=e.http_status, content={"detail": {"code": e.code, "message": e.message}})
    return {
        "file_path": str(path),
        "cached": cached,
        "duration": round(wav_duration(path), 2),
        "chars": len(req.text.strip()),
    }


@router.get("/api/tts/audio")
def tts_audio(file_path: str):
    if not is_safe_cache_path(file_path):
        raise HTTPException(status_code=404, detail="Audio not found")
    return FileResponse(file_path, media_type="audio/wav")


@router.post("/api/mix-voice")
async def mix_voice_into_upload(
    file: UploadFile = File(...),
    tts_audio_path: str = Form(...),
    volume: float = Form(1.0),
    duck: bool = Form(True),
    duck_level: float = Form(0.3),
    freeze: bool = Form(False),
    center_text: Optional[str] = Form(None),
    text_case: str = Form("uppercase"),
):
    """Browser render paths: send the finished clip, get it back with the title voice at the start."""
    from backend.routers.media import MAX_VIDEO_UPLOAD_BYTES, _save_uploaded_file_chunked

    if not is_safe_cache_path(tts_audio_path):
        raise HTTPException(status_code=400, detail="Voice audio not found. Generate it again.")
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    tag = uuid.uuid4().hex[:8]
    in_path = TEMP_DIR / f"voice_in_{tag}.mp4"
    out_path = TEMP_DIR / f"voice_out_{tag}.mp4"
    try:
        await _save_uploaded_file_chunked(file, in_path, MAX_VIDEO_UPLOAD_BYTES)
        await asyncio.to_thread(
            mix_voiceover, str(in_path), tts_audio_path, str(out_path),
            volume=volume, duck=duck, duck_level=duck_level,
            freeze=freeze, center_text=center_text, text_case=text_case, temp_dir=TEMP_DIR,
        )
        return Response(content=out_path.read_bytes(), media_type="video/mp4")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Voice mix failed: {type(e).__name__}")
        raise HTTPException(status_code=500, detail=str(e)[:300])
    finally:
        for p in (in_path, out_path):
            try:
                p.unlink(missing_ok=True)
            except Exception:
                pass
