import smtplib
from collections.abc import Generator
from datetime import UTC, datetime, timedelta
from email.message import EmailMessage

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from backend.app.db.base import Base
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
