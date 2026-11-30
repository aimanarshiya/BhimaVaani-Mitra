# BhimaVaani Mitra Redesign — Forensic Findings

**Date:** 2026-11-29
**Scope:** Static inspection of the current frontend, FastAPI endpoints, SQLAlchemy models, MySQL schema, Docker files, and existing project documentation.
**Purpose:** Establish the current product baseline before approving implementation work.

## Executive finding

The repository contains a working Phase 2 prototype with a FastAPI/MySQL API, a React/Vite client, deterministic Telugu conversation prompts, evidence upload, ClaimReady completeness checks, report correction/confirmation endpoints, and bilingual Telugu/English PDF generation. It does not yet meet the requested premium, multilingual Hindi/Telugu, voice-first product experience. The redesign should build on these existing contracts and capabilities rather than replacing them with mock frontend data.

## Findings

### 1. Brand and visual experience

- The current landing page is a centered, single-column gradient/card layout, designed mobile-first; it has no agricultural photography or responsive desktop composition. See [WelcomePage.tsx](../../frontend/src/components/WelcomePage.tsx) and [index.css](../../frontend/src/index.css).
- The `bhima` Tailwind palette is blue, not the requested forest/agricultural green. The interface uses crop and microphone emojis as product/conversation marks. See [tailwind.config.js](../../frontend/tailwind.config.js), [App.tsx](../../frontend/src/App.tsx), and [ConversationFlow.tsx](../../frontend/src/components/ConversationFlow.tsx).
- `lucide-react` is already a dependency, but the current farmer journey predominantly uses emoji glyphs rather than a consistent icon system. There is no assistant photograph/avatar or documented photographic asset/license inventory. The only current visual asset is the favicon.
- No photo source or license has been verified for this audit. Any selected image needs a source URL, author/creator, license and attribution requirements recorded in project documentation before use.

### 2. Language support and text integrity

- Telugu is the only implemented language module. [conversation.py](../../backend/app/services/conversation.py) returns `TeluguLanguage` for every language code, including Hindi.
- The database seed marks Telugu and English active, while Hindi is inactive; [languages.py](../../backend/app/routers/languages.py) exposes only active languages. Session creation silently falls back to Telugu for an inactive language. See [01_schema.sql](../../mysql/init/01_schema.sql) and [sessions.py](../../backend/app/routers/sessions.py).
- The frontend imports the Telugu dictionary directly in the welcome and voice components. Stage labels, errors, buttons, and status content also appear as component-level Telugu/English strings. This prevents a language change from updating the full journey consistently. See [te.ts](../../frontend/src/i18n/te.ts), [WelcomePage.tsx](../../frontend/src/components/WelcomePage.tsx), [VoiceWidget.tsx](../../frontend/src/components/VoiceWidget.tsx), and [ConversationFlow.tsx](../../frontend/src/components/ConversationFlow.tsx).
- Browser recognition defaults to `te-IN`; speech playback also defaults to `te-IN` and searches only for a Telugu voice. No Hindi voice selection or verified-voice fallback exists. Browser API presence is treated as availability even if the requested language voice is absent. See [useVoiceInput.ts](../../frontend/src/hooks/useVoiceInput.ts) and [useTTS.ts](../../frontend/src/hooks/useTTS.ts).
- The PDF template is Telugu plus English and declares a fixed Telugu document language. There is no Hindi report translation/font selection path. See [pdf.py](../../backend/app/services/pdf.py) and [report_template.py](../../backend/app/languages/te/report_template.py).
- This audit did not certify the accuracy of existing Telugu translations. Hindi translations do not yet exist for review. Translation review by qualified Hindi and Telugu speakers remains a release requirement.

### 3. Voice interaction and conversation state

