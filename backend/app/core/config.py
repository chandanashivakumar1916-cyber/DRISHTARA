from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env file."""

    model_config = SettingsConfigDict(
        env_file=str(BACKEND_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Product Identity (configurable while provisional)
    app_name: str = "DRISHTARA"
    app_tagline: str = "Prevent. Investigate. Respond."
    app_env: str = "development"
    app_debug: bool = True

    # Server
    backend_host: str = "127.0.0.1"
    backend_port: int = 8000
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Database (PostgreSQL recommended for production; SQLite for local zero-setup dev)
    database_url: str = f"sqlite:///{(BACKEND_DIR / 'drishtara_dev.db').as_posix()}"

    # Security & Sessions
    secret_key: str = "CHANGE_ME_LOCAL_DEV_ONLY_REPLACE_IN_PRODUCTION"
    session_cookie_name: str = "drishtara_session"
    session_cookie_secure: bool = False
    session_cookie_samesite: str = "lax"
    session_expire_hours: int = 24
    csrf_cookie_name: str = "drishtara_csrf"
    csrf_header_name: str = "X-CSRF-Token"

    # Evidence Storage
    evidence_storage_backend: str = "local"
    evidence_storage_dir: str = str(BACKEND_DIR / "storage" / "private_evidence")
    max_evidence_file_size_mb: int = 10

    # Rate Limiting
    rate_limit_enabled: bool = True
    rate_limit_requests_per_minute: int = 120
    auth_rate_limit_per_minute: int = 20

    # Optional External Providers (never fabricated when unconfigured)
    url_reputation_provider: str = ""
    url_reputation_api_key: str = ""
    google_oauth_client_id: str = ""
    google_oauth_client_secret: str = ""
    google_oauth_redirect_uri: str = "http://localhost:8000/api/v1/auth/google/callback"
    sms_provider: str = ""
    sms_api_key: str = ""
    email_provider: str = ""
    email_api_key: str = ""
    email_from_address: str = ""

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def is_production(self) -> bool:
        return self.app_env.lower() == "production"

    @property
    def max_evidence_bytes(self) -> int:
        return self.max_evidence_file_size_mb * 1024 * 1024

    @property
    def evidence_dir_path(self) -> Path:
        path = Path(self.evidence_storage_dir)
        if not path.is_absolute():
            path = (BACKEND_DIR / path).resolve()
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def integration_status(self) -> dict[str, dict[str, object]]:
        """Honest runtime status of optional external integrations."""
        return {
            "url_reputation": {
                "configured": bool(self.url_reputation_provider and self.url_reputation_api_key),
                "provider": self.url_reputation_provider or None,
                "mode": "live" if (self.url_reputation_provider and self.url_reputation_api_key) else "local_rules_only",
            },
            "google_oauth": {
                "configured": bool(self.google_oauth_client_id and self.google_oauth_client_secret),
                "mode": "live" if (self.google_oauth_client_id and self.google_oauth_client_secret) else "not_configured",
            },
            "phone_otp": {
                "configured": bool(self.sms_provider and self.sms_api_key),
                "provider": self.sms_provider or None,
                "mode": "live" if (self.sms_provider and self.sms_api_key) else "not_configured",
            },
            "email_delivery": {
                "configured": bool(self.email_provider and self.email_api_key),
                "provider": self.email_provider or None,
                "mode": "live" if (self.email_provider and self.email_api_key) else "not_configured",
            },
            "phone_reputation": {
                "configured": False,
                "provider": None,
                "mode": "deferred_no_verified_provider",
            },
            "evidence_storage": {
                "configured": True,
                "provider": self.evidence_storage_backend,
                "mode": "local_private_dev" if self.evidence_storage_backend == "local" else "cloud",
            },
        }


@lru_cache
def get_settings() -> Settings:
    return Settings()
