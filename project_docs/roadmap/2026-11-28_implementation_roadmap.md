# Implementation Roadmap
**Date:** 2026-11-28\
**Project:** BhimaVaani Mitra\
**Hackathon Deadline:** ~2026-11-30 (estimated 48 hours remaining)

---

## Phased Implementation Plan

> Each phase has measurable acceptance criteria. A phase is "done" only when ALL criteria pass.
> Do not start a phase until the previous phase is approved.

---

## Phase 0 — Foundation (Target: 6 hours)
*Stack setup, Docker Compose, hello world endpoints*

### Deliverables
- [ ] `docker-compose.yml` with all 5 services (nginx, backend, frontend, mysql, redis)
- [ ] `docker-compose.dev.yml` with volume mounts for hot reload
- [ ] `.env.example` with all required environment variables and clear comments
- [ ] FastAPI backend with `/api/v1/health` returning `{"status": "ok", "demo_mode": true|false}`
- [ ] MySQL 8.0 container with `01_schema.sql` init script
- [ ] Redis 7 container running and reachable from backend
- [ ] React + Vite + TypeScript + Tailwind project scaffolding
- [ ] nginx reverse proxy: `/` → frontend, `/api/` → backend
- [ ] `CURRENT_PROGRESS.md` updated

### Acceptance Criteria
1. `docker compose up` starts all 5 services with no errors
2. `curl http://localhost/api/v1/health` returns HTTP 200
3. `http://localhost/` serves the React app (even just "Hello World")
4. `docker compose down -v` and `docker compose up` restores full state
5. No secrets or `.env` files committed to git

---

## Phase 1 — Voice Input and Transcript (Target: 8 hours)
*Working microphone → transcript → editable display*

### Deliverables
- [ ] `VoiceWidget` React component with mic button
- [ ] Web Speech API integration for `te-IN` (Telugu)
- [ ] Interim results shown as user speaks (live transcript)
- [ ] Final transcript shown in editable `TranscriptPanel`
- [ ] Demo mode: synthetic Telugu phrases replace real STT
- [ ] WebSocket endpoint `/ws/conversation/{session_id}` accepts audio/text
- [ ] Backend `DemoSTT` service returns scripted Telugu → English entity extraction
- [ ] Session created in MySQL on first connection
- [ ] All transcript turns saved to `conversation` table

### Acceptance Criteria
1. Click microphone button → browser requests mic permission
2. Speaking in English or Telugu produces text in transcript panel
3. User can tap any word and edit it
4. Demo mode toggle shows synthetic transcript without microphone
5. Transcript persists after page refresh (fetched from MySQL via session_id)
6. `GET /api/v1/sessions/{id}/transcript` returns all conversation turns

---

## Phase 2 — Conversation Engine and Data Collection (Target: 8 hours)
*State machine, 7-stage interview, field extraction*

### Deliverables
- [ ] `ConversationEngine` state machine (7 stages)
- [ ] Telugu prompt text for each stage (hardcoded, not LLM-generated)
- [ ] Entity extractor: pulls structured fields from free-form Telugu/English text
- [ ] `ClaimReadyEngine` completeness checker
- [ ] `ClaimReadyBadge` UI component (shows score 0–100%, missing fields)
- [ ] "Skip" intent detection (user says "తర్వాత చెప్తాను" / skip / next)
- [ ] Report object constructed and saved to MySQL after each stage

### Telugu Prompts (Phase 2 script)
```
Stage 1 (Greeting):   "నమస్కారం! నేను భీమవాణి మిత్ర. మీ పేరు చెప్పండి."
Stage 2 (Location):   "మీరు ఏ గ్రామం నుండి వస్తున్నారు?"
Stage 3 (Crop):       "మీకు ఏ పంట నష్టం జరిగింది?"
Stage 4 (Incident):   "ఏం జరిగింది? వరదలా, కరువా, లేదా తెగులా?"
Stage 5 (Date):       "నష్టం ఎప్పుడు జరిగింది?"
Stage 6 (Loss):       "మొత్తం పంటలో ఎంత శాతం నష్టం జరిగింది?"
Stage 7 (Evidence):   "మీ దగ్గర ఏదైనా ఫోటో లేదా పత్రం ఉందా?"
```

### Acceptance Criteria
1. Fresh session progresses through all 7 stages in correct order
2. If user answers two questions in one turn, both are extracted and both stages advance
3. "Skip" in Telugu or English marks the field as optional-missing, not null
4. ClaimReady score updates after each turn (visible in UI)
5. After all required fields: score ≥ 80%, "ClaimReady" badge shown in green
6. `GET /api/v1/reports/{id}/completeness` returns JSON with score + missing fields

