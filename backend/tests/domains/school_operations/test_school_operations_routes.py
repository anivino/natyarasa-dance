from collections.abc import Generator
from urllib.parse import parse_qs, urlparse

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


def claim_portal(client: TestClient, student_id: str, password: str) -> None:
    """Issue a portal invite as the signed-in admin, then claim it as the student."""
    invite = client.post(
        f"/api/admin/school/students/{student_id}/portal-invite",
        json={"base_url": "https://www.natyarasa.co.uk", "channels": ["email"]},
    )
    assert invite.status_code == 200, invite.text
    token = parse_qs(urlparse(invite.json()["invite_url"]).query)["token"][0]
    claim = client.post("/api/student/claim", json={"token": token, "password": password})
    assert claim.status_code == 200, claim.text


def create_program(client: TestClient, title: str = "Bharatanatyam Foundations") -> str:
    response = client.post(
        "/api/admin/school/programs",
        json={"title": title, "level": "Beginner", "age_group": "Children"},
    )
    assert response.status_code == 200
    return response.json()["id"]


def create_dance_option(client: TestClient, name: str = "Bharatanatyam") -> str:
    response = client.post(
        "/api/admin/school/dance-options",
        json={"name": name, "description": "Classical dance option"},
    )
    assert response.status_code == 200
    return response.json()["id"]


def create_class(
    client: TestClient,
    program_id: str | None = None,
    dance_option_id: str | None = None,
) -> str:
    response = client.post(
        "/api/admin/school/classes",
        json={
            "name": "Saturday Juniors",
            "schedule_label": "Saturdays 10:00",
            "capacity": 20,
            "program_id": program_id,
            "dance_option_id": dance_option_id,
        },
    )
    assert response.status_code == 200
    return response.json()["id"]


def test_school_operations_routes_require_authentication(client: TestClient) -> None:
    response = client.get("/api/admin/school/summary")

    assert response.status_code == 401
    assert response.json()["detail"]["error"]["code"] == "AUTH_REQUIRED"


def test_public_class_enquiry_creates_follow_up_reminders(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/public/school/enquiries",
        json={
            "student_name": "Isha Kumar",
            "guardian_name": "Anita Kumar",
            "contact_email": "isha@example.com",
            "contact_phone": "555-0111",
            "interested_class": "Bharatanatyam foundations",
        },
    )
    login(client)
    enquiries_response = client.get("/api/admin/school/enquiries")
    reminders_response = client.get("/api/admin/school/reminders")

    assert response.status_code == 200
    assert response.json()["status"] == "new"
    assert len(enquiries_response.json()["enquiries"]) == 1
    assert len(reminders_response.json()["reminders"]) == 2


def test_programs_can_be_created_updated_listed_and_archived(
    client: TestClient,
) -> None:
    login(client)
    program_id = create_program(client)

    update_response = client.patch(
        f"/api/admin/school/programs/{program_id}",
        json={"title": "Bharatanatyam Level 1"},
    )
    active_response = client.get("/api/admin/school/programs")
    archive_response = client.post(f"/api/admin/school/programs/{program_id}/archive")
    active_after_archive_response = client.get("/api/admin/school/programs")
    all_response = client.get("/api/admin/school/programs?active_only=false")

    assert update_response.status_code == 200
    assert update_response.json()["title"] == "Bharatanatyam Level 1"
    assert len(active_response.json()["programs"]) == 1
    assert archive_response.status_code == 200
    assert archive_response.json()["status"] == "archived"
    assert active_after_archive_response.json()["programs"] == []
    assert len(all_response.json()["programs"]) == 1


def test_dance_option_duplicate_names_are_rejected(client: TestClient) -> None:
    login(client)
    create_dance_option(client, name="Kuchipudi")

    response = client.post(
        "/api/admin/school/dance-options",
        json={"name": " kuchipudi "},
    )

    assert response.status_code == 409
    assert response.json()["detail"]["error"]["code"] == "SCHOOL_DUPLICATE_DANCE_OPTION"


