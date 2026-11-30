# Phase 1 — Docker startup and 502 investigation

Date: 2026-11-29

## Scope and outcome

Investigated the reported HTTP 502 before making infrastructure changes. No application infrastructure files or containers were changed. The apparent failure is endpoint-specific: the normal project deployment at `http://localhost/` (port 80) is healthy and returns HTTP 200; `http://localhost:8088/` is a separate, isolated `bhima-acceptance` test stack returning 502.

## Exact cause of the 502

Docker labels identify `bhima-acceptance-nginx-1` as project `bhima-acceptance`, configured by `docker-compose.yml` plus `D:\Temp\bhimavaani-acceptance-override.yml` and mapped to host port 8088. Its Compose network currently contains only `bhima-acceptance-nginx-1` (`172.19.0.5`) and `bhima-acceptance-backend-1` (`172.19.0.4`); there is no acceptance frontend container attached. Its Nginx error log records:

```text
connect() failed (113: Host is unreachable) while connecting to upstream
upstream: "http://172.19.0.2:80/"
host: "localhost:8088"
```

The acceptance stack's MySQL container was also found exited with code 137. These are conditions in that isolated acceptance deployment, not the normal project stack. It was left untouched to avoid affecting the separate containers or database state.

## Normal project stack inspection

Inspected `docker-compose.yml`, `frontend/Dockerfile`, `backend/Dockerfile`, `nginx/default.conf`, `frontend/src/api.ts`, FastAPI startup/health implementation, container state, network membership, ports and MySQL mounts. Compose configuration validation (`docker compose config --quiet`) completed without an error. Existing Compose settings use the `bhimavaani-mitra_internal` network, Nginx host port 80, MySQL host port 3307, and named volume `bhimavaani-mitra_mysql_data` mounted at `/var/lib/mysql`.

Observed normal stack state and live verification:

- `bhimavaani-nginx`: running, port `80:80`.
- `bhimavaani-frontend`: running, internal port 80.
- `bhimavaani-backend`: running, healthy, internal port 8000.
- `bhimavaani-mysql`: running, healthy, host port `3307:3306`.
- `docker exec bhimavaani-mysql mysqladmin ping -h 127.0.0.1 -u bhima -p[redacted]`: returned `mysqld is alive`. Password is intentionally redacted and was not saved in this report.
- `http://localhost/`: HTTP 200 with the React HTML document.
- `http://localhost/api/v1/health`: HTTP 200; JSON reported `status: ok` and `db_connected: true`.
- From the normal Nginx container, `wget -qO- http://frontend:80/` returned the frontend HTML and `wget -qO- http://backend:8000/api/v1/health` returned healthy API JSON. This confirms normal Nginx upstream reachability and API proxy routing.
- Normal MySQL data mount remained `bhimavaani-mitra_mysql_data`; it was not removed, reset, or modified. No Compose down command was run.

## Browser and responsive inspection

Opened the normal `http://localhost/` in the browser. The page title and rendered welcome interface loaded, and browser requests reached the normal homepage rather than the 8088 acceptance endpoint. Browser DOM inspection verified the welcome content. Screenshot files were captured at requested desktop and mobile settings and are saved as [desktop screenshot](./screenshots/2026-11-29_phase1_normal_localhost_desktop.png) and [mobile screenshot](./screenshots/2026-11-29_phase1_normal_localhost_mobile.png). However, the browser capture output is tiled/repeated and does not constitute reliable visual evidence of the layouts. The viewport harness also reported a different CSS viewport than the requested dimensions on one run. Therefore desktop/mobile visual layout acceptance remains **unverified**, despite successful HTTP/browser page loading.

## Commands executed

```text
git status --short
docker ps --format "table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}"
docker compose config --quiet
docker logs --tail 100 bhima-acceptance-nginx-1
docker logs --tail 100 bhimavaani-nginx
docker inspect bhimavaani-nginx bhimavaani-frontend bhimavaani-backend bhimavaani-mysql --format ...
docker inspect bhima-acceptance-nginx-1 bhima-acceptance-backend-1 --format ...
docker network inspect bhima-acceptance_internal --format ...
docker ps -a --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
docker compose ps
Invoke-WebRequest http://localhost/ -UseBasicParsing
Invoke-WebRequest http://localhost:8088/ -UseBasicParsing
Invoke-WebRequest http://localhost/api/v1/health -UseBasicParsing
docker exec bhimavaani-mysql mysqladmin ping -h 127.0.0.1 -u bhima -p[redacted]
docker exec bhimavaani-nginx wget -qO- http://frontend:80/
docker exec bhimavaani-nginx wget -qO- http://backend:8000/api/v1/health
docker volume inspect bhimavaani-mitra_mysql_data
docker exec bhimavaani-nginx nginx -T
```

Actual HTTP results: port 80 homepage **200**; port 8088 homepage **502**; normal API health **200** with database connected. Browser title/accessibility snapshot showed the port 80 welcome interface loaded. Desktop/mobile screenshot files exist, but are malformed tiled captures; responsive visual verification remains open. The two isolated stack container statuses and Nginx upstream error above explain the 8088 response.

## Changes, preservation and rollback

Only this Phase 1 investigation record, two browser captures and the Phase 1 progress entry were added. No Dockerfile, Compose, Nginx, API, frontend, `.env`, MySQL data, schema or volumes were changed. No files were staged; no commit or push was made. No containers were stopped or replaced during this phase.

Rollback for the documentation-only additions: delete this dated report, its two dated screenshot files, and remove the matching Phase 1 subsection from `CURRENT_PROGRESS.md`. No infrastructure rollback is needed because no infrastructure change was made.

## Remaining issues and boundary

- Port 8088 remains a failing isolated acceptance-stack endpoint; this was not treated as the normal deployment and was not repaired or restarted because it has a separate container/database context.
- The normal project stack is available on port 80 and its API/database checks passed, but this is only Phase 1 startup verification. Desktop/mobile visual layout is unverified due unreliable tiled browser captures. This does not establish complete report-journey or Hindi/Telugu correctness.
- Existing UI/localization/photo defects remain outside this phase.
