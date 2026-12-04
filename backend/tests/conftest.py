import os
import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_BACKEND_DIR = _PROJECT_ROOT / "backend"
for _p in (str(_PROJECT_ROOT), str(_BACKEND_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

_TEST_DB_DIR = _BACKEND_DIR / "data"
_TEST_DB_DIR.mkdir(parents=True, exist_ok=True)
os.environ["HEALTHTWIN_DATABASE_URL"] = f"sqlite:///{(_TEST_DB_DIR / 'test_healthtwin_backend.db').as_posix()}"

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client():
    from app.infrastructure.database.session import Base, engine
    from app.infrastructure.database import models  # noqa: F401
    from app.main import create_app

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    app = create_app()
    with TestClient(app) as c:
        yield c


@pytest.fixture()
def admin_headers(client):
    """Seed an administrator directly via the application service (never via public /register)."""
    from app.application.services.auth_service import AuthService
    from app.domain.entities.user import UserRole
    from app.infrastructure.database.session import SessionLocal
    from app.infrastructure.repositories.sqlalchemy_user_repository import SqlAlchemyUserRepository

    with SessionLocal() as db:
        auth_svc = AuthService(SqlAlchemyUserRepository(db))
        auth_svc.register(
            "admin@x.com", "adminpass123", "Admin", role=UserRole.ADMINISTRATOR, allow_elevated=True
        )
    r = client.post("/api/v1/auth/login", json={"email": "admin@x.com", "password": "adminpass123"})
    assert r.status_code == 200
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture()
def viewer_headers(client):
    client.post("/api/v1/auth/register", json={"email": "viewer@x.com", "password": "viewerpass123", "full_name": "Viewer"})
    r = client.post("/api/v1/auth/login", json={"email": "viewer@x.com", "password": "viewerpass123"})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}
