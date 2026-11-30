# Engineering Decisions Log
**Date:** 2026-11-28\
**Project:** BhimaVaani Mitra\

> This log records significant technical decisions with their rationale and alternatives considered.\
> Append only — never edit a past decision entry.

---

## Decision 001 — Backend Framework: FastAPI over Flask/Streamlit
**Date:** 2026-11-28\
**Decision:** Use FastAPI as the backend framework\
**Alternatives considered:** Flask, Streamlit, Django\

**Rationale:**
- FastAPI has native async support via `asyncio` — essential for simultaneous WebSocket connections, STT streaming, and TTS generation
- FastAPI's WebSocket support is first-class and well-documented
- Pydantic models (built into FastAPI) match the structured data collection (crop fields, incident details) perfectly
- Automatic OpenAPI docs at `/docs` help with hackathon demo
- Streamlit was rejected: poor WebSocket/audio UX, no real-time voice control
- Flask was rejected: synchronous by default; async support is bolted on
- Django was rejected: too heavy for a hackathon prototype

**Risk:** Less familiar to some contributors. Mitigation: FastAPI docs are excellent.

---

## Decision 002 — Frontend Framework: React + Vite over Streamlit/Vanilla JS
**Date:** 2026-11-28\
**Decision:** Use React 18 with Vite as the frontend\
**Alternatives considered:** Streamlit frontend, Vanilla JS, Vue 3\

**Rationale:**
- Voice-first UX requires microphone permission management, real-time partial transcripts, audio playback, and editable text — all require fine-grained DOM control that Streamlit cannot provide
- React's component model (VoiceWidget, TranscriptPanel, ClaimReadyBadge) is a natural fit
- Vite's HMR makes hackathon-speed development fast
- Vue 3 would also work but React has broader ecosystem support for voice/audio hooks

**Risk:** React adds build step complexity. Mitigation: Vite setup is minimal; Docker serves the built output.

---

## Decision 003 — Voice Input: Web Speech API Primary, Whisper Fallback
**Date:** 2026-11-28\
**Decision:** Use browser's Web Speech API for primary STT; Whisper (server-side) as fallback\
**Alternatives considered:** Deepgram, AssemblyAI, Google Cloud STT only, Whisper only\

**Rationale:**
- Web Speech API works in Chrome on Android (most likely farmer device) with no server round-trip
- Zero cost, zero API key
- Chrome's `te-IN` Telugu recognition is acceptable for structured short phrases (crop names, numbers, dates)
- Whisper provides a server-side fallback that works fully offline
- Google Cloud STT is the premium option when credentials exist

**Known limitation:** Web Speech API Telugu quality varies by accent. This is documented in the risk register (R01) and mitigated by the editable transcript.

---

## Decision 004 — TTS: gTTS Primary (No API Key), Google Cloud TTS with Key
**Date:** 2026-11-28\
**Decision:** Use gTTS (unofficial, no API key) as the primary TTS; Google Cloud TTS when available\
**Alternatives considered:** Festival TTS, eSpeak, Coqui TTS\

**Rationale:**
- gTTS produces intelligible Telugu audio for prompt responses
- No API key required — aligns with zero-cost startup requirement
- Google Cloud TTS (Neural2 `te-IN-Standard-A`) produces the best quality when credentials exist
- Coqui TTS has no good Telugu model as of 2026
- Festival/eSpeak Telugu quality is poor

**Risk:** gTTS uses unofficial Google Translate endpoint — potential ToS issue in production. Mitigation: clearly stated as demo-only; production would use Cloud TTS.

---

## Decision 005 — Conversation Engine: Rule-Based State Machine, Not LLM
**Date:** 2026-11-28\
**Decision:** Implement the conversation engine as a deterministic state machine with hardcoded Telugu prompts\
**Alternatives considered:** LLM-driven conversation (Gemini, GPT-4o), Rasa NLU\

**Rationale:**
- LLM-driven conversation introduces hallucination risk — a farmer might receive incorrect information about their claim
- LLM adds API cost and dependency
- LLM responses in Telugu are inconsistent in quality
- The conversation has a known, fixed structure (7 stages, ~20 required fields) — this does not need LLM flexibility
- A state machine is fully testable, deterministic, and auditable
- Rasa NLU requires significant training data in Telugu that we do not have

**Decision is final for Phase 1-2. May revisit for Phase 3+ if time permits.**

---

## Decision 006 — ClaimReady Engine: Completeness Only, No Insurance Logic
**Date:** 2026-11-28\
**Decision:** ClaimReady checks ONLY report completeness (required fields present), not insurance eligibility\
**Rationale:**
- We must not fabricate or imply official claim status
- Insurance eligibility depends on government rules (PMFBY, state schemes) that change and vary by state
- Building a fake eligibility engine would mislead real farmers
- Completeness check is honest, helpful, and legally safe

**Non-negotiable. Must never be changed without legal review.**

---

## Decision 007 — Database: MySQL 8.0 (Specified in Requirements)
**Date:** 2026-11-28\
**Decision:** Use MySQL 8.0 as specified\
**Alternatives:** PostgreSQL (would have been preferred for async LISTEN/NOTIFY), SQLite (too simple)\

**Rationale:** MySQL specified in requirements. Using `aiomysql` driver for async compatibility. All limitations (no LISTEN/NOTIFY, no array columns) are acceptable given app scope.

---

## Decision 008 — PDF Generation: WeasyPrint in Docker Only
**Date:** 2026-11-28\
**Decision:** Run WeasyPrint exclusively inside Docker — never attempt to install it on Windows host\
**Rationale:** WeasyPrint has complex native dependencies (libpango, libcairo) that are painful on Windows. Docker resolves this cleanly. Backend Dockerfile uses `python:3.11-slim` with apt-installed WeasyPrint deps.

---

*Last entry: Decision 008 — 2026-11-28*
