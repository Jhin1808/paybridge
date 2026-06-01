"""Fixtures for api_keys tests."""
from __future__ import annotations

import secrets

import pytest

from apps.api_keys.models import APIKey
from apps.accounts.models import Membership, Organization, User


@pytest.fixture
def org_with_owner(db) -> Organization:
    user = User.objects.create_user(email="key-owner@example.com", password="Hunter2!@#")
    org = Organization.objects.create(name="Key Org", slug="key-org")
    Membership.objects.create(user=user, organization=org, role="owner")
    return org


@pytest.fixture
def raw_api_key(org_with_owner) -> tuple[str, APIKey]:
    raw = f"sk_test_{secrets.token_urlsafe(24)}"
    key = APIKey.objects.create(
        organization=org_with_owner,
        name="Test key",
        hashed_key=APIKey.hash(raw),
        prefix=raw[:12],
    )
    return raw, key
