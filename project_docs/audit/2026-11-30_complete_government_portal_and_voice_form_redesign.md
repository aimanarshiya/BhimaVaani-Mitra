# BhimaVaani Mitra — Complete Government-Service Portal Redesign, Progressive Voice Form, TTS Reliability & Report Data Integrity

**Date:** 2026-11-30
**Scope:** Phases A–G (Portal UI Redesign, Google Forms-Style Progressive Voice Form, Complete Field Mapping, Hybrid TTS Rate/Overlap Repair, Localization, Performance & Regression Testing)
**Historical Reports Preserved:** All prior reports under `project_docs/audit/` remain untouched.

---

## 1. Initial State and Baseline Findings
- **UI Baseline:** Welcome page contained a large 10-language "Coming soon" grid cluttering the interface and a remote external photo URL (`ccafs.cgiar.org`) that timed out in restricted networks. The reporting screen used a traditional chat-bubble thread (`ConversationFlow.tsx`).
- **Field Mapping Baseline:** `ReportPreview.tsx` displayed 18 fields including `state`, `crop_variety`, `insurance_company`, and `insurance_policy_number`, even though the conversation only explicitly asked 7 questions (`name`, `location`, `crop`, `incident`, `date`, `area`, `evidence`). Empty optional/uninsured fields were highlighted in red as "Not Provided".
- **TTS Baseline:** `useTTS.ts` used `utterance.rate = 0.95` and set `status = 'speaking'` prematurely before `utterance.onstart` fired.

## 2. Existing Architecture & Preserved Functionality
Preserved intact without breaking API contracts or MySQL schemas:
- FastAPI + SQLAlchemy Async + MySQL 8.0 persistence (`Session`, `ConversationTurn`, `CropReport`, `EvidenceFile`, `ClaimReadyCheck`).
- Hybrid TTS: Native Chrome `Google हिन्दी (hi-IN)` for Hindi + backend `gTTS` (`POST /api/v1/tts/synthesize`) for Telugu (`te-IN`) and Hindi fallback.
- Web Speech API microphone input (`useVoiceInput.ts`), Gemini contextual follow-ups (`gemini.py`), deterministic fallback, ClaimReady engine, WeasyPrint bilingual PDF generation, explicit confirmation gates, and session restoration.

## 3. UI Issues Discovered & Final Design Decisions
- **Header (`PortalHeader.tsx`):** Unified compact government-service header with BhimaVaani Mitra logo, `"Voice-based Crop Loss Reporting"` subtitle, Hindi/Telugu selector, and small non-interactive `"More languages coming soon"` notice in top-right.
- **Homepage (`WelcomePage.tsx`):** Clean white/warm-white (`#f7f8fa`) background, deep navy (`#1b365d`) headings, restrained agricultural green (`#1f6e43`) primary CTA (`"Start Reporting"`), 5-step **How It Works**, and **Trust and Transparency** notice. Removed all coming-soon language cards, glassmorphism, gradients, and emoji icons.
- **Progressive Form (`ProgressiveReportForm.tsx`):** Replaced chatbot thread with numbered Google Forms-style cards in 3 localized states:
  - **Waiting (`प्रतीक्षारत` / `వేచి ఉంది`)**: Collapsed, neutral border, inputs hidden.
  - **Current Question (`वर्तमान सवाल` / `ప్రస్తుత ప్రశ్న`)**: Expanded, `#1b365d` navy border, voice replay/stop controls, speaking/listening/loading indicators, mic button (disabled during playback), manual text input, and date quick-picker for `incident_date`.
  - **Filled (`भरा हुआ` / `పూర్తయింది`)**: Compact card with `#1f6e43` green left border, green checkmark, captured answer summary, and inline **Edit** button saving via `PATCH /api/v1/sessions/{id}/report`.

## 4. Complete Report Field Inventory & Classifications

