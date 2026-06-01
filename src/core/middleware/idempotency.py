# =============================================================================
# ASSIGNMENT 3.4 — Idempotency Middleware  (Week 3)
# =============================================================================
# Spec:
#   • For any mutating request (POST/PUT/PATCH/DELETE) with an
#     "Idempotency-Key" header, look up the key in Redis.
#   • If found AND the stored request fingerprint matches: replay the
#     stored response (status, headers, body).
#   • If found AND the fingerprint DOESN'T match: return 409
#     IdempotencyConflict (use core.exceptions.IdempotencyConflict).
#   • If not found: pass through; after the view runs, store the
#     response under the key with a 24h TTL.
#
# Hints:
#   • The fingerprint is SHA-256 of (method, path, body). Use
#     hashlib.sha256(...).hexdigest().
#   • Stash the response body *before* Django closes the response.
#   • Tests live in src/apps/payments/tests/test_idempotency.py
#
# Debugging exercise: see docs/DEBUGGING.md "Symptom → cause" cheatsheet,
# the IntegrityError row. The race condition test in conftest.py
# (test_concurrent_idempotency) will fail until you use Redis SETNX
# to win the race exactly once.
#
# Recruiter signal: this is THE pattern every payments engineer
# knows. Getting it right (and explaining why) is interview gold.
# =============================================================================

from __future__ import annotations

import hashlib
import json
from typing import Callable

from django.core.cache import cache
from django.http import HttpRequest, HttpResponse

from core.exceptions import IdempotencyConflict

IDEMPOTENCY_HEADER = "Idempotency-Key"
MUTATING_METHODS = {"POST", "PUT", "PATCH", "DELETE"}
CACHE_TTL_SECONDS = 60 * 60 * 24  # 24h


def _fingerprint(request: HttpRequest) -> str:
    """Return a stable hash of the request's "logical payload"."""
    body = request.body or b""
    payload = f"{request.method}:{request.path}:{body.decode('utf-8', errors='replace')}"
    return hashlib.sha256(payload.encode()).hexdigest()


class IdempotencyMiddleware:
    """Cache and replay responses for requests carrying Idempotency-Key."""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        if request.method not in MUTATING_METHODS:
            return self.get_response(request)
        key = request.headers.get(IDEMPOTENCY_HEADER)
        if not key:
            return self.get_response(request)

        # TODO(week-3, assignment 3.4): implement the cache lookup + replay.
        #
        # Pseudocode:
        #   1. Compute the fingerprint.
        #   2. cache_key = f"idempotency:{key}"
        #   3. existing = cache.get(cache_key)
        #   4. If existing:
        #        if existing["fingerprint"] != fingerprint: raise IdempotencyConflict
        #        return HttpResponse(existing["body"], status=existing["status"], headers=existing["headers"])
        #   5. response = self.get_response(request)
        #   6. cache.set(cache_key, {"fingerprint": ..., "body": response.content, ...}, CACHE_TTL_SECONDS)
        #   7. return response
        raise NotImplementedError("IdempotencyMiddleware — see assignment 3.4")
