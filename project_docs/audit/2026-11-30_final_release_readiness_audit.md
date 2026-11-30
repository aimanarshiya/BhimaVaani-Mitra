# Final Release Readiness Audit — 2026-11-30

**Repository:** `aimanarshiya/BhimaVaani-Mitra`
**Target branch:** `main`
**Configured remote:** `origin` → `https://github.com/aimanarshiya/BhimaVaani-Mitra.git`

## Executive status

**Overall: PARTIALLY VERIFIED.** The current local Docker demo builds, its backend suite passes, and its primary frontend/API routes respond. It is not production-ready for real farmer records: sessions have no user authentication, optional Google services may receive report-related text, actual microphone/audio quality was not tested, and the live database row-count delta described below remains unexplained.

No files were staged. No commit, push, migration, database reset, or volume deletion was performed. The existing MySQL named volume was retained while containers were recreated to apply the updated images and loopback-only host bindings.

| Area | Status | Evidence |
|---|---|---|
| Frontend build and browser rendering | VERIFIED | `tsc` and Vite production build passed; localhost rendered after redeploy |
| Backend automated tests | VERIFIED | 163 passed in a disposable, network-isolated container |
| Hindi/Telugu API workflows | VERIFIED | Isolated SQLite workflows cover extraction, corrections, ClaimReady, confirmation, and PDF |
| Live MySQL connectivity and schema | PARTIALLY VERIFIED | Health is healthy; key migration columns exist; a prior-to-current session/turn count delta needs owner review |
| PDF generation/download | VERIFIED | Hindi and Telugu PDF generation and API download responses tested; bytes start with `%PDF-` |
| Evidence upload/association | VERIFIED | Synthetic file validation, size limit, and report association tests pass |
| Evidence binary download | NOT VERIFIED | No evidence-file download endpoint is implemented; the API lists evidence metadata |
| Voice recognition and TTS | PARTIALLY VERIFIED | Locale configuration and fallback inspected; browser APIs exist, but no Hindi/Telugu native voices were detected and no physical audio was tested |
| Security for public production use | NOT VERIFIED | Demo-only: no login/access control; external provider and deployment caveats remain |
| GitHub publication candidate | PARTIALLY VERIFIED | No high-confidence secret signatures found and local secrets/backups are ignored; extensive pre-existing worktree changes still require owner review |

## Scope inspected

- React/TypeScript application, language strings, API client, progressive conversation form, report review, evidence UI, voice hooks, and PDF success flow.
- FastAPI routers, SQLAlchemy models/schemas, extractor, conversation state machine, ClaimReady, PMFBY-oriented summary, PDF and TTS services, error handling, and upload validation.
- MySQL initialization schema, Migration 002 and its rollback, Compose services, Dockerfiles, and Nginx routing.
- README, environment example, existing audit/progress documentation, tests, current branch/remote, ignore rules, and the complete dirty-worktree status.

ClaimReady remains based on the existing seven required fields: `farmer_name`, `district`, `crop_type`, `incident_type`, `incident_date`, `affected_area_acres`, and `loss_description` or `incident_description`. Other fields remain supplemental/conditional. Completeness is not insurance eligibility, official verification, or claim approval.

## Confirmed findings and fixes

