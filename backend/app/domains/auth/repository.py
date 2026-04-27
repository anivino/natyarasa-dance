from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.domains.auth.models import AdminSession, AdminUser


def normalize_email(email: str) -> str:
    return email.strip().lower()


class AdminUserRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_id(self, admin_user_id: str) -> AdminUser | None:
        return self._session.get(AdminUser, admin_user_id)

    def get_by_email(self, email: str) -> AdminUser | None:
        statement = select(AdminUser).where(AdminUser.email == normalize_email(email))
        return self._session.scalar(statement)

    def save(self, admin_user: AdminUser) -> AdminUser:
        admin_user.email = normalize_email(admin_user.email)
        self._session.add(admin_user)
        self._session.flush()
        return admin_user

    def email_exists(self, email: str) -> bool:
        return self.get_by_email(email) is not None


class AdminSessionRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, admin_session: AdminSession) -> AdminSession:
        self._session.add(admin_session)
        self._session.flush()
        return admin_session

    def get_by_token_hash(self, token_hash: str) -> AdminSession | None:
        statement = select(AdminSession).where(
            AdminSession.session_token_hash == token_hash
        )
        return self._session.scalar(statement)

    def revoke(self, admin_session: AdminSession, revoked_at: datetime) -> AdminSession:
        admin_session.revoked_at = revoked_at
        self._session.add(admin_session)
        self._session.flush()
        return admin_session
