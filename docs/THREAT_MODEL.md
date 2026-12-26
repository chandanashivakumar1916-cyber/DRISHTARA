# DRISHTARA — Threat Model & Security Controls

## Key Assets
- User authentication credentials & active session cookies
- Private fraud incident records (descriptions, INR amounts, complaint acknowledgements)
- Private uploaded evidence files (screenshots, PDFs, text records, UTR references)
- Audit logs of security/account events

## Trust Boundaries
1. **Browser ↔ FastAPI API:** Untrusted client input, authenticated via HttpOnly session cookie + CSRF header.
2. **FastAPI API ↔ Local/Cloud Evidence Storage:** Private non-public directory; files served only after ownership check with `Content-Disposition: attachment` and `X-Content-Type-Options: nosniff`.
3. **Submitted Message/URL ↔ Detection Engine:** Untrusted user strings; analysed strictly in memory using static rules. **Never fetched over the network.**

## Threats & Mitigations

| Threat | Mitigation Implemented | Verification |
| :--- | :--- | :--- |
| **Password Database Breach** | Argon2id hashing (`time_cost=2, memory_cost=64MiB`) | Unit test verifies `$argon2id$` prefix |
| **Session Hijacking from DB Leak** | Only SHA-256 hash of session token stored in `auth_sessions` | Code review + logout revocation test |
| **CSRF on State-Changing Routes** | Double-submit `X-CSRF-Token` verified with `secrets.compare_digest` | Test confirms 403 without token |
| **IDOR / Broken Access Control** | Every query filters by `owner_id == user.id`; returns 404 for non-owned | Cross-user test (Alice vs Bob) |
| **Malicious File Upload / Stored XSS** | Strict extension + MIME allowlist (blocks `.exe`, `.html`, `.svg`, `.js`), UUID filenames, path-traversal guard, `nosniff` download | Upload rejection tests |
| **SSRF via Link Checker** | Link Checker performs purely static URL parsing—never performs HTTP/DNS requests | Test asserts `fetched_remotely == False` |
| **Brute-Force / Abuse** | Sliding-window rate limiter on auth & checker routes | Implemented in `rate_limit.py` |
| **Secret Leakage** | `.env` gitignored; `.env.example` contains placeholders only; zero keys in frontend | Repository review |

## Remaining Risks Before Public Production
1. **Live Malware Scanning:** Connect ClamAV or a sandboxed cloud scanning pipeline before marking uploaded evidence as clean (currently `unchecked_local_dev`).
2. **HTTPS & Secure Cookies:** Set `SESSION_COOKIE_SECURE=true` and `APP_ENV=production` behind TLS.
3. **Distributed Rate Limiting:** Replace in-memory limiter with Redis if running multiple backend workers.
4. **PostgreSQL + Encrypted Backups:** Switch from SQLite dev DB to managed PostgreSQL with automated encrypted backups and run `alembic upgrade head`.
5. **External Auth / Email Verification:** Configure Google OAuth, email verification, and password reset flows via verified providers before public launch.
6. **Human Translation Review:** Have Kannada and Hindi safety/legal text reviewed by qualified human translators.
7. **Official Link Verification:** Re-verify `cybercrime.gov.in`, `1930`, and `sancharsaathi.gov.in` immediately before release.