def test_students_classes_assignments_and_summary_counts(client: TestClient) -> None:
    login(client)
    program_id = create_program(client)
    dance_option_id = create_dance_option(client)
    class_id = create_class(
        client,
        program_id=program_id,
        dance_option_id=dance_option_id,
    )

    student_response = client.post(
        "/api/admin/school/students",
        json={
            "first_name": "Anaya",
            "last_name": "Rao",
            "contact_email": "anaya@example.com",
            "assignments": [{"class_id": class_id, "program_id": program_id}],
        },
    )
    student_id = student_response.json()["id"]
    summary_response = client.get("/api/admin/school/summary")
    archive_response = client.post(f"/api/admin/school/classes/{class_id}/archive")
    assign_archived_response = client.post(
        f"/api/admin/school/students/{student_id}/assignments",
        json={"class_id": class_id},
    )
    consent_forms_response = client.get("/api/admin/school/consent-forms")
    reminders_response = client.get("/api/admin/school/reminders")

    assert student_response.status_code == 200
    assert student_response.json()["assignments"][0]["class_id"] == class_id
    assert summary_response.status_code == 200
    assert summary_response.json() == {
        "active_student_count": 1,
        "active_class_count": 1,
        "active_program_count": 1,
    }
    assert archive_response.status_code == 200
    assert assign_archived_response.status_code == 409
    assert (
        assign_archived_response.json()["detail"]["error"]["code"]
        == "SCHOOL_ARCHIVED_REFERENCE"
    )
    assert consent_forms_response.status_code == 200
    assert len(consent_forms_response.json()["consent_forms"]) == 1
    assert reminders_response.status_code == 200
    assert len(reminders_response.json()["reminders"]) == 1


def test_attendance_records_can_be_upserted_and_filtered(client: TestClient) -> None:
    login(client)
    class_id = create_class(client)
    student_response = client.post(
        "/api/admin/school/students",
        json={"first_name": "Maya", "last_name": "Iyer"},
    )
    student_id = student_response.json()["id"]

    create_response = client.post(
        "/api/admin/school/attendance",
        json={
            "student_id": student_id,
            "class_id": class_id,
            "session_date": "2026-04-27",
            "status": "present",
        },
    )
    upsert_response = client.post(
        "/api/admin/school/attendance",
        json={
            "student_id": student_id,
            "class_id": class_id,
            "session_date": "2026-04-27",
            "status": "late",
            "notes": "Arrived after warm-up.",
        },
    )
    list_response = client.get(
        f"/api/admin/school/attendance?student_id={student_id}&class_id={class_id}"
    )
    invalid_response = client.post(
        "/api/admin/school/attendance",
        json={
            "student_id": student_id,
            "class_id": class_id,
            "session_date": "2026-04-28",
            "status": "unknown",
        },
    )

    assert create_response.status_code == 200
    assert upsert_response.status_code == 200
    assert upsert_response.json()["id"] == create_response.json()["id"]
    assert upsert_response.json()["status"] == "late"
    assert len(list_response.json()["attendance_records"]) == 1
    assert invalid_response.status_code == 422


def test_class_reminders_create_email_and_whatsapp_outbox(
    client: TestClient,
) -> None:
    login(client)
    class_id = create_class(client)
    student_response = client.post(
        "/api/admin/school/students",
        json={
            "first_name": "Meera",
            "last_name": "Patel",
            "contact_email": "meera@example.com",
            "contact_phone": "+447700900123",
            "assignments": [{"class_id": class_id}],
        },
    )

    response = client.post(
        "/api/admin/school/reminders/class",
        json={
            "class_id": class_id,
            "session_date": "2026-05-02",
            "channels": ["email", "whatsapp"],
            "subject": "Class reminder",
            "message": "Please arrive ten minutes early.",
        },
    )

    assert student_response.status_code == 200
    assert response.status_code == 200
    assert response.json()["created_count"] == 2
    assert response.json()["skipped_count"] == 0
    assert {item["channel"] for item in response.json()["reminders"]} == {
        "email",
        "whatsapp",
    }


def test_announcements_can_target_selected_students(
    client: TestClient,
) -> None:
    login(client)
    student_response = client.post(
        "/api/admin/school/students",
        json={
            "first_name": "Kavya",
            "contact_email": "kavya@example.com",
        },
    )
    student_id = student_response.json()["id"]

    response = client.post(
        "/api/admin/school/reminders/announcements",
        json={
            "audience": "students",
            "student_ids": [student_id],
            "channels": ["email"],
            "category": "payment",
            "subject": "Payment reminder",
            "message": "Please check your student portal for outstanding fees.",
        },
    )

    assert student_response.status_code == 200
    assert response.status_code == 200
    assert response.json()["created_count"] == 1
    reminder = response.json()["reminders"][0]
    assert reminder["student_id"] == student_id
    assert reminder["channel"] == "email"
    assert reminder["status"] == "ready_to_send"
    assert "Announcement type: payment" in reminder["message"]


def test_student_portal_lists_attendance_with_counts_and_terms(
    client: TestClient,
) -> None:
    login(client)
    class_id = create_class(client)
    student_response = client.post(
        "/api/admin/school/students",
        json={
            "first_name": "Leela",
            "last_name": "Nair",
            "contact_email": "leela@example.com",
        },
    )
    student_id = student_response.json()["id"]
    for session_date, status in [
        ("2026-04-27", "present"),
        ("2026-05-04", "absent"),
    ]:
        response = client.post(
            "/api/admin/school/attendance",
            json={
                "student_id": student_id,
                "class_id": class_id,
                "session_date": session_date,
                "status": status,
            },
        )
        assert response.status_code == 200

    claim_portal(client, student_id, "Student@1234")
    attendance_response = client.get("/api/student/attendance")

    assert attendance_response.status_code == 200
    assert attendance_response.json()["attended_count"] == 1
    assert attendance_response.json()["missed_count"] == 1
    assert attendance_response.json()["attendance_records"][0]["term"] == "Term 3"


