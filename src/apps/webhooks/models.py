# =============================================================================
# ASSIGNMENTS 4.2, 4.3 — Webhook endpoint, delivery, signing  (Week 4)
# =============================================================================

from __future__ import annotations

import uuid

from django.db import models
from django.utils import timezone


class WebhookEndpoint(models.Model):
    """A URL we deliver events to.

    The `secret` is generated on creation and shown to the user once.
    We use it to sign every payload (HMAC-SHA256) so receivers can
    verify authenticity (see OWASP A08 in docs/SECURITY.md).
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        "accounts.Organization", on_delete=models.CASCADE, related_name="webhook_endpoints"
    )
    url = models.URLField(max_length=500)
    secret = models.CharField(max_length=64)
    description = models.CharField(max_length=255, blank=True)
    enabled_events = models.JSONField(default=list, blank=True)  # [] == all
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.url} ({'on' if self.is_active else 'off'})"


class WebhookDelivery(models.Model):
    """A single attempt (or row representing all attempts) for an event."""

    STATUS_PENDING = "pending"
    STATUS_SUCCEEDED = "succeeded"
    STATUS_FAILED = "failed"
    STATUS_GIVEN_UP = "given_up"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_SUCCEEDED, "Succeeded"),
        (STATUS_FAILED, "Failed"),
        (STATUS_GIVEN_UP, "Given up"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    endpoint = models.ForeignKey(WebhookEndpoint, on_delete=models.CASCADE, related_name="deliveries")
    event_type = models.CharField(max_length=64)   # e.g. "charge.succeeded"
    payload = models.JSONField()
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default=STATUS_PENDING)
    attempts = models.PositiveSmallIntegerField(default=0)
    last_error = models.TextField(blank=True)
    last_attempt_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    delivered_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ("-created_at",)
        indexes = [models.Index(fields=("status", "-created_at"))]

    def __str__(self) -> str:  # pragma: no cover
        return f"Delivery {self.id} {self.event_type} {self.status}"
