"""Integration tests: the API and PostgreSQL working together in the Compose stack."""

import uuid

import pytest
import requests

pytestmark = pytest.mark.integration


def test_health_reports_database_ok(base_url):
    response = requests.get(f"{base_url}/health", timeout=5)

    assert response.status_code == 200
    assert response.json()["database"] == "ok"


def test_created_task_can_be_read_back(base_url):
    title = f"integration {uuid.uuid4()}"

    created = requests.post(f"{base_url}/api/tasks", json={"title": title}, timeout=5)
    assert created.status_code == 201
    task_id = created.json()["id"]

    fetched = requests.get(f"{base_url}/api/tasks/{task_id}", timeout=5)
    assert fetched.status_code == 200
    assert fetched.json()["title"] == title

    listed = requests.get(f"{base_url}/api/tasks", timeout=5)
    assert title in [task["title"] for task in listed.json()]
