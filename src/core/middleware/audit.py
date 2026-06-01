# =============================================================================
# ASSIGNMENT 4.6 — Audit Log Middleware  (Week 4)
# =============================================================================
# Spec:
#   • For every state-changing request (POST/PUT/PATCH/DELETE), create
#     an AuditLog row with: actor (user or api_key), organization,
#     method, path, status_code, ip, user_agent, request_id,
#     payload_hash (sha256 of body), timestamp.
#   • Do this for non-mutating requests too if DEBUG is on.
#   • Use an AsyncAtomic block (transaction.atomic + select_for_update)
#     if you read-then-write to avoid races.
#
# Hints:
#   • The model lives in src/apps/accounts/models.py (you add it).
#   • Wrap the write in try/except — never let audit failure break
#     a request, but log loudly.
#   • request_id: use request.headers.get("X-Request-ID") or generate
#     one with uuid.uuid4().
#
# Tests: src/apps/accounts/tests/test_audit.py
# =============================================================================

from __future__ import annotations

import hashlib
import logging
import uuid
from typing import Callable

from django.conf import settings
from django.http import HttpRequest, HttpResponse

logger = logging.getLogger("paybridge.audit")
MUTATING_METHODS = {"POST", "PUT", "PATCH", "DELETE"}


class AuditLogMiddleware:
    """Persist a row for every state-changing HTTP request."""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        response = self.get_response(request)
        try:
            self._maybe_log(request, response)
        except Exception:  # noqa: BLE001
            logger.exception("Audit log write failed; not blocking the response")
        return response

    def _maybe_log(self, request: HttpRequest, response: HttpResponse) -> None:
        should_log = request.method in MUTATING_METHODS or settings.DEBUG
        if not should_log:
            return

        # TODO(week-4, assignment 4.6): implement the AuditLog write.
        #
        # from apps.accounts.models import AuditLog
        # AuditLog.objects.create(
        #     actor_user=getattr(request, "user", None) if request.user.is_authenticated else None,
        #     api_key=getattr(request, "auth", None) if hasattr(request, "auth") else None,
        #     organization=getattr(request, "organization", None),
        #     method=request.method,
        #     path=request.path,
        #     status_code=response.status_code,
        #     ip=self._client_ip(request),
        #     user_agent=request.headers.get("User-Agent", ""),
        #     request_id=request.headers.get("X-Request-ID") or str(uuid.uuid4()),
        #     payload_hash=hashlib.sha256(request.body or b"").hexdigest(),
        # )
        return

    @staticmethod
    def _client_ip(request: HttpRequest) -> str:
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()
        return request.META.get("REMOTE_ADDR", "")
