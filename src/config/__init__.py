"""PayBridge Django project package.

Imports the Celery app so that @shared_task works on import.
"""
from .celery import app as celery_app

__all__ = ("celery_app",)
