from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.core.config import Settings, get_settings
from backend.app.db.base import Base
from backend.app.db.session import get_db_session
from backend.app.domains.auth.models import AdminUser
from backend.app.domains.auth.security import PasswordHasher
from backend.app.main import create_app


@pytest.fixture()
def client() -> Generator[TestClient, None, None]:
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    session = session_factory()
    session.add(
        AdminUser(
            email="admin@example.com",
            password_hash=PasswordHasher().hash("secret"),
            display_name="Natyarasa Admin",
            is_active=True,
        )
    )
    session.commit()
    session.close()

    def override_db_session() -> Generator[Session, None, None]:
        db_session = session_factory()
        try:
            yield db_session
        finally:
            db_session.close()

    def override_settings() -> Settings:
        return Settings(
            database_url="sqlite+pysqlite:///:memory:",
            auth_cookie_secure=False,
            auth_session_ttl_seconds=3600,
        )

    app = create_app()
    app.dependency_overrides[get_db_session] = override_db_session
    app.dependency_overrides[get_settings] = override_settings

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def test_login_sets_session_cookie(client: TestClient) -> None:
    response = client.post(
        "/api/auth/login",
        json={"email": "admin@example.com", "password": "secret"},
    )

    assert response.status_code == 200
    assert response.json()["admin"]["email"] == "admin@example.com"
    assert "natyarasa_admin_session" in response.cookies


def test_login_returns_user_safe_error_for_invalid_credentials(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/auth/login",
        json={"email": "admin@example.com", "password": "wrong"},
    )

    assert response.status_code == 401
    assert response.json()["detail"]["error"]["code"] == "AUTH_INVALID_CREDENTIALS"


def test_me_requires_authentication(client: TestClient) -> None:
    response = client.get("/api/auth/me")

    assert response.status_code == 401
    assert response.json()["detail"]["error"]["code"] == "AUTH_REQUIRED"


def test_me_returns_current_admin_after_login(client: TestClient) -> None:
    login_response = client.post(
        "/api/auth/login",
        json={"email": "admin@example.com", "password": "secret"},
    )

    response = client.get("/api/auth/me")

    assert login_response.status_code == 200
    assert response.status_code == 200
    assert response.json()["admin"]["display_name"] == "Natyarasa Admin"


def test_logout_revokes_session(client: TestClient) -> None:
    client.post(
        "/api/auth/login",
        json={"email": "admin@example.com", "password": "secret"},
    )

    logout_response = client.post("/api/auth/logout")
    me_response = client.get("/api/auth/me")

    assert logout_response.status_code == 200
    assert me_response.status_code == 401


def admin_login(client: TestClient, password: str, email: str = "admin@example.com", **headers: str):
    return client.post(
        "/api/auth/login", json={"email": email, "password": password}, headers=headers
    )


def test_admin_login_is_blocked_after_five_wrong_passwords(client: TestClient) -> None:
    for _ in range(5):
        assert admin_login(client, "wrong").status_code == 401

    blocked = admin_login(client, "secret")

    assert blocked.status_code == 429
    assert int(blocked.headers["Retry-After"]) > 0


def test_one_visitor_guessing_many_emails_is_blocked(client: TestClient) -> None:
    visitor = {"CF-Connecting-IP": "203.0.113.7"}
    for n in range(30):
        admin_login(client, "guess", email=f"guess{n}@example.com", **visitor)

    assert admin_login(client, "secret", **visitor).status_code == 429
    other_visitor = {"CF-Connecting-IP": "198.51.100.9"}
    assert admin_login(client, "secret", **other_visitor).status_code == 200


def test_ip_limit_only_applies_when_cloudflare_names_the_visitor(client: TestClient) -> None:
    # Without Cloudflare's header every request shares the frontend container's address.
    for n in range(30):
        admin_login(client, "guess", email=f"guess{n}@example.com")

    assert admin_login(client, "secret").status_code == 200
