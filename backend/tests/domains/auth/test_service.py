from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from backend.app.db.base import Base
from backend.app.domains.auth.errors import AuthRequiredError, InvalidCredentialsError
from backend.app.domains.auth.models import AdminSession, AdminUser
from backend.app.domains.auth.security import PasswordHasher, hash_session_token
from backend.app.domains.auth.service import AuthenticationService


@pytest.fixture()
def db_session() -> Session:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = session_factory()
    try:
        yield session
    finally:
        session.close()


def create_admin(
    session: Session,
    *,
    email: str = "admin@example.com",
    password: str = "secret",
    is_active: bool = True,
) -> AdminUser:
    hasher = PasswordHasher()
    admin = AdminUser(
        email=email,
        password_hash=hasher.hash(password),
        display_name="Natyarasa Admin",
        is_active=is_active,
    )
    session.add(admin)
    session.commit()
    return admin


def test_login_creates_session_for_valid_admin(db_session: Session) -> None:
    create_admin(db_session)
    service = AuthenticationService(db_session, session_ttl_seconds=3600)

    admin, raw_token, expires_at = service.login(
        "ADMIN@EXAMPLE.COM",
        "secret",
    )

    persisted_session = (
        db_session.query(AdminSession)
        .filter_by(session_token_hash=hash_session_token(raw_token))
        .one()
    )
    assert admin.email == "admin@example.com"
    assert persisted_session.admin_user_id == admin.id
    assert persisted_session.revoked_at is None
    assert expires_at > datetime.now(UTC)


def test_login_rejects_invalid_password(db_session: Session) -> None:
    create_admin(db_session)
    service = AuthenticationService(db_session, session_ttl_seconds=3600)

    with pytest.raises(InvalidCredentialsError):
        service.login("admin@example.com", "wrong")


def test_login_rejects_inactive_admin(db_session: Session) -> None:
    create_admin(db_session, is_active=False)
    service = AuthenticationService(db_session, session_ttl_seconds=3600)

    with pytest.raises(InvalidCredentialsError):
        service.login("admin@example.com", "secret")


def test_validate_session_returns_admin_for_active_session(db_session: Session) -> None:
    create_admin(db_session)
    service = AuthenticationService(db_session, session_ttl_seconds=3600)
    admin, raw_token, _ = service.login("admin@example.com", "secret")

    current_admin = service.validate_session(raw_token)

    assert current_admin.id == admin.id


def test_validate_session_rejects_expired_session(db_session: Session) -> None:
    admin = create_admin(db_session)
    raw_token = "expired-token"
    db_session.add(
        AdminSession(
            admin_user_id=admin.id,
            session_token_hash=hash_session_token(raw_token),
            expires_at=datetime.now(UTC) - timedelta(seconds=1),
        )
    )
    db_session.commit()
    service = AuthenticationService(db_session, session_ttl_seconds=3600)

    with pytest.raises(AuthRequiredError):
        service.validate_session(raw_token)


def test_logout_revokes_session(db_session: Session) -> None:
    create_admin(db_session)
    service = AuthenticationService(db_session, session_ttl_seconds=3600)
    _, raw_token, _ = service.login("admin@example.com", "secret")

    service.logout(raw_token)

    with pytest.raises(AuthRequiredError):
        service.validate_session(raw_token)
