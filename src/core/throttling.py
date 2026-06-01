"""DRF throttle classes."""
from __future__ import annotations

from rest_framework.throttling import SimpleRateThrottle


class APIKeyRateThrottle(SimpleRateThrottle):
    """Per-API-key throttle bucket, independent of user bucket."""

    scope = "api_key"

    def get_cache_key(self, request, view) -> str | None:
        auth = request.auth
        if auth is None or not hasattr(auth, "id"):
            return None
        return self.cache_format % {"scope": self.scope, "ident": str(auth.id)}
