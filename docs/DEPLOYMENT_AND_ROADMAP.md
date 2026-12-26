# DRISHTARA — Deployment Checklist & Phase 9 Roadmap

## Phase 9: Planned Later Features (Require Separate Implementation)
- **Phone Number Checker:** Implement only after selecting and verifying a lawful, reliable reputation provider.
- **Cyber Safety Academy:** Interactive lessons & quizzes for students, families, seniors, and small businesses.
- **Family Safety Mode:** Consent-based organiser/member groups (organisers never automatically access private incidents/evidence).
- **Notifications & Reminders:** Channel-independent controls (`notification_preferences` table already modeled).
- **Administrator Dashboard:** RBAC-guarded (`require_admin` dependency ready) management of `detection_rules`, safety content, and platform health.
- **Advanced Auth:** Google OAuth, Phone OTP (provider-backed), Passkeys/WebAuthn.
- **Live URL Reputation Integration:** Plug into `URL_REPUTATION_PROVIDER` when API credentials are provided.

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
