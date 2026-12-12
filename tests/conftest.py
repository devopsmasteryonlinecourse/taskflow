"""Shared pytest fixtures. pytest makes these available to every test file."""

import pytest

from app import create_app


@pytest.fixture
def app(tmp_path):
    """A TaskFlow app backed by a fresh, empty SQLite database for each test."""
    return create_app(
        {
            "TESTING": True,
            "DATABASE_URL": f"sqlite:///{tmp_path / 'test.db'}",
        }
    )


@pytest.fixture
def client(app):
    """A test client that sends requests to the app without starting a server."""
    return app.test_client()
