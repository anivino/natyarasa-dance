import smtplib
from collections.abc import Generator
from datetime import UTC, datetime, timedelta
from email.message import EmailMessage

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from backend.app.db.base import Base
from backend.app.domains.school_operations import delivery
from backend.app.domains.school_operations.delivery import send_due_emails
from backend.app.domains.school_operations.models import CommunicationReminder

NOW = datetime(2026, 12, 5, 18, 0, tzinfo=UTC)
SENDER = "Natyarasa School Of Arts <info@natyarasa.co.uk>"


@pytest.fixture()
def session() -> Generator[Session, None, None]:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as db_session:
        yield db_session


def queue(
    session: Session,
    recipient: str = "parent@example.com",
    channel: str = "email",
    subject: str = "Class reminder",
    scheduled_for: datetime | None = None,
) -> CommunicationReminder:
    reminder = CommunicationReminder(
        channel=channel,
        recipient=recipient,
        subject=subject,
        message="See you on Saturday.",
        status="ready_to_send",
        scheduled_for=scheduled_for,
    )
    session.add(reminder)
    session.commit()
    return reminder


def test_due_email_is_sent_and_marked_sent(session: Session) -> None:
    reminder = queue(session)
    outbox: list[EmailMessage] = []

    assert send_due_emails(session, SENDER, outbox.append, NOW) == 1

    assert [(m["From"], m["To"], m["Subject"]) for m in outbox] == [
        (SENDER, "parent@example.com", "Class reminder")
    ]
    assert outbox[0].get_content().strip() == "See you on Saturday."
    assert reminder.status == "sent"
    assert reminder.sent_at is not None


def test_future_and_whatsapp_messages_are_left_alone(session: Session) -> None:
    later = queue(session, scheduled_for=NOW + timedelta(hours=1))
    whatsapp = queue(session, channel="whatsapp", recipient="+447700900000")
    outbox: list[EmailMessage] = []

    assert send_due_emails(session, SENDER, outbox.append, NOW) == 0

    assert outbox == []
    assert (later.status, whatsapp.status) == ("ready_to_send", "ready_to_send")


def test_unreachable_server_keeps_every_message_queued(session: Session) -> None:
    first = queue(session)
    second = queue(session, recipient="other@example.com")

    def server_down(message: EmailMessage) -> None:
        raise ConnectionRefusedError("SMTP server unreachable")

    with pytest.raises(ConnectionRefusedError):
        send_due_emails(session, SENDER, server_down, NOW)

    assert (first.status, second.status) == ("ready_to_send", "ready_to_send")


def test_undeliverable_messages_fail_and_the_rest_still_go(session: Session) -> None:
    refused = queue(session, recipient="gone@example.com")
    broken_subject = queue(session, subject="Line one\nLine two")
    fine = queue(session)
    outbox: list[EmailMessage] = []

    def send(message: EmailMessage) -> None:
        if message["To"] == "gone@example.com":
            raise smtplib.SMTPRecipientsRefused({"gone@example.com": (550, b"No such user")})
        outbox.append(message)

    assert send_due_emails(session, SENDER, send, NOW) == 1

    assert (refused.status, broken_subject.status, fine.status) == ("failed", "failed", "sent")
    assert len(outbox) == 1


def refuse(code: int):
    def send(message: EmailMessage) -> None:
        raise smtplib.SMTPRecipientsRefused({message["To"]: (code, b"Try again later")})

    return send


def test_temporary_refusal_keeps_the_message_queued(session: Session) -> None:
    # Mail servers often greylist a new sender with a 4xx code and expect a retry.
    greylisted = queue(session)

    assert send_due_emails(session, SENDER, refuse(450), NOW) == 0

    assert greylisted.status == "ready_to_send"


def test_temporarily_refused_messages_do_not_hold_up_newer_ones(
    session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(delivery, "BATCH_SIZE", 1)
    older = queue(session, recipient="greylisted@example.com")
    newer = queue(session, recipient="parent@example.com")
    older.updated_at = NOW - timedelta(hours=2)
    newer.updated_at = NOW - timedelta(hours=1)
    session.commit()
    outbox: list[EmailMessage] = []

    send_due_emails(session, SENDER, refuse(451), NOW)
    send_due_emails(session, SENDER, outbox.append, NOW + timedelta(minutes=1))

    assert [m["To"] for m in outbox] == ["parent@example.com"]
    assert (older.status, newer.status) == ("ready_to_send", "sent")