| Finding | Root cause | Fix |
|---|---|---|
| Swagger/OpenAPI path returned 404 through the `/api/` Nginx proxy | FastAPI used its default `/openapi.json` path while the proxy exposes the API under `/api/` | Set the OpenAPI schema path to `/api/openapi.json`; `/api/docs` and `/api/openapi.json` now return 200 |
| Unhandled exceptions and PDF failures could log exception text/tracebacks containing user data | Error logging included exception messages or traceback information | Log only exception class and safe route metadata; focused tests confirm private exception text is absent |
| Health check could report an unhealthy database with HTTP 200 | Failed `SELECT 1` did not set a failure status | Return a degraded health body with HTTP 503 on database failure |
| Host ports were bound to every interface by default | Compose used broad host port publishing | Default HTTP and optional MySQL bindings to `127.0.0.1`; verified published mappings are `127.0.0.1:80` and `127.0.0.1:3307` |
| Oversized evidence was fully read before the size check | Upload handler called an unbounded `UploadFile.read()` | Read at most `max_upload_bytes + 1`; regression test asserts the bounded read and 413 response |
| A district such as `Noida` was treated as a skip answer because `"no"` was matched as a substring | Skip detection searched for skip words anywhere in the response | Match normalized whole words/phrases; regression test verifies the district is accepted |
| Hindi `कल`/`परसों` and month-only dates could become invented exact dates | Relative-date parsing assumed the past; month parsing defaulted missing day/year | Only infer Hindi relative dates with clear past context; require explicit month, day, and year; ambiguous inputs remain missing for follow-up |
| Fresh-session restore generated three expected 404s and called ClaimReady unnecessarily | Frontend fetched report, evidence, and ClaimReady on every restore, even before a farmer turn; ClaimReady persists a check when a report exists | Fetch report/evidence only after a user turn and report exist; defer ClaimReady until the user opens that screen |
| README test instructions ran pytest inside the live backend container | The live service mounts persistent evidence/PDF volumes | Document a disposable `--network none` test container with a read-only source mount |
| A rollback comment could imply all migrated data was preserved | It did not warn that values in newly-added columns are dropped | Clarify that rollback discards migration-added column values; do not execute without review |
| Local SQL dumps were not excluded generically | Only the known backup directory was ignored | Ignore `*.sql` outside `mysql/`, plus local dump/backup/temp/build artifacts; preserve SQL schema and migration sources |
| Provider privacy behavior was not explicit in README | Optional Gemini and gTTS can send prompt/speech text to Google services | Document use of synthetic/demo information only when those providers are enabled |

## Verification actually executed

### Backend

- Full backend pytest suite in a disposable container using `--network none`, a read-only repository mount, and the test fixture's in-memory SQLite database: **163 passed, 0 failed**.
- The suite includes API/session/report, conversational story extraction, Hindi and Telugu workflows, ClaimReady, confirmation, evidence validation, PDF generation, and TTS fallback tests.
- Focused upload/conversation/health tests passed after the related fixes; focused bilingual PDF/API download tests: **7 passed**.
- Live database tests were not run against production data. The test container had no network access and no Compose data volumes.

### Frontend and browser

- `npm run build`: TypeScript check passed; Vite transformed 1,529 modules and built successfully.
- Docker frontend image build also passed after the stale-session restoration fix.
- The browser loaded `http://localhost/`; after redeploy, the restore path produced **0 failed requests and 0 console/page errors**. API calls use the configured `/api/v1` base through Nginx.
- At a narrow 300 CSS-pixel viewport, document/body scroll widths were both 300 pixels (no horizontal overflow). Other browsers and device sizes were not exhaustively tested.
- `frontend/package.json` has no automated test script; frontend validation is the type-check/build plus browser inspection.

### Docker, API, and MySQL

- `docker compose config -q`: passed.
- All four containers are running; MySQL and backend report healthy.
- Nginx and MySQL host mappings are loopback-only.
- HTTP 200 verified for `/`, `/api/v1/health`, `/api/docs`, `/api/openapi.json`, and `/api/v1/languages/`.
- Health reported `status=ok`, `db_connected=true`, version `2.0.0`, demo mode enabled, and TTS provider `browser`.
- Live MySQL `SELECT 1` succeeded. The existing `bhimavaani-mitra_mysql_data` volume remains present. Live schema checks confirmed the comprehensive crop-report columns and evidence category existed; no migration was executed.
- Read-only counts after recreation: sessions 47, conversation turns 479, crop reports 36, evidence files 7, ClaimReady checks 90. A previous captured snapshot recorded sessions 46 and turns 478 (the other listed counts matched). The one-session/one-turn difference is unexplained; the test suite did not use live MySQL, and no release action intentionally inserted a live test record. Do not delete or alter that record without owner review.

### Language, report, PDF, evidence, and voice

- Isolated Hindi and Telugu journeys exercised story input, field extraction, corrections, missing-field follow-ups, required-field completeness, explicit confirmation, reference generation, report retrieval, and PDF API download.
- Generated PDF responses were `application/pdf` and began with `%PDF-`. HTML output preserved Hindi/Telugu Unicode strings and correct document language. Pixel-level PDF page inspection and extracted-text/font-glyph inspection were not performed.
- Evidence tests used synthetic JPEG/PNG/PDF content and exercised magic-byte checks, invalid extension/MIME rejection, path-traversal filename sanitization, size rejection, metadata listing, and association. There is no binary evidence download route.
- Code configures recognition with `hi-IN`/`te-IN`, microphone permission/error handling, editable transcript, and typed fallback. The integrated browser exposed Web Speech Recognition and `speechSynthesis`; it returned no native Hindi/Telugu voice locales.
- Native TTS uses rate `1.30` and pitch `0.78`; audio fallback uses playback rate `1.30` with pitch preservation. Physical microphone permission, actual recognition accuracy, spoken quality, and real gTTS network availability were not tested. No audio was listened to. Do not represent these as physically verified.

