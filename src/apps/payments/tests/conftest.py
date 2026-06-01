"""Fixtures for the payments app."""
from __future__ import annotations

import pytest

from apps.accounts.models import Membership, Organization, User
from apps.payments.models import PaymentIntent


@pytest.fixture
def payment_org(db) -> Organization:
    return Organization.objects.create(name="Pay Org", slug="pay-org")


@pytest.fixture
def payment_owner(payment_org) -> User:
    user = User.objects.create_user(email="payments@example.com", password="Hunter2!@#")
    Membership.objects.create(user=user, organization=payment_org, role="owner")
    return user


@pytest.fixture
def payment_intent_factory(payment_org, payment_owner):
    def _make(**overrides):
        defaults = {
            "organization": payment_org,
            "amount_cents": 4999,
            "currency": "USD",
            "description": "Test payment",
            "status": "requires_payment_method",
            "created_by": payment_owner,
        }
        defaults.update(overrides)
        return PaymentIntent.objects.create(**defaults)

    return _make
