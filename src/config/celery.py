"""Celery application for PayBridge.

Reads CELERY_* settings from Django settings and autodiscovers tasks
in all installed apps (via apps.<name>.tasks modules).
"""
from __future__ import annotations

import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")

app = Celery("paybridge")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()


@app.task(bind=True, ignore_result=True)
def debug_task(self) -> None:  # pragma: no cover
    """Trivial task for sanity-checking the worker."""
    print(f"Request: {self.request!r}")
