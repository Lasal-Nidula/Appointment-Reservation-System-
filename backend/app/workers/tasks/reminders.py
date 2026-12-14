"""Appointment reminder tasks.

OWNER: Student 4 - feature/appointments
Foundation placeholder only: no scheduling, SMTP delivery or business rules are
implemented yet. Do not schedule this task until the implementation is complete.
"""

from __future__ import annotations

import logging

from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(
    name="appointments.send_appointment_reminder",
    bind=True,
    max_retries=3,
    default_retry_delay=60,
)
def send_appointment_reminder(self, appointment_id: str) -> dict[str, str]:
    """Placeholder reminder task to be implemented by Student 4."""

    logger.info("Reminder placeholder invoked for appointment %s", appointment_id)
    return {"appointment_id": appointment_id, "status": "not_implemented"}
