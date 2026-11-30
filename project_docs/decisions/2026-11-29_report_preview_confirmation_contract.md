# Decision — Version-bound report confirmation and session language

Date: 2026-11-29

## Decision

Confirmation is bound to the exact report version shown in the farmer's review. The frontend sends that report's existing `updated_at` value as `previewed_report_updated_at`. FastAPI rejects confirmation if the report changed since preview, if the latest completeness check is incomplete/stale, or if the farmer has not explicitly confirmed. Repeated confirmation for an already confirmed report returns its existing reference.

The contract change avoids confirming stale or incomplete data without adding a database column or migration. The complete backend test suite covers valid confirmation, incomplete reports, stale previews, edits and duplicate confirmation.

## Language behavior

Hindi (`hi`) and Telugu (`te`) remain the only selectable session languages. The user selects a language before creating a session. The UI does not allow switching the language of an active or restored session; this avoids changing historical turn meaning, losing transcripts, or implying translation that the app does not perform. Reload restores the original session language, turns, report, evidence list and completion state from saved session data.

## ClaimReady semantics

ClaimReady describes required-report completeness only. It does not imply insurance eligibility, verified loss, official submission, acknowledgement or compensation. Those states remain false/unclaimed absent an implemented and verified external process.

## Follow-up

Revisit active-session language switching only after a product decision defines whether old messages retain their original language or are translated, and after persistence tests prove original and corrected transcripts, structured corrections, evidence and confirmation remain unchanged.
