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


def login(client: TestClient) -> None:
    response = client.post(
        "/api/auth/login",
        json={"email": "admin@example.com", "password": "secret"},
    )
    assert response.status_code == 200


def create_student(client: TestClient, first_name: str = "Anaya") -> str:
    response = client.post(
        "/api/admin/school/students",
        json={"first_name": first_name, "last_name": "Rao"},
    )
    assert response.status_code == 200
    return response.json()["id"]


def create_payment_option(client: TestClient, name: str = "Monthly Plan") -> str:
    response = client.post(
        "/api/admin/payments/options",
        json={"name": name, "description": "Manual tracking option"},
    )
    assert response.status_code == 200
    return response.json()["id"]


def create_payment_period(client: TestClient, label: str = "April 2026") -> str:
    response = client.post(
        "/api/admin/payments/periods",
        json={
            "label": label,
            "period_type": "month",
            "start_date": "2026-04-01",
            "end_date": "2026-04-30",
        },
    )
    assert response.status_code == 200
    return response.json()["id"]


def test_payment_routes_require_authentication(client: TestClient) -> None:
    response = client.get("/api/admin/payments/summary")

    assert response.status_code == 401
    assert response.json()["detail"]["error"]["code"] == "AUTH_REQUIRED"


def test_payment_options_can_be_created_updated_listed_and_archived(
    client: TestClient,
) -> None:
    login(client)
    option_id = create_payment_option(client)

    update_response = client.patch(
        f"/api/admin/payments/options/{option_id}",
        json={"name": "Term Plan"},
    )
    active_response = client.get("/api/admin/payments/options")
    archive_response = client.post(f"/api/admin/payments/options/{option_id}/archive")
    active_after_archive_response = client.get("/api/admin/payments/options")
    all_response = client.get("/api/admin/payments/options?active_only=false")

    assert update_response.status_code == 200
    assert update_response.json()["name"] == "Term Plan"
    assert len(active_response.json()["payment_options"]) == 1
    assert archive_response.status_code == 200
    assert archive_response.json()["status"] == "archived"
    assert active_after_archive_response.json()["payment_options"] == []
    assert len(all_response.json()["payment_options"]) == 1


def test_payment_periods_validate_date_ranges(client: TestClient) -> None:
    login(client)

    response = client.post(
        "/api/admin/payments/periods",
        json={
            "label": "Bad Period",
            "period_type": "month",
            "start_date": "2026-05-31",
            "end_date": "2026-05-01",
        },
    )

    assert response.status_code == 422


def test_student_payment_upsert_updates_current_status_and_summary(
    client: TestClient,
) -> None:
    login(client)
    student_id = create_student(client)
    option_id = create_payment_option(client)
    period_id = create_payment_period(client)

    create_response = client.post(
        "/api/admin/payments/student-payments",
        json={
            "student_id": student_id,
            "payment_period_id": period_id,
            "payment_option_id": option_id,
            "amount_due": "50.00",
            "status": "pending",
        },
    )
    update_response = client.post(
        "/api/admin/payments/student-payments",
        json={
            "student_id": student_id,
            "payment_period_id": period_id,
            "payment_option_id": option_id,
            "amount_due": "50.00",
            "amount_paid": "50.00",
            "status": "paid",
            "paid_on": "2026-04-15",
        },
    )
    list_response = client.get(
        f"/api/admin/payments/student-payments?student_id={student_id}"
    )
    summary_response = client.get(f"/api/admin/payments/summary?payment_period_id={period_id}")

    assert create_response.status_code == 200
    assert create_response.json()["status"] == "pending"
    assert update_response.status_code == 200
    assert update_response.json()["id"] == create_response.json()["id"]
    assert update_response.json()["status"] == "paid"
    assert len(list_response.json()["student_payments"]) == 1
    assert summary_response.json() == {
        "paid_count": 1,
        "pending_count": 0,
        "overdue_count": 0,
        "total_count": 1,
    }


def test_student_payment_rejects_archived_student_period_and_option(
    client: TestClient,
) -> None:
    login(client)
    student_id = create_student(client)
    option_id = create_payment_option(client)
    period_id = create_payment_period(client)

    archive_option_response = client.post(
        f"/api/admin/payments/options/{option_id}/archive"
    )
    archived_option_response = client.post(
        "/api/admin/payments/student-payments",
        json={
            "student_id": student_id,
            "payment_period_id": period_id,
            "payment_option_id": option_id,
            "status": "pending",
        },
    )
    archive_period_response = client.post(
        f"/api/admin/payments/periods/{period_id}/archive"
    )
    archived_period_response = client.post(
        "/api/admin/payments/student-payments",
        json={
            "student_id": student_id,
            "payment_period_id": period_id,
            "status": "pending",
        },
    )
    archive_student_response = client.post(f"/api/admin/school/students/{student_id}/archive")
    archived_student_response = client.post(
        "/api/admin/payments/student-payments",
        json={
            "student_id": student_id,
            "payment_period_id": create_payment_period(client, "May 2026"),
            "status": "pending",
        },
    )

    assert archive_option_response.status_code == 200
    assert archived_option_response.status_code == 409
    assert archive_period_response.status_code == 200
    assert archived_period_response.status_code == 409
    assert archive_student_response.status_code == 200
    assert archived_student_response.status_code == 409


def test_payment_changes_record_who_changed_what_and_when(client: TestClient) -> None:
    login(client)
    student_id = create_student(client)
    period_id = create_payment_period(client)
    created = client.post(
        "/api/admin/payments/student-payments",
        json={
            "student_id": student_id,
            "payment_period_id": period_id,
            "amount_due": "45",
            "status": "pending",
        },
    )
    payment_id = created.json()["id"]
    client.patch(
        f"/api/admin/payments/student-payments/{payment_id}",
        json={"status": "paid", "amount_paid": "45.00", "paid_on": "2026-12-01"},
    )
    # Saving the same values again is not a change.
    client.patch(
        f"/api/admin/payments/student-payments/{payment_id}",
        json={"status": "paid", "amount_due": "45.00"},
    )
    listed = client.get(
        f"/api/admin/payments/student-payments?student_id={student_id}"
    ).json()["student_payments"][0]

    latest, first = listed["changes"]
    assert latest["changed_by"] == "Natyarasa Admin"
    assert latest["changes"] == {
        "status": ["pending", "paid"],
        "amount_paid": [None, "45.00"],
        "paid_on": [None, "2026-12-01"],
    }
    assert first["changes"]["status"] == [None, "pending"]
    assert first["changes"]["amount_due"] == [None, "45.00"]
    assert latest["created_at"] >= first["created_at"]
