"""
BhimaVaani — TTS Service.
Synthesizes genuine Hindi (hi) and Telugu (te) speech via gTTS (no API key required)
with disk caching. Never silently substitutes English.
"""
import hashlib
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

SUPPORTED_TTS_LANGS = {"hi", "te"}


class TTSService:
    def __init__(self, provider: str, cache_dir: str):
        self.provider = (provider or "gtts").lower()
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def synthesize(self, text: str, lang: str = "te") -> Optional[str]:
        """
        Synthesize speech for supported languages ('hi' or 'te').
        Returns path to non-empty MP3 file, or None.
        Never raises — always returns gracefully.
        """
        clean_text = (text or "").strip()
        if not clean_text:
            return None

        clean_lang = (lang or "").strip().lower().split("-")[0]
        if clean_lang not in SUPPORTED_TTS_LANGS:
            logger.warning("Unsupported TTS language requested: %s", lang)
            return None

        if self.provider == "demo":
            logger.info("TTS in demo mode — no audio generated.")
            return None

        cache_key = hashlib.md5(f"{clean_lang}:{clean_text}".encode("utf-8")).hexdigest()
        cache_path = self.cache_dir / f"{cache_key}.mp3"

        if cache_path.exists() and cache_path.stat().st_size > 0:
            return str(cache_path)

        return self._gtts(clean_text, clean_lang, cache_path)

    def _gtts(self, text: str, lang: str, output_path: Path) -> Optional[str]:
        """Generate TTS using gTTS (free, no API key)."""
        try:
            from gtts import gTTS  # type: ignore

            tts = gTTS(text=text, lang=lang, slow=False)
            tmp_path = output_path.with_suffix(".tmp")
            tts.save(str(tmp_path))
            if tmp_path.exists() and tmp_path.stat().st_size > 0:
                tmp_path.replace(output_path)
                return str(output_path)
            logger.warning("gTTS produced empty file for lang=%s", lang)
            return None
        except Exception as e:
            logger.warning("gTTS failed for lang=%s: %s", lang, type(e).__name__)
            return None