## Security and publication review

- `.env` is ignored and not tracked. The local MySQL dump under `project_backups/` is present on disk but ignored and not tracked. High-confidence API/private-key token signature scanning returned no matches in searched files.
- Ignore rules cover `.env*` (except `.env.example`), `node_modules`, Python environments/bytecode, caches, temporary files, local SQL dumps/backups, generated uploads/PDFs/TTS cache, and build outputs; all three SQL files under `mysql/` remain eligible for release.
- Evidence uploads validate file extension, MIME, magic bytes, size, sanitized original name, and resolved storage path. SQL access observed in the inspected application uses SQLAlchemy query expressions; no dynamic SQL construction was found by the targeted source scan.
- Global/health/PDF error logging no longer emits exception messages. The backend image runs as a non-root user.
- Compose/Settings contain documented demo defaults, not user secrets. Do not deploy them as production credentials. Runtime `APP_ENV` is development and `DEMO_MODE` is true.
- There is no login or per-user authorization. Anyone who obtains a session UUID may access that session's report; loopback binding is appropriate for this local demo but is not a substitute for production authentication.
- Optional Gemini and backend gTTS processing may send prompt/speech text to Google services. The live external provider was not called during verification. Do not use real sensitive farmer data.
- CORS origins are configurable. No public-hosted production configuration, TLS, authentication, rate limiting, or penetration test was verified.

## Known limitations and manual verification still required

1. Reconcile the one-session/one-turn count delta against the prior snapshot before asserting exact live-data preservation. Preserve the database and do not reset it.
2. Owner review of all existing dirty/untracked changes is required; this audit did not stage or commit any of them.
3. Perform the physical microphone permission/recognition and speaker playback walkthrough on supported target devices. Verify actual Hindi/Telugu voice quality only after listening.
4. If testing real gTTS or Gemini, use synthetic text and explicitly assess provider privacy/network behavior.
5. Inspect a generated Hindi and Telugu PDF visually on the target system; verify fonts and glyph rendering there.
6. Evidence metadata is listable, but evidence binaries cannot be downloaded through a dedicated endpoint.
7. Treat this as a local hackathon/demo prototype only until authentication, data retention/access controls, provider privacy, and production deployment controls are addressed.
8. The `verify_*.py` scripts are not part of the default pytest collection; they were not run against the live database.

## Candidate files, excluded files, and Git state

This is a review inventory, **not an approved staging list**. The worktree was already extensively dirty when final-preparation began. Current status contains tracked modifications and untracked project documentation/migration/test files from earlier work as well as this audit. Preserve all of it until the owner selects what belongs in the release.

Release-relevant files changed during this final-preparation pass:

- `.env.example`, `.gitignore`, `README.md`, `docker-compose.yml`
- `backend/app/main.py`
- `backend/app/routers/evidence.py`, `backend/app/routers/health.py`
- `backend/app/services/conversation.py`, `backend/app/services/extractor.py`, `backend/app/services/pdf.py`
- `backend/tests/test_conversational_story.py`, `backend/tests/test_evidence.py`, `backend/tests/test_health.py`, `backend/tests/test_phase2_phase3_workflow.py`
- `mysql/migrations/002_comprehensive_crop_report_rollback.sql`
- `CURRENT_PROGRESS.md`, `project_docs/CURRENT_PROGRESS.md`
- This audit and the implementation report

Other modified or untracked worktree files were present before or alongside this final-preparation pass. They include the broader Hindi/Telugu conversation, ClaimReady, report, model/schema, frontend, MySQL initialization, PMFBY, migration, audit, decision, and submission documentation work. Their exact current paths must be reviewed with `git status --short --untracked-files=all`; do not infer that they are all approved for one commit.

Exact observed status inventory at audit completion (all unstaged):

**Tracked modifications**

