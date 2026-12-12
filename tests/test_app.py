"""Starter tests: the API begins empty and the home page shows tasks."""


def test_api_starts_with_no_tasks(client):
    response = client.get("/api/tasks")

    assert response.status_code == 200
    assert response.get_json() == []


def test_home_page_lists_tasks(client):
    client.post("/api/tasks", json={"title": "Write the workflow plan"})

    response = client.get("/")

    assert response.status_code == 200
    assert b"Write the workflow plan" in response.data
