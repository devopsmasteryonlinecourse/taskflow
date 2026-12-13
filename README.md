# TaskFlow

TaskFlow is a small task-tracking web application written in Python with Flask.
It stores tasks in SQLite for local work and in PostgreSQL when it runs in
containers, Kubernetes and AWS. It is the application you build, test, package,
deploy and operate throughout the DevOps Engineering Mastery course.

## Project layout

```
app/
  __init__.py        application factory: create_app()
  routes.py          HTML page and JSON API routes
  db.py              database layer (SQLite or PostgreSQL)
  logs.py            JSON log formatter
  templates/
    index.html       the task list page
tests/
  conftest.py        shared pytest fixtures (app, client)
  test_app.py        starter unit tests
wsgi.py              entry point for Gunicorn and the Flask development server
loadgen.py           HTTP load generator (standard library only)
requirements.txt     runtime dependencies
requirements-dev.txt runtime plus test dependencies
pytest.ini           pytest settings
```

## Run locally

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/flask --app wsgi run --host 0.0.0.0 --port 8000
```

Open `http://localhost:8000` for the task list. In production the app runs
under Gunicorn instead of the development server:

```bash
.venv/bin/gunicorn --bind 0.0.0.0:8000 --workers 2 wsgi:app
```

## Configuration

All settings are environment variables.

| Variable | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | `sqlite:///<project>/instance/taskflow.db` | `sqlite:///path/to/file.db` or `postgresql://user:password@host:5432/dbname` |
| `APP_VERSION` | `dev` | Version shown on the page and written to every log line |
| `TASKFLOW_ENV` | `development` | Environment name shown on the page and in the startup log |
| `LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARNING` or `ERROR` |

The `tasks` table is created automatically when the app starts. With
PostgreSQL, the app retries the connection a few times while the database
starts, then exits with an error if it still cannot connect.

## Endpoints

The home page `/` lists tasks and has forms to add, complete and delete them.
The JSON API:

| Method | Path | Description |
|---|---|---|
| GET | `/api/tasks` | List all tasks |
| POST | `/api/tasks` | Create a task from `{"title": "..."}` |
| GET | `/api/tasks/<id>` | Get one task |
| PATCH | `/api/tasks/<id>` | Change `title` and/or `done` |
| DELETE | `/api/tasks/<id>` | Delete a task (return 204 No Content) |
| GET | `/health` | Health check: status, version and database connectivity |


Example:

```bash
curl -s -X POST -H "Content-Type: application/json" \
  -d '{"title": "Write the workflow plan"}' http://localhost:8000/api/tasks
```

## Tests

```bash
.venv/bin/python -m pytest -v
```

`tests/conftest.py` defines the shared fixtures. `app` builds TaskFlow with a
fresh SQLite database for every test, and `client` sends requests to it
without starting a server. Any test can use them by naming them as arguments.

## Logs

TaskFlow writes one JSON object per line to standard output, ready for a log
pipeline to parse. Every request produces a line like this:

```json
{"time": "<UTC timestamp>", "level": "INFO", "message": "GET /api/tasks 200", "method": "GET", "path": "/api/tasks", "status": 200, "duration_ms": 1.84, "version": "dev"}
```

Responses with status 4xx are logged at `WARNING` and 5xx at `ERROR`.

## Load generator

`loadgen.py` sends concurrent requests to the API and prints request counts,
status codes and latency percentiles:

```bash
python3 loadgen.py --url http://localhost:8000 --requests 200
python3 loadgen.py --url http://localhost:8000 --concurrency 20 --duration 60
```

Add `--write-every 10` to make every tenth request create a task.
