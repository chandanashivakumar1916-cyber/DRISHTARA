# DRISHTARA — Prevent. Investigate. Respond.

> **Brand Notice:** `DRISHTARA` is a **provisional working product name**. Do not treat it as legally cleared or trademark-registered. The product name is configurable via `.env` (`APP_NAME` / `VITE_APP_NAME`).

DRISHTARA is an AI-assisted, privacy-first digital fraud prevention, investigation assistance, incident management, and response guidance platform built initially for **India** (INR, `DD/MM/YYYY`, IST) with future international expansion in mind.

---

## Features Implemented (MVP)

| Stage | Feature | Status | Notes |
| :--- | :--- | :--- | :--- |
| **Prevent** | **Message Checker** | Implemented | Local rule-based analysis in memory; message text is **not stored** by default |
| **Prevent** | **Link Checker** | Implemented | Static URL structure inspection only; **never opens or fetches** submitted URLs |
| **Prevent** | **Verify Before You Pay** | Implemented | Interactive checklists for 6 common fraud scenarios |
| **Investigate** | **Authentication & Accounts** | Implemented | Email/password with **Argon2id**, HttpOnly cookies, double-submit CSRF |
| **Investigate** | **User Dashboard** | Implemented | Strictly real database records (zero fabricated threat counts) |
| **Investigate** | **Fraud Incident Manager** | Implemented | Owner-scoped CRUD with backend IDOR protection |
| **Investigate** | **Evidence Organiser** | Implemented | Private local file storage (dev), allowlist + size limit + SHA-256 + text refs |
| **Investigate** | **Fraud Timeline** | Implemented | Automatic status/evidence events + manual chronological notes (IST) |
| **Respond** | **What Should I Do Next?** | Implemented | Guided response workflows for 6 situations |
| **Respond** | **Official Reporting Centre** | Implemented | Helpline **1930**, `cybercrime.gov.in`, `sancharsaathi.gov.in` (CHAKSHU) |
| **Platform** | **EN / KN / HI + Dark/Light** | Implemented | Language switcher, dark/light themes, text sizing, high contrast, reduced motion |

### Intentionally Deferred / Not Yet Configured (Never Fabricated)

- **Phone Number Checker**: Deferred until a reliable, lawful data provider is configured.
- **External URL Reputation API**: Not configured (`mode: local_rules_only`).
- **Google OAuth, Phone OTP, Passkeys/WebAuthn**: Not yet configured (only Email + Password is live).
- **Cyber Safety Academy, Family Safety Mode, Notifications, Admin Dashboard**: Planned for Phase 9 (DB models/foundation ready for `DetectionRule` and `NotificationPreference`).
- **Malware Scanning on Uploaded Files**: Local dev marks uploaded files as `unchecked_local_dev`.

---

## Official Brand Palette

- **Deep Burgundy:** `#3B0A1E` (primary brand colour — buttons, sidebar, headings, active states)
- **Ivory:** `#FFFFF0` (main light background, cards, clean reading surfaces)
- **Coffee Brown:** `#6F4E37` (secondary buttons, icons, highlights, accents)

## Technology Stack

- **Frontend:** React 18, Vite, TypeScript, React Router, Context API, CSS Design Tokens, React Icons, Vitest + React Testing Library
- **Backend:** Python 3.14, FastAPI, SQLAlchemy 2.0, Alembic, Pydantic v2, Argon2id (`argon2-cffi`), Pytest
- **Database:** PostgreSQL-compatible SQLAlchemy 2.0 schema (SQLite zero-setup fallback for local dev; `docker-compose.yml` included for PostgreSQL 16)

---

## Quick Start (Windows PowerShell)

### 1. Start the Backend API
Run from: `C:\Users\yashw\OneDrive\Desktop\dristhara\backend`
```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```
Health check: `http://127.0.0.1:8000/api/v1/health`  
Interactive API docs (dev only): `http://127.0.0.1:8000/docs`

### 2. Start the Frontend Web App
Open a second terminal and run from: `C:\Users\yashw\OneDrive\Desktop\dristhara\frontend`
```powershell
npm run dev
```
Open: `http://localhost:5173`

*(Note: Vite proxies `/api` requests automatically to `http://127.0.0.1:8000`.)*

### 3. Optional: Run PostgreSQL via Docker Desktop
Run from: `C:\Users\yashw\OneDrive\Desktop\dristhara`
```powershell
docker compose up -d db
```
Then copy `.env.example` to `backend/.env` and set `DATABASE_URL` to your PostgreSQL connection string (install `psycopg[binary]` in the backend venv).

---

## Running Tests

### Backend (Pytest)
Run from: `C:\Users\yashw\OneDrive\Desktop\dristhara\backend`
```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

### Frontend (Vitest + Production Build)
Run from: `C:\Users\yashw\OneDrive\Desktop\dristhara\frontend`
```powershell
npm test
npm run build
```

---

## Documentation

- [System Architecture & Database ER Diagram](docs/ARCHITECTURE.md)
- [Threat Model & Security Controls](docs/THREAT_MODEL.md)
- [Deployment Checklist & Phase 9 Roadmap](docs/DEPLOYMENT_AND_ROADMAP.md)
- [Environment Variables Template](.env.example)

---

## Disclaimer

DRISHTARA complements official reporting channels—it does not replace government services, banks, law enforcement, or legal advice. Never submit banking passwords, OTPs, UPI PINs, or card PINs to DRISHTARA.
