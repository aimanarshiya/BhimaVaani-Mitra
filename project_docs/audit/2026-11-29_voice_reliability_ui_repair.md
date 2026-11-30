# BhimaVaani Mitra — Critical Voice Reliability & UI Repair Audit Report

**Date:** 2026-11-29
**Scope:** Telugu & Hindi TTS Repair, Voice Input Recovery, Conversation State Machine, Logo & Chat UI Polish
**Related Report:** [2026-11-29_telugu_tts_repair.md](./2026-11-29_telugu_tts_repair.md)

---

## 1. Initial Defects & Forensic Root Causes

### Defect 1: Telugu Spoken Questions Unavailable in Chrome
- **Symptom:** Chrome exposes 22 speech voices including `Google हिन्दी (hi-IN)`, but **zero** Telugu (`te-IN`) voices.
- **Root Causes:**
  1. `frontend/src/hooks/useTTS.ts` relied exclusively on `window.speechSynthesis`. When no `te-IN` voice existed, `isAvailable` became `false` and Telugu audio never played.
  2. `backend/app/services/tts.py` had a `gTTS` implementation, but `TTS_PROVIDER=browser` in `docker-compose.yml` caused `synthesize()` to return `None`, and no FastAPI router exposed `/api/v1/tts/synthesize` in `backend/app/main.py`.

### Defect 2: Hindi Opening Question Often Skipped on Mount
- **Symptom:** Opening Hindi question was not spoken automatically in Chrome despite `Google हिन्दी` being present.
- **Root Cause:** In `ConversationFlow.tsx`, `lastSpokenRef.current = systemMessage` was assigned *before* checking `tts.isAvailable`. Because Chrome loads `speechSynthesis.getVoices()` asynchronously via `voiceschanged`, `tts.isAvailable` was `false` on first render and flipped to `true` ~50ms later — at which point `lastSpokenRef.current` already matched `systemMessage`, suppressing playback.

### Defect 3: Voice Input Stalls & Stale Closures
- **Symptom:** Microphone button or conversation could stop accepting answers or hang in `requesting` / `listening` / `loading`.
- **Root Causes:**
  1. `useVoiceInput.ts` checked `else if (state === 'listening')` inside `recognition.onend`, reading a stale closure (`state` was `'idle'` when `startListening` was called). Silence/no-speech left `state` stuck.
  2. `startListening()` did not clear previous `transcript` state.
  3. Intentional `abort()` triggered `onerror('aborted')` -> `error_failed`.
  4. `frontend/src/api.ts` `request()` had no `AbortController` timeout, allowing hung network calls to lock `loading = true` forever, which also hid the input form in `ConversationFlow.tsx`.

### Defect 4: Missing Brand Logo in Chat Interface
- **Symptom:** Chat bubbles rendered `<FarmerAvatar size="sm" />` pointing to a timed-out external URL (`ccafs.cgiar.org`), falling back to a plain `"B"` instead of the BhimaVaani paddy-leaf + sound-wave logo.

---

## 2. Files Modified & Created

### Backend
- `backend/app/services/tts.py` — Repaired `TTSService` to synthesize `hi` and `te` MP3s via `gTTS` with disk caching and atomic temp-file writes (unless `provider == "demo"`). Never falls back to English.
- `backend/app/schemas.py` — Added `TTSRequest` Pydantic model (`text`, `language_code` pattern `^(hi|te)$`).
- `backend/app/routers/tts.py` *(new)* — Added `POST /api/v1/tts/synthesize` using `asyncio.to_thread()` and returning `FileResponse(media_type="audio/mpeg")` or `503` on failure.
- `backend/app/main.py` — Registered `tts.router`.
- `backend/tests/test_tts.py` *(new)* — Added 6 unit/integration tests for TTS validation, caching, MP3 response, and 503 fallback.

### Frontend
- `frontend/src/api.ts` — Added `fetchWithTimeout` (15s default via `AbortController`) and `synthesizeTTS(text, languageCode)`.
- `frontend/src/hooks/useTTS.ts` — Implemented hybrid TTS:
  - Uses native browser `speechSynthesis` when a genuine matching voice exists (`Google हिन्दी` for `hi-IN`).
  - Automatically uses backend `POST /api/v1/tts/synthesize` + HTML5 `Audio` with in-memory `Blob` URL caching when no native voice exists (e.g. `te-IN` on Chrome) or if browser synthesis errors.
  - Added `voicesReady` state to eliminate the `voiceschanged` race condition.
  - Added monotonic `playIdRef` to cancel stale fetches and prevent overlapping audio.
  - Surfaces `autoplay_blocked` / `tts_unavailable` errors honestly.
