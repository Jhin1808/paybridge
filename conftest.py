"""Top-level pytest fixtures + factory_boy factories.

Imported by every test through pyproject.toml [tool.pytest.ini_options].
"""
from __future__ import annotations

import secrets
from typing import Any

import pytest
from factory.django import DjangoModelFactory

from apps.accounts.models import Membership, Organization, User
from apps.api_keys.models import APIKey
from apps.payments.models import Charge, PaymentIntent, Refund


# =============================================================================
# Factory Boy factories
# =============================================================================
class UserFactory(DjangoModelFactory):
    class Meta:
        model = User
        django_get_or_create = ("email",)

    email = "factory@example.com"
    full_name = "Factory User"
    is_active = True

    @classmethod
    def _create(cls, model_class: type[User], *args: Any, **kwargs: Any) -> User:
        password = kwargs.pop("password", "FactoryPass!23")
        user = model_class(*args, **kwargs)
        user.set_password(password)
        user.save()
        return user


class OrganizationFactory(DjangoModelFactory):
    class Meta:
        model = Organization
        django_get_or_create = ("slug",)

    name = "Factory Org"
    slug = "factory-org"


class MembershipFactory(DjangoModelFactory):
    class Meta:
        model = Membership

    user = None  # type: ignore[assignment]
    organization = None  # type: ignore[assignment]
    role = Membership.ROLE_OWNER


class APIKeyFactory(DjangoModelFactory):
    class Meta:
        model = APIKey

    organization = None  # type: ignore[assignment]
    name = "Test key"
    prefix = "sk_test_fac"
    hashed_key = "f" * 64
    scopes: list[str] = ["payments:read", "payments:write"]


class PaymentIntentFactory(DjangoModelFactory):
    class Meta:
        model = PaymentIntent

    organization = None  # type: ignore[assignment]
    amount_cents = 4999
    currency = "USD"
    description = "Factory intent"
    status = PaymentIntent.STATUS_REQUIRES_PAYMENT_METHOD
    created_by = None  # type: ignore[assignment]


class ChargeFactory(DjangoModelFactory):
    class Meta:
        model = Charge

    organization = None  # type: ignore[assignment]
    payment_intent = None  # type: ignore[assignment]
    amount_cents = 4999
    status = "succeeded"


class RefundFactory(DjangoModelFactory):
    class Meta:
        model = Refund

    organization = None  # type: ignore[assignment]
    charge = None  # type: ignore[assignment]
    amount_cents = 1000
    reason = "factory"
    status = Refund.STATUS_PENDING


# =============================================================================
# Convenience fixtures
# =============================================================================
@pytest.fixture
def make_user(db):
    counter = {"n": 0}

    def _make(**kwargs) -> User:
        counter["n"] += 1
        defaults: dict[str, Any] = {
            "email": f"user{counter['n']}@example.com",
            "password": "Hunter2!@#",
        }
        defaults.update(kwargs)
        password = defaults.pop("password")
        user = UserFactory(**defaults)
        if password:
            user.set_password(password)
            user.save()
        return user

    return _make


@pytest.fixture
def make_org(db):
    counter = {"n": 0}

    def _make(**kwargs) -> Organization:
        counter["n"] += 1
        defaults: dict[str, Any] = {
            "name": f"Org {counter['n']}",
            "slug": f"org-{counter['n']}",
        }
        defaults.update(kwargs)
        return OrganizationFactory(**defaults)

    return _make


@pytest.fixture
def org_with_owner(make_user, make_org):
    user = make_user()
    org = make_org()
    MembershipFactory(user=user, organization=org, role="owner")
    return org, user


@pytest.fixture
def make_api_key(org_with_owner):
    org, _ = org_with_owner

    def _make(*, scopes: list[str] | None = None, **kwargs) -> tuple[str, APIKey]:
        raw = f"sk_test_{secrets.token_urlsafe(24)}"
        key = APIKeyFactory(
            organization=org,
            name=kwargs.get("name", "Test key"),
            prefix=raw[:12],
            hashed_key=APIKey.hash(raw),
            scopes=scopes or ["payments:read", "payments:write"],
        )
        return raw, key

    return _make


@pytest.fixture(autouse=True)
def _enable_db_access_for_all_tests(db):
    """Grant database access to every test by default.

    Tests that don't need DB can opt out with `@pytest.mark.django_db(databases=[])`.
    """
    pass
