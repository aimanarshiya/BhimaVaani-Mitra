# Language selector and rollout policy

Date: 2026-11-29

## Decision

- The frontend's explicit `SUPPORTED_LANGUAGES` allowlist contains only Hindi (`hi`, `हिंदी`) and Telugu (`te`, `తెలుగు`). It is the source for the selector; the database language endpoint does not determine what the UI offers.
- The welcome selector has an empty initial value. A farmer must select a supported language before Start is enabled.
- Ten roadmap entries are displayed separately as disabled buttons, each with a visible “Coming soon” label. They have no selection handler and cannot alter the selected language.
- The app start handler validates the selected code against the same allowlist.
- The list of planned languages is a roadmap request from the product owner, not a ranking derived from population or agricultural statistics.

## Boundaries

This UI decision does not establish that Hindi or Telugu is complete end-to-end. The server currently falls back to Telugu for Hindi sessions, the full client workflow has Telugu-only screens, and there is no safe in-session language-switch endpoint. Do not switch an active report's language until session, turns, report fields, readback, and PDF are kept consistent by a verified implementation.

No MySQL data, `.env`, or application container was modified as part of this selector change.
