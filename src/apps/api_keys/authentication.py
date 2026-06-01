# =============================================================================
# ASSIGNMENT 2.5 — DRF Authentication class  (Week 2)
# =============================================================================
# Reads `Authorization: Bearer sk_test_xxx` and resolves it to a
# (User, APIKey) tuple using APIKey.authenticate().
#
# Acceptance criteria:
# - `authenticate(request)` returns (user, api_key) on success.
# - Sets `request.organization` to the key's organization.
# - On missing/invalid header: returns None (let other auth classes try).
# - On revoked/expired key: raises AuthenticationFailed.
# - On valid but no User (server-to-server): returns (None, api_key).
# =============================================================================

from __future__ import annotations

from typing import Any

from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from apps.accounts.models import Membership
from apps.api_keys.models import APIKey


class APIKeyAuthentication(BaseAuthentication):
    """Bearer-token authentication backed by the APIKey model.

    Use this for service-to-service calls. For end-user browser
    sessions, prefer SimpleJWT.
    """

    keyword = "Bearer"

    def authenticate(self, request) -> tuple[Any, APIKey] | None:
        # TODO(week-2, assignment 2.5): implement.
        #
        #   1. header = request.headers.get("Authorization", "")
        #   2. parts = header.split()
        #   3. If len != 2 or parts[0] != self.keyword: return None
        #   4. raw = parts[1]
        #   5. key = APIKey.authenticate(raw)
        #   6. If key is None: raise AuthenticationFailed("Invalid API key.")
        #   7. If not key.is_active: raise AuthenticationFailed("API key revoked or expired.")
        #   8. request.organization = key.organization
        #   9. owner = key.organization.memberships.filter(role="owner").first()
        #  10. user = owner.user if owner else None
        #  11. return (user, key)
        return None

    def authenticate_header(self, request) -> str:
        return self.keyword
