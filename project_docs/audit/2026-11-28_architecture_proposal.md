# Architecture Proposal
**Date:** 2026-11-28\
**Project:** BhimaVaani Mitra — Voice-First Crop-Loss Report Preparation Assistant\
**Status:** PROPOSED — Awaiting team approval before implementation

---

## 1. Architecture Philosophy

> **Voice-first means every UX decision starts from the spoken word, not the screen.**

The architecture must:
- Accept Telugu speech as primary input, not an afterthought
- Degrade gracefully when API keys are absent (demo mode with synthetic data)
- Keep session state server-side so a dropped connection does not lose the farmer's report
- Produce a ClaimReady-checked PDF/printout without fabricating any official submission

---

## 2. High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                      FARMER'S DEVICE                            │
│   Browser (Chrome / Android WebView)                            │
│   ┌───────────────────────────────────────────────────────┐     │
│   │  React + Vite SPA                                     │     │
│   │  ┌──────────────┐  ┌────────────────┐  ┌──────────┐  │     │
│   │  │ Voice Widget │  │ Transcript View│  │ Report   │  │     │
│   │  │ (Web Speech  │  │ (editable,     │  │ Preview  │  │     │
│   │  │  API /       │  │  Telugu +      │  │ (PDF)    │  │     │
│   │  │  Whisper.js) │  │  transliterate)│  │          │  │     │
│   │  └──────┬───────┘  └───────┬────────┘  └────┬─────┘  │     │
│   │         │                  │                 │        │     │
│   │         └──────────────────┴─────────────────┘        │     │
│   │                           │ REST / WebSocket           │     │
│   └───────────────────────────┼───────────────────────────┘     │
└───────────────────────────────┼─────────────────────────────────┘
                                │ HTTPS
