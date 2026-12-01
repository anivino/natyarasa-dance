"""Background jobs, run as `python -m backend.app.worker` (the `worker` Compose service).

Every minute: send queued emails, when outgoing email is set up.
"""

import logging
import time
from datetime import UTC, datetime

from backend.app.core.config import get_settings
from backend.app.db.session import SessionLocal
from backend.app.domains.school_operations.delivery import send_due_emails, smtp_send

log = logging.getLogger("natyarasa.worker")
POLL_SECONDS = 60


def run_once() -> None:
    settings = get_settings()
    if not settings.email_enabled:
        return
    with SessionLocal() as session:
        sent = send_due_emails(
            session, settings.smtp_from, smtp_send(settings), datetime.now(UTC)
        )
    if sent:
        log.info("Sent %d email(s).", sent)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    if get_settings().email_enabled:
        log.info("Worker started; sending queued emails every %ds.", POLL_SECONDS)
    else:
        log.warning(
            "Worker started, but email is not set up "
            "(NATYARASA_SMTP_HOST and NATYARASA_SMTP_FROM); emails stay queued."
        )
    while True:
        try:
            run_once()
        except Exception:
            # Server down or bad credentials: messages stay queued for the next round.
            log.exception("Sending emails failed; will retry in %ds.", POLL_SECONDS)
        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    main()