def test_student_self_registration_is_not_available(client: TestClient) -> None:
    # Knowing an enrolled student's email must not be enough to take over their portal.
    login(client)
    client.post(
        "/api/admin/school/students",
        json={"first_name": "Child", "contact_email": "parent@example.com"},
    )
    client.cookies.clear()

    response = client.post(
        "/api/student/register",
        json={
            "first_name": "Stranger",
            "contact_email": "parent@example.com",
            "password": "Stranger@1234",
        },
    )

    assert response.status_code == 404
    assert client.get("/api/student/me").status_code == 401


def test_admin_invite_allows_student_to_claim_portal_login(
    client: TestClient,
) -> None:
    login(client)
    student_response = client.post(
        "/api/admin/school/students",
        json={
            "first_name": "Isha",
            "contact_email": "isha-portal@example.com",
            "contact_phone": "+447700900456",
        },
    )
    student_id = student_response.json()["id"]
    invite_response = client.post(
        f"/api/admin/school/students/{student_id}/portal-invite",
        json={
            "base_url": "https://www.natyarasa.co.uk",
            "channels": ["email", "whatsapp"],
        },
    )
    invite_url = urlparse(invite_response.json()["invite_url"])
    token = parse_qs(invite_url.query)["token"][0]
    claim_response = client.post(
        "/api/student/claim",
        json={"token": token, "password": "Student@1234"},
    )
    login_response = client.post(
        "/api/student/login",
        json={"email": "isha-portal@example.com", "password": "Student@1234"},
    )
    reused_response = client.post(
        "/api/student/claim",
        json={"token": token, "password": "Another@1234"},
    )

    assert student_response.status_code == 200
    assert invite_response.status_code == 200
    assert invite_response.json()["created_count"] == 2
    # The student page that claims invites lives at /student; /student/claim is a 404.
    assert (invite_url.netloc, invite_url.path) == ("www.natyarasa.co.uk", "/student")
    assert claim_response.status_code == 200
    assert claim_response.json()["student"]["portal_enabled"] is True
    assert login_response.status_code == 200
    assert reused_response.status_code == 410


def test_siblings_sharing_an_email_can_each_sign_in(client: TestClient) -> None:
    login(client)
    ids = {}
    for name in ("Asha", "Bala", "Chitra"):
        email = "other@example.com" if name == "Chitra" else "family@example.com"
        response = client.post(
            "/api/admin/school/students", json={"first_name": name, "contact_email": email}
        )
        ids[name] = response.json()["id"]
    claim_portal(client, ids["Asha"], "Asha@12345")
    claim_portal(client, ids["Bala"], "Bala@12345")
    claim_portal(client, ids["Chitra"], "Chitra@1234")

    def sign_in(password: str, **extra: str):
        client.cookies.clear()
        return client.post(
            "/api/student/login",
            json={"email": "family@example.com", "password": password, **extra},
        )

    # Different passwords: each one opens its own child.
    assert sign_in("Asha@12345").json()["student"]["first_name"] == "Asha"
    assert sign_in("Bala@12345").json()["student"]["first_name"] == "Bala"
    assert sign_in("Wrong@12345").status_code == 401

    # Same password for both: the parent must pick, never silently get one child.
    login(client)
    claim_portal(client, ids["Bala"], "Asha@12345")
    choice = sign_in("Asha@12345")
    assert choice.status_code == 409
    students = choice.json()["detail"]["error"]["students"]
    assert sorted(student["name"] for student in students) == ["Asha", "Bala"]
    assert client.get("/api/student/me").status_code == 401
    picked = sign_in("Asha@12345", student_id=ids["Bala"])
    assert picked.status_code == 200
    assert picked.json()["student"]["first_name"] == "Bala"

    # A child may use the family email even though a sibling already does.
    client.cookies.clear()
    client.post("/api/student/login", json={"email": "other@example.com", "password": "Chitra@1234"})
    moved = client.patch("/api/student/me", json={"contact_email": "family@example.com"})
    assert moved.status_code == 200


def test_student_login_is_blocked_after_five_wrong_passwords(client: TestClient) -> None:
    login(client)
    student = client.post(
        "/api/admin/school/students",
        json={"first_name": "Leela", "contact_email": "leela-limit@example.com"},
    )
    claim_portal(client, student.json()["id"], "Leela@12345")
    client.cookies.clear()

    def attempt(password: str) -> int:
        return client.post(
            "/api/student/login",
            json={"email": "leela-limit@example.com", "password": password},
        ).status_code

    assert [attempt("Wrong@12345") for _ in range(5)] == [401] * 5
    assert attempt("Leela@12345") == 429