| Display Field | Canonical Backend Key | Asked / Derived | Classification | Condition | Report & PDF Destination |
|---|---|---|---|---|---|
| Farmer Name | `farmer_name` | Q1 (`STAGE_2_NAME`) | Required | Always | Farmer Details + ClaimReady |
| District | `district` | Q2 (`STAGE_3_LOCATION`) | Required | Always | Farmer Details + ClaimReady |
| Village | `village` | Q2 (`STAGE_3_LOCATION`) | Recommended | Always | Farmer Details |
| State | `state` | Auto-derived or Q3 (`PATCH`) | Recommended | Asked if not derived | Farmer Details |
| Crop Type | `crop_type` | Q4 (`STAGE_4_CROP`) | Required | Always | Crop Details + ClaimReady |
| Crop Variety | `crop_variety` | Q5 (`PATCH`) | Optional | Skippable | Crop Details |
| Incident Type | `incident_type` | Q6 (`STAGE_5_INCIDENT`) | Required | Always | Crop Details + ClaimReady |
| Incident Date | `incident_date` | Q7 (`STAGE_6_DATE`) | Required | Always | Crop Details + ClaimReady |
| Affected Area | `affected_area_acres` | Q8 (`STAGE_7_AREA`) | Recommended | Always | Crop Details |
| Loss Percentage | `loss_percentage` | Q8 (`STAGE_7_AREA`) | Recommended | Always | Crop Details |
| Crop Insurance? | *(branching control)* | Q9 (`boolean_insurance`) | Conditional | Determines Q10 | Controls `insurance_*` |
| Insurance Company | `insurance_company` | Q10 (`PATCH`) | Conditional | Only if insured; else `Not Applicable` | Farmer Details + PDF |
| Policy Number | `insurance_policy_number` | Q10 (`PATCH`) | Conditional | Only if insured; else `Not Applicable` | Farmer Details + PDF |
| Proof Name / Evidence | `evidence_files[].original_name` | Upload (`POST /evidence`) | Evidence-dependent | Derived from uploaded files | ReportPreview + PDF |
| Additional Notes | `additional_notes` | Q11 (`STAGE_8_EVIDENCE`) | Optional | Skippable | Crop Details |
| Incident/Loss Desc | `incident_description`, `loss_description` | Derived from Q6/Q8 | Derived | Automatic | Crop Details |
| Patwari / Circle / Witnesses | `patwari_name`, `revenue_circle`, `witnesses` | Editable in `ReportPreview` | Optional | Not mandatory | Farmer Details (neutral if empty) |

## 5. Final Ordered Question Sequence (`frontend/src/config/questionSequence.ts`)
1. `q_farmer_name` (`farmer_name`)
2. `q_location` (`district`, `village`)
3. `q_state` (`state`)
4. `q_crop_type` (`crop_type`)
5. `q_crop_variety` (`crop_variety` — optional/skippable)
6. `q_incident_type` (`incident_type`)
7. `q_incident_date` (`incident_date`)
8. `q_affected_area` (`affected_area_acres`, `loss_percentage`)
9. `q_has_insurance` (Yes/No conditional branch)
10. `q_insurance_details` (`insurance_company`, `insurance_policy_number` — shown only if Yes)
11. `q_evidence_intent` (`additional_notes` — leads to Evidence Upload)

## 6. TTS & Voice Reliability Changes (`useTTS.ts`)
- Applied `utterance.rate = 1.05` and `utterance.pitch = 1.0` for native `SpeechSynthesisUtterance`.
- Moved `setStatus('speaking')` strictly inside `utterance.onstart` so speech is never marked started prematurely.
- Preserved hybrid Telugu backend `gTTS` fallback (`POST /api/v1/tts/synthesize`) and Blob URL memory cache.
- Cleaned up `HTMLAudioElement` event handlers (`onplay`, `onended`, `onerror`) in `cancel()` to prevent stale callbacks or overlapping playback.
- Mic button disabled while `tts.isSpeaking || tts.isLoading`.

## 7. Performance Findings & Improvements
- **Eliminated network-blocking external image in `index.css`:** Removed `url('https://ccafs.cgiar.org/...')` which previously stalled initial rendering until TCP timeout.
- **Reduced unnecessary re-renders:** Replaced unmemoized chat message stream with memoized `visibleSteps`, `activeStep`, and `activeStepId` (`useMemo`) in `ProgressiveReportForm.tsx`, plus stable callback refs (`speakRef`, `stopListeningRef`).
- **Removed heavy bounce/ring animations** in favor of crisp static public-service borders and transitions.