```text
.env.example
.gitignore
CURRENT_PROGRESS.md
README.md
backend/app/languages/hi/language.py
backend/app/languages/hi/report_template.py
backend/app/languages/te/language.py
backend/app/languages/te/report_template.py
backend/app/main.py
backend/app/models.py
backend/app/routers/evidence.py
backend/app/routers/health.py
backend/app/routers/reports.py
backend/app/schemas.py
backend/app/services/claimready.py
backend/app/services/conversation.py
backend/app/services/extractor.py
backend/app/services/pdf.py
backend/tests/test_claimready.py
backend/tests/test_evidence.py
backend/tests/test_health.py
backend/tests/test_phase2_phase3_workflow.py
backend/tests/test_reports.py
backend/tests/test_tts.py
backend/tests/test_unit.py
docker-compose.yml
frontend/src/App.tsx
frontend/src/api.ts
frontend/src/components/ClaimReadyStatus.tsx
frontend/src/components/EvidenceUpload.tsx
frontend/src/components/OfficialGuidance.tsx
frontend/src/components/PortalHeader.tsx
frontend/src/components/ProgressiveReportForm.tsx
frontend/src/components/ReportPreview.tsx
frontend/src/components/ReportSuccessScreen.tsx
frontend/src/components/WelcomePage.tsx
frontend/src/hooks/useTTS.ts
frontend/src/hooks/useVoiceInput.ts
frontend/src/i18n/copy.ts
frontend/src/i18n/te.ts
frontend/src/index.css
frontend/src/types.ts
mysql/init/01_schema.sql
```

**Untracked project files**

```text
backend/app/services/pmfby.py
backend/tests/test_comprehensive_model.py
backend/tests/test_conversational_story.py
mysql/migrations/002_comprehensive_crop_report.sql
mysql/migrations/002_comprehensive_crop_report_rollback.sql
project_docs/CURRENT_PROGRESS.md
project_docs/audit/2026-11-30_conversational_story_implementation.md
project_docs/audit/2026-11-30_conversational_story_investigation.md
project_docs/audit/2026-11-30_final_judge_readiness_audit.md
project_docs/audit/2026-11-30_final_release_implementation_report.md
project_docs/audit/2026-11-30_final_release_readiness_audit.md
project_docs/audit/2026-11-30_focused_voice_speed_improvement.md
project_docs/audit/2026-11-30_four_ui_changes.md
project_docs/audit/2026-11-30_live_backup_and_migration_gate.md
project_docs/audit/2026-11-30_live_integration_completion.md
project_docs/audit/2026-11-30_localhost_docker_failure_diagnosis.md
project_docs/audit/2026-11-30_localhost_docker_repair_and_verification.md
project_docs/audit/2026-11-30_mature_male_voice_character.md
project_docs/audit/2026-11-30_phase2_data_model_report.md
project_docs/audit/2026-11-30_phase2_database_preflight.md
project_docs/decisions/2026-11-30_comprehensive_data_model_and_migration_plan.md
project_docs/submission/DEMO_SCRIPT.md
project_docs/submission/FINAL_SUBMISSION_CHECKLIST.md
project_docs/submission/LIMITATIONS_AND_TRUST_BOUNDARIES.md
project_docs/submission/MANUAL_TEST_GUIDE.md
project_docs/submission/PROBLEM_SOLUTION.md
project_docs/submission/PROJECT_OVERVIEW.md
project_docs/submission/TECHNICAL_ARCHITECTURE.md
project_docs/submission/TESTING_AND_VERIFICATION.md
```

Intentionally excluded from GitHub candidate:

- Local `.env` and environment-specific secrets.
- `project_backups/bhimavaani-before-migration-002-20261130-161548.sql` and any other local database dumps.
- Private farmer uploads, generated PDFs, TTS cache, local logs, `node_modules`, virtual environments, and build/test caches.

## Publication decision

**PARTIALLY VERIFIED — not yet ready for publication approval.** The app build/tests and local runtime are healthy, but owner review is still required for the broad pre-existing dirty tree and the unexplained live session/turn count delta. The public source appears free of tracked local secrets/backups, but this is a demo-only application and must not be presented as production-safe for sensitive farmer data.

No Git command that stages, commits, or pushes was run. After reviewing and explicitly selecting the release paths, use an explicit `git add <approved paths>` (not `git add -A`), then `git diff --cached --check`, review `git diff --cached`, commit with the required co-author trailer, and push only after separate authorization.

## Final GitHub blocker investigation addendum — 2026-11-30 19:23 IST

This addendum records the follow-up investigation. Earlier entries remain as the historical account of the prior checks; the database-count origin is now narrowed but cannot be attributed to a specific person or browser with certainty.

### Database count discrepancy

