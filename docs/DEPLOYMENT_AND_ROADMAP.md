# DRISHTARA — Deployment Checklist & Phase 9 Roadmap

## Phase 9: Planned Later Features (Require Separate Implementation)
- **Phone Number Checker:** Implement only after selecting and verifying a lawful, reliable reputation provider.
- **Cyber Safety Academy:** Interactive lessons & quizzes for students, families, seniors, and small businesses.
- **Family Safety Mode:** Consent-based organiser/member groups (organisers never automatically access private incidents/evidence).
- **Notifications & Reminders:** Channel-independent controls (`notification_preferences` table already modeled).
- **Administrator Dashboard:** RBAC-guarded (`require_admin` dependency ready) management of `detection_rules`, safety content, and platform health.
- **Advanced Auth:** Google OAuth, Phone OTP (provider-backed), Passkeys/WebAuthn.
- **Live URL Reputation Integration:** Plug into `URL_REPUTATION_PROVIDER` when API credentials are provided.

## Vercel Backend Deployment (`drishtara-api`)

Configuration files inside `backend/`:
- `backend/.python-version` — Pins **Python `3.12`** (stable Vercel runtime).
- `backend/pyproject.toml` — Declares `requires-python = ">=3.12,<3.13"` and explicit FastAPI entrypoint `[tool.vercel] entrypoint = "app.main:app"`.
- `backend/vercel.json` — Minimal schema-validated config (avoids deprecated `builds` arrays that can trigger legacy `vc_handler` mismatches).
- `backend/requirements.txt` — Pinned production dependencies only.
- `backend/requirements-dev.txt` — Includes `pytest` and `httpx` for local testing.

### Required Vercel Project Settings
- **Root Directory:** `backend`
- **Framework Preset:** FastAPI (auto-detected) or Other
- **Before redeploying after `vc_handler` errors:** Go to **Settings → General → Clear Build Cache**, then trigger a fresh deployment.

### Required Environment Variables (Set in Vercel Dashboard — Never Hardcode)
| Variable | Purpose | Notes |
| :--- | :--- | :--- |
| `APP_ENV` | Runtime mode | Set to `production` (disables `/docs`, skips cold-start `create_all`, enables HSTS) |
| `APP_DEBUG` | Debug flag | Set to `false` |
| `SECRET_KEY` | Strong random secret | Generate with `python -c "import secrets; print(secrets.token_urlsafe(48))"` |
| `CORS_ORIGINS` | Allowed frontend origin(s) | Exact HTTPS frontend URL (comma-separated if multiple) |
| `SESSION_COOKIE_SECURE` | Secure cookie flag | Set to `true` (requires HTTPS) |
| `SESSION_COOKIE_SAMESITE` | Cross-site cookie policy | `lax` if same-site; `none` only if frontend & backend are on different domains over HTTPS |
| `DATABASE_URL` | External PostgreSQL URL | Required for persistent serverless data (`postgresql+psycopg://...`). Also uncomment `psycopg[binary]` in `backend/requirements.txt`. |

### Required External Services (Not Assumed Configured)
1. **Managed PostgreSQL:** Vercel's serverless filesystem (`/var/task`) is read-only; SQLite cannot persist data in production. Run `alembic upgrade head` against PostgreSQL before enabling traffic.
2. **Private Cloud Object Storage:** Evidence uploads stored on local disk do not persist on serverless functions. Connect encrypted private object storage (plus malware scanning) before enabling production evidence uploads.

## Phase 10: Production Deployment Checklist (Do Not Declare Production-Ready Until Complete)
- [ ] Run against live **PostgreSQL** (`DATABASE_URL=postgresql+psycopg://...`) and apply Alembic migrations (`alembic upgrade head`).
- [ ] Set `APP_ENV=production`, `APP_DEBUG=false`, `SESSION_COOKIE_SECURE=true`, strong random `SECRET_KEY`.
- [ ] Restrict `CORS_ORIGINS` strictly to your real HTTPS frontend origin.
- [ ] Configure encrypted private cloud object storage (e.g., S3-compatible / GCS private bucket) for evidence files.
- [ ] Enable malware scanning / quarantine pipeline for uploaded evidence files.
- [ ] Enable Redis-backed rate limiting across workers.
- [ ] Run Playwright E2E suite against a live staging environment.
- [ ] Resolve any production-path npm/pip dependency vulnerabilities (`npm audit` / `pip-audit`).
- [ ] Verify trademark/domain clearance for final product name (rename via `APP_NAME` / `VITE_APP_NAME` if needed).
- [ ] Have Kannada and Hindi safety/legal translations reviewed by human translators.
- [ ] Confirm current free-tier pricing & limits for chosen hosting providers before deployment.
