"""Sends queued email reminders (announcements, class reminders, portal invites).

WhatsApp messages are not sent from here: the admin opens and sends them by hand
from the outbox, then marks them sent.
"""

import smtplib
from collections.abc import Callable
from datetime import datetime
from email.message import EmailMessage

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from backend.app.core.config import Settings
from backend.app.domains.school_operations.models import CommunicationReminder

BATCH_SIZE = 50


def send_due_emails(
    session: Session,
    sender_from: str,
    send: Callable[[EmailMessage], None],
    now: datetime,
) -> int:
    """Send due emails one by one; return how many were sent.

    A message that can never be delivered as written is marked failed. One the
    server refuses for now (4xx, e.g. greylisting) stays queued and moves to the
    back. Any other error (server down, bad credentials) is raised and leaves the
    rest queued.
    """
    due = session.scalars(
        select(CommunicationReminder)
        .where(
            CommunicationReminder.channel == "email",
            CommunicationReminder.status == "ready_to_send",
            or_(
                CommunicationReminder.scheduled_for.is_(None),
                CommunicationReminder.scheduled_for <= now,
            ),
        )
        # Least recently tried first, so retried messages don't hold up new ones.
        .order_by(CommunicationReminder.updated_at)
        .limit(BATCH_SIZE)
    ).all()

    sent = 0
    for reminder in due:
        try:
            message = EmailMessage()
            message["From"] = sender_from
            message["To"] = reminder.recipient
            message["Subject"] = reminder.subject
            message.set_content(reminder.message)
            send(message)
        except smtplib.SMTPRecipientsRefused as error:
            if all(code >= 500 for code, _ in error.recipients.values()):
                reminder.status = "failed"
            else:
                reminder.updated_at = now  # temporary refusal: retry later
        except ValueError:
            # A header the email library refuses (e.g. a line break).
            reminder.status = "failed"
        else:
            reminder.status = "sent"
            reminder.sent_at = now
            sent += 1
        session.commit()
    return sent


def smtp_send(settings: Settings) -> Callable[[EmailMessage], None]:
    """Sender for the configured SMTP server: implicit TLS on 465, STARTTLS otherwise."""

    def send(message: EmailMessage) -> None:
        if settings.smtp_port == 465:
            smtp = smtplib.SMTP_SSL(settings.smtp_host, settings.smtp_port, timeout=30)
        else:
            smtp = smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=30)
        with smtp:
            if settings.smtp_port != 465:
                smtp.starttls()
            if settings.smtp_username:
                smtp.login(settings.smtp_username, settings.smtp_password or "")
            smtp.send_message(message)

    return send
