# BhimaVaani Mitra Redesign — Proposed Architecture for Review

**Date:** 2026-11-29
**Status:** Working architecture for phased implementation; Phase 0 alignment remains open.
**Product:** BhimaVaani Mitra — *One voice interface. Every Indian farmer.*

**Phase A requirement alignment (2026-11-29):** The founder supplied the authoritative Round 2 acceptance directive. Hindi and Telugu are the only selectable farmer-facing languages. English is not a third app locale. Wispr Flow is not a farmer dependency. The deliverable and verification requirements are recorded in the [competition compliance matrix and internal scorecard](../audit/2026-11-29_competition_requirements_and_judge_readiness.md); the internal scorecard is not an official competition rubric.

## Design intent

Build one dependable crop-loss reporting journey around a clear farmer and assistant conversation. Keep the existing React/Vite, FastAPI, MySQL and Docker Compose stack. Preserve useful API behavior and data; make additive changes where the journey needs them. The review outcome should approve the design boundaries and phase order before application code is rewritten.

## 1. Experience architecture

### Visual system

- Use a deep forest green primary, warm white surfaces, muted agricultural green supporting colors, and restrained saffron/earth accents. Set type scale, spacing, focus, contrast, and mobile/desktop breakpoints as shared design tokens.
- Use authentic, verifiable agricultural photographs for the landing hero and the consistent circular assistant avatar. Before use, record the exact source page, photographer/creator, license, attribution obligations, download date and local asset path in a dated asset register. Favor imagery depicting Indian farmers in real agricultural settings and smartphone use. Do not use generated-looking illustrations or decorative stock motifs.
- Build the interface with Lucide icons already available in the frontend dependency set. Remove emoji branding and status glyphs from the product UI.
- Design two deliberate layouts: a spacious desktop landing and conversation workspace that uses side-by-side context where useful, and a small-screen flow with large touch targets and persistent voice controls. Maintain readable contrast over any photographic surface with a tested overlay.
- Show the same assistant portrait beside every assistant turn; use a distinct farmer message treatment. The assistant portrait identifies the product and must not be presented as a real advisor or official.

### Journey states

1. Welcome: product identity, problem/solution, language choice, privacy explanation and one primary start action.
2. Session: select Hindi or Telugu before creating the session; keep the chosen language visible and consistent for the session.
3. Conversation: one relevant question at a time, clear progress, assistant avatar, persistent conversation history and voice/text controls.
4. Review: structured report fields, missing-information checklist, ClaimReady completeness and field correction.
5. Evidence and confirmation: show uploaded evidence, read back the actual collected summary, ask for explicit confirmation, and allow returning to edits.
6. Generated report: show the actual report reference/time, completeness, download, evidence summary, verified next steps and an honest status timeline.

The completion screen must only follow the explicit review/confirmation workflow. A spoken conversational “yes” can acknowledge a readback, but must not silently bypass structured report review and confirmation.

## 2. Central localization architecture

- Add a typed frontend locale registry with complete `hi` and `te` message dictionaries. Choose locale at the app boundary and pass a translator/locale context into components; prohibit inline farmer-facing literals except nonlocalized data values and language names.
- Organize strings by journey surface (navigation, welcome, voice states, validation/errors, conversation labels, report fields/statuses, privacy, next steps). Add a parity check so both dictionaries expose the same keys.
- Define one locale metadata map for Hindi and Telugu containing native display name, BCP-47 recognition locale (`hi-IN`, `te-IN`), speech locale, document language, and font family. The selected locale must drive frontend copy, the backend session, speech recognition, speech playback, labels, and report generation.
- Implement matching backend language modules for prompts, labels, field names and report text. Reject unsupported locales clearly rather than silently switching the farmer's language.
- Use Noto Sans Devanagari and Noto Sans Telugu with explicit font installation/packaging for frontend and PDF rendering. Set document `lang` correctly and test shaping, conjuncts, numerals, line wrapping and print output in both scripts.
- Do not mark either locale fully supported until all strings receive human review and the entire journey passes language-specific tests. Do not silently fall back to English or Telugu/Hindi when the selected locale is unavailable.

## 3. Voice and conversation architecture

### Voice interaction state model

Represent voice input explicitly as `idle → requesting permission → listening → processing → transcript ready → submitting`, with terminal/recoverable branches for permission denied, unsupported browser, recognition failed, empty result, request failed and retry. Keep `speaking` and `playback unavailable` as separate output states.

- Keep the original recognition transcript immutable in the pending turn. Let the farmer edit a separate corrected value. Submit both to the existing turn contract using `text` as the recognized original and `corrected_text` as the edited value; display and process the correction while retaining the source transcript.
- Do not clear the transcript or pending answer on network failure. Keep a retry path and associate every submission with the current session and displayed question. Avoid duplicate submissions with a request state/idempotency strategy.
- Verify local speech voices after `voiceschanged`; select only a voice whose language matches the chosen Hindi or Telugu locale. If no matching voice is available, explain that spoken playback is unavailable and retain the assistant's complete readable response. Never pass an English voice off as an Indic voice.
- Keep manual text entry equally usable. Clearly state when browser recognition is unsupported or network/browser-dependent. Wispr Flow is not part of the farmer application.