┌───────────────────────────────▼─────────────────────────────────┐
│                     DOCKER COMPOSE HOST                          │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  NGINX (port 80/443)  — static files + API reverse proxy │   │
│  └────────────────────────────┬─────────────────────────────┘   │
│                               │                                  │
│  ┌────────────────────────────▼─────────────────────────────┐   │
│  │  FastAPI Backend (port 8000)                              │   │
│  │                                                           │   │
│  │  ┌─────────────────┐   ┌──────────────────────────────┐  │   │
│  │  │  STT Module     │   │  Conversation Engine          │  │   │
│  │  │  (Whisper /     │   │  (State machine per session)  │  │   │
│  │  │   Google STT /  │   │  Collects: crop, incident,    │  │   │
│  │  │   Demo mock)    │   │  location, evidence, contact  │  │   │
│  │  └────────┬────────┘   └──────────────┬───────────────┘  │   │
│  │           │                           │                   │   │
│  │  ┌────────▼────────┐   ┌──────────────▼───────────────┐  │   │
│  │  │  TTS Module     │   │  ClaimReady Engine            │  │   │
│  │  │  (gTTS /        │   │  Completeness checker —       │  │   │
│  │  │   Google TTS /  │   │  NOT insurance approval       │  │   │
│  │  │   Demo silent)  │   │  Returns missing fields list  │  │   │
│  │  └─────────────────┘   └──────────────┬───────────────┘  │   │
│  │                                        │                   │   │
│  │  ┌─────────────────────────────────────▼───────────────┐  │   │
│  │  │  Report Generator (WeasyPrint / ReportLab)          │  │   │
│  │  │  Produces farmer-printable PDF — clearly labelled   │  │   │
│  │  │  "DRAFT — NOT AN OFFICIAL CLAIM SUBMISSION"         │  │   │
│  │  └─────────────────────────────────────────────────────┘  │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
│  ┌──────────────────────┐    ┌────────────────────────────┐     │
│  │  MySQL 8.0           │    │  Redis 7                   │     │
│  │  (port 3306 internal)│    │  (port 6379 internal)      │     │
│  │  Stores: sessions,   │    │  Session cache / rate-limit │     │
│  │  reports, users,     │    │  TTS audio cache           │     │
│  │  audit log           │    │                            │     │
│  └──────────────────────┘    └────────────────────────────┘     │
└──────────────────────────────────────────────────────────────────┘
```

---

## 3. Technology Decisions

### 3.1 Frontend

| Decision | Choice | Reason |
|---|---|---|
| Framework | **React 18 + Vite** | Fast dev experience, component model suits voice widget; lighter than Next.js for a hackathon |
| Styling | **Tailwind CSS** | Rapid UI; works well for accessible, mobile-first layouts (farmers often on phones) |
| Voice input (primary) | **Web Speech API (browser-native)** | Zero latency, works in Chrome; falls back to file upload for Whisper if unavailable |
| Voice input (fallback) | **Whisper.js (WASM, in-browser)** | Offline-capable, no API key needed for basic use |
| Audio playback | **HTML5 Audio + React state** | Simple, reliable TTS audio streaming |
| Form corrections | **Editable transcript panel** | Farmers must be able to correct mishears; plain `contenteditable` with field highlights |
| PDF preview | **iframe + blob URL** | Backend generates PDF; frontend shows it inline |
| State management | **Zustand** | Minimal boilerplate; sufficient for this app's complexity |
| Routing | **React Router v6** | Simple 3-view app: Home → Session → Report |

**Why not Streamlit?**\
Streamlit is Python-only, server-rendered, and has poor real-time voice/audio UX. For a voice-first app, React gives full control over microphone, audio playback, and transcript UI.

---

### 3.2 Backend

| Decision | Choice | Reason |
|---|---|---|
| Framework | **FastAPI** | Async-native, WebSocket support, automatic OpenAPI docs, Pydantic validation |
| Python version | **3.11** | Stable, well-supported in Docker |
| Session management | **Server-side (UUID session tokens)** | Preserves data through connection drops |
| WebSocket | **FastAPI WebSocket** | Real-time transcript streaming, TTS audio chunks |
| PDF generation | **WeasyPrint** (primary) / **ReportLab** (fallback) | WeasyPrint renders HTML→PDF beautifully; ReportLab has zero native deps |
| Image handling | **Pillow** | Evidence photo resizing/compression before storage |
| Task queue | **In-process async** (Phase 1) → **Celery + Redis** (Phase 2) | Keep Phase 1 simple; add queue for TTS audio generation in Phase 2 |

---

### 3.3 Database (MySQL)

| Decision | Choice | Reason |
|---|---|---|
| Database | **MySQL 8.0** | Specified in requirements; well-supported Docker image |
| ORM | **SQLAlchemy 2.0 (async)** | Native async driver (`aiomysql`), Pydantic compatible |
| Migrations | **Alembic** | Version-controlled schema changes |
| Connection pooling | **SQLAlchemy async pool** | Efficient connection reuse in FastAPI |

**Schema overview (Phase 1):**
```sql
sessions        — session_id, farmer_id?, start_time, status, raw_transcript
reports         — report_id, session_id, field data (20 columns), completeness_score, pdf_path
conversation    — turn_id, session_id, role (system|user), text_te, text_en, audio_path, timestamp
audit_log       — id, session_id, event_type, payload_json, created_at
```

---

### 3.4 Voice Architecture — Telugu

#### Speech-to-Text (STT)

| Tier | Technology | Key Properties | API Key? |
|---|---|---|---|
| **Primary** | Google Cloud Speech-to-Text v2 | Best-in-class Telugu; streaming; punctuation | ✅ Required |
| **Secondary** | Whisper Large v3 (self-hosted, Faster-Whisper) | Good Telugu; runs locally in Docker | ❌ Not required |
| **Demo/Offline** | Mock STT with synthetic sentences | Deterministic test responses | ❌ Not required |

**Offline-first decision:** The app boots and runs in demo mode if no Google credentials are present. Whisper can be loaded lazily when the user opts in.

#### Text-to-Speech (TTS)

| Tier | Technology | Key Properties | API Key? |
|---|---|---|---|
| **Primary** | Google Cloud TTS (Neural2 / Wavenet, `te-IN`) | Natural Telugu voice | ✅ Required |
| **Secondary** | **gTTS** (Google Translate TTS, unofficial) | Passable Telugu; no API key; rate-limited | ❌ Not required |
| **Demo/Offline** | Browser `window.speechSynthesis` with `lang=te-IN` | Available on Android Chrome | ❌ Not required |

**Key design decision:** TTS audio is generated server-side, cached in Redis, and streamed to the browser as an audio blob. This prevents repeated API calls for the same phrase.

---

### 3.5 Conversational Workflow

The conversation is a **state machine** with 7 stages:

```
START
  │
  ▼
[1] GREETING        → "నమస్కారం! మీ పేరు చెప్పండి." (What is your name?)
  │
  ▼
[2] FARMER_PROFILE  → Name, village, district, phone, Aadhaar (optional)
  │
  ▼
[3] CROP_DETAILS    → Crop type, variety, area (acres/hectares), season, survey number
  │
  ▼
[4] INCIDENT        → Incident type (flood/drought/pest/fire), date, description
  │
  ▼
[5] LOSS_ESTIMATE   → Estimated loss percentage, estimated value, witnesses
  │
  ▼
[6] EVIDENCE        → Photo upload, Patwari name, revenue circle
  │
  ▼
[7] CLAIMREADY_CHECK → Completeness engine runs, asks for missing fields
  │
  ▼
REPORT_GENERATION   → PDF draft, printable summary
```

**Rules for follow-up questions:**
- Ask ONE question per turn
- If the user provides multiple answers, extract and move forward
- Never repeat a question that was already answered
- If a user says "skip" (or Telugu equivalent), mark as optional-missing

---

### 3.6 ClaimReady Engine

The ClaimReady engine is a **rule-based completeness checker** — not an AI model and not an insurance approval system.

```python
REQUIRED_FIELDS = [
    "farmer_name", "village", "district", "phone",
    "crop_type", "area_acres", "season",
    "incident_type", "incident_date", "incident_description",
    "loss_percentage"
]

OPTIONAL_FIELDS = [
    "aadhaar", "survey_number", "crop_variety",
    "estimated_value", "patwari_name", "revenue_circle",
    "evidence_photos", "witnesses"
]

