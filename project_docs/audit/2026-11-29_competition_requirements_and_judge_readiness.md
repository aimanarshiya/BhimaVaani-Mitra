# Scaler × Wispr Flow — Competition Requirements and Internal Judge-Readiness

**Date researched:** 2026-11-29
**Phase:** 0 — competition research and architecture alignment
**Evidence rule:** Official event and Wispr sources are primary. Items not visible in public material or the public dashboard rendering are explicitly marked unknown. This document does not infer official scoring weights.

**Authority update (2026-11-29):** The founder supplied the actual Round 2 Final Prototype Build Directive as a read-only attachment. For this build, its requirements below are authoritative and supersede public-page unknowns where the attachment gives explicit requirements. Public sources remain the evidence for independently verified event facts; the founder's supplied directive is recorded as the source for acceptance criteria and is not represented as an independently located Scaler webpage.

## Official source register

| ID | Official source | Use |
|---|---|---|
| S1 | [India Runs on Voice event page](https://hackos.scaler.com/wispr/) | Theme, tracks, rounds, FAQ, language and AI-tool statements |
| S2 | [India Runs on Voice participant dashboard](https://hackos.scaler.com/wispr/dashboard.html) | Publicly rendered Round 2 build panel and visible submission artifacts; account-specific details require participant access |
| S3 | [Wispr Flow for Developers](https://wisprflow.ai/developers) | Public product positioning, platforms and developer page; it links to “Internal API docs” rather than publishing an embeddable speech SDK contract |
| S4 | [Wispr Flow setup guide](https://docs.wisprflow.ai/articles/3152211871-setup-guide) | Official setup and platform-specific microphone requirements |
| S5 | [Wispr Flow Notetaker MCP setup](https://docs.wisprflow.ai/articles/5166327995-switching-to-wispr-flow-keep-all-your-notetakers-in-one-place-mcp) | Official MCP integration scope for Notetaker data; not an application dictation SDK |

## Competition requirements matrix

| Requirement | Official evidence and exact interpretation | Implementation consequence | Verification | Status |
|---|---|---|---|---|
| Competition theme | S1 describes voice-first tools for India, with voice as the primary way in and a hands-free build workflow. | Keep voice central to the farmer journey; demonstrate the voice value, not a voice button decoration. | Live farmer journey, voice evidence and demo recording. | Confirmed at theme level |
| Track selection | S1 lists Civic services, Healthcare, Education, Small business and Everyday access. There is no explicitly named agriculture track. | Do not claim an official track fit until the Round 2 statement is known. Assess whether crop-loss reporting maps to Everyday access or another track only against the actual prompt. | Compare product scope to the official Round 2 prompt and document mapping. | Unresolved |
| Round 2 challenge | S1 says one shared problem statement goes live on 27 Nov. The public event page does not show the statement text. | Product compliance with the assigned challenge cannot yet be asserted. | Inspect the registered Round 2 entry and record the exact prompt/version. | **Unknown: statement text not publicly visible in inspected pages** |
| Round 2 timing | S1 event page reports “Submit your build” on 29 Nov. S2 dashboard rendering shows a 27–30 Nov build and a live link working until 2 Dec. The public content also varies by page state/query snapshot. | Treat deadline/timezone as unverified; do not infer that the later live-link date extends submission. | Confirm the signed-in round card's exact timestamp, timezone and submission lock. | **Conflicting public date displays** |
| Submission artifacts | S2 visible Round 2 panel lists: “Codebase — On the Docker template”; “Live link — Working until 2 Dec”; “Video walkthrough — Public link”; “Idea deck — On your theme.” | Preserve Docker Compose and prepare a reproducible codebase, hosted demo, public walkthrough and theme-aligned deck. Exact fields/formats/limits are not visible. | Check account-specific submission form and upload each required artifact. | Partially confirmed; field details unknown |
| Repository requirements | S2 calls for a codebase on the Docker template. No public page inspected specifies a Git provider, repository visibility, branch name or README format. | Keep a Docker-runnable repository; do not claim GitHub is explicitly required until the round form confirms it. | Read the authenticated form/help text. | Partially known; exact rules unknown |
| Docker/environment | S2 names a Docker template but its exact template, expected services, environment variables, secrets policy and build limits are not exposed in the public rendering. | Keep the existing FastAPI/MySQL/Docker Compose stack unless the actual template imposes a compatible adaptation. Never commit secrets. | Compare current repository with downloadable official template and submit/start it cleanly. | Partially known; template details unknown |
| Walkthrough video | S2 specifies a public link for a video walkthrough. Public pages inspected do not specify duration, hosting service, audience setting or required content. | Produce an accessible public demo video after the product journey is verified; include truthful limitations. | Open link in a signed-out browser; verify audio, access and full journey. | Artifact confirmed; format details unknown |
| Deck / pitch | S2 specifies an “Idea deck” on the chosen theme. S1 says shortlisted teams build and demo in person in the finale before Wispr leadership, AI founders and investors. No Round 2 deck slide count/template is public. | Prepare a theme-specific idea deck; keep the finale pitch as a later possibility, not a Round 2 requirement unless the portal says otherwise. | Confirm round form and finale invitation requirements. | Artifact/finale context confirmed; exact format unknown |
| Evaluation criteria | S1 FAQ states each round’s criteria are shared in that round’s details when it goes live. No published Round 2 weights/rubric were visible in inspected public pages. | Do not represent the internal scorecard below as official criteria or weights. Replace/extend it when official Round 2 rubric is obtained. | Capture the official rubric in the source register and map every criterion to evidence. | **Unknown: official Round 2 rubric not public in inspected material** |
| Language | S1 says builders may build for users in their own language and names Hindi, English, Tamil, Bengali as examples, followed by “whatever your users speak.” | This product directive fixes its farmer-facing choices to Hindi and Telugu only. Do not add English as a selectable app language. | Test both complete journeys and verify no silent language switching. | Event supports broad language choice; product scope fixed to Hindi/Telugu |
| Wispr Flow role | S1 frames building hands-free with Wispr Flow; S2 dashboard tells participants to download/sign in to Flow to take part in the build workflow. S1 FAQ says editors and AI tools such as ChatGPT, Claude and Cursor may be used. | Use Wispr Flow in the developer workflow where available. Public materials inspected do not establish a runtime embedded dictation API requirement. Keep it non-mandatory for farmers, as the product directive requires. | Confirm any app-integration requirement in the Round 2 details; use only officially documented interfaces. | Developer workflow evidenced; runtime integration requirement unknown |
| Wispr integration capability | S3 public developer page advertises dictation across apps/platforms and links to “Internal API docs”; S5 describes MCP access to Notetaker data, not a dictation SDK. No public app-embedding dictation API contract was found in inspected official material. | Do not use private/reverse-engineered endpoints or make a farmer install Flow. Use browser/platform speech or a separately vetted documented provider. | If runtime integration is proposed, request public official API documentation/approval from Wispr first. | No public embeddable speech SDK found |
| AI / external tools | S1 FAQ says participants may use editors, terminal and AI tools. It does not, in the visible FAQ, grant blanket rights for every data/API use or waive safety/privacy obligations. | AI assistance may be used for development. In product, preserve farmer evidence and deterministic validation; disclose any external processing and do not fabricate values. | Review round-specific rules and provider terms before external data processing. | General tool use confirmed; data/API restrictions unresolved |
| Eligibility/team | S1 FAQ states students and working professionals in India, aged 18+, and solo or teams of up to three; team changes lock after first submission. | Keep hackathon team/account setup stable before submission. This does not change product architecture. | Verify account/team status in participant dashboard. | Confirmed on event page |
| Wispr account/Flow setup | S2 says participant should download Flow and sign in using the registration email; the setup guide S4 describes microphone permission and platform-specific setup. | Keep participant Flow setup separate from the farmer's in-product speech experience. | Verify Flow is configured for development/demo use without exposing account credentials. | Confirmed for participant workflow |

### Unknowns to resolve from the registered Round 2 entry

1. Exact shared problem statement and any mandatory track/theme interpretation.
2. Official criterion names, scoring method and any weighting.
3. Exact submission deadline, time zone, lock time and whether event-page date variations are stale or state-specific.
4. Official Docker template download, required stack, health checks, deployment shape and environment rules.
5. Repository URL/visibility/branch requirements, if any.
6. Video length, hosting/accessibility requirements, and deck format/limits.
7. Whether “built hands-free with Wispr Flow” means participant development workflow only or any runtime integration in the submitted product.

Until verified, no competition fit, scoring, submission compliance, or runtime Wispr integration should be claimed.

## Founder-supplied Round 2 acceptance matrix

Source **F1:** Founder-provided “BHIMAVAANI MITRA — ROUND 2 FINAL PROTOTYPE BUILD DIRECTIVE”, supplied as a read-only attachment on 2026-11-29. It explicitly states that the requirements are authoritative for this build.

| Requirement | Exact interpretation from F1 | Evidence required | Current baseline/status |
|---|---|---|---|
| Public GitHub repository | Existing project retained, public repository, approximately 300+ meaningful lines of original hackathon code, no real secrets or `.env` files. | Public URL, visibility check in signed-out browser, tracked-file secret scan, line/code provenance review. | Not yet verified; no push performed. |
| Docker Compose, no `.env` | `docker compose up` starts the actual app and main screen without `.env`, API keys, or preexisting local state; document every environment variable. Preserve persistent MySQL data. | Compose config validation; startup with `.env` absent; UI request; backend health; existing-volume preservation; variable inventory comparison. | **Fail:** compose requires `.env` variables and backend has `env_file: .env`. |
| Main screen with no keys | UI starts without paid/optional keys; unavailable features show honest states. | Clean startup and UI evidence with no keys configured. | Not verified; no-key UX incomplete. |
| YouTube demo | Public or unlisted, maximum 3 minutes, real product functionality and one actual voice interaction. | Public/unlisted video URL, measured duration <= 3:00, playback check and full-workflow evidence. | Not created. |
| Pitch deck | PDF, <=30 pages and <=10 MB. Must explain problem/solution, target users/addressable market, dependencies/cost/availability risks, launch and first-user acquisition. | PDF page/size checks, source and assumption review, content checklist. | Not created. |
| Live link | Optional bonus; only after required deliverables stable. | Public link and availability checks, if pursued. | Deferred. |
| Hindi/Telugu only | No English farmer-facing option; selected language controls all visible text, recognition, playback and report content; no silent fallback. | Locale key parity and journey tests in both languages; missing locale/voice error-state tests. | **Fail:** only Telugu implemented; English is mixed in; backend falls back to Telugu. |
| Core farmer journey | Voice-first end-to-end flow from language choice through saved PDF and return to a saved report. | Full integration journey with DB assertions and refresh/restart recovery. | **Fail/partial:** endpoints exist, but no complete verified journey and session restoration. |
| Transcript and voice integrity | Actual mic; `hi-IN`/`te-IN`; interim/final transcript, edit/retry/errors/permissions; preserve raw, corrected and effective text. | Browser/device recordings, DB transcript assertions, failure/retry tests. | **Fail:** Telugu-only locale and edited text can overwrite original. No real mic test recorded. |
| Conversation completeness | Extract required fields from natural speech, remember prior values, ask relevant missing questions, clarify uncertain values, correct fields, village not fixed-keyword-only, persist turns. | Labeled realistic Hindi/Telugu test set and DB-backed conversation tests. | **Partial:** deterministic Telugu/English regex/keyword extractor; limited village patterns; no Hindi. |
| Review and report | Structured preview, missing fields, edits, ClaimReady completeness, exact readback, explicit confirmation, PDF, real reference, truthful next steps/status, saved report revisit. | API/UI journey assertions, PDF field comparison, reload/revisit test, status claims audit. | **Partial:** endpoints/PDF exist; stage confirmation can bypass structured review; PDF Hindi unsupported. |
| Preserved technology/security | React/TypeScript/Vite, FastAPI, MySQL, Docker Compose, existing API/database functions retained; validated uploads; no secrets/PII leakage; no volume deletion. | API and regression suite, upload abuse tests, secret scan, Docker tests with named existing volumes untouched. | Stack exists. Security/startup and regression need verification. |
| Responsive polished UI | Premium agritech palette, licensed/photo-attributed agricultural assets, Lucide icons, mobile and desktop layout, no emoji UI. | Actual browser screenshots at desktop/mobile sizes, accessibility checks, asset license records. | **Fail:** blue card template, emoji marks, no verified photo assets. |

## Frozen implementation priorities

1. Remove the `.env`/API-key startup blocker without touching existing MySQL volumes; document all settings and expose honest feature status.
2. Make backend language support explicit for Hindi and Telugu; correct transcript provenance and session restoration; preserve deterministic validation.
3. Enforce the review → explicit confirmation → PDF sequence and prove persisted report recovery.
4. Complete Hindi/Telugu UI, voice-state, report and PDF parity; verify real browser voices and use honest text-only fallback.
5. Build the polished responsive farmer journey and verified photographic asset register.
6. Complete browser/API/DB/PDF/Docker verification and security review.
7. Prepare the required public repository, short real-voice YouTube demonstration and compliant pitch PDF; pursue optional live deployment last.

The priority order is based on blocking functionality and the supplied acceptance requirements, not on an invented judging score.

## Internal judge-readiness scorecard

This is an internal engineering tool, **not an official Scaler × Wispr rubric**. Scores are provisional from static inspection on 2026-11-29; no fresh build, browser, live voice, integration, Docker or performance evidence was collected in Phase 0.

Scale: **0** absent/unknown; **1** early or materially incomplete; **2** substantial implementation present but not verified end-to-end; **3** passes the stated test with recorded evidence. The score is unweighted; no overall total is presented as a competition score.

| Dimension (internal) | Provisional baseline | What judges may inspect | Evidence/test required | Failure condition | Passing result |
|---|---:|---|---|---|---|
| Problem understanding and real-world relevance | 1 | Does the product solve the actual assigned challenge and a credible crop-loss reporting need? | Exact Round 2 prompt mapping; farmer scenario review; validated assumptions. | Track/prompt fit is assumed; need is described only by the team. | Prompt mapping is explicit and the core journey solves the documented user problem without unsupported claims. |
| Innovation and differentiation | 1 | What is meaningfully different from a form, generic chatbot or dictation layer? | Comparative walkthrough and clear evidence of voice-led field capture, memory and truthful report output. | Voice is cosmetic or the product is a template with a new brand. | A judge can observe a distinct, useful voice-first reporting workflow in a live demo. |
| Voice-first experience | 1 | Recognition, correction, failure recovery, playback, language match and readback. | Hindi/Telugu device/browser matrix with recorded success and failure cases. | Recognition failure is hidden, transcript lost, or wrong-language voice is used. | Both languages complete tested core voice paths; errors are explicit; transcript and fallback are reliable. |
| Hindi and Telugu language quality | 0 | UI, prompts, errors, validation, report and PDF in both languages. | Native-speaker review checklist plus locale parity and journey tests. | Mixed-language or mistranslated messages, missing keys, broken script. | Every farmer-facing surface is complete and signed off by qualified reviewers; Unicode is verified. |
| Functional completeness | 1 | Can the farmer finish each promised step without dead controls? | End-to-end test: start, conversation, corrections, evidence, review, confirm, PDF, next steps. | Bypass of review, fake success, broken navigation or dead button. | Full journey works from a clean session and produces a real persisted report artifact. |
| UI/UX and accessibility | 1 | Responsive landing and journey, contrast, labels, focus, text sizing and legibility. | Desktop/mobile screenshots, keyboard/screen-reader checks, axe/manual contrast review. | Clipping, inaccessible controls, generic/unfinished layout or unreadable photo overlay. | Tested mobile and desktop layouts; controls are keyboard/screen-reader usable and visual hierarchy is consistent. |
| Frontend engineering quality | 2 | React/TypeScript structure, localization boundaries, error handling, state recovery. | Production build, lint/type checks, component/state tests, browser console review. | Widespread literals, swallowed errors, disabled checks or invalid UI state transitions. | Clean build and diagnostics; tested states; clear locale/session boundaries. |
| Backend and database reliability | 2 | API correctness, transaction behavior, persistence, upload validation and restart recovery. | API integration tests with MySQL, upload/security cases, restart/session restoration. | Data loss, cross-session association, invalid file accepted, or inconsistent confirm state. | Required endpoints and persistence paths pass repeatable integration tests and recovery checks. |
| AI/extraction accuracy | 1 | Whether reported fields are grounded in farmer speech, including village and corrections. | Labeled Hindi/Telugu utterance set with varied word order, dates, numbers, areas and errors. | Invented values, silently discarded village, overwritten original or unsupported certainty. | Measured field-level precision/recall and explicit uncertainty; no fabricated report values. |
| Security and privacy | 1 | Secrets, PII minimization, file validation, retention, logs and external speech processing. | Secret scan, dependency/security review, upload abuse tests, privacy/data-flow review. | Secret leak, unbounded upload, unnecessary sensitive field, undisclosed processing. | No committed secrets; validated uploads; documented minimal data flow and retention; no unsupported privacy promise. |
| Technical feasibility and scalability | 1 | Can the current stack run in the provided Docker environment and recover from expected failures? | Official template comparison, Docker build/start/restart and load smoke test. | Environment mismatch, memory failure, unavailable dependency or unclear operating model. | Reproducible startup in required template with documented resource/latency bounds. |
| Demo quality and presentation | 0 | Is the full flow understandable live, with a reliable backup for network/mic issues? | Timed rehearsal, clean-data run, public walkthrough link and judge Q&A rehearsal. | Demo depends on unverified microphone/network or shows fake status. | Repeatable end-to-end demo plus honest fallback and accessible public video. |
| Performance and reliability | 0 | Load/turn/PDF times, startup and recovery under realistic use. | Measure page load, API latency, voice-state timing, PDF generation and restart. | No measurements; timeout or unstable experience during the demo. | Measured against targets set in Phase 1; no critical failure across repeated runs. |
| Documentation and maintainability | 2 | Architecture, API contract, decisions, tests, risks, setup and contribution clarity. | Documentation review against actual build and official submission requirements. | Docs contradict code or omit setup, sources, limitations and test results. | Dated docs match verified behavior; source-backed requirements, test evidence and known issues are current. |

The baseline is intentionally conservative and evidence-limited. It must be revised after each phase using actual tests, screenshots, browser observations and review records. No official criterion is inferred from this table.

## Phase 0 outcome

- Public official competition sources and visible submission artifacts have been recorded.
- The product remains on React/TypeScript + FastAPI + MySQL + Docker Compose.
- Product language scope is locked to Hindi and Telugu; English is not a selectable farmer-facing language.
- Wispr Flow remains a participant/developer workflow unless official Round 2 instructions establish a documented runtime requirement. No private API will be used.
- The exact Round 2 statement, public-event rubric, submission timestamp and Docker template details remain unresolved in independently inspected public evidence. Product-to-track fit cannot be independently confirmed from those pages.
- The founder-supplied acceptance requirements close the build-alignment gate for this implementation; they do not retroactively verify public Scaler pages. Official submission status still requires evidence from the participant portal.
- Phase A is complete against F1. Public competition source checks remain open where noted above.
