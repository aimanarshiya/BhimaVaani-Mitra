"""
BhimaVaani — TTS router.
POST /api/v1/tts/synthesize — synthesize Hindi or Telugu speech via gTTS.
"""
import asyncio
import logging

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.config import get_settings
from app.schemas import TTSRequest
from app.services.tts import TTSService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/tts", tags=["tts"])


@router.post("/synthesize")
async def synthesize_speech(payload: TTSRequest):
    """
    Generate MP3 speech audio for the requested language ('hi' or 'te').
    Returns audio/mpeg bytes on success, or 503 if synthesis is unavailable.
    """
    settings = get_settings()
    svc = TTSService(provider=settings.tts_provider, cache_dir=settings.tts_cache_dir)

    mp3_path = await asyncio.to_thread(svc.synthesize, payload.text, payload.language_code)
    if not mp3_path:
        raise HTTPException(
            status_code=503,
            detail="Spoken audio could not be generated at this moment.",
        )

    return FileResponse(
        path=mp3_path,
        media_type="audio/mpeg",
        filename=f"speech_{payload.language_code}.mp3",
        headers={"Cache-Control": "public, max-age=3600"},
    )