def check_completeness(report: dict) -> ClaimReadyResult:
    missing_required = [f for f in REQUIRED_FIELDS if not report.get(f)]
    missing_optional = [f for f in OPTIONAL_FIELDS if not report.get(f)]
    score = (len(REQUIRED_FIELDS) - len(missing_required)) / len(REQUIRED_FIELDS)
    return ClaimReadyResult(
        is_claimready=score == 1.0,
        score=score,
        missing_required=missing_required,
        missing_optional=missing_optional,
        disclaimer="This check verifies report completeness only. It does not constitute insurance approval."
    )
```

---

### 3.7 Docker Compose Architecture

```yaml
services:
  frontend:   React build served by nginx
  backend:    FastAPI (uvicorn, 4 workers)
  mysql:      MySQL 8.0 with init scripts
  redis:      Redis 7 Alpine
  nginx:      Reverse proxy + SSL termination (dev: HTTP only)

networks:
  internal:   backend ↔ mysql ↔ redis (not exposed)
  external:   nginx ↔ internet

volumes:
  mysql_data
  redis_data
  audio_cache
  evidence_uploads
  pdf_outputs
```

**Zero-API-key startup:**\
All services start with `DEMO_MODE=true` in `.env.example`. The STT/TTS modules detect missing credentials and fall back automatically. The app is fully functional for demonstration with synthetic Telugu data.

---

## 4. Proposed Folder Structure

```
BhimaVaani-Mitra/
├── .gitignore                     (extend existing)
├── README.md                      (rewrite with real content)
├── CURRENT_PROGRESS.md
├── docker-compose.yml
├── docker-compose.dev.yml
├── .env.example                   (never commit .env)
│
├── project_docs/
│   ├── audit/
│   │   └── 2026-11-28_initial_repository_audit.md
│   ├── architecture/
│   │   └── 2026-11-28_architecture_proposal.md
│   ├── risks/
│   │   └── 2026-11-28_technical_risk_assessment.md
│   ├── costs/
│   │   └── 2026-11-28_dependency_cost_assessment.md
│   ├── roadmap/
│   │   └── 2026-11-28_implementation_roadmap.md
│   ├── decisions/
│   │   └── 2026-11-28_engineering_decisions.md
│   └── reports/                   (dated phase reports go here)
│
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.ts
│   ├── index.html
│   └── src/
│       ├── main.tsx
│       ├── App.tsx
│       ├── components/
│       │   ├── VoiceWidget/
│       │   │   ├── VoiceWidget.tsx
│       │   │   ├── MicButton.tsx
│       │   │   └── AudioPlayer.tsx
│       │   ├── Transcript/
│       │   │   ├── TranscriptPanel.tsx
│       │   │   └── EditableField.tsx
│       │   ├── ReportPreview/
│       │   │   ├── ReportPreview.tsx
│       │   │   └── ClaimReadyBadge.tsx
│       │   └── common/
│       │       ├── LanguageSelector.tsx
│       │       └── DemoModeBanner.tsx
│       ├── store/
│       │   └── sessionStore.ts
│       ├── hooks/
│       │   ├── useSpeechRecognition.ts
│       │   └── useWebSocket.ts
│       └── types/
│           └── index.ts
│
├── backend/
│   ├── Dockerfile
│   ├── pyproject.toml
│   ├── alembic.ini
│   ├── alembic/
│   │   └── versions/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py               (reads .env, sets demo mode)
│   │   ├── database.py             (SQLAlchemy async engine)
│   │   ├── models/
│   │   │   ├── session.py
│   │   │   ├── report.py
│   │   │   ├── conversation.py
│   │   │   └── audit_log.py
│   │   ├── schemas/
│   │   │   ├── session.py
│   │   │   └── report.py
│   │   ├── api/
│   │   │   ├── v1/
│   │   │   │   ├── router.py
│   │   │   │   ├── sessions.py
│   │   │   │   ├── reports.py
│   │   │   │   └── health.py
│   │   │   └── ws/
│   │   │       └── conversation.py  (WebSocket endpoint)
│   │   ├── core/
│   │   │   ├── conversation_engine.py
│   │   │   ├── claim_ready.py
│   │   │   ├── report_generator.py
│   │   │   └── state_machine.py
│   │   └── services/
│   │       ├── stt/
│   │       │   ├── base.py
│   │       │   ├── google_stt.py
│   │       │   ├── whisper_stt.py
│   │       │   └── demo_stt.py     (synthetic Telugu responses)
│   │       └── tts/
│   │           ├── base.py
│   │           ├── google_tts.py
│   │           ├── gtts_tts.py
│   │           └── browser_tts.py  (instruction to frontend)
│
├── mysql/
│   └── init/
│       └── 01_schema.sql
│
├── nginx/
│   └── default.conf
│
└── demo_data/
    ├── README.md                   (clearly labels all data as synthetic)
    ├── synthetic_sessions.json
    └── sample_reports.json
```

---

*Architecture is proposed, not approved. Awaiting team sign-off before Phase 1 implementation begins.*
