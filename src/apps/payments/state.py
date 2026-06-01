"""Payment state machine.

Acceptance criteria:
- All transitions go through `transition(intent, new_status)`.
- Invalid transitions raise InvalidStateTransition.
- The set of legal transitions is the only source of truth.
- See Week 3, Assignment 3.1.
"""
from __future__ import annotations

from typing import Final

from apps.payments.models import PaymentIntent
from core.exceptions import InvalidStateTransition

# All legal transitions for a PaymentIntent.
TRANSITIONS: Final[dict[str, set[str]]] = {
    PaymentIntent.STATUS_REQUIRES_PAYMENT_METHOD: {
        PaymentIntent.STATUS_REQUIRES_CONFIRMATION,
        PaymentIntent.STATUS_CANCELED,
    },
    PaymentIntent.STATUS_REQUIRES_CONFIRMATION: {
        PaymentIntent.STATUS_SUCCEEDED,
        PaymentIntent.STATUS_REQUIRES_ACTION,
        PaymentIntent.STATUS_CANCELED,
    },
    PaymentIntent.STATUS_REQUIRES_ACTION: {
        PaymentIntent.STATUS_SUCCEEDED,
        PaymentIntent.STATUS_CANCELED,
    },
    PaymentIntent.STATUS_SUCCEEDED: set(),  # terminal
    PaymentIntent.STATUS_CANCELED: set(),   # terminal
    PaymentIntent.STATUS_FAILED: set(),     # terminal
}


def can_transition(current: str, target: str) -> bool:
    return target in TRANSITIONS.get(current, set())


def transition(intent: PaymentIntent, target: str) -> PaymentIntent:
    """Move `intent` to `target` if legal, else raise.

    Recruiter signal: explicit state machines prevent an entire
    category of "what status can a charge be in?" bugs.
    """
    if not can_transition(intent.status, target):
        raise InvalidStateTransition(
            f"Cannot transition from '{intent.status}' to '{target}'",
            details={"current": intent.status, "target": target},
        )
    intent.status = target
    return intent
