# Phase 2–3 — Farmer Reporting Workflow and Hindi/Telugu Verification

Date: 2026-11-29
Scope: Phase 2 report journey and Phase 3 Hindi/Telugu localization only. Future language list remains frozen.

## Summary

Implemented and verified the text-first report journey independently in Hindi and Telugu in a browser connected to a disposable SQLite API service. Both journeys created sessions, collected and extracted report information, showed a structured review and ClaimReady completeness, required explicit confirmation, generated a PDF response, and restored the saved completed report after reload. A Hindi run also uploaded a sample evidence file and verified its association with the report through the API.

The normal project deployment was rebuilt for the changed backend/frontend and Nginx upstream, then verified at `http://localhost/`. Homepage returned HTTP 200; FastAPI health returned HTTP 200 with `db_connected: true`; the existing MySQL container remained healthy and its `bhimavaani-mitra_mysql_data` volume was retained. No test journey wrote to the project MySQL database. No `.env` was read, edited, or exposed. No file was staged, committed, or pushed by this work.

This is not a claim of complete localization or deployment readiness for every capability. Browser microphone recognition was not exercised with permission, the available browser voices were English-only, the remote farmer image timed out, and Hindi/Telugu copy still needs review by native-language reviewers. PDF response bytes, HTML language/content, and font subsetting were verified; manual visual inspection of rendered PDF pages was not possible in the integrated browser harness.

## Audit findings and changes

The baseline audit found Telugu fallback for Hindi sessions, incomplete raw/corrected transcript handling, session restoration gaps, required-field skip-through, confirmation bypasses, and report/PDF output that did not consistently follow the session language. The implementation retained React/TypeScript/Vite, FastAPI, SQLAlchemy, MySQL, and Docker Compose. No database schema migration was introduced.

- Added explicit Hindi resources and language-specific backend responses, field labels, ClaimReady messages, guidance, and PDF content.
- Kept the selectable set explicitly limited to `hi` and `te`; the ten roadmap languages remain disabled in the existing separate Coming soon section.
- Added original transcript and edited transcript preservation; deterministic corrections and extracted fields are stored separately. Added Hindi district extraction for an explicitly marked `जिला/ज़िला` value and a test that checks the district and known Uttar Pradesh mapping.
- Prevented a missing required field from being silently skipped and removed a stage-confirm bypass. A report can only be confirmed after a complete ClaimReady result and after the current report version has been previewed. The confirm contract carries the previewed `updated_at`; duplicate confirmation returns the stable existing reference rather than creating another report.
- Applied report corrections including explicit null/clear values. Prevented evidence mutation after confirmation and cleaned up an uploaded file when its DB commit fails.
- Added session restoration from the saved session ID, including language, turns, report, completeness, and evidence. The app does not offer language switching while a session is active, so it cannot silently translate or overwrite session history.
- Localized the farmer workflow and post-report guidance; replaced the remaining hardcoded Telugu/English-only guidance labels with centralized Hindi/Telugu copy and Lucide icons.
- Updated bilingual PDF templates for language-specific headings, completeness, missing fields, evidence, reference labels, and report attribution. User-provided values are HTML escaped.

Contract change: report confirmation now requires `previewed_report_updated_at`. This prevents confirmation against a stale preview after a field edit. No schema migration is required; the value uses the existing report update timestamp.

## Verification results

