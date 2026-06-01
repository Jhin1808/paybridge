# =============================================================================
# ASSIGNMENT 2.4 — API Key model  (Week 2)
# =============================================================================
# This is the most security-sensitive model in the project. Read the
# OWASP A02 notes in docs/SECURITY.md before implementing.
#
# Acceptance criteria:
# - The raw key (sk_test_xxx or sk_live_xxx) is generated once and
#   NEVER persisted. Only its SHA-256 hash + 12-char prefix are stored.
# - `hash(raw)` is a static method that returns the hex SHA-256.
# - `authenticate(raw)` is a class method that returns the matching
#   APIKey or None. It must use hmac.compare_digest, not ==.
# - `revoke()` is an instance method that sets revoked_at.
# - `is_active` returns True if not revoked and not past expires_at.
# - Each APIKey belongs to one Organization (tenant isolation).
# - Scopes are stored as JSONField (list of strings), e.g.
#   ["payments:read", "payments:write", "webhooks:write"].
#
# Recruiter signal: getting hashing + constant-time comparison right
# is the difference between "I read about security" and "I shipped
# production security."
# =============================================================================

from __future__ import annotations

import hashlib
import hmac
import secrets
import uuid
from typing import ClassVar

from django.db import models
from django.utils import timezone


class APIKey(models.Model):
    """A bearer token a merchant uses to call the API.

    Storage: we keep the SHA-256 of the raw key + its 12-char prefix.
    The raw key is shown to the user exactly once at creation time.
    """

    PREFIX_LIVE = "sk_live_"
    PREFIX_TEST = "sk_test_"
    PREFIX_LENGTH: ClassVar[int] = 12

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        "accounts.Organization", on_delete=models.CASCADE, related_name="api_keys"
    )
    name = models.CharField(max_length=100)
    prefix = models.CharField(max_length=16, db_index=True)
    hashed_key = models.CharField(max_length=128, unique=True, db_index=True)
    scopes = models.JSONField(default=list, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    last_used_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="api_keys_created",
    )

    class Meta:
        ordering = ("-created_at",)
        indexes = [models.Index(fields=("organization", "-created_at"))]

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.prefix}… ({self.name})"

    @staticmethod
    def hash(raw_key: str) -> str:
        """Return SHA-256 hex digest of the raw key. Pure function."""
        return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()

    @classmethod
    def generate_raw(cls, *, test_mode: bool = True) -> str:
        """Generate a brand new raw key. The caller MUST show it once."""
        prefix = cls.PREFIX_TEST if test_mode else cls.PREFIX_LIVE
        return f"{prefix}{secrets.token_urlsafe(24)}"

    @classmethod
    def authenticate(cls, raw_key: str) -> "APIKey | None":
        """Look up an APIKey by raw value. Constant-time comparison."""
        # TODO(week-2, assignment 2.4): implement.
        #
        #   1. h = cls.hash(raw_key)
        #   2. Walk active keys; for each, hmac.compare_digest(h, key.hashed_key)
        #      - We use compare_digest to avoid timing attacks.
        #   3. Return the matching key, or None.
        #   4. Update last_used_at in a single bulk update (don't write on every request
        #      — see throttle).
        raise NotImplementedError("APIKey.authenticate — see assignment 2.4")

    @property
    def is_active(self) -> bool:
        if self.revoked_at is not None:
            return False
        if self.expires_at and self.expires_at < timezone.now():
            return False
        return True

    def revoke(self) -> None:
        self.revoked_at = timezone.now()
        self.save(update_fields=("revoked_at",))
