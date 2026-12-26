"""FastAPI dependencies for authentication, CSRF protection, and RBAC."""
from datetime import timezone
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.config import Settings, get_settings
from app.core.security import constant_time_equal, hash_token, utc_now
from app.db.session import get_db
from app.models import AuthSession, User


def _is_expired(expires_at) -> bool:
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    return expires_at <= utc_now()


def get_active_session(
    request: Request,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> AuthSession | None:
    raw_token = request.cookies.get(settings.session_cookie_name)
    if not raw_token:
        return None
    token_hash = hash_token(raw_token)
    session = db.scalar(
        select(AuthSession).where(
            AuthSession.token_hash == token_hash,
            AuthSession.revoked_at.is_(None),
        )
    )
    if not session or _is_expired(session.expires_at):
        return None
    return session


def get_current_user(
    session: AuthSession | None = Depends(get_active_session),
    db: Session = Depends(get_db),
) -> User:
    if not session:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please sign in to continue.",
        )
    user = db.get(User, session.user_id)
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is inactive or unavailable.",
        )
    return user


def verify_csrf(
    request: Request,
    session: AuthSession | None = Depends(get_active_session),
    settings: Settings = Depends(get_settings),
) -> None:
    """Validate double-submit CSRF token for state-changing authenticated requests."""
    if request.method in ("GET", "HEAD", "OPTIONS"):
        return
    if not session:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
        )
    header_token = request.headers.get(settings.csrf_header_name, "")
    if not header_token or not constant_time_equal(header_token, session.csrf_token):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid or missing CSRF security token. Please refresh and try again.",
        )


def require_admin(user: User = Depends(get_current_user)) -> User:
    """Role-based access control guard for administrator-only routes."""
    if user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator privileges required.",
        )
    return user
