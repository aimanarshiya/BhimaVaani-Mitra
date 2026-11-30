# Refined Architecture Proposal — BhimaVaani (India-Wide)
**Date:** 2026-11-29\
**Supersedes:** `project_docs/audit/2026-11-28_architecture_proposal.md` (preserved, not deleted)\
**Status:** APPROVED FOR PHASE 2 IMPLEMENTATION

---

## 1. Product Identity Refinements

BhimaVaani is **India-wide** and **multilingual by design**.\
Telugu is the **first** fully implemented and tested language.\
The tagline is: *"One voice interface. Every Indian farmer."*

Wispr Flow is used exclusively as a **developer productivity tool**. It is not embedded in or required by the farmer application.

---

## 2. Language Architecture

```
backend/app/languages/
├── te/                    Telugu (Phase 2 — first full implementation)
│   ├── prompts.py         Conversation prompts in Telugu
│   ├── labels.py          UI label translations
│   └── report_template.py Report field labels in Telugu
├── hi/                    Hindi (architecture ready, not implemented)
├── ta/                    Tamil (architecture ready, not implemented)
└── base.py                Abstract language interface
```

Language is stored in `sessions.language_code` (ISO 639-1: `te`, `hi`, `ta`, etc.).

**Rule:** No language is advertised as supported until its complete workflow is tested.

---

## 3. MVP Architecture (Phase 2)

```
FARMER (Chrome / Android)
      │  Web Speech API te-IN  │  HTTPS
      ▼
  React 18 + Vite SPA  (Tailwind CSS + shadcn/ui + Lucide icons)
  ┌─────────────────────────────────────────────────────────┐
  │  WelcomeScreen    │  LanguageSelector                   │
  │  VoiceWidget      │  TranscriptPanel (editable)         │
  │  ConversationFlow │  ClaimReadyStatus                   │
  │  ReportPreview    │  EvidenceUpload                     │
  │  DemoModeBanner   │  OfficialGuidancePanel              │
  └─────────────────────────────────────────────────────────┘
      │  REST API (JSON)
      ▼
  nginx:80 (reverse proxy: / → frontend:5173 dev, /api/ → backend:8000)
      │
      ▼
  FastAPI (Python 3.13, uvicorn)
  ┌────────────────────────────────────────────────────────────┐
  │  GET  /api/v1/health                                       │
  │  POST /api/v1/sessions/                                    │
  │  GET  /api/v1/sessions/{id}                                │
  │  POST /api/v1/sessions/{id}/turns                          │
  │  GET  /api/v1/sessions/{id}/report                         │
  │  POST /api/v1/sessions/{id}/evidence                       │
  │  GET  /api/v1/sessions/{id}/claimready                     │
  │  GET  /api/v1/sessions/{id}/pdf                            │
  │  GET  /api/v1/languages/                                   │
  ├────────────────────────────────────────────────────────────┤
  │  Conversation State Machine (7 stages)                     │
  │  ClaimReady Engine (deterministic rules)                   │
  │  Entity Extractor (regex + keyword, no LLM in Phase 2)     │
  │  Report Generator (WeasyPrint, Noto Sans Telugu)           │
  │  STT Abstraction (Web Speech → gTTS mock → Demo)          │
  │  TTS Abstraction (gTTS → browser speechSynthesis → Demo)  │
  │  Language Resource Loader                                  │
  └────────────────────────────────────────────────────────────┘
      │
      ▼
  MySQL 8.0 (Docker internal port 3306)
  ┌──────────────────────────────────────┐
  │  sessions       │  conversation_turns │
  │  crop_reports   │  evidence_files     │
  │  claimready_checks                   │
  └──────────────────────────────────────┘
```

**Removed from MVP:** Redis (Decision 012). Will re-add if TTS latency justifies it.\
**Deferred:** WebSockets (Decision 015). REST polling is sufficient for Phase 2–3.

---

## 4. Docker Compose Stack (MVP — 4 services)

```yaml
services:
  mysql:    MySQL 8.0 — internal port 3306
  backend:  FastAPI — internal port 8000
  frontend: React (nginx-served build) OR Vite dev server
  nginx:    Reverse proxy — public port 80
```

Command: `docker-compose up --build` (uses `docker-compose.exe` v5.7.1)

**Zero-API-key startup:** All containers start with `DEMO_MODE=true`.\
No Google credentials, no paid services required.

---

## 5. Conversation State Machine

```
STAGE_1_GREETING
    "నమస్కారం! నేను భీమవాణి. మీ పేరు చెప్పండి."
  ↓
STAGE_2_LOCATION
    "మీ గ్రామం మరియు జిల్లా పేరు చెప్పండి."
  ↓
STAGE_3_CROP
    "మీకు ఏ పంట నష్టం జరిగింది?"
  ↓
STAGE_4_INCIDENT
    "ఏమి జరిగింది? (వరదలు, కరువు, తెగులు, గాలివాన...)"
  ↓
STAGE_5_DATE
    "నష్టం ఎప్పుడు జరిగింది?"
  ↓
STAGE_6_AREA
    "మొత్తం ఎంత పంట నష్టం జరిగింది? (ఎకరాలు లేదా శాతం)"
  ↓
STAGE_7_EVIDENCE
    "మీ దగ్గర ఏదైనా ఫోటో లేదా పత్రం ఉందా?"
  ↓
CLAIMREADY_CHECK → REPORT_GENERATION
```

Rules:
- One question per turn
- Multi-answer turns advance multiple stages
- "skip" / "తర్వాత" marks field as explicitly_skipped (not null)
- Already-answered fields are never re-asked

---

## 6. ClaimReady Engine — Field Rules

```python
REQUIRED_FIELDS = [
    "farmer_name", "state", "district",
    "crop_type", "incident_type", "incident_date",
]
RECOMMENDED_FIELDS = [
    "village", "crop_variety", "sowing_date",
    "affected_area", "loss_percentage", "loss_description"
]
OPTIONAL_FIELDS = [
    "farm_location_text", "insurance_policy_number",
    "patwari_name", "revenue_circle", "witnesses",
    "evidence_photos", "additional_notes"
]
```

ClaimReady score = (required_present / total_required) × 100\
Report is "ClaimReady" only when score = 100% (all required fields present).\
Never implies insurance eligibility, approval, or compensation.

---

## 7. Demonstration Scenarios

**Scenario A — Successful:** Farmer speaks → transcript → 7-stage conversation → evidence → ClaimReady 100% → bilingual PDF.

**Scenario B — Incomplete:** Missing required fields → ClaimReady shows specific gaps → prompts for missing info.

**Scenario C — Time-sensitive:** System notes the incident date, explains that reporting windows depend on the applicable scheme and state, advises prompt verification. Does not apply any universal 72-hour rule.

---

## 8. Multilingual Expansion Plan

| Language | Status | Target Phase |
|---|---|---|
| Telugu (`te`) | ✅ Full implementation | Phase 2 |
| Hindi (`hi`) | 🏗️ Architecture ready | Phase 6+ |
| Tamil (`ta`) | 🏗️ Architecture ready | Future |
| Kannada (`kn`) | 🏗️ Architecture ready | Future |
| All others | Architecture ready | Future |

A language is only listed as "supported" after end-to-end testing.

---

*This document supersedes the Phase 1 architecture proposal. The Phase 1 document is preserved at `project_docs/audit/2026-11-28_architecture_proposal.md`.*