Read-only queries against the live MySQL database returned 47 sessions and 479 conversation turns (36 reports, 7 evidence files, 90 ClaimReady checks). The earlier repair snapshot recorded 46 sessions and 478 turns.

The newest session is the one-row delta consistent with those counts:

- Created/updated: `2026-11-30 13:01:15 UTC` (`18:31:15 IST`); language `te`; `is_demo=true`; active at `STAGE_2_NAME`.
- It has exactly one turn, at the same timestamp: role `system`, stage `STAGE_1_GREETING`, and `is_voice=false`.
- It has no report, ClaimReady check, or associated evidence. No farmer-turn text or personal fields were selected or included here; the session identifier is omitted.
- The session-creation route in `backend/app/routers/sessions.py` creates the session at `STAGE_2_NAME` and stores a system greeting turn, matching this record shape.

This is consistent with a newly initialized Telugu demo/browser session or a simple API smoke check that stopped after the greeting. It is not evidence of a completed farmer workflow or farmer-submitted information. The actor and whether a human browser or an automated client initiated it cannot be proven: the prior snapshot has counts only, and the available application logs do not identify the request origin. The visible acceptance stack uses a separate Docker network and has a separate MySQL volume; its logs in this time window contained no matching session/turn access event. Those facts weigh against attributing this row to that stack, but do not establish who created it. No records were changed or deleted.

The exact net delta is accounted for by one session and its greeting turn, while other listed table counts match. Because the earlier evidence is an aggregate snapshot rather than a row-level backup comparison, this does not prove that no other rows changed in offsetting ways.

### Worktree provenance and security

- At this investigation, the worktree has **43 modified tracked files, 29 untracked files, and 0 staged files**. It remains on `main`; the reviewed Git baseline is commit `cda05d5` (`Initial release: BhimaVaani Mitra voice-first crop loss reporting`).
- Earlier phase-2 and conversation audit records already documented a dirty worktree before final release preparation. The implementation report identifies a subset touched during the prior final-preparation pass. Available history does not preserve a reliable per-file original-worktree snapshot, so the complete set must not be characterized as newly created in one pass or assumed to belong in one release.
- A signature scan of the 72 modified/untracked candidate files found no high-confidence credential signatures. The `.env` file and local SQL dump are ignored and untracked. Tracked secret/data-path scanning found only the expected `.env.example` template and `mysql/init/01_schema.sql` source.
- A contact-pattern scan found three occurrences of the same plausible phone-like literal in the untracked `backend/tests/test_comprehensive_model.py` fixture/assertion; its provenance could not be established. All three were replaced with `TEST-CONTACT-REDACTED`. The focused test passed: **7 passed** in a disposable container with `--network none` and a read-only source mount. A repeat contact-pattern scan found no phone-like or email-like values in the candidate files. This is a pattern scan, not a guarantee against every form of personal information.
- `.env`, `/project_backups/`, `backend/uploads/`, `backend/pdfs/`, `backend/tts_cache/`, root `/uploads/`, `/pdfs/`, `/tts_cache/`, `node_modules`, `dist`, and `*.log` are ignored by the current rules. The local `.env` (635 bytes) and database dump (138,683 bytes) are present but not tracked. The backend upload/PDF/TTS cache directories currently contain no files. The application’s persisted MySQL, evidence, PDF, and TTS data lives in Docker named volumes, not Git.
- No blanket rule covers an arbitrary future `local-runtime/` path or every PDF anywhere in the repository. No such path/file is present in the candidate tree; configured app output paths and Docker volumes are excluded. Review any future generated file outside those configured paths rather than relying on a broad ignore rule that could hide useful project documents.

### Explicit final candidate inventory

These are classifications for owner review, not staging approval. Counts below cover all 72 changed/untracked worktree entries exactly once: **A: 36 source/config/migration files; B: 35 documentation/test files; C: 1 file requiring special review**.

#### A. Source-code/configuration files suitable for the candidate

