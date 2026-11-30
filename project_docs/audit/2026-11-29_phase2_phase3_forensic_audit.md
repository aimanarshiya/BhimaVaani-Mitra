# Phase 2–3 forensic workflow and localization audit

Date: 2026-11-29

## Scope

Read the React app, report/conversation components, API client/types, FastAPI routers, SQLAlchemy models, services, MySQL initialization schema, Docker/PDF font setup, and existing tests before implementation.

## Phase 2 workflow findings

### Implemented surfaces (not proof of a complete journey)

- Session create/get and turn history API routes exist; `sessions` and `conversation_turns` persist state.
- Report GET/PATCH and one-report-per-session uniqueness exist. Evidence uploads are stored and linked to `crop_reports` with a foreign key. ClaimReady is a deterministic completeness score with approval/eligibility/damage flags hard-coded false.
- PDF endpoint requires a confirmed report and invokes WeasyPrint; Docker installs Noto fonts. The template currently contains only Telugu and English.
- Frontend has text conversation, report editing, evidence, ClaimReady and PDF components. Existing backend tests cover some endpoints and extraction.

### Partial or incorrect behavior

- `App.tsx` sets stages and screens optimistically and does not persist/restore session IDs. Its report/evidence/check loaders swallow errors. VoiceWidget and TTS hooks are not connected to the active ConversationFlow.
- The opening greeting asks for a name while the session starts in `STAGE_1_GREETING`; the first farmer answer is ignored and the name is asked again at stage 2.
- The service advances stages even when required answers cannot be extracted. It can save a village in the free-text location field, but not retain it in the structured village field in every phrasing. It only protects nonempty fields from replacement in turn extraction; correction is otherwise the report PATCH route.
- Original text is preserved only for voice turns. Pydantic strips submitted text, and the UI does not send separate original and corrected transcript values.
- `STAGE_9_CONFIRM` can confirm and complete from a text response without preview/ClaimReady; the report-confirm endpoint also confirms any existing report without recomputing or requiring complete status. Repeated calls reuse the unique report, but overwrite confirmation time.
- Frontend can navigate to confirmation without an explicit completeness guard, does not refresh ClaimReady after edits, and does not expose saved-session restoration. The completion screen presents a report ID as reference but lacks a persistent restoration affordance.
- ClaimReady semantics are mostly safe, but labels and disclaimer are Telugu-only and some score copy is English.

## Phase 3 language findings

- Backend `ConversationService._get_language()` returns Telugu for all non-`te` codes. `create_session` silently falls back to Telugu for inactive/unsupported DB languages. MySQL initialization marks Hindi inactive and English active.
- Conversation/extraction dictionaries and ClaimReady labels are Telugu/English. Extractor recognizes Telugu/English only; Hindi inputs can be stored as raw answers but are not localized or reliably parsed.
- Frontend welcome copy has Hindi/Telugu selection, but conversation labels are partly Hindi/Telugu and errors/navigation/report/evidence/ClaimReady/guidance are Telugu-only. Welcome planned-language section and placeholder are bilingual Hindi/Telugu regardless of selection.
- Speech hooks hard-code `te-IN`; TTS selects a Telugu voice if found but otherwise uses a default voice while marking synthesis available. Speech UI is not connected to App, so runtime voice availability has not been verified.
- PDF generation labels/content are Telugu-English and the HTML language is `te`. Noto fonts are installed in the image but explicit font embedding and Hindi glyph output are not verified.
- Schema already contains `hi` in `languages` (inactive) and UTF-8 `utf8mb4` fields. No schema migration is required to use the existing row; runtime allowlisting can enforce only `hi`/`te` without resetting data.

## Baseline checks

- Frontend `npm run build`: passed (TypeScript and Vite; 1,522 modules transformed).
- `docker compose -p bhimavaani-mitra exec -T backend pytest -q`: **87 passed, 24 failed**. The failures all surfaced SQLite `conversation_turns.id` autoincrement `NOT NULL` errors. The normal running backend image predates the current workspace model compatibility fix; the Phase 1 running backend was not rebuilt for this baseline. New tests will be run against a fresh disposable container from current source, not by changing or restarting the live backend/database.

## Planned implementation boundary

- Keep React/TypeScript/Vite, FastAPI, SQLAlchemy/MySQL and existing API routes where viable.
- Enforce only `hi`/`te` on backend session creation without silent fallback.
- Preserve original/corrected text separately, make stage/required information behavior honest, gate report confirmation on a current complete ClaimReady check, keep confirmation idempotent, and add browser session restoration using existing persisted session endpoints.
- Add complete Hindi backend prompts/extraction labels, language-aware ClaimReady/report/PDF, and selected-language speech locales with an honest no-voice fallback. Historical turn text remains in its original stored language and is not silently translated.
- Verify against fresh-source isolated tests and the normal browser deployment; do not modify `.env`, reset MySQL data, stage, commit or push.
- Translation copy is implementation text and still requires review by native Hindi and Telugu speakers; tests cannot certify linguistic quality.
