import os

from backend.app.db.session import SessionLocal
from backend.app.domains.auth.models import AdminUser
from backend.app.domains.auth.repository import AdminUserRepository
from backend.app.domains.auth.security import PasswordHasher


EMAIL_ENV = "NATYARASA_BOOTSTRAP_ADMIN_EMAIL"
PASSWORD_ENV = "NATYARASA_BOOTSTRAP_ADMIN_PASSWORD"
DISPLAY_NAME_ENV = "NATYARASA_BOOTSTRAP_ADMIN_DISPLAY_NAME"


def bootstrap_admin() -> None:
    email = os.environ.get(EMAIL_ENV, "").strip()
    password = os.environ.get(PASSWORD_ENV, "")
    display_name = os.environ.get(DISPLAY_NAME_ENV, "Natyarasa Admin").strip()

    if not email or not password:
        print("Bootstrap admin skipped; email or password env var is not set.")
        return

    with SessionLocal() as session:
        users = AdminUserRepository(session)
        existing_admin = users.get_by_email(email)
        if existing_admin is not None:
            print(f"Bootstrap admin already exists: {existing_admin.email}")
            return

        admin = AdminUser(
            email=email,
            password_hash=PasswordHasher().hash(password),
            display_name=display_name or "Natyarasa Admin",
            is_active=True,
        )
        users.save(admin)
        session.commit()
        print(f"Bootstrap admin created: {admin.email}")


if __name__ == "__main__":
    bootstrap_admin()