```text
.env.example
.gitignore
docker-compose.yml
backend/app/languages/hi/language.py
backend/app/languages/hi/report_template.py
backend/app/languages/te/language.py
backend/app/languages/te/report_template.py
backend/app/main.py
backend/app/models.py
backend/app/routers/evidence.py
backend/app/routers/health.py
backend/app/routers/reports.py
backend/app/schemas.py
backend/app/services/claimready.py
backend/app/services/conversation.py
backend/app/services/extractor.py
backend/app/services/pdf.py
backend/app/services/pmfby.py
frontend/src/App.tsx
frontend/src/api.ts
frontend/src/components/ClaimReadyStatus.tsx
frontend/src/components/EvidenceUpload.tsx
frontend/src/components/OfficialGuidance.tsx
frontend/src/components/PortalHeader.tsx
frontend/src/components/ProgressiveReportForm.tsx
frontend/src/components/ReportPreview.tsx
frontend/src/components/ReportSuccessScreen.tsx
frontend/src/components/WelcomePage.tsx
frontend/src/hooks/useTTS.ts
frontend/src/hooks/useVoiceInput.ts
frontend/src/i18n/copy.ts
frontend/src/i18n/te.ts
frontend/src/index.css
frontend/src/types.ts
mysql/init/01_schema.sql
mysql/migrations/002_comprehensive_crop_report.sql
```

#### B. Documentation and tests suitable for the candidate

```text
CURRENT_PROGRESS.md
README.md
backend/tests/test_claimready.py
backend/tests/test_evidence.py
backend/tests/test_health.py
backend/tests/test_phase2_phase3_workflow.py
backend/tests/test_reports.py
backend/tests/test_tts.py
backend/tests/test_unit.py
backend/tests/test_comprehensive_model.py
backend/tests/test_conversational_story.py
project_docs/CURRENT_PROGRESS.md
project_docs/audit/2026-11-30_conversational_story_implementation.md
project_docs/audit/2026-11-30_conversational_story_investigation.md
project_docs/audit/2026-11-30_final_judge_readiness_audit.md
project_docs/audit/2026-11-30_final_release_implementation_report.md
project_docs/audit/2026-11-30_final_release_readiness_audit.md
project_docs/audit/2026-11-30_focused_voice_speed_improvement.md
project_docs/audit/2026-11-30_four_ui_changes.md
project_docs/audit/2026-11-30_live_backup_and_migration_gate.md
project_docs/audit/2026-11-30_live_integration_completion.md
project_docs/audit/2026-11-30_localhost_docker_failure_diagnosis.md
project_docs/audit/2026-11-30_localhost_docker_repair_and_verification.md
project_docs/audit/2026-11-30_mature_male_voice_character.md
project_docs/audit/2026-11-30_phase2_data_model_report.md
project_docs/audit/2026-11-30_phase2_database_preflight.md
project_docs/decisions/2026-11-30_comprehensive_data_model_and_migration_plan.md
project_docs/submission/DEMO_SCRIPT.md
project_docs/submission/FINAL_SUBMISSION_CHECKLIST.md
project_docs/submission/LIMITATIONS_AND_TRUST_BOUNDARIES.md
project_docs/submission/MANUAL_TEST_GUIDE.md
project_docs/submission/PROBLEM_SOLUTION.md
project_docs/submission/PROJECT_OVERVIEW.md
project_docs/submission/TECHNICAL_ARCHITECTURE.md
project_docs/submission/TESTING_AND_VERIFICATION.md
```

#### C. Exclude or investigate further

| File/data | Decision and reason |
|---|---|
| `mysql/migrations/002_comprehensive_crop_report_rollback.sql` | Keep out of the selected release set until explicitly reviewed. Running it removes migration-added columns and any values stored in them; it is not needed to apply the forward migration. |
| `.env` | Exclude. Local environment configuration; ignored and not tracked. |
| `project_backups/bhimavaani-before-migration-002-20261130-161548.sql` | Exclude. Local database dump with application data; ignored and not tracked. |
| `backend/uploads/`, `backend/pdfs/`, `backend/tts_cache/` and corresponding Docker named volumes | Exclude. Private uploads, generated reports, TTS cache, and database/runtime data; the checked host directories are empty and persisted data is outside Git in named volumes. |
| `frontend/node_modules/`, `frontend/dist/`, local logs and caches | Exclude. Generated dependencies/build/runtime artifacts; ignored and not part of the 72 candidate entries. |
| Any future files under an arbitrary `local-runtime/` path or generated PDFs outside configured output folders | Investigate before adding. No such candidate files exist; these arbitrary paths are not covered by a blanket ignore rule. |

### Final decision

**Publication is not ready yet.** The count delta is now accounted for by a single greeting-only demo session, but its exact initiator remains unverified. The owner must select the approved files from categories A/B, review the rollback exclusion and broader pre-existing worktree, and retain the local data exclusions. The app also remains a demo without authentication; publication must not imply it is safe for real sensitive farmer data. No staging, commit, push, reset, migration, database write, or volume operation was performed during this investigation.
