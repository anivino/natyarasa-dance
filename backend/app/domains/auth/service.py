from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from backend.app.domains.auth.errors import AuthRequiredError, InvalidCredentialsError
from backend.app.domains.auth.models import AdminSession, AdminUser
from backend.app.domains.auth.repository import (
    AdminSessionRepository,
    AdminUserRepository,
)
from backend.app.domains.auth.security import (
    PasswordHasher,
    SessionTokenGenerator,
    hash_session_token,
)


class AuthenticationService:
    def __init__(
        self,
        session: Session,
        session_ttl_seconds: int,
        password_hasher: PasswordHasher | None = None,
        token_generator: SessionTokenGenerator | None = None,
    ) -> None:
        self._session = session
        self._session_ttl_seconds = session_ttl_seconds
        self._users = AdminUserRepository(session)
        self._sessions = AdminSessionRepository(session)
        self._password_hasher = password_hasher or PasswordHasher()
        self._token_generator = token_generator or SessionTokenGenerator()

    def login(self, email: str, password: str) -> tuple[AdminUser, str, datetime]:
        now = datetime.now(UTC)
        admin_user = self._users.get_by_email(email)

        if (
            admin_user is None
            or not admin_user.is_active
            or not self._password_hasher.verify(password, admin_user.password_hash)
        ):
            raise InvalidCredentialsError()

        issued_token = self._token_generator.issue()
        expires_at = now + timedelta(seconds=self._session_ttl_seconds)
        admin_session = AdminSession(
            admin_user_id=admin_user.id,
            session_token_hash=issued_token.token_hash,
            expires_at=expires_at,
            last_seen_at=now,
        )
        admin_user.last_login_at = now

        self._sessions.create(admin_session)
        self._users.save(admin_user)
        self._session.commit()
        return admin_user, issued_token.raw, expires_at

    def logout(self, raw_session_token: str | None) -> None:
        if raw_session_token is None:
            raise AuthRequiredError()

        admin_session = self._sessions.get_by_token_hash(
            hash_session_token(raw_session_token)
        )
        if admin_session is None:
            raise AuthRequiredError()

        self._sessions.revoke(admin_session, datetime.now(UTC))
        self._session.commit()

    def validate_session(self, raw_session_token: str | None) -> AdminUser:
        if raw_session_token is None:
            raise AuthRequiredError()

        now = datetime.now(UTC)
        admin_session = self._sessions.get_by_token_hash(
            hash_session_token(raw_session_token)
        )
        if admin_session is None or not admin_session.is_valid_at(now):
            raise AuthRequiredError()

        admin_user = self._users.get_by_id(admin_session.admin_user_id)
        if admin_user is None or not admin_user.is_active:
            raise AuthRequiredError()

        admin_session.last_seen_at = now
        self._session.add(admin_session)
        self._session.commit()
        return admin_user
