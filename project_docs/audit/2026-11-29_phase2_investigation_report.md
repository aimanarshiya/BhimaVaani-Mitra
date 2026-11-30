# Phase 2 Investigation Report — BhimaVaani
**Date:** 2026-11-29\
**Author:** Antigravity (Phase 2 build agent)\
**Status:** Pre-implementation audit — COMPLETE

---

## 1. Actual Repository State

| Item | Status |
|---|---|
| Git repository | ✅ Initialised, 1 commit, all files untracked (never committed) |
| `.gitignore` | ✅ Comprehensive Python template |
| `README.md` | ⚠️ 2-line placeholder only |
| `CURRENT_PROGRESS.md` | ✅ Accurate — shows Phase 0 pending |
| `docker-compose.yml` | ✅ 4-service stack (mysql, backend, frontend, nginx) |
| `.env.example` | ✅ All required variables documented |
| `backend/Dockerfile` | ✅ Python 3.11-slim, WeasyPrint + Noto fonts |
| `mysql/init/01_schema.sql` | ✅ Full schema: sessions, turns, reports, evidence, claimready, audit |
| `nginx/default.conf` | ✅ Reverse-proxy config (/ → frontend, /api/ → backend) |
| `project_docs/` | ✅ Architecture, decisions, risks, costs, roadmap all documented |
| `backend/app/` | ❌ DOES NOT EXIST — no Python code at all |
| `frontend/` | ❌ DOES NOT EXIST — no React code at all |

**Root cause of the gap:** Phase 0–1 produced documentation and scaffolding only. No application code was ever written.

---

## 2. What Was Promised vs What Exists

### Promised (Phase 0 deliverables from CURRENT_PROGRESS.md)
- docker-compose.yml ✅ Exists
- backend/ FastAPI scaffold ❌ Missing
- frontend/ React + Vite scaffold ❌ Missing
- mysql/init/01_schema.sql ✅ Exists
- .env.example ✅ Exists
- Working `docker compose up` → all services green ❌ Cannot work (no backend/frontend code)

### Assessment
Previous phases produced excellent planning artifacts but **zero working code**. The claim "Phase 0 PENDING APPROVAL" suggests the implementation was blocked awaiting sign-off. As of this audit, it was never executed.

---

## 3. Architecture Review — What Stands, What Changes

### Approved, unchanged:
- FastAPI + MySQL + nginx + React/Vite/Tailwind — ✅ Keep
- No Redis (Decision 012) — ✅ Confirmed correct
- No WebSockets for Phase 2 (Decision 015) — ✅ Confirmed
- npm (not pnpm) — ✅ Confirmed (pnpm not installed)
- docker-compose standalone v5.7.1 — ✅ Confirmed
- ClaimReady = deterministic rules only — ✅ Non-negotiable
- PMFBY = guidance only — ✅ Non-negotiable
- Telugu as sole tested language — ✅ Correct framing

### Identified simplification opportunities:
1. **WeasyPrint in Docker** — Appropriate. Do not attempt WeasyPrint on Windows host.
2. **TTS**: gTTS (no API key) → browser speechSynthesis fallback. No paid TTS required.
3. **STT**: Web Speech API (te-IN) in browser only. No server-side STT in Phase 2.
4. **LLM/AI**: Zero LLM calls in Phase 2. Entity extraction = regex + keyword patterns.

### New risks identified:
- R-NEW-01: `backend/Dockerfile` references `requirements.txt` which does not exist → will fail build
- R-NEW-02: `docker-compose.yml` references `./frontend` with a Dockerfile — no Dockerfile exists yet
- R-NEW-03: MySQL driver `aiomysql` is assumed — must be in `requirements.txt`
- R-NEW-04: WeasyPrint has complex system deps — test inside container before claiming PDF works
- R-NEW-05: `fonts-noto` in Dockerfile may not include Telugu specifically — verify `fonts-noto-extra`

---

## 4. Implementation Plan (Phase 2)

