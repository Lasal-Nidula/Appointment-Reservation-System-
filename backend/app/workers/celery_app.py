"""Celery application configuration.

Redis is the broker and result backend. Start the worker with:

    celery -A app.workers.celery_app.celery_app worker --loglevel=info

The foundation wires scheduling infrastructure only. Reminder emails and other
jobs belong to Student 4 (feature/appointments) and Student 2 (transactional
email templates).
"""

from __future__ import annotations

from celery import Celery

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "booksync",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.workers.tasks.reminders"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,
    task_soft_time_limit=240,
    broker_connection_retry_on_startup=True,
    worker_max_tasks_per_child=200,
)

# Populated by Student 4 together with the reminder task implementation.
celery_app.conf.beat_schedule = {}
