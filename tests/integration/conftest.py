"""Fixtures for integration tests that call a running TaskFlow over HTTP."""

import os

import pytest


@pytest.fixture(scope="session")
def base_url():
    """Base URL of the running stack, for example http://localhost:8000."""
    url = os.environ.get("TASKFLOW_URL")
    if not url:
        pytest.fail("Set TASKFLOW_URL to the running stack, e.g. http://localhost:8000")
    return url.rstrip("/")
