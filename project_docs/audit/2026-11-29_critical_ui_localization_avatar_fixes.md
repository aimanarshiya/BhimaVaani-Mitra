# Critical UI, localization and assistant identity corrections

Date: 2026-11-29

## Scope

This pass addresses the language-first first screen, farmer-facing demo banner, crop emoji brand mark, requested text-only web interaction, language-script rendering at the welcome screen, and a farmer photograph reference. It does not certify the entire farmer journey as localized or visually complete.

## Findings and changes

- The prior initial language was Telugu; the language list included English and exposed a corrupted native label. `frontend/index.html` now starts with `lang="und"`; the welcome offers exactly Hindi (`हिंदी`) and Telugu (`తెలుగు`) and sets `html.lang` to `hi` or `te` after selection. Browser observation showed the switch without navigation/reload.
- Removed the farmer-facing demo banner from the application render and removed the crop emoji from the application header. Sample/demo state still exists in application data and downstream report flows; this pass did not audit every sample-data label.
- Replaced the voice widget in the conversation screen with a typed reply textarea and send button, following the request for a web application rather than a voice assistant. The existing server workflow still handles those submitted text turns.
- Added Google Fonts stylesheet references for Noto Sans Devanagari and Noto Sans Telugu. Font network delivery was not verified; the environment timed out on the external photograph request, so CDN reachability cannot be assumed.
- Added a consistent circular avatar component and photo treatment referencing the CCAFS image credited to P. Vijay Kumar / ICRISAT. The photograph request failed in the browser with `net::ERR_CONNECTION_TIMED_OUT`; the avatar used its `B` fallback and the welcome photo region displayed only its gradient. This does **not** satisfy the real-photo requirement.

## Image source and rights

The proposed image is the CCAFS article image captioned as a farmer accessing mobile-based information, with credit to P. Vijay Kumar (ICRISAT): [CCAFS article](https://ccafs.cgiar.org/news/peek-indias-next-generation-agromet-advisory-services), [image URL](https://ccafs.cgiar.org/sites/default/files/styles/social_share/public/blog/pictures/Farmer_with_Plantix_Phone.jpg?itok=FfONMhqD). The article page states a CC BY-NC 4.0 site licence. This pass did not independently confirm that the image itself is licensed for redistribution or that the asset can be served reliably by this app. Keep the image marked as **unverified for redistribution and delivery** until those points are confirmed; do not present the fallback as a farmer photograph.

## Verification performed

- `npm run build` in `frontend/`: passed (`tsc` and Vite production build).
- `docker compose -p bhima-acceptance -f docker-compose.yml exec -T backend pytest -q`: **111 passed**.
- `nginx -t` in the isolated frontend container: passed.
- Built a separate frontend image and served it temporarily on port 8089 because Compose recreation encountered a fixed container-name conflict with the pre-existing `/bhimavaani-frontend`. The existing app stack was not replaced. The browser opened `http://localhost:8089/`, observed the neutral language-first welcome, exact Hindi and Telugu strings, no English selector, no prominent demo banner, and `lang` transitions `und` → `hi` → `te` on the welcome screen without reload.
- Browser request for the external photo failed: `net::ERR_CONNECTION_TIMED_OUT`. No successful image load is claimed.
- Browser viewport automation did not produce a reproducible narrow mobile viewport. A prior mobile capture shows text/card overflow; the later CSS adjustment has not been validated on a real narrow viewport. Mobile visual acceptance is open.
- Existing `http://localhost:8088/` was found in a post-build browser check still showing the prior running session in conversation, and was not replaced by the separately served test image. Thus this pass does not claim the requested application at the user's default localhost route has been updated.
- Hindi support after starting a session, complete navigation/report/PDF localization, backend language selection, safe language changes during a session, full UTF-8/browser font rendering, and language-specific report output were not tested and remain incomplete. Backend currently falls back to Telugu for Hindi sessions; this is a known correctness blocker.

## Files changed in this pass

- `frontend/index.html`
- `frontend/src/App.tsx`
- `frontend/src/components/ConversationFlow.tsx`
- `frontend/src/components/FarmerAvatar.tsx` (new)
- `frontend/src/components/WelcomePage.tsx`
- `frontend/src/index.css`
- `CURRENT_PROGRESS.md`
- `project_docs/decisions/2026-11-29_image_attribution.md` (new)
- `project_docs/audit/2026-11-29_critical_ui_localization_avatar_fixes.md` (new)
- `project_docs/audit/screenshots/2026-11-29_critical_welcome_desktop.png` (browser capture)

Other changes already present in the worktree/staging area predate this pass; no unrelated staged changes were restaged here. No commit or push was made, and the actual `.env` file was not read or changed.
