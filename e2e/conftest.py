"""E2E test configuration.

Run:  docker compose exec web pytest e2e/
Or:   docker compose exec web python -m pytest e2e/ -m e2e
"""
from __future__ import annotations

import pytest


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):  # type: ignore[no-untyped-def]
    return {
        **browser_context_args,
        "viewport": {"width": 1280, "height": 800},
    }


@pytest.fixture
def live_url(live_server) -> str:  # type: ignore[no-untyped-def]
    return live_server.url
