# =============================================================================
# ASSIGNMENT 4.1 — Ledger model  (Week 4)
# =============================================================================
# Double-entry: every business event writes 2+ rows whose amounts sum
# to zero (or rather, debits == credits within a currency).
#
# Acceptance criteria:
# - LedgerEntry(organization, account, direction, amount_cents, currency, ref_type, ref_id, created_at)
# - direction in {"debit", "credit"}
# - account in {"customer_cash", "platform_receivable", "platform_revenue", "refund_payable", ...}
# - Indexed on (organization, account, -created_at) for fast balance lookups
# - Tests assert Σ debits == Σ credits for every charge
# =============================================================================

from __future__ import annotations

import uuid

from django.db import models


class LedgerEntry(models.Model):
    DIRECTION_DEBIT = "debit"
    DIRECTION_CREDIT = "credit"
    DIRECTION_CHOICES = [(DIRECTION_DEBIT, "Debit"), (DIRECTION_CREDIT, "Credit")]

    # Account names are a free-text enum — every charge uses 2 of these.
    # We start with a small chart of accounts; extend as features grow.
    ACCOUNT_CUSTOMER_CASH = "customer_cash"               # asset
    ACCOUNT_PLATFORM_RECEIVABLE = "platform_receivable"   # asset
    ACCOUNT_PLATFORM_REVENUE = "platform_revenue"         # revenue
    ACCOUNT_REFUND_PAYABLE = "refund_payable"             # liability

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        "accounts.Organization", on_delete=models.PROTECT, related_name="ledger_entries"
    )
    account = models.CharField(max_length=64, db_index=True)
    direction = models.CharField(max_length=8, choices=DIRECTION_CHOICES)
    amount_cents = models.PositiveIntegerField()
    currency = models.CharField(max_length=3, default="USD")
    ref_type = models.CharField(max_length=32)   # e.g. "charge", "refund"
    ref_id = models.UUIDField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        indexes = [
            models.Index(fields=("organization", "account", "-created_at")),
            models.Index(fields=("organization", "ref_type", "ref_id")),
        ]
        constraints = [
            models.CheckConstraint(
                check=models.Q(amount_cents__gt=0), name="ledger_amount_positive"
            ),
        ]

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.direction} {self.amount_cents} {self.account} ({self.ref_type}:{self.ref_id})"
