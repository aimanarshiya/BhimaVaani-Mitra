# Normal localhost frontend refresh

Date: 2026-11-29

## Reason

The normal Compose frontend container was serving an older build. The current source includes the refreshed language-first welcome and the explicit Hindi/Telugu selector with disabled planned languages, but that source was not yet active on the project endpoint.

## Action

Inspected the normal project labels (`bhimavaani-mitra`), service names, mounts, image, and ports. Rebuilt and recreated only the project's `frontend` service, then verified the normal project Nginx still routed to the new container. Commands:

```text
docker compose -p bhimavaani-mitra build frontend
docker compose -p bhimavaani-mitra up -d --no-deps frontend nginx
```

Compose reported the frontend image built and the `bhimavaani-frontend` container recreated and started. It left the already-running Nginx in place; HTTP checks confirmed the upstream was reachable. No backend or MySQL service was included in the operation.

## Verification

- `http://localhost/` returned HTTP **200** after recreation.
- `http://localhost/api/v1/health` returned HTTP **200**.
- Reloaded the actual `http://localhost/` browser page. Its title is `BhimaVaani Mitra`; accessibility snapshot now shows the updated language-first hero, required empty selector, exact Hindi/Telugu options, all ten disabled “Coming soon” languages, and disabled Start until language selection. This confirms that the current frontend image is active on the normal endpoint.
- `bhimavaani-mysql` remained running/healthy, and `bhimavaani-mitra_mysql_data` remained the mounted MySQL volume. Backend and database were not restarted or changed.
- Port 8088 remains the separate failed acceptance stack described in [the Phase 1 investigation](./2026-11-29_phase1_docker_startup_recovery.md); this refresh does not claim to repair it.

## Limits

This only refreshed the frontend image to match the current workspace source. It does not complete Hindi/Telugu workflow localization, fix the unavailable farmer photograph, resolve mixed-language copy visible in the current page, or verify the end-to-end report journey. No screenshot was added because the browser screenshot capture was producing tiled/repeated images. No files were staged, and no commit or push was made.

## Rollback

The previous frontend image remains available locally as an image layer but was untagged by the current build. To roll back safely, rebuild the prior frontend source revision/image and recreate only `frontend` and `nginx`; do not touch the MySQL volume or run Compose down commands.
