# Engineering Decisions Log — Addendum
**Date:** 2026-11-29\
**Project:** BhimaVaani (India-wide; Telugu-first)\
**Note:** Decisions 001–008 recorded 2026-11-28. New decisions appended below. Never edit past entries.

---

## Decision 009 — Product Name: BhimaVaani (not "BhimaVaani Mitra")
**Date:** 2026-11-29\
**Decision:** Refer to the product as **BhimaVaani** in all user-facing surfaces. The GitHub repository name remains `BhimaVaani-Mitra`.\
**Rationale:** The master product instruction specifies "BhimaVaani" as the official product name. "Mitra" is the repository suffix, not the brand.

---

## Decision 010 — India-Wide Vision, Telugu-First Delivery
**Date:** 2026-11-29\
**Decision:** BhimaVaani is explicitly India-wide and multilingual by design. Telugu is the first fully implemented and tested language. The architecture must accommodate all major Indian languages without requiring a rewrite.\
**Consequence:** A `languages/` resource directory holds language-specific prompts, labels and TTS scripts. The `LANGUAGE` identifier is stored in every session. No translated string is scattered in component code — all UI strings are keyed and loaded from language resources.\
**Non-claim:** We do not claim support for any language that has not been end-to-end tested. Only Telugu is currently tested.

---

## Decision 011 — Wispr Flow Is a Development Tool, Not an Application Dependency
**Date:** 2026-11-29\
**Decision:** Wispr Flow is used by the developer to dictate instructions to Antigravity during development. It is not embedded in the BhimaVaani farmer application. Farmers are not required to install or use Wispr Flow.\
**Consequence:** No Wispr Flow SDK, API or embed code appears in the frontend or backend. BhimaVaani implements its own voice input using standard browser APIs.

---

## Decision 012 — Remove Redis from MVP; Reintroduce Only if Justified
**Date:** 2026-11-29\
**Decision:** Redis is removed from the Phase 2 MVP architecture. The initial Docker Compose stack is: nginx + FastAPI backend + React frontend + MySQL.\
**Rationale:** Redis adds operational complexity without demonstrated MVP benefit. TTS results can be cached on disk or in MySQL in the short term. Session state is managed in MySQL.\
**Reversal condition:** If TTS latency becomes a measured problem in Phase 3, Redis may be re-added with explicit justification.

---

## Decision 013 — docker-compose Standalone (v5.7.1), Not docker compose Plugin
**Date:** 2026-11-29\
**Decision:** Use `docker-compose` (standalone binary, v5.7.1) rather than `docker compose` (plugin).\
**Rationale:** The `docker compose` plugin is not available on this machine. `docker-compose.exe` is at `C:\Users\DELL-PC\AppData\Local\Programs\...`.\
**Consequence:** All Makefile commands and documentation use `docker-compose`, not `docker compose`.

---

## Decision 014 — npm (Not pnpm) for Frontend Package Management
**Date:** 2026-11-29\
**Decision:** Use `npm` for frontend package management. pnpm is not installed.\
**Consequence:** `package-lock.json` is committed. `node_modules` is git-ignored.

---

## Decision 015 — No WebSockets in Phase 2; Simple REST for MVP
**Date:** 2026-11-29\
**Decision:** Phase 2 uses plain REST API (HTTP polling / form submission). WebSockets are deferred until Phase 4–5 when real-time transcription streaming justifies the complexity.\
**Rationale:** Keeps the initial stack simple and testable within the hackathon time constraint.

---

## Decision 016 — PMFBY Referenced as Guidance Only
**Date:** 2026-11-29\
**Decision:** PMFBY (Pradhan Mantri Fasal Bima Yojana) is referenced as a known Indian crop insurance scheme in reporting guidance text. BhimaVaani does not claim PMFBY API integration, does not access government records and does not generate official PMFBY claim numbers.\
**Consequence:** All PMFBY references use phrases such as "for PMFBY claims, visit your nearest bank or Common Service Centre." No fake integration code is written.

---

## Decision 017 — ClaimReady: Deterministic Rules, Not AI
**Date:** 2026-11-29\
**Decision (reaffirmed and strengthened):** The ClaimReady engine must remain a deterministic rule-based completeness checker. AI may assist with understanding free-form speech input, but it must never override or simulate the ClaimReady validation output.\
**Non-negotiable.** ClaimReady never implies insurance eligibility, official approval or guaranteed compensation.

---

## Decision 018 — shadcn/ui Included in Frontend
**Date:** 2026-11-29\
**Decision:** Use shadcn/ui component library in addition to Tailwind CSS, as specified in the master product instruction.\
**Rationale:** shadcn/ui provides accessible, composable UI primitives (Button, Card, Dialog, Badge) that reduce custom CSS while keeping full control. Lucide icons for iconography.

---

*Log continues. Last entry: Decision 018 — 2026-11-29.*
