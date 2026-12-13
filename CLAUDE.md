# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Monorepo: FastAPI backend (`backend/`, Python 3.11+, SQLAlchemy 2.x, SQLite) and React/TypeScript frontend (`frontend/`, Vite 5, React 18, React Router 6, i18next). Deployed via Docker Compose; nginx in `frontend/` acts as a reverse proxy in production.

## Local development

Always run the stack via Docker Compose:

```bash
docker compose -f docker/docker-compose.local.yml up
```

Exposes frontend on `:3000` and backend on `:8000`. The local compose file already sets `AUTH_MODE=none` and `ALLOW_INSECURE_LOCAL=true` — do not commit code that requires those two together for any other mode.

Other compose variants in `docker/`:
- `docker-compose.gateway.yml` — production (only nginx `:32123` exposed, backend internal)
- `docker-compose.traefik.yml` — production behind Traefik ForwardAuth SSO

## Auth modes

Backend `AUTH_MODE` is either `none` (local dev only, requires `ALLOW_INSECURE_LOCAL=true`) or `forwardauth` (reads identity from `X-Forwarded-User` / `-Email` / `-Groups` headers). Permissions key off application roles resolved from `ROLE_GROUPS`, a JSON list like `[{"role":"admin","groups":["admins"]},{"role":"editor","groups":["family"]},{"role":"member","groups":["members"]},{"role":"viewer","groups":["relatives","friends"]}]`. Supported roles are `admin`, `editor`, `member`, and `viewer`; `viewer` is read-only and is also the fallback for authenticated users without a mapped group.

## Database

SQLAlchemy auto-creates all tables on startup (`Base.metadata.create_all()` in `backend/app/main.py` lifespan), then runs any `backend/migrate_*.py` via `run_migrations()`. No manual migration step is needed locally. To add a new migration, create `backend/migrate_<name>.py` following the pattern of `migrate_add_soft_delete.py` and register it in `run_migrations()`.

## Frontend URLs

In production (gateway mode) the frontend uses **relative** `/api/...` and `/media/...` paths — nginx proxies these to the backend. Never hardcode `http://localhost:8000` or similar in frontend code. The dev compose file sets `VITE_API_BASE_URL=http://localhost:8000` explicitly; production leaves it empty.

## i18n — three locales must stay in sync

User-facing strings live in `frontend/src/i18n/{en,he,ru}.json`. **Any new or renamed key must be added to all three files** (English, Hebrew, Russian) in the same commit. Use `/i18n-check` to verify keys match across locales before finishing work.

## Testing

The backend has a small pytest smoke suite in `backend/tests/` (startup and migrations, doll CRUD, multipart photo upload), run from `backend/` with `pip install -r requirements-dev.txt && pytest`. The frontend has no unit tests; `npx tsc --noEmit`, `npm run build` and `node scripts/check-locales.mjs` (in `frontend/`) are its checks. Keep the suite small: do not propose eslint / mypy / prettier setups or a broad test framework unless explicitly asked. For behaviour the smoke tests do not cover, verify by running the stack and exercising the feature.

## Git

**Ask before committing or pushing.** This is a solo project but the user wants to decide each time. Don't create branches or PRs unprompted.

## CI

`.github/workflows/docker-images.yml` builds both service images on push to `main` and version tags, publishing to `ghcr.io/bronweg/doll-inventory-{backend,frontend}`; on pull requests it builds them without pushing.

`.github/workflows/ci.yml` runs on pull requests and pushes to `main`: the backend job (`pip check`, ruff for syntax errors and undefined names, pytest) and the frontend job (`npm ci`, `tsc --noEmit`, build, locale check). Renovate automerges allowed dependency updates only when every check passes, so keep these green. The frontend installs from the committed `frontend/package-lock.json` (`npm ci`); update the lockfile together with `package.json`.