## 8. Exact Files Changed
- **Created:**
  - `frontend/src/components/PortalHeader.tsx`
  - `frontend/src/config/questionSequence.ts`
  - `frontend/src/components/ProgressiveReportForm.tsx`
  - `backend/tests/verify_scenarios_ae.py`
  - `project_docs/audit/2026-11-30_complete_government_portal_and_voice_form_redesign.md`
- **Modified:**
  - `frontend/src/index.css`
  - `frontend/src/components/WelcomePage.tsx`
  - `frontend/src/components/ReportPreview.tsx`
  - `frontend/src/hooks/useTTS.ts`
  - `frontend/src/App.tsx`
  - `backend/app/services/pdf.py`
  - `CURRENT_PROGRESS.md`

## 9. Build and Automated Test Results
- **Frontend Production Build:** `npm --prefix frontend run build` (`tsc && vite build`) → **PASS** (0 errors, built in 14.97s; deployed to `bhimavaani-frontend`).
- **Backend Full Test Suite:** `docker exec bhimavaani-backend pytest` → **136 passed in 10.71s**.
- **Scenarios A–E Regression Suite (`verify_scenarios_ae.py`):**
  - Scenario A (Insured Farmer, Hindi + Evidence + Confirm + PDF): **PASS** (`BVM-CAA7F25E`, 32,384 bytes PDF).
  - Scenario B (Uninsured Farmer, Telugu + `Not Applicable` + PDF): **PASS** (`BVM-129B6080`, 37,569 bytes PDF).
  - Scenario C (No Evidence Uploaded): **PASS** (0 files, no fabricated proof name).
  - Scenario D (Incomplete Report Blocked): **PASS** (HTTP 409).
  - Scenario E (Answer Correction via `PATCH /report`): **PASS** (unrelated fields preserved).

## 10. Known Issues & Unverified Behavior
- **Interactive Chrome DevTools / Screenshot Capture:** `chrome_devtools` MCP server is not loaded in this environment, so automated desktop/mobile screenshots and live browser DOM/audio checks could not be executed by the agent and require manual inspection at `http://localhost/`.

## 11. PhonePe-Style Report Completion Success Screen (`ReportSuccessScreen.tsx`)
- Replaced the cluttered multi-card completion screen in `App.tsx` (attached files, ClaimReady score, OfficialGuidance, repeated reference numbers) with a dedicated, minimal, PhonePe-style success screen (`frontend/src/components/ReportSuccessScreen.tsx`).
- **Pre-Transition PDF Verification:** `handleConfirmReport` in `App.tsx` now verifies `confirmReport` + `getReport` + `downloadPDF` succeed *before* transitioning to `complete` and caches the PDF `Blob` for instant download.
- **Visual Design:** Clean white card, centered large green checkmark in `#eaf4ee` circle, clear success heading (`"रिपोर्ट सफलतापूर्वक तैयार हो गई!"` / `"నివేదిక విజయవంతంగా తయారైంది!"`), real backend reference number (`BVM-XXXXXXXX`) with copy button, actual `confirmed_at` timestamp, compact PDF summary, prominent green **Download Report PDF** CTA, secondary **Start New Report** action (preserving backend records), and transparent non-submission notice.
- **Automatic Voice Confirmation:** Plays the exact localized Telugu or Hindi confirmation once automatically upon entering the completed screen (`shouldSpeakOnMount={justCompleted}`), with a replay/stop control and zero English fallback. Verified live TTS synthesis via Nginx: Telugu confirmation (`74,304` bytes MP3, HTTP 200) and Hindi confirmation (`74,688` bytes MP3, HTTP 200).
- **Frontend Production Build:** Re-verified `npm --prefix frontend run build` → **PASS** (0 errors, 12.20s) and deployed to `bhimavaani-frontend`.
