"""Unit tests for the task API.

Every test receives the shared `client` fixture from tests/conftest.py,
which gives it a fresh, empty database.

"""

import pytest


@pytest.fixture
def new_task(client):
    """Create one task through the API and return its JSON body."""
    response = client.post("/api/tasks", json={"title": "Write unit tests"})
    return response.get_json()


def test_create_task_returns_201_and_the_task(client):
    """POST {"title": "Write unit tests"} to /api/tasks.

    Assert: status 201; the body's title matches; done is False; the
    Location header is /api/tasks/<id of the new task>.
    """
    response = client.post("/api/tasks", json={"title": "Write unit tests"})

    assert response.status_code == 201
    body = response.get_json()
    assert body["title"] == "Write unit tests"
    assert body["done"] is False
    assert response.headers["Location"] == f"/api/tasks/{body['id']}"


def test_mark_task_done(client, new_task):
    """PATCH {"done": true} to /api/tasks/<id of new_task>.

    Assert: status 200 and done is True in the response body.
    """
    response = client.patch(f"/api/tasks/{new_task['id']}", json={"done": True})

    assert response.status_code == 200
    assert response.get_json()["done"] is True


def test_deleted_task_is_not_found(client, new_task):
    """DELETE /api/tasks/<id of new_task>, then GET the same URL.

    Assert: the DELETE returns 204 and the GET returns 404.
    """
    url = f"/api/tasks/{new_task['id']}"

    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404
