# =============================================================================
# ASSIGNMENTS 3.1, 3.2 — PaymentIntent, Charge, Refund  (Week 3)
# =============================================================================
# Models in the payments domain. Build these in order; services.py
# drives the state machine.
# =============================================================================

from __future__ import annotations

import uuid
from decimal import Decimal

from django.db import models
from django.utils import timezone


class PaymentIntent(models.Model):
    """A request to collect money from a customer.

    Acceptance criteria:
    - UUID PK
    - organization FK (tenant)
    - amount_cents: PositiveIntegerField (NEVER Float)
    - currency: CharField(max_length=3) — ISO 4217, uppercase
    - description: CharField(max_length=500, blank=True)
    - status: see STATUS_* choices
    - customer_email: optional
    - metadata: JSONField for caller-defined fields
    - created_at, updated_at, confirmed_at (nullable)
    - created_by FK to User
    - idem_key: optional char(64) for client-side idempotency
    """

    STATUS_REQUIRES_PAYMENT_METHOD = "requires_payment_method"
    STATUS_REQUIRES_CONFIRMATION = "requires_confirmation"
    STATUS_REQUIRES_ACTION = "requires_action"
    STATUS_SUCCEEDED = "succeeded"
    STATUS_FAILED = "failed"
    STATUS_CANCELED = "canceled"
    STATUS_CHOICES = [
        (STATUS_REQUIRES_PAYMENT_METHOD, "Requires payment method"),
        (STATUS_REQUIRES_CONFIRMATION, "Requires confirmation"),
        (STATUS_REQUIRES_ACTION, "Requires action"),
        (STATUS_SUCCEEDED, "Succeeded"),
        (STATUS_FAILED, "Failed"),
        (STATUS_CANCELED, "Canceled"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        "accounts.Organization", on_delete=models.PROTECT, related_name="payment_intents"
    )
    amount_cents = models.PositiveIntegerField()
    currency = models.CharField(max_length=3, default="USD")
    description = models.CharField(max_length=500, blank=True)
    status = models.CharField(
        max_length=32, choices=STATUS_CHOICES, default=STATUS_REQUIRES_PAYMENT_METHOD
    )
    customer_email = models.EmailField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    idem_key = models.CharField(max_length=64, blank=True, db_index=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, related_name="payment_intents"
    )

    class Meta:
        ordering = ("-created_at",)
        indexes = [
            models.Index(fields=("organization", "-created_at")),
            models.Index(fields=("organization", "status")),
        ]

    def __str__(self) -> str:  # pragma: no cover
        return f"PI {self.id} ({self.amount_cents} {self.currency}) {self.status}"


class Charge(models.Model):
    """The successful outcome of a PaymentIntent confirmation."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        "accounts.Organization", on_delete=models.PROTECT, related_name="charges"
    )
    payment_intent = models.ForeignKey(
        PaymentIntent, on_delete=models.PROTECT, related_name="charges"
    )
    amount_cents = models.PositiveIntegerField()
    status = models.CharField(max_length=32, default="succeeded")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self) -> str:  # pragma: no cover
        return f"Charge {self.id} ({self.amount_cents} {self.status})"


class Refund(models.Model):
    """Return some or all of a charge to the customer."""

    STATUS_PENDING = "pending"
    STATUS_SUCCEEDED = "succeeded"
    STATUS_FAILED = "failed"
    STATUS_CANCELED = "canceled"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_SUCCEEDED, "Succeeded"),
        (STATUS_FAILED, "Failed"),
        (STATUS_CANCELED, "Canceled"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        "accounts.Organization", on_delete=models.PROTECT, related_name="refunds"
    )
    charge = models.ForeignKey(Charge, on_delete=models.PROTECT, related_name="refunds")
    amount_cents = models.PositiveIntegerField()
    reason = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=32, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-created_at",)
        constraints = [
            models.CheckConstraint(
                check=models.Q(amount_cents__gt=0), name="refund_amount_positive"
            ),
        ]

    def __str__(self) -> str:  # pragma: no cover
        return f"Refund {self.id} ({self.amount_cents} {self.status})"


# =============================================================================
# ASSIGNMENT 3.5 — Money value object  (Week 3)
# =============================================================================
# A small wrapper around Decimal that prevents the float-money bug.
#
# Usage:
#     from apps.payments.values import Money
#     m = Money(cents=4999, currency="USD")
#     m.amount()  # Decimal("49.99")
#     m + Money(cents=100, currency="USD")
#
# Acceptance criteria:
# - Constructor takes (cents: int, currency: str) or (amount: Decimal, currency: str).
# - Currencies must match for arithmetic; raise ValueError otherwise.
# - All math is Decimal-based, never float.
# =============================================================================
class Money:
    """Immutable amount in minor units (cents) + ISO currency code."""

    __slots__ = ("_cents", "_currency")

    def __init__(self, cents: int, currency: str = "USD") -> None:
        if not isinstance(cents, int):
            raise TypeError("Money.cents must be int, not float")
        if cents < 0:
            raise ValueError("Money.cents must be non-negative")
        if not currency or len(currency) != 3 or not currency.isalpha():
            raise ValueError("Money.currency must be a 3-letter ISO code")
        self._cents = cents
        self._currency = currency.upper()

    @classmethod
    def from_amount(cls, amount: Decimal, currency: str = "USD") -> "Money":
        # TODO(week-3, assignment 3.5): convert Decimal to cents.
        #   Hints: quantize to 2dp, multiply by 100, round HALF_EVEN.
        raise NotImplementedError("Money.from_amount — see assignment 3.5")

    @property
    def cents(self) -> int:
        return self._cents

    @property
    def currency(self) -> str:
        return self._currency

    def amount(self) -> Decimal:
        return (Decimal(self._cents) / Decimal(100)).quantize(Decimal("0.01"))

    def _check_currency(self, other: "Money") -> None:
        if self._currency != other._currency:
            raise ValueError(f"Currency mismatch: {self._currency} vs {other._currency}")

    def __add__(self, other: "Money") -> "Money":
        self._check_currency(other)
        return Money(self._cents + other._cents, self._currency)

    def __sub__(self, other: "Money") -> "Money":
        self._check_currency(other)
        return Money(self._cents - other._cents, self._currency)

    def __repr__(self) -> str:  # pragma: no cover
        return f"Money({self.amount()} {self._currency})"
