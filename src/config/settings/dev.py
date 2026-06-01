"""Development settings.

Inherits from base.py. Adds:
- DEBUG = True
- Django Debug Toolbar
- Console email backend
- More permissive CORS
- Lower throttle rates
"""
from .base import *  # noqa: F401, F403

DEBUG = True
ALLOWED_HOSTS = ["*"]  # safe in dev only

# Email (writes to console)
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Debug Toolbar
INSTALLED_APPS = list(INSTALLED_APPS) + ["debug_toolbar"]  # type: ignore[name-defined]
MIDDLEWARE = [  # type: ignore[name-defined]
    "debug_toolbar.middleware.DebugToolbarMiddleware",
    *MIDDLEWARE,  # type: ignore[name-defined]
]
DEBUG_TOOLBAR_CONFIG = {
    "SHOW_TOOLBAR_CALLBACK": lambda request: True,  # show for all
}

# More permissive CORS for local dev
CORS_ALLOW_ALL_ORIGINS = True

# Lower throttle so dev isn't painful
REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"] = {  # type: ignore[index]
    "anon": "600/min",
    "user": "6000/min",
    "api_key": "6000/min",
}

# Allow DRF browsable API in dev
REST_FRAMEWORK["DEFAULT_RENDERER_CLASSES"] = [  # type: ignore[index]
    "rest_framework.renderers.JSONRenderer",
    "rest_framework.renderers.BrowsableAPIRenderer",
]

# Use console Sentry (no-op)
import sentry_sdk  # noqa: E402
sentry_sdk.init(dsn=None)
