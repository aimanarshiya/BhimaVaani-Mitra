# BhimaVaani Mitra — Telugu TTS Repair Report

**Date:** 2026-11-29
**Full Repair Audit:** [2026-11-29_voice_reliability_ui_repair.md](./2026-11-29_voice_reliability_ui_repair.md)

## Summary
- **Problem:** Chrome exposes 22 speech voices including `Google हिन्दी (hi-IN)` but **0 Telugu (`te-IN`) voices**, making browser-only TTS silent for Telugu farmers.
- **Solution:** Implemented a hybrid TTS pipeline:
  1. **Backend (`backend/app/services/tts.py`, `backend/app/routers/tts.py`):** Exposed `POST /api/v1/tts/synthesize` using the existing `gTTS` dependency (`lang="te"` and `lang="hi"`) with disk caching (`/app/tts_cache`) and `asyncio.to_thread()` non-blocking execution.
  2. **Frontend (`frontend/src/api.ts`, `frontend/src/hooks/useTTS.ts`, `frontend/src/components/ConversationFlow.tsx`):**
     - Uses native browser `speechSynthesis` when a genuine matching voice exists (e.g., `Google हिन्दी` for Hindi).
     - Automatically calls `POST /api/v1/tts/synthesize` and plays `audio/mpeg` via HTML5 `Audio` with in-memory `Blob` URL caching when no native voice exists (Telugu on Chrome).
     - Fixed the Chrome `voiceschanged` race condition (`voicesReady`) so opening questions are not skipped.
     - Disabled microphone listening while TTS is loading or speaking, and prevented duplicate/overlapping playback.
     - Displays localized text and replay/retry controls if audio fails or autoplay is blocked; never blocks the conversation.
- **Verification:**
  - `POST http://localhost/api/v1/tts/synthesize` returned `HTTP 200` (`audio/mpeg`, 25,728 bytes for Telugu; 24,384 bytes for Hindi).
  - `docker exec bhimavaani-backend pytest` passed **136/136** tests (including 6 new tests in `backend/tests/test_tts.py`).
  - `npm --prefix frontend run build` passed with 0 errors.
  - **Chrome Physical Audio Check:** Chrome DevTools MCP was unavailable in this session; physical speaker playback of Telugu audio in Chrome remains to be verified manually by the user at `http://localhost/`.