| Workflow/check | Result | Evidence and boundary |
|---|---|---|
| Backend full test suite | **PASS — 123 passed** | `PYTHONPATH=/tmp/current_backend pytest -q -p no:cacheprovider /tmp/current_backend/tests`, executed inside disposable `bvm-phase23-sqlite-api`. SQLite in-memory test fixtures; no project MySQL writes. |
| Frontend production build | **PASS** | `npm run build` (`tsc && vite build`); Docker frontend image also completed `npm run build` successfully. |
| Backend Docker build | **PASS** | `docker compose build backend` completed with the current backend source. |
| Hindi browser report | **PASS, text journey** | Selected Hindi, `html lang=hi-IN`, answered the seven report prompts, reviewed the current report, and confirmed. Exact result: HTTP 200 confirmation; reference `BVM-829BA8B4`; 100% required completeness. Synthetic sample evidence file `phase23_sample_evidence.png` (68 bytes) associated with report `829ba8b4-5dc0-4747-9431-8bb101e983e1`. |
| Hindi saved session restore | **PASS** | Reload restored the confirmed report, Hindi UI, reference, completeness and evidence list. |
| Hindi PDF API generation | **PASS, content-boundary noted** | HTTP 200, `application/pdf`, 29,980 bytes, signature `%PDF-`. Unit test asserts Hindi `hi-IN`, Hindi labels/copy, bilingual headings, evidence label and report disclaimer in generated HTML. |
| Telugu browser report | **PASS, text journey** | Selected Telugu, `html lang=te-IN`, answered the seven report prompts, reviewed and confirmed. HTTP 200 confirmation; reference `BVM-7C2403B8`; 100% required completeness. |
| Telugu saved session restore | **PASS** | Reload restored the confirmed Telugu report and session. |
| Telugu PDF API generation | **PASS, content-boundary noted** | HTTP 200, `application/pdf`, 37,074 bytes, signature `%PDF-`. Unit test asserts `te-IN`, Telugu labels/copy, bilingual headings, evidence label and report disclaimer in generated HTML. |
| Evidence association | **PASS for successful upload** | Browser uploaded a synthetic 68-byte PNG to the Hindi test session; `GET /sessions/{id}/evidence` returned the file with the matching report ID. Existing suite includes upload failure/error coverage. |
| Confirmation integrity | **PASS in API tests** | Existing and new tests cover incomplete reports, stale preview, corrections, and duplicate confirmation behavior. |
| Normal homepage and API | **PASS** | `http://localhost/` returned HTTP 200. `http://localhost/api/v1/health` returned `status=ok`, `db_connected=true`, `demo_mode=true`, and `tts_provider=browser`. Normal browser DOM shows the explicit two-language selector and no forced initial language (`lang=und`). |
| MySQL preservation | **PASS, read-only check only** | Project MySQL container reported healthy; mount remained `bhimavaani-mitra_mysql_data`. No test report/session/evidence was written to this database. |
| Voice recognition/TTS | **NOT VERIFIED / PARTIAL** | Browser exposed the voice input control, but no microphone permission or actual speech recognition was exercised. Its available voice list was `en-US` only; the app disables Telugu/Hindi playback and shows a readable fallback. No English voice was presented as Hindi/Telugu. |
| PDF visual pages and embedded glyph inspection | **PARTIAL** | PDFs were produced as valid PDF bytes; WeasyPrint/fontTools logs show subsetted fonts during generation. Integrated browser download responses were treated as downloads and its local-file viewer rejected untrusted paths, so visual glyph/layout inspection and font-table audit were not completed. |
| Desktop/mobile browser layout | **PARTIAL** | Normal localhost was rendered and screenshots saved. Browser harness capped requested viewport dimensions (desktop observed 819×614 CSS px; mobile metrics observed 312px inner width, 300px document width/scrollWidth). No overflow was reported by those mobile metrics, but this is not a device/browser matrix. |

## Browser screenshots

- [Normal localhost desktop](./screenshots/2026-11-29_phase23_normal_localhost_desktop.png)
- [Normal localhost mobile](./screenshots/2026-11-29_phase23_normal_localhost_mobile.png)
- [Normal localhost welcome](./screenshots/2026-11-29_phase23_normal_localhost_welcome.png)
- [Hindi confirmed report with uploaded sample evidence](./screenshots/2026-11-29_phase23_hindi_completed_report_with_evidence.png)
- [Hindi confirmed report](./screenshots/2026-11-29_phase23_hindi_completed_report.png)
- [Telugu confirmed report](./screenshots/2026-11-29_phase23_telugu_completed_report.png)

The image host `ccafs.cgiar.org` timed out in the integrated browser (`net::ERR_CONNECTION_TIMED_OUT`). The UI showed its local fallback. This does not meet the requested authentic-photo presentation or establish that the current image source's usage rights are verified.

## Deployment and data safety

The repository stack's project containers were identified as `bhimavaani-backend`, `bhimavaani-frontend`, `bhimavaani-nginx`, and `bhimavaani-mysql`; the separate acceptance stack was not changed. Rebuilt/recreated only the project backend and frontend, then force-recreated only project Nginx to refresh the backend/frontend upstream resolution. The MySQL container was not recreated. Final checks: backend healthy, MySQL healthy, homepage 200, API health 200/DB connected. A separate disposable SQLite service on loopback port 8001 held browser E2E data and the sample image. It was not connected to MySQL.