---

## Phase 3 — TTS Audio Output (Target: 4 hours)
*Text-to-speech responses in Telugu*

### Deliverables
- [ ] Backend `gTTS` service: converts Telugu text → MP3
- [ ] Redis cache: TTS outputs cached by text hash (avoid repeat API calls)
- [ ] Frontend `AudioPlayer` plays TTS response after each bot turn
- [ ] Browser `speechSynthesis` fallback when backend TTS fails
- [ ] Demo mode: play pre-recorded Telugu audio clips for each stage prompt

### Acceptance Criteria
1. After bot sends a prompt, Telugu audio plays automatically
2. User can mute audio (persistent preference in Zustand store)
3. Demo mode plays synthetic audio for all 7 prompts
4. Cached TTS: second call for same text served from Redis, not gTTS

---

## Phase 4 — Report Generation and PDF (Target: 4 hours)
*ClaimReady PDF draft download*

### Deliverables
- [ ] HTML report template (Noto Sans Telugu font embedded)
- [ ] WeasyPrint renders HTML → PDF
- [ ] PDF header: **"[DEMO — SYNTHETIC DATA] DRAFT REPORT — NOT AN OFFICIAL CLAIM SUBMISSION"**
- [ ] `ReportPreview` React component: shows inline PDF preview in browser
- [ ] `GET /api/v1/reports/{id}/pdf` streams the PDF file
- [ ] Evidence photos embedded (or placeholder if none)
- [ ] Demo reports in `demo_data/sample_reports.json` shown with banner

### Acceptance Criteria
1. After ClaimReady check passes, "Download Draft Report" button is enabled
2. PDF opens in browser iframe
3. PDF contains all collected fields in Telugu + English
4. PDF has prominent "DRAFT" and disclaimer watermark
5. Demo mode generates a PDF from synthetic data with no real API calls

---

## Phase 5 — Polish, Evidence Uploads, and Hackathon Demo Prep (Target: 4 hours)
*Evidence photos, error handling, demo script*

### Deliverables
- [ ] Evidence photo upload (file input, Pillow compress, store in Docker volume)
- [ ] Photo thumbnails shown in report preview
- [ ] Error boundary: if WebSocket drops, reconnect with session_id
- [ ] `DemoModeBanner` shown prominently when `DEMO_MODE=true`
- [ ] README rewritten with setup instructions and demo script
- [ ] `demo_data/README.md` clearly labels all synthetic data
- [ ] Final CURRENT_PROGRESS.md update

### Acceptance Criteria
1. Upload a photo → photo appears in report preview and PDF
2. Kill the backend mid-conversation → reconnect → session resumes from last state
3. Demo script: 3-minute end-to-end voice demo with synthetic data completes without errors
4. Judges can clone repo, run `docker compose up`, and reach the app in < 5 minutes

---

## Phase Timing Summary

| Phase | Description | Target Hours | Cumulative |
|---|---|---|---|
| Audit (now) | Repository audit and documentation | 2h | 2h |
| 0 | Docker Compose + project scaffold | 6h | 8h |
| 1 | Voice input + transcript | 8h | 16h |
| 2 | Conversation engine + ClaimReady | 8h | 24h |
| 3 | TTS audio output | 4h | 28h |
| 4 | PDF report generation | 4h | 32h |
| 5 | Polish + demo prep | 4h | 36h |

**36 hours total — achievable before hackathon deadline.**

**MVP Cutoff:** If time runs short, Phases 3–5 are deprioritised. A working Phase 0–2 demo is a valid submission.

---

## First Milestone — Phase 0 Acceptance Test

Before writing application code, the following must pass:

```bash
# 1. Build and start all services
docker compose up --build -d

# 2. Health check
curl http://localhost/api/v1/health
# Expected: {"status":"ok","demo_mode":true,"version":"0.1.0"}

# 3. Frontend reachable
curl -s http://localhost/ | grep -q "BhimaVaani"

# 4. MySQL ready
docker compose exec mysql mysqladmin ping -h 127.0.0.1 -u bhima -pbhima

# 5. Redis ready
docker compose exec redis redis-cli ping
# Expected: PONG
```

**STOP after each phase. Update `CURRENT_PROGRESS.md`. Get approval before proceeding.**

---

*Roadmap is subject to revision as implementation reveals new constraints.*
