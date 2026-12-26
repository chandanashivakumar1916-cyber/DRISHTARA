"""Pytest fixtures providing an isolated temporary database & private storage dir."""
import os
import tempfile
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from app.core.config import Settings, get_settings
from app.core.rate_limit import rate_limiter
from app.db.base import Base
from app.db.session import get_db
from app.main import create_app


@pytest.fixture()
def test_env(tmp_path: Path):
    db_file = tmp_path / "test_drishtara.db"
    evidence_dir = tmp_path / "private_evidence"
    evidence_dir.mkdir(parents=True, exist_ok=True)
    db_url = f"sqlite:///{db_file.as_posix()}"

    engine = create_engine(db_url, connect_args={"check_same_thread": False}, future=True)

    @event.listens_for(engine, "connect")
    def _fk_pragma(dbapi_conn, _rec):
        cur = dbapi_conn.cursor()
        cur.execute("PRAGMA foreign_keys=ON")
        cur.close()

    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)

    settings = Settings(
        app_env="testing",
        database_url=db_url,
        evidence_storage_dir=str(evidence_dir),
        max_evidence_file_size_mb=1,
        rate_limit_enabled=True,
        auth_rate_limit_per_minute=50,
    )

    app = create_app()

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_settings] = lambda: settings
    rate_limiter.reset()

    with TestClient(app) as client:
        yield client, settings, TestingSession

    engine.dispose()
