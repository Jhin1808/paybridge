"""Service layer for payments.

Views stay thin. All business logic lives here.

Week 3 + 4 work happens in the TODO functions.
"""
from __future__ import annotations

import logging
from decimal import Decimal

from django.db import transaction

from apps.accounts.models import Organization, User
from apps.payments.models import Charge, PaymentIntent, Refund
from apps.payments.state import transition
from core.exceptions import NotFound, ValidationFailed

logger = logging.getLogger("paybridge.payments")


def create_payment_intent(
    *,
    organization: Organization,
    created_by: User,
    amount_cents: int,
    currency: str = "USD",
    description: str = "",
    customer_email: str = "",
    metadata: dict | None = None,
    idem_key: str = "",
) -> PaymentIntent:
    """Create a new PaymentIntent in the initial state.

    Wrapped in a transaction. Returns the persisted object.
    """
    if amount_cents <= 0:
        raise ValidationFailed("amount_cents must be positive")
    currency = (currency or "USD").upper()
    with transaction.atomic():
        return PaymentIntent.objects.create(
            organization=organization,
            created_by=created_by,
            amount_cents=amount_cents,
            currency=currency,
            description=description,
            customer_email=customer_email,
            metadata=metadata or {},
            idem_key=idem_key,
        )


def confirm_payment_intent(intent: PaymentIntent) -> Charge:
    """Confirm an intent, creating a Charge. Uses the state machine.

    In a real payment system this would call out to a processor
    (Stripe, Adyen, etc.). Here we simulate success.
    """
    from django.utils import timezone

    with transaction.atomic():
        if intent.status == PaymentIntent.STATUS_SUCCEEDED:
            raise ValidationFailed("PaymentIntent already succeeded")
        transition(intent, PaymentIntent.STATUS_REQUIRES_CONFIRMATION)
        # Simulate a successful processor call:
        transition(intent, PaymentIntent.STATUS_SUCCEEDED)
        intent.confirmed_at = timezone.now()
        intent.save(update_fields=("status", "confirmed_at", "updated_at"))
        charge = Charge.objects.create(
            organization=intent.organization,
            payment_intent=intent,
            amount_cents=intent.amount_cents,
            status="succeeded",
        )
        # TODO(week-4, assignment 4.1): post double-entry ledger rows here.
        #
        #   from apps.ledger.services import post_charge
        #   post_charge(charge)
        #
        # TODO(week-4, assignment 4.4): enqueue webhook delivery on state change.
        #
        #   from apps.webhooks.tasks import deliver_event
        #   deliver_event.delay("charge.succeeded", {"id": str(charge.id), ...})
        return charge


def refund_charge(charge: Charge, *, amount_cents: int | None = None, reason: str = "") -> Refund:
    """Issue a refund against a charge. Default = full refund."""
    if charge.status != "succeeded":
        raise ValidationFailed("Only succeeded charges can be refunded")
    if amount_cents is None:
        amount_cents = charge.amount_cents
    if amount_cents <= 0 or amount_cents > charge.amount_cents:
        raise ValidationFailed("Refund amount out of bounds")
    with transaction.atomic():
        refund = Refund.objects.create(
            organization=charge.organization,
            charge=charge,
            amount_cents=amount_cents,
            reason=reason,
            status=Refund.STATUS_SUCCEEDED,  # simulated
        )
        # TODO(week-4, assignment 4.4): enqueue webhook for refund.succeeded
        return refund