### Priority order (from master instruction):
1. Working application startup (backend + DB)
2. Farmer interface + Telugu language support
3. Actual speech input + editable transcript
4. Structured extraction + conversational follow-up
5. ClaimReady validation
6. Confirmation + bilingual PDF generation
7. Evidence uploads + safe storage
8. Error handling + tests
9. Docker validation

### Scope decisions:
- Build the complete backend first (testable via API)
- Build the complete frontend second (wired to backend)
- Run backend tests before wiring frontend
- Do NOT build admin dashboards, analytics, decorative animations

---

## 5. Files to Create

### Backend (new — `backend/app/`)
```
backend/
├── requirements.txt
├── app/
│   ├── __init__.py
│   ├── main.py                   FastAPI app entrypoint
│   ├── config.py                 Settings (pydantic-settings)
│   ├── database.py               Async SQLAlchemy engine
│   ├── models.py                 SQLAlchemy ORM models
│   ├── schemas.py                Pydantic request/response schemas
│   ├── routers/
│   │   ├── health.py
│   │   ├── sessions.py
│   │   ├── turns.py
│   │   ├── reports.py
│   │   ├── evidence.py
│   │   └── languages.py
│   ├── services/
│   │   ├── conversation.py       State machine
│   │   ├── extractor.py          Entity extraction (regex/keyword)
│   │   ├── claimready.py         Completeness checker
│   │   ├── pdf.py                WeasyPrint PDF generator
│   │   └── tts.py                gTTS / browser fallback
│   └── languages/
│       ├── base.py
│       └── te/
│           ├── prompts.py
│           ├── labels.py
│           └── report_template.py
tests/
├── conftest.py
├── test_health.py
├── test_sessions.py
├── test_turns.py
├── test_claimready.py
├── test_reports.py
├── test_evidence.py
└── test_telugu.py
```

### Frontend (new — `frontend/`)
```
frontend/
├── Dockerfile
├── package.json
├── vite.config.ts
├── tsconfig.json
├── tailwind.config.js
├── index.html
├── public/
│   └── fonts/                    NotoSansTelugu-Regular.ttf
└── src/
    ├── main.tsx
    ├── App.tsx
    ├── api.ts                    API client
    ├── types.ts                  TypeScript interfaces
    ├── i18n/
    │   └── te.ts                 Telugu UI strings
    ├── hooks/
    │   ├── useVoiceInput.ts      Web Speech API wrapper
    │   └── useSession.ts         Session state management
    └── components/
        ├── WelcomePage.tsx
        ├── LanguageSelector.tsx
        ├── VoiceWidget.tsx
        ├── TranscriptPanel.tsx
        ├── ConversationFlow.tsx
        ├── ClaimReadyStatus.tsx
        ├── EvidenceUpload.tsx
        ├── ReportPreview.tsx
        ├── OfficialGuidance.tsx
        └── DemoModeBanner.tsx
```

---

## 6. Known Risks and Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Web Speech API Telugu quality | High | Editable transcript; manual text fallback always visible |
| WeasyPrint Telugu font rendering | High | Noto Sans Telugu in Docker; test in container |
| MySQL connection timing on cold start | Medium | Retry logic + depends_on healthcheck |
| 48-hour hackathon deadline | Critical | Build in priority order; working end-to-end beats polished partial |
| Browser microphone permission | Medium | Explicit UI for permission request; clear error messages |
| Extracting Telugu dates/numbers | Medium | Accept both Devanagari and Arabic numerals in regex |

---

## 7. What Must Not Be Done

- ❌ No Redis (Decision 012)
- ❌ No LLM calls for ClaimReady (Decision 017)
- ❌ No Wispr SDK in farmer app (Decision 011)
- ❌ No claim of PMFBY integration (Decision 016)
- ❌ No hardcoded fake success responses
- ❌ No Aadhaar / bank details collection
- ❌ No universal 72-hour deadline claim

---

*Audit complete. Implementation begins immediately.*