Rollback: the previous backend/frontend image IDs were not recorded before rebuilding, so an image-tag rollback is not documented. Source rollback can be performed by reviewing this unstaged working-tree diff and restoring the implementation files before rebuilding the same three project services; do not remove or recreate the MySQL service or its volume. Historical reports remain untouched.

## Code-review findings and remaining issues

1. **Native-speaker review required.** The Hindi copy and existing Telugu copy have not been reviewed by independent native speakers. Therefore neither language is being certified as fully localized.
2. **Speech devices require real testing.** No microphone permission test was run. Current integrated browser voice inventory contained only English voices; hi-IN and te-IN speech output is honestly unavailable in that environment.
3. **Image source / licence unresolved.** The remote image timed out and no local image asset exists. Existing attribution notes do not establish verified reuse permission. Do not claim the photographic identity is complete.
4. **PDF rendering review remains open.** Valid PDFs were returned and the generation path subsets fonts, but actual PDF page screenshots and font-table/glyph validation need a reader/tool run outside the integrated browser harness.
5. **No active-session language switch.** User can select language before creating a session; while a report is active/restored, switching language is not offered. This avoids losing or translating stored data but does not implement bilingual view switching.
6. **MySQL workflow persistence not write-tested.** Normal MySQL health was checked read-only. Full journey persistence tests use isolated SQLite because project database contents were to be preserved.
7. **Synthetic evidence.** The successful browser evidence upload used a tiny generated test PNG and validates association plumbing, not a real farmer photograph/document or production image validation.
8. **No automated frontend test script is configured.** The frontend was TypeScript-checked and production-built; browser checks were manual Playwright runs.

## Changed source and test files

Backend:

- `backend/app/languages/hi/language.py` (new)
- `backend/app/languages/hi/report_template.py` (new)
- `backend/app/languages/te/report_template.py`
- `backend/app/models.py`
- `backend/app/routers/evidence.py`
- `backend/app/routers/languages.py`
- `backend/app/routers/reports.py`
- `backend/app/routers/sessions.py`
- `backend/app/schemas.py`
- `backend/app/services/claimready.py`
- `backend/app/services/conversation.py`
- `backend/app/services/extractor.py`
- `backend/app/services/pdf.py`
- `backend/tests/test_phase2_phase3_workflow.py` (new)
- `backend/tests/test_reports.py`
- `backend/tests/test_sessions.py`

Frontend:

- `frontend/index.html`
- `frontend/src/App.tsx`
- `frontend/src/api.ts`
- `frontend/src/components/ClaimReadyStatus.tsx`
- `frontend/src/components/ConversationFlow.tsx`
- `frontend/src/components/EvidenceUpload.tsx`
- `frontend/src/components/OfficialGuidance.tsx`
- `frontend/src/components/ReportPreview.tsx`
- `frontend/src/components/WelcomePage.tsx`
- `frontend/src/hooks/useTTS.ts`
- `frontend/src/i18n/copy.ts` (new)
- `frontend/src/i18n/errors.ts` (new)
- `frontend/src/i18n/languages.ts` (new)
- `frontend/src/i18n/te.ts`
- `frontend/src/index.css`
- `frontend/src/types.ts`

Documentation:

- `CURRENT_PROGRESS.md`
- `project_docs/audit/2026-11-29_phase2_phase3_forensic_audit.md`
- `project_docs/audit/2026-11-29_phase2_phase3_implementation_and_verification.md` (this report)
- `project_docs/decisions/2026-11-29_report_preview_confirmation_contract.md`
- `project_docs/audit/screenshots/2026-11-29_phase23_normal_localhost_desktop.png`
- `project_docs/audit/screenshots/2026-11-29_phase23_normal_localhost_mobile.png`
- `project_docs/audit/screenshots/2026-11-29_phase23_normal_localhost_welcome.png`
- `project_docs/audit/screenshots/2026-11-29_phase23_hindi_completed_report.png`
- `project_docs/audit/screenshots/2026-11-29_phase23_hindi_completed_report_with_evidence.png`
- `project_docs/audit/screenshots/2026-11-29_phase23_telugu_completed_report.png`

No files were staged, committed, or pushed in this phase. Some repository files were already staged before this work began; the index was not changed by this phase.
