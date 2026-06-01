"""Domain exception hierarchy and DRF exception handler.

All app code raises subclasses of `DomainError`. The custom handler in
REST_FRAMEWORK["EXCEPTION_HANDLER"] maps them to consistent JSON
responses.

Error envelope (all API errors):
    {
      "error": {
        "code": "invalid_state_transition",
        "message": "Cannot transition from 'succeeded' to 'requires_payment_method'",
        "details": { ... }                # optional
      }
    }
"""
from __future__ import annotations

from typing import Any

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_default_handler


class DomainError(Exception):
    """Base class for all domain-level errors.

    Subclasses set `code` (machine-readable) and `http_status`. They
    may set `message` and `details`.
    """

    code: str = "domain_error"
    http_status: int = status.HTTP_400_BAD_REQUEST
    message: str = "Domain error"

    def __init__(self, message: str | None = None, *, details: dict[str, Any] | None = None) -> None:
        self.message = message or self.message
        self.details = details or {}
        super().__init__(self.message)


class NotFound(DomainError):
    code = "not_found"
    http_status = status.HTTP_404_NOT_FOUND
    message = "Resource not found"


class InvalidStateTransition(DomainError):
    code = "invalid_state_transition"
    http_status = status.HTTP_409_CONFLICT
    message = "Invalid state transition"


class PermissionDenied(DomainError):
    code = "permission_denied"
    http_status = status.HTTP_403_FORBIDDEN
    message = "Permission denied"


class AuthenticationFailed(DomainError):
    code = "authentication_failed"
    http_status = status.HTTP_401_UNAUTHORIZED
    message = "Authentication failed"


class ValidationFailed(DomainError):
    code = "validation_failed"
    http_status = status.HTTP_422_UNPROCESSABLE_ENTITY
    message = "Validation failed"


class IdempotencyConflict(DomainError):
    """Same Idempotency-Key reused with a different request body."""
    code = "idempotency_conflict"
    http_status = status.HTTP_409_CONFLICT
    message = "Idempotency key reused with a different payload"


class WebhookDeliveryFailed(DomainError):
    code = "webhook_delivery_failed"
    http_status = status.HTTP_502_BAD_GATEWAY
    message = "Webhook delivery failed"


def domain_exception_handler(exc: Exception, context: dict[str, Any]) -> Response | None:
    """DRF exception handler that wraps everything in a consistent envelope."""
    if isinstance(exc, DomainError):
        return Response(
            {
                "error": {
                    "code": exc.code,
                    "message": exc.message,
                    "details": exc.details,
                }
            },
            status=exc.http_status,
        )
    # Fall back to DRF default for validation, auth, throttle, etc.
    response = drf_default_handler(exc, context)
    if response is None:
        return None
    # Re-wrap DRF's default error payload in the same envelope.
    original = response.data
    response.data = {
        "error": {
            "code": _drf_code(exc),
            "message": _drf_message(exc, original),
            "details": original if isinstance(original, (dict, list)) else {},
        }
    }
    return response


def _drf_code(exc: Exception) -> str:
    name = type(exc).__name__
    return "".join(["_" + c.lower() if c.isupper() else c for c in name]).lstrip("_")


def _drf_message(exc: Exception, data: Any) -> str:
    if isinstance(data, dict) and "detail" in data:
        return str(data["detail"])
    return str(exc) or "Error"
