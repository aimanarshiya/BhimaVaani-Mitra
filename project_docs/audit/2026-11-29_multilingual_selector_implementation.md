# Multilingual selector implementation and verification

Date: 2026-11-29

## Implemented

- Added the explicit frontend language configuration in `frontend/src/i18n/languages.ts`. Only `hi` / `हिंदी` and `te` / `తెలుగు` are selectable. The selector no longer depends on the backend language list.
- Changed the welcome selector to an accessible native dropdown with an empty required placeholder. Start remains disabled until Hindi or Telugu is selected. The start handler checks the allowlist.
- Added the requested ten planned languages as a separate section with disabled buttons and visible “Coming soon” labels: বাংলা, मराठी, தமிழ், ಕನ್ನಡ, ગુજરાતી, ਪੰਜਾਬੀ, ଓଡ଼ିଆ, മലയാളം, অসমীয়া, اردو.
- Added mobile-specific layout rules for the planned-language list.
- Added dated research separating general population language, rural mother tongue, agriculture structure/workforce, and direct field-user demand. The supported and planned lists are not represented as a demand ranking.

## Verification results

- `npm run build` in `frontend/`: passed (`tsc` plus Vite production build).
- Backend suite in the isolated acceptance backend: **111 passed**. No backend or database code/data was changed in this selector pass.
- Browser preview used a dedicated temporary frontend container on port 8090. The existing application containers and MySQL data were left untouched.
- Initial state: selector value empty, HTML `lang=und`, Start disabled.
- Hindi selection: selector value `hi`, HTML `lang=hi`, Start enabled.
- Telugu selection: selector value `te`, HTML `lang=te`, Start enabled.
- Keyboard test: from the empty selector, `ArrowDown` + `Enter` selected Hindi and changed `lang` to `hi`; the next `ArrowDown` + `Enter` selected Telugu and changed `lang` to `te`.
- Planned options: all ten rendered with exact requested Unicode labels and disabled state. Browser click attempts were rejected for all ten. API request listener observed **0** session-creation requests during these attempts.
- Desktop browser metrics at requested width 1440 (harness-reported CSS viewport 1152): document width 1140; welcome uses two columns. See [desktop capture](./screenshots/2026-11-29_language_selector_desktop.png).
- Mobile browser metrics at requested width 390 (harness-reported CSS viewport 312): document width 300, so no horizontal document overflow; all ten planned items present in a two-column list. See [mobile capture](./screenshots/2026-11-29_language_selector_mobile.png).
- Browser accessibility snapshot rendered Hindi, Telugu, and the ten planned language labels as Unicode text. Font CDN delivery was not verified; the external CCAFS image request continued to time out.

## Not verified / blockers

- No API-backed session was created in the browser preview; the preview served only the frontend. Thus “both selected languages start the existing workflow” is not verified by this test.
- Backend session creation silently falls back from inactive Hindi to Telugu. Downstream workflow views and report/PDF are not fully localized. This selector must not be described as proof of complete Hindi or Telugu support.
- The app has no safe in-session language switch. No active-session data-preservation test was possible; existing session data must not be reset or relabeled as another language until the backend has an explicit verified migration/update path.
- The default localhost app instance remains unavailable/502 in the shared browser. A prior attempt to recreate through Compose encountered the fixed `bhimavaani-frontend` container-name conflict. This pass did not stop, replace, or reconfigure that app container. The tested preview was isolated on port 8090.
- The requested farmer photo still did not load from the external URL; the image and licensing verification remain separate blockers documented in [the image attribution decision](../decisions/2026-11-29_image_attribution.md).

## Files changed by this pass

- `frontend/src/i18n/languages.ts` (new)
- `frontend/src/components/WelcomePage.tsx`
- `frontend/src/App.tsx`
- `frontend/src/components/ConversationFlow.tsx` (central language-code type only)
- `frontend/src/index.css`
- `project_docs/research/2026-11-29_language_prioritization_evidence.md` (new)
- `project_docs/decisions/2026-11-29_language_selector_rollout.md` (new)
- `project_docs/audit/2026-11-29_multilingual_selector_implementation.md` (new)
- `CURRENT_PROGRESS.md`
- `project_docs/audit/screenshots/2026-11-29_language_selector_desktop.png` (new)
- `project_docs/audit/screenshots/2026-11-29_language_selector_mobile.png` (new)

No MySQL rows or schema, `.env`, dependencies, or current application containers were modified. No commit or push was made.
