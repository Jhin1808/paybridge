"""Playwright E2E tests for the merchant dashboard.

Week 5, Assignment 5.2.
"""
from __future__ import annotations

import secrets

import pytest

pytestmark = pytest.mark.e2e


def test_dashboard_loads(page, live_url):
    """A user can land on the dashboard and see the org list."""
    # TODO(week-5, assignment 5.2): implement the full E2E flow.
    #
    # Suggested test cases:
    #   1. Sign up via the API, get a JWT, visit the dashboard.
    #   2. Switch organizations via the org switcher.
    #   3. Create a payment intent via curl-equivalent from Python.
    #   4. Reload the dashboard and assert the intent appears in the list.
    #   5. Click "Refund" and confirm the modal.
    #   6. Assert the row updates to a refunded state.
    raise NotImplementedError("test_dashboard_loads — see assignment 5.2")