- An editable transcript is presented by the voice widget, and the backend model has `raw_text` and `corrected_text` columns. However, the frontend submits the edited text as `text` without passing the original recognition text as `corrected_text`; the original recognized transcript can therefore be lost. See [App.tsx](../../frontend/src/App.tsx), [api.ts](../../frontend/src/api.ts), [conversation.py](../../backend/app/services/conversation.py), and [models.py](../../backend/app/models.py).
- The voice hook has several error states, but calls `stopListening()` and immediately sets the state to `done`, even though recognition may still be finalizing. There is no explicit durable draft/recovery state for an unsubmitted transcript after a request failure. See [useVoiceInput.ts](../../frontend/src/hooks/useVoiceInput.ts) and [VoiceWidget.tsx](../../frontend/src/components/VoiceWidget.tsx).
- Backend conversation is a fixed Telugu-oriented sequence with bounded keyword/regex extraction. Village extraction depends on explicit markers; arbitrary natural descriptions and corrections are not comprehensively handled. Existing report fields are only populated where the database field is null during turn processing, so conversational correction of an already-set value is limited. See [conversation.py](../../backend/app/services/conversation.py) and [extractor.py](../../backend/app/services/extractor.py).
- Turns are persisted to MySQL and can be reloaded by session, which provides a useful base for history. The client does not restore a session after a page refresh. The current turn role model uses `system` and `user`, rather than an explicit assistant role.
- Speech recognition depends on browser support and permissions. Speech synthesis only checks API presence and assigns a Telugu locale; it does not verify that a matching voice is actually available before speaking. Unsupported, denied, failed, and no-matching-voice outcomes need distinct, recoverable UI states.

### 4. Report lifecycle and truthful status

- The current backend supports report reads and field updates, explicit confirmation, ClaimReady checks, evidence retrieval/upload, and confirmed-report PDF downloads. These are real server capabilities and should be retained.
- The conversation state machine also treats a Telugu confirmation word as report confirmation and changes the session to `completed`. The client can transition to the completion screen when the API returns `COMPLETE`; this path can skip the separate report preview and its explicit confirmation action. See [conversation.py](../../backend/app/services/conversation.py), [App.tsx](../../frontend/src/App.tsx), and [reports.py](../../backend/app/routers/reports.py).
- PDF generation occurs on download after confirmation, and persists a PDF path. No submission integration exists in the inspected API. The redesigned status model must therefore distinguish draft, ready for submission and report generated from submitted/acknowledged/reviewed/resolved, which require external verified evidence.
- `is_demo` defaults to true and the UI has a demo banner, but generated content and report screens still need clear synthetic/demo labeling throughout the journey.

### 5. Typography, responsive behavior, and documentation

- CSS references Noto Sans Telugu but the frontend Docker image does not install fonts; browser rendering depends on fonts available on the host. The backend image installs Noto font packages, while the PDF template relies on local font names. Hindi Devanagari font behavior is not configured or tested.
- Existing project records document an earlier prototype plan and implementation. Historical records should remain unchanged; the redesign proposal should be a new dated document. `CURRENT_PROGRESS.md` contains prior phase history and will receive an additive review-phase entry.

## Existing API and data contracts to preserve

- `GET /api/v1/languages/`
- `POST /api/v1/sessions/`, `GET /api/v1/sessions/{id}`, and `GET /api/v1/sessions/{id}/turns`
- `POST /api/v1/sessions/{id}/turns`
- `GET/PATCH /api/v1/sessions/{id}/report` and `POST /api/v1/sessions/{id}/report/confirm`
- `GET /api/v1/sessions/{id}/claimready`
- Evidence upload/list endpoints and confirmed report PDF download
- MySQL persistence for sessions, turns, reports, evidence and ClaimReady checks

An implementation plan should first identify additive API/schema changes needed for locale-complete missing-field labels, transcript preservation, recovery, and accurate status timestamps. No migration or contract change is proposed for implementation in this review phase.

## Verification boundary

This is a static code and documentation inspection. No frontend build, backend test suite, integration test, browser/voice test, PDF rendering test, or Docker build was run for this audit. Photo licensing and translation quality have not been independently verified. See the companion [proposed architecture](../architecture/2026-11-29_redesign_proposed_architecture.md).
