"""TaskFlow routes.

web: the HTML task list at /
api: the JSON API under /api
"""

from flask import Blueprint, abort, current_app, jsonify, redirect, render_template, request, url_for

from . import db

MAX_TITLE_LENGTH = 200

web = Blueprint("web", __name__)
api = Blueprint("api", __name__, url_prefix="/api")


# --- HTML pages --------------------------------------------------------------


@web.get("/")
def index():
    return render_template(
        "index.html",
        tasks=db.list_tasks(),
        version=current_app.config["APP_VERSION"],
        env=current_app.config["TASKFLOW_ENV"],
    )


@web.post("/tasks")
def add_task():
    title = request.form.get("title", "").strip()
    if title:
        db.create_task(title[:MAX_TITLE_LENGTH])
    return redirect(url_for("web.index"))


@web.post("/tasks/<int:task_id>/toggle")
def toggle_task(task_id):
    task = db.get_task(task_id) or abort(404)
    db.update_task(task_id, done=not task["done"])
    return redirect(url_for("web.index"))


@web.post("/tasks/<int:task_id>/delete")
def remove_task(task_id):
    db.delete_task(task_id)
    return redirect(url_for("web.index"))


# --- JSON API ------------------------------------------------------------------


def _error(message, status):
    return jsonify(error=message), status


def _valid_title(value):
    return isinstance(value, str) and 0 < len(value.strip()) <= MAX_TITLE_LENGTH


@api.get("/tasks")
def list_tasks():
    return jsonify(db.list_tasks())


@api.post("/tasks")
def create_task():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not _valid_title(data.get("title")):
        return _error(f"'title' must be a string of 1-{MAX_TITLE_LENGTH} characters", 400)
    task = db.create_task(data["title"].strip())
    return jsonify(task), 201, {"Location": url_for("api.get_task", task_id=task["id"])}


@api.get("/tasks/<int:task_id>")
def get_task(task_id):
    task = db.get_task(task_id)
    if task is None:
        return _error(f"task {task_id} not found", 404)
    return jsonify(task)


@api.patch("/tasks/<int:task_id>")
def update_task(task_id):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return _error("request body must be a JSON object", 400)
    title, done = data.get("title"), data.get("done")
    if title is not None and not _valid_title(title):
        return _error(f"'title' must be a string of 1-{MAX_TITLE_LENGTH} characters", 400)
    if done is not None and not isinstance(done, bool):
        return _error("'done' must be true or false", 400)
    task = db.update_task(task_id, title=title.strip() if title else None, done=done)
    if task is None:
        return _error(f"task {task_id} not found", 404)
    return jsonify(task)


@api.delete("/tasks/<int:task_id>")
def delete_task(task_id):
    if not db.delete_task(task_id):
        return _error(f"task {task_id} not found", 404)
    return "", 204


# --- Operational endpoints -----------------------------------------------------


@web.get("/health")
def health():
    """Report the app version and whether the database answers."""
    version = current_app.config["APP_VERSION"]
    try:
        db.ping()
    except Exception:
        current_app.logger.exception("Health check failed: database unavailable")
        return jsonify(status="error", database="unavailable", version=version), 503
    return jsonify(status="ok", database="ok", version=version)
