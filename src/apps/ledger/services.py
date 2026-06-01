"""Service layer for the ledger.

Week 4, Assignment 4.1.
"""
from __future__ import annotations

from django.db import transaction

from apps.ledger.models import LedgerEntry
from apps.payments.models import Charge, Refund


def _post_pair(*, organization, debit_account, credit_account, amount_cents, currency, ref_type, ref_id) -> None:
    """Write a balanced pair of entries inside an atomic block."""
    LedgerEntry.objects.create(
        organization=organization,
        account=debit_account,
        direction=LedgerEntry.DIRECTION_DEBIT,
        amount_cents=amount_cents,
        currency=currency,
        ref_type=ref_type,
        ref_id=ref_id,
    )
    LedgerEntry.objects.create(
        organization=organization,
        account=credit_account,
        direction=LedgerEntry.DIRECTION_CREDIT,
        amount_cents=amount_cents,
        currency=currency,
        ref_type=ref_type,
        ref_id=ref_id,
    )


def post_charge(charge: Charge) -> None:
    """Record a successful charge: cash in, revenue recognized."""
    with transaction.atomic():
        # TODO(week-4, assignment 4.1): implement the double-entry.
        #
        #   _post_pair(
        #       organization=charge.organization,
        #       debit_account=LedgerEntry.ACCOUNT_PLATFORM_RECEIVABLE,
        #       credit_account=LedgerEntry.ACCOUNT_PLATFORM_REVENUE,
        #       amount_cents=charge.amount_cents,
        #       currency="USD",
        #       ref_type="charge",
        #       ref_id=charge.id,
        #   )
        raise NotImplementedError("post_charge — see assignment 4.1")


def post_refund(refund: Refund) -> None:
    """Record a refund: reverse the original revenue, increase liability."""
    with transaction.atomic():
        # TODO(week-4, assignment 4.1)
        raise NotImplementedError("post_refund — see assignment 4.1")


def assert_balanced(ref_type: str, ref_id) -> bool:
    """Test helper / runtime invariant: debits == credits for a ref."""
    entries = LedgerEntry.objects.filter(ref_type=ref_type, ref_id=ref_id)
    debits = sum(e.amount_cents for e in entries if e.direction == LedgerEntry.DIRECTION_DEBIT)
    credits = sum(e.amount_cents for e in entries if e.direction == LedgerEntry.DIRECTION_CREDIT)
    return debits == credits
