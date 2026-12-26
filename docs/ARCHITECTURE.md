# DRISHTARA — System Architecture & Database ER Diagram

## Architecture Layers

1. **Presentation Layer (`frontend/`)**
   - React 18 + TypeScript + Vite SPA
   - Official brand palette: Deep Burgundy (`#3B0A1E`), Ivory (`#FFFFF0`), Coffee Brown (`#6F4E37`)
   - Typography: Manrope (headings), Inter (body)
   - Zero secrets stored in frontend bundle; communicates via `credentials: 'include'` HttpOnly cookies + `X-CSRF-Token` header.

2. **API & Security Layer (`backend/app/api/`, `backend/app/core/`)**
   - FastAPI REST API under `/api/v1`
   - Argon2id password hashing (`argon2-cffi`)
   - Server-side session table storing **only SHA-256 token hashes**
   - Double-submit CSRF protection on all authenticated state-changing endpoints
   - Sliding-window rate limiting on auth & checker endpoints
   - Security headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`, HSTS in production)

3. **Domain Services (`backend/app/services/`)**
   - `detection.py`: In-memory rule-based Message Checker and static-only Link Checker (never fetches URLs)
   - `evidence_storage.py`: Allowlisted file types, size limit, random UUID filenames, path-traversal guards, SHA-256 integrity hash
   - `guidance.py`: Structured Indian verification checklists, response workflows, and official reporting resources

4. **Persistence Layer (`backend/app/models/`, `backend/alembic/`)**
   - SQLAlchemy 2.0 ORM compatible with PostgreSQL (recommended production) and SQLite (zero-setup local dev)
   - Strict backend ownership scoping (`owner_id == current_user.id`) on every private query

## Database ER Diagram

```mermaid
erDiagram
    USERS ||--o{ AUTH_SESSIONS : has
    USERS ||--o{ INCIDENTS : owns
    USERS ||--o{ EVIDENCE_FILES : owns
    USERS ||--o{ NOTIFICATION_PREFERENCES : configures
    USERS ||--o{ AUDIT_LOGS : triggers
    INCIDENTS ||--o{ INCIDENT_EVENTS : tracks
    INCIDENTS ||--o{ EVIDENCE_FILES : attaches

    USERS {
        string id PK
        string email UK
        string full_name
        string password_hash
        string role
        string preferred_language
        string preferred_theme
        boolean is_active
        datetime created_at
    }

    AUTH_SESSIONS {
        string id PK
        string user_id FK
        string token_hash UK
        string csrf_token
        datetime expires_at
        datetime revoked_at
    }

    INCIDENTS {
        string id PK
        string owner_id FK
        string title
        string category
        string platform
        text description
        numeric amount_inr
        string status
        string acknowledgement_ref
        datetime created_at
        datetime updated_at
    }

    INCIDENT_EVENTS {
        string id PK
        string incident_id FK
        string owner_id FK
        string event_type
        string title
        text details
        datetime event_time
        boolean is_auto_generated
    }

    EVIDENCE_FILES {
        string id PK
        string incident_id FK
        string owner_id FK
        string evidence_type
        string original_filename
        string stored_filename UK
        string content_type
        int file_size_bytes
        string sha256_hash
        string reference_value
        string scan_status
    }

    AUDIT_LOGS {
        string id PK
        string actor_user_id FK
        string action
        string target_type
        string target_id
        string outcome
        datetime created_at
    }

    DETECTION_RULES {
        string id PK
        string code UK
        string category
        string severity
        text pattern
        boolean is_enabled
    }

    NOTIFICATION_PREFERENCES {
        string id PK
        string user_id FK
        string category
        boolean in_app_enabled
        boolean email_enabled
        boolean push_enabled
        boolean sms_enabled
    }
```