def test_whatsapp_message_can_be_marked_sent_by_hand(client: TestClient) -> None:
    login(client)
    student = client.post(
        "/api/admin/school/students",
        json={"first_name": "Isha", "contact_phone": "07700 900456"},
    )
    created = client.post(
        "/api/admin/school/reminders/announcements",
        json={
            "audience": "students",
            "student_ids": [student.json()["id"]],
            "channels": ["whatsapp"],
            "category": "schedule",
            "subject": "Hall change",
            "message": "Saturday's class is in Studio 2.",
        },
    )
    reminder_id = created.json()["reminders"][0]["id"]

    marked = client.patch(f"/api/admin/school/reminders/{reminder_id}", json={"status": "sent"})
    not_allowed = client.patch(
        f"/api/admin/school/reminders/{reminder_id}", json={"status": "ready_to_send"}
    )
    missing = client.patch("/api/admin/school/reminders/no-such-id", json={"status": "sent"})

    # No SMTP server is configured in tests, so the admin is told nothing goes out by itself.
    assert created.json()["email_delivery_enabled"] is False
    assert marked.status_code == 200
    assert marked.json()["status"] == "sent"
    assert marked.json()["sent_at"] is not None
    assert not_allowed.status_code == 422
    assert missing.status_code == 404


def test_teachers_can_be_created_updated_listed_and_archived(
    client: TestClient,
) -> None:
    login(client)

    create_response = client.post(
        "/api/admin/school/teachers",
        json={
            "first_name": "Priya",
            "last_name": "Menon",
            "email": "priya@example.com",
            "specialities": "Bharatanatyam, abhinaya",
        },
    )
    teacher_id = create_response.json()["id"]
    update_response = client.patch(
        f"/api/admin/school/teachers/{teacher_id}",
        json={"display_name": "Guru Priya", "phone": "555-0199"},
    )
    active_response = client.get("/api/admin/school/teachers")
    archive_response = client.post(f"/api/admin/school/teachers/{teacher_id}/archive")
    active_after_archive_response = client.get("/api/admin/school/teachers")
    all_response = client.get("/api/admin/school/teachers?active_only=false")

    assert create_response.status_code == 200
    assert create_response.json()["email"] == "priya@example.com"
    assert update_response.status_code == 200
    assert update_response.json()["display_name"] == "Guru Priya"
    assert update_response.json()["phone"] == "555-0199"
    assert len(active_response.json()["teachers"]) == 1
    assert archive_response.status_code == 200
    assert archive_response.json()["status"] == "archived"
    assert active_after_archive_response.json()["teachers"] == []
    assert len(all_response.json()["teachers"]) == 1


def test_grade_videos_can_be_managed(client: TestClient) -> None:
    login(client)

    create_response = client.post(
        "/api/admin/school/grade-videos",
        json={
            "title": "Grade 1 adavu practice",
            "grade": "Grade 1",
            "video_url": "https://example.com/video",
            "description": "Practice sequence",
        },
    )
    grade_video_id = create_response.json()["id"]
    update_response = client.patch(
        f"/api/admin/school/grade-videos/{grade_video_id}",
        json={"title": "Grade 1 practice"},
    )
    list_response = client.get("/api/admin/school/grade-videos")
    archive_response = client.post(
        f"/api/admin/school/grade-videos/{grade_video_id}/archive"
    )

    assert create_response.status_code == 200
    assert update_response.status_code == 200
    assert update_response.json()["title"] == "Grade 1 practice"
    assert len(list_response.json()["grade_videos"]) == 1
    assert archive_response.status_code == 200
    assert archive_response.json()["status"] == "archived"


def test_registration_creates_student_assignment_and_registration_record(
    client: TestClient,
) -> None:
    login(client)
    program_id = create_program(client)
    class_id = create_class(client, program_id=program_id)

    response = client.post(
        "/api/admin/school/registrations",
        json={
            "student": {
                "first_name": "Meera",
                "last_name": "Iyer",
                "guardian_name": "Priya Iyer",
                "contact_phone": "555-0100",
            },
            "requested_program_id": program_id,
            "requested_class_id": class_id,
            "notes": "Offline enquiry",
        },
    )
    student_id = response.json()["student"]["id"]
    registrations_response = client.get(
        f"/api/admin/school/students/{student_id}/registrations"
    )

    assert response.status_code == 200
    assert response.json()["student"]["assignments"][0]["class_id"] == class_id
    assert response.json()["registration_record"]["student_id"] == student_id
    assert registrations_response.status_code == 200
    assert len(registrations_response.json()["registration_records"]) == 1