- `frontend/src/hooks/useVoiceInput.ts` — Replaced stale `state` closure with `stateRef`, added 5s `requesting` watchdog timeout, handled `aborted` and `no-speech` cleanly, cleared prior `transcript` on `startListening`.
- `frontend/src/App.tsx` — Added `turnSeqRef` to prevent stale turn responses from overwriting newer state; preserved optimistic turn if `getTurns()` fails after `submitTurn()` succeeds.
- `frontend/src/components/ConversationFlow.tsx` —
  - Replaced `<FarmerAvatar />` with `<BhimaVaaniLogo size={32} />` on assistant messages and active question card, plus `<User />` icon on farmer bubbles.
  - Kept input form visible during `isLoading` (showing spinner on Send button).
  - Disabled microphone button while `tts.isSpeaking || tts.isLoading` to prevent mic from recording speaker output.
  - Added clear loading, speaking, listening, requesting, autoplay-blocked, no-speech, and replay/stop controls using Lucide icons.

---

## 3. TTS Provider & Cost / Configuration Summary

- **Primary Hindi Provider:** Browser `window.speechSynthesis` (`Google हिन्दी (hi-IN)` when available), with automatic fallback to backend `gTTS`.
- **Primary Telugu Provider:** Backend `gTTS` (`lang="te"`) via `POST /api/v1/tts/synthesize`, with disk caching in `/app/tts_cache` and client-side `Blob` URL caching.
- **Cost & Credentials:** Zero cost, no API keys required (`gTTS>=2.5.0` already in `backend/requirements.txt`). Application starts normally even offline (`503` triggers graceful text-only fallback).
- **Real Audio Verification on Backend:**
  - `gTTS("నమస్కారం! నేను భీమవాణి.", lang="te")` -> 25,728 bytes MP3 (`HTTP 200`, `audio/mpeg` via Nginx `http://localhost/api/v1/tts/synthesize`).
  - `gTTS("नमस्ते! मैं भिमावाणी मित्र हूँ।", lang="hi")` -> 24,384 bytes MP3 (`HTTP 200`, `audio/mpeg` via Nginx `http://localhost/api/v1/tts/synthesize`).

---

## 4. Verification Results (Categorized)

### Automated Tests Passed
- `npm --prefix frontend run build` (`tsc && vite build`): **PASS** (0 errors, 20.25s).
- `docker exec bhimavaani-backend pytest`: **136 passed** in 17.65s (130 existing + 6 new TTS tests in `tests/test_tts.py`).
- `docker exec bhimavaani-backend python /app/tests/verify_sprint_e2e.py`: **PASS** for full 7-turn Hindi (`BVM-FBB64EDF`, 31,647B PDF) and Telugu (`BVM-ECDA8C87`, 37,584B PDF) journeys, ClaimReady 100%, confirmation, and session restore.

### Live HTTP / Nginx Integration Tests Passed
- `POST http://localhost/api/v1/tts/synthesize` (Telugu): **HTTP 200**, `audio/mpeg`, 25,728 bytes.
- `POST http://localhost/api/v1/tts/synthesize` (Hindi): **HTTP 200**, `audio/mpeg`, 24,384 bytes.

### Browser Automation & Physical Device Tests NOT Performed
- **Chrome DevTools MCP:** Unavailable in this session (`chrome_devtools` MCP server not loaded).
- **Physical Speaker/Microphone Playback:** Not directly heard or spoken on physical hardware by the agent; requires human verification in Chrome at `http://localhost/`.

---

## 5. Known Issues & Remaining Manual Checks

1. **Autoplay Policy on First Load:** If a browser blocks unmuted `<audio>` playback before a user gesture (though clicking "Start" usually counts as a user gesture), `useTTS` catches `NotAllowedError` and displays a prominent "ప్రశ్న వినండి / सवाल सुनें" button.
2. **Manual Chrome Verification Required:**
   - Open `http://localhost/` in Chrome, select `తెలుగు`, click Start, and confirm **real Telugu audio is heard** through speakers.
   - Click Replay (`ప్రశ్నను మళ్లీ వినండి`), verify no overlapping audio, and verify mic button is disabled while audio plays and re-enables immediately after.
   - Repeat with `हिंदी` and test microphone speech recognition (`hi-IN` and `te-IN`).