### Conversation service

- Retain deterministic validation and the current persisted session/report model. Organize question rules by locale and required data fields.
- Extract only values supported by the farmer's actual text. Treat parsing as a candidate, preserve source turns, and ask for confirmation when a field is uncertain. Never fill a missing value from assumptions.
- Track what is known and what remains missing. Ask the highest-value missing question, one at a time, and do not ask for already captured values unless the farmer requests a correction.
- Implement “what have I told you?” from persisted session turns and report fields, with an explicit readback. Keep the original transcript when corrections change the effective field value.
- Use explicit field correction from report review as the reliable correction route. Conversational corrections should be accepted only when safely tied to a specific field/value; otherwise ask which detail to change.

## 4. Existing backend and report lifecycle

- Keep FastAPI, MySQL, Docker Compose, current session and report endpoints, upload handling, ClaimReady rules, and PDF delivery. No government submission or scheme integration is implied.
- Make status transitions explicit and persisted: `draft`, `ready_for_submission`, `report_generated`. Do not display `submitted`, `acknowledged`, `under_review` or `resolved` unless a real authorized integration/event verifies that state.
- Treat report completeness as document completeness only. Preserve the current invariant that eligibility, approval and damage verification are not asserted by ClaimReady.
- Separate the conversational readback acknowledgement from the report confirmation action. Require the farmer to inspect/correct the structured preview and explicitly confirm before PDF generation.
- Preserve evidence metadata and show the actual upload summary. Do not request Aadhaar or bank account information.
- Mark synthetic demonstration sessions, values and generated reports visibly at each relevant surface and in the PDF.
- Generate a bilingual Hindi/English or Telugu/English PDF (or a fully selected-language report plus a clearly labeled English version) only after content and font review. Show its generated timestamp/reference from actual stored values, not client placeholders.

Before implementation, document any database changes as a migration plan. Avoid destructive schema changes and preserve existing records.

## 5. Assets, fonts, and licensing record

Create a small documented asset inventory for the landing photograph and assistant avatar. Each entry should include source URL, license text/link, creator, attribution, acquisition date, local filename, crop/derivative notes and intended placement. Confirm the license permits the intended use and redistribution. Do not fetch or integrate assets before their source and license have been checked.

Package Noto Sans Telugu and Noto Sans Devanagari intentionally for browser and PDF rendering. Record font package/version/license in the same asset/dependency documentation and test actual generated output in Docker.

## 6. Implementation phases and review gates

### Phase A — Design and contract approval (this review)

Approve the visual direction, complete-journey scope, locale strategy, transcript retention contract and report-status rules. No application code is changed in this phase.

### Phase B — Foundation

Create shared design tokens, responsive app shell, central typed locale registry, Hindi/Telugu parity checks, font packaging plan, asset/license register, and API/data migration plan. Review the translation source text with native reviewers before exposing Hindi.

### Phase C — Voice journey

Implement locale-aware recognition, editable transcript retention, retryable submission, verified TTS voice selection, assistant portrait, accessible state announcements and session history restoration. Validate on supported desktop and mobile browsers with actual Hindi/Telugu devices/voices.

### Phase D — Conversation and report review

Improve deterministic extraction/readback and missing-question selection while preserving user-provided text. Ensure structured review and explicit confirmation cannot be bypassed. Implement truthful statuses and synthetic-demo labeling.

### Phase E — PDF and end-to-end hardening

Add bilingual locale templates/fonts and verified generation timestamps; test end-to-end on Docker and mobile/desktop. Complete translation review, image/license review, API/integration tests and voice fallback tests. Record results and unresolved limitations in dated project documentation.

Each phase updates `CURRENT_PROGRESS.md` and adds dated audit, implementation, test and review records. Historical project documents remain in place.

## 7. Acceptance checks proposed

- Hindi and Telugu can each complete the journey from language selection through a downloadable, correctly shaped report.
- Every farmer-visible label, validation, error, question, status and next step comes from the selected locale dictionary; parity check finds no missing keys.
- User can see, edit, submit, retry and recover a voice transcript without losing the original transcript or corrected answer.
- Voice failure is represented as failure; speech output uses a verified matching voice or a clear readable-only fallback.
- Conversation history and session survive reload; responses and answers remain associated with the correct session and question.
- Report preview, missing fields, ClaimReady disclaimer, evidence, explicit confirmation and generated report state are accurate and reachable on desktop and small screens.
- No unsupported submission, acknowledgement, eligibility, compensation or resolution claim appears.
- Image and font source/license records are complete; translations have documented native-speaker review.
- Frontend build, backend unit/integration tests, browser voice/localization checks, PDF checks and Docker verification pass and are recorded before a completion claim.

## Review decision requested

Please review the findings and architecture before implementation. The next step after approval is Phase B foundation work; image selection and native-speaker translation review should be completed before those assets/translations are presented as verified product content.

See the companion [forensic findings](../audit/2026-11-29_redesign_forensic_findings.md).
