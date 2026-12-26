from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.api.deps import get_active_session, get_current_user, verify_csrf
from app.core.config import Settings, get_settings
from app.core.rate_limit import client_identifier, rate_limiter
from app.core.security import (
    clear_auth_cookies,
    generate_token,
    hash_password,
    hash_token,
    session_expiry,
    set_auth_cookies,
    utc_now,
    verify_password,
)
from app.db.session import get_db
from app.models import AuditLog, AuthSession, User
from app.schemas import AuthResponse, LoginRequest, RegisterRequest, UserPreferencesUpdate, UserPublic

router = APIRouter(prefix="/auth", tags=["auth"])


def _record_audit(db: Session, actor_id: str | None, action: str, outcome: str = "success", summary: str | None = None) -> None:
    db.add(
        AuditLog(
            actor_user_id=actor_id,
            action=action,
            target_type="user",
            target_id=actor_id,
            outcome=outcome,
            metadata_summary=summary,
        )
    )


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register(
    payload: RegisterRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> AuthResponse:
    if settings.rate_limit_enabled:
        rate_limiter.check(f"register:{client_identifier(request)}", settings.auth_rate_limit_per_minute)

    normalized_email = payload.email.strip().lower()
    existing = db.scalar(select(User).where(User.email == normalized_email))
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email address already exists.",
        )

    user = User(
        email=normalized_email,
        full_name=payload.full_name.strip(),
        password_hash=hash_password(payload.password),
        role="individual",
        preferred_language=payload.preferred_language,
        preferred_theme="dark",
    )
    db.add(user)
    db.flush()

    raw_token = generate_token(32)
    csrf_token = generate_token(24)
    session = AuthSession(
        user_id=user.id,
        token_hash=hash_token(raw_token),
        csrf_token=csrf_token,
        user_agent=(request.headers.get("user-agent") or "")[:500],
        expires_at=session_expiry(settings),
    )
    db.add(session)
    _record_audit(db, user.id, "auth.register", summary="New individual account created")
    db.commit()
    db.refresh(user)

    set_auth_cookies(response, raw_token, csrf_token, settings)
    return AuthResponse(user=UserPublic.model_validate(user), csrf_token=csrf_token, message="Account created successfully.")


@router.post("/login", response_model=AuthResponse)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> AuthResponse:
    if settings.rate_limit_enabled:
        rate_limiter.check(f"login:{client_identifier(request)}", settings.auth_rate_limit_per_minute)

    normalized_email = payload.email.strip().lower()
    user = db.scalar(select(User).where(User.email == normalized_email))

    # Avoid user enumeration with a generic message
    if not user or not verify_password(payload.password, user.password_hash) or not user.is_active:
        _record_audit(db, user.id if user else None, "auth.login", outcome="failure", summary="Invalid credentials")
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    raw_token = generate_token(32)
    csrf_token = generate_token(24)
    session = AuthSession(
        user_id=user.id,
        token_hash=hash_token(raw_token),
        csrf_token=csrf_token,
        user_agent=(request.headers.get("user-agent") or "")[:500],
        expires_at=session_expiry(settings),
    )
    db.add(session)
    _record_audit(db, user.id, "auth.login", summary="Signed in via email/password")
    db.commit()

    set_auth_cookies(response, raw_token, csrf_token, settings)
    return AuthResponse(user=UserPublic.model_validate(user), csrf_token=csrf_token, message="Signed in successfully.")


@router.post("/logout")
def logout(
    response: Response,
    session: AuthSession | None = Depends(get_active_session),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict:
    if session:
        session.revoked_at = utc_now()
        _record_audit(db, session.user_id, "auth.logout", summary="Session revoked")
        db.commit()
    clear_auth_cookies(response, settings)
    return {"message": "Signed out successfully."}


@router.get("/session")
def get_session_status(
    session: AuthSession | None = Depends(get_active_session),
    db: Session = Depends(get_db),
) -> dict:
    """Safe read-only session check for frontend boot.

    Returns HTTP 200 with authenticated=False when no valid session cookie exists,
    so guest visits to public pages do not trigger spurious 401 errors.
    The protected /auth/me endpoint continues to enforce HTTP 401.
    """
    if not session:
        return {"authenticated": False, "user": None, "csrf_token": None}
    user = db.get(User, session.user_id)
    if not user or not user.is_active:
        return {"authenticated": False, "user": None, "csrf_token": None}
    return {
        "authenticated": True,
        "user": UserPublic.model_validate(user).model_dump(mode="json"),
        "csrf_token": session.csrf_token,
    }


@router.get("/me", response_model=AuthResponse)
def get_me(
    user: User = Depends(get_current_user),
    session: AuthSession = Depends(get_active_session),
) -> AuthResponse:
    return AuthResponse(
        user=UserPublic.model_validate(user),
        csrf_token=session.csrf_token,
        message="Active session",
    )


@router.patch("/me/preferences", response_model=UserPublic, dependencies=[Depends(verify_csrf)])
def update_preferences(
    payload: UserPreferencesUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserPublic:
    if payload.full_name is not None:
        user.full_name = payload.full_name.strip()
    if payload.preferred_language is not None:
        user.preferred_language = payload.preferred_language
    if payload.preferred_theme is not None:
        user.preferred_theme = payload.preferred_theme
    db.commit()
    db.refresh(user)
    return UserPublic.model_validate(user)


@router.delete("/me", status_code=status.HTTP_200_OK, dependencies=[Depends(verify_csrf)])
def delete_my_account(
    response: Response,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict:
    """User-controlled account and data deletion (cascades incidents, sessions, evidence records)."""
    # Remove stored evidence files from local disk before cascading DB delete
    from app.services.evidence_storage import delete_evidence_blob

    for ev in list(user.evidence_files):
        delete_evidence_blob(ev.stored_filename, settings)

    db.add(
        AuditLog(
            actor_user_id=None,
            action="auth.account_deleted",
            target_type="user",
            target_id=user.id,
            outcome="success",
            metadata_summary="User requested permanent account deletion",
        )
    )
    db.delete(user)
    db.commit()
    clear_auth_cookies(response, settings)
    return {"message": "Your account and associated private records have been deleted."}


@router.get("/methods")
def auth_methods(settings: Settings = Depends(get_settings)) -> dict:
    """Transparently report which sign-in methods are actually active."""
    return {
        "email_password": {"enabled": True, "mode": "live", "hashing": "Argon2id"},
        "google_oauth": settings.integration_status["google_oauth"],
        "phone_otp": settings.integration_status["phone_otp"],
        "passkeys_webauthn": {"enabled": False, "configured": False, "mode": "planned_not_yet_configured"},
    }
