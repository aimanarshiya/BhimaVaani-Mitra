# Phase B Startup and Backend Verification

**Date:** 2026-11-29
**Scope:** Remove the `.env` prerequisite for local demo Compose startup and execute fresh build/start/API/backend checks without altering the existing MySQL volume.
**Status:** Startup and backend test slice verified; the full farmer workflow is not yet acceptance-ready.

## Changes made

- `docker-compose.yml`: added development/demo defaults for database connection and backend settings; removed the mandatory backend `.env` file reference. The MySQL service, initialization SQL, persistent volume names, and production schema were preserved. Defaults are for local demonstrations and are not production credentials.
- `backend/app/models.py`: made autoincrement identifier columns use `INTEGER` only on SQLite tests while retaining `BIGINT` for MySQL.
- `backend/app/services/extractor.py`: exposed the existing deterministic location extraction method under the public name called by the conversation service.

The actual `.env` file was not opened or modified.

## Verification performed

| Check | Result |
|---|---|
| `docker compose config --quiet` with explicit empty env file | Passed, exit 0 |
| Isolated `docker compose up -d --build` | Passed; MySQL healthy, backend healthy, frontend and nginx started |
| Frontend production build (`npm run build`) | Passed (`tsc` and Vite build) |
| Front page over HTTP | HTTP 200; page title includes BhimaVaani |
| `/api/v1/health` through nginx | HTTP 200; `db_connected: true`, `demo_mode: true`, `tts_provider: browser` |
| Backend test suite in the isolated stack | **111 passed** |
| Integrated-browser inspection of landing screen | Served successfully; Telugu welcome content visible; language selector still exposes English and its Telugu language name is corrupted |

The acceptance stack used an explicitly empty temporary env file, a separate Compose project, ports 8088/3308, and `bhima-acceptance_*` named volumes. The already-running project stack and its MySQL volume were not recreated, stopped, or deleted. The isolated acceptance stack remains running for continuation.

The first test run reported 24 failures. Inspection identified SQLite's `BIGINT` autoincrement incompatibility. After that fix, a rerun reported 6 failures because the service called a missing `extract_location()` method. After adding the delegating public method, the complete suite passed: 111 passed in 6.65 seconds.

## Remaining mandatory blockers

- Hindi is not implemented end to end; the farmer-facing language selection still includes English.
- Localization, language-matched recognition and playback, verified Indic voices, and transcript provenance need implementation and testing.
- Session recovery, structured-review-before-confirmation enforcement, report-language parity, and the complete farmer journey remain unverified.
- Actual voice input, microphone permission/error recovery, generated Hindi/Telugu PDF glyph rendering, mobile layout, evidence security, and authenticated/real report revisit remain unverified.
- Public repository readiness, a real-voice YouTube demo (three minutes maximum), and the text-rich pitch deck are not prepared or verified.

No commit or push was performed. These checks do not establish that the full product acceptance journey works.
