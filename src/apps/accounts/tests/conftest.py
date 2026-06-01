"""Shared pytest fixtures for the accounts app."""
from __future__ import annotations

from collections.abc import Iterator

import pytest

from apps.accounts.models import Organization, User


@pytest.fixture
def user(db) -> User:
    return User.objects.create_user(email="alice@example.com", password="Hunter2!@#")


@pytest.fixture
def other_user(db) -> User:
    return User.objects.create_user(email="bob@example.com", password="Hunter2!@#")


@pytest.fixture
def organization(db) -> Organization:
    return Organization.objects.create(name="Acme Inc.", slug="acme")


@pytest.fixture
def organization_with_owner(db, user) -> Iterator[Organization]:
    org = Organization.objects.create(name="Acme Inc.", slug="acme")
    from apps.accounts.models import Membership

    Membership.objects.create(user=user, organization=org, role="owner")
    yield org
