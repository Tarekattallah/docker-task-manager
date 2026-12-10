
import os

import psycopg
from flask import Flask, request, jsonify

from database import get_connection

from cache import (
    get_cached_tasks,
    cache_tasks,
    invalidate_tasks,
    redis_health
)

app = Flask(__name__)


def valid_title(title):
    return (
        isinstance(title, str)
        and 0 < len(title.strip()) <= 200
    )


@app.errorhandler(psycopg.Error)
def database_error(error):
    app.logger.error("Database operation failed")
    return jsonify({"error": "Database unavailable"}), 503


# Health Check
@app.get("/health")
def health():
    with get_connection() as conn:
        conn.execute("SELECT 1")

    cache_available = redis_health()

    return jsonify({
        "status": "healthy" if cache_available else "degraded",
        "database": "connected",
        "redis": "connected" if cache_available else "unavailable",
        "service": "taskflow-backend",
        "environment": os.getenv("APP_ENV", "development")
    })


# Get All Tasks
@app.get("/api/tasks")
def get_tasks():
    cached_tasks = get_cached_tasks()

    if cached_tasks is not None:
        response = jsonify(cached_tasks)
        response.headers["X-Cache"] = "HIT"
        return response

    with get_connection() as conn:
        tasks = conn.execute(
            """
            SELECT id, title, completed
            FROM tasks
            ORDER BY id
            """
        ).fetchall()

    cache_tasks(tasks)

    response = jsonify(tasks)
    response.headers["X-Cache"] = "MISS"

    return response


# Get Single Task
@app.get("/api/tasks/<int:task_id>")
def get_task(task_id):
    with get_connection() as conn:
        task = conn.execute(
            """
            SELECT id, title, completed
            FROM tasks WHERE id = %s
            """,
            (task_id,)
        ).fetchone()

    if task is None:
        return jsonify({"error": "Task not found"}), 404

    return jsonify(task)


# Create Task
@app.post("/api/tasks")
def create_task():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON"}), 400

    title = data.get("title")

    if not valid_title(title):
        return jsonify({"error": "Invalid task title"}), 400

    with get_connection() as conn:
        task = conn.execute(
            """
            INSERT INTO tasks (title)
            VALUES (%s)
            RETURNING id, title, completed
            """,
            (title.strip(),)
        ).fetchone()

    invalidate_tasks()

    return jsonify(task), 201


# Update Task
@app.put("/api/tasks/<int:task_id>")
def update_task(task_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON"}), 400

    title = data.get("title")

    if not valid_title(title):
        return jsonify({"error": "Invalid task title"}), 400

    with get_connection() as conn:
        task = conn.execute(
            """
            UPDATE tasks
            SET title = %s
            WHERE id = %s
            RETURNING id, title, completed
            """,
            (title.strip(), task_id)
        ).fetchone()

        if task is None:
            return jsonify({"error": "Task not found"}), 404

    invalidate_tasks()

    return jsonify(task)


# Toggle Task Status
@app.patch("/api/tasks/<int:task_id>/toggle")
def toggle_task(task_id):
    with get_connection() as conn:
        task = conn.execute(
            """
            UPDATE tasks
            SET completed = NOT completed
            WHERE id = %s
            RETURNING id, title, completed
            """,
            (task_id,)
        ).fetchone()

        if task is None:
            return jsonify({"error": "Task not found"}), 404

    invalidate_tasks()

    return jsonify(task)


# Delete Task
@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id):
    with get_connection() as conn:
        task = conn.execute(
            """
            DELETE FROM tasks
            WHERE id = %s
            RETURNING id
            """,
            (task_id,)
        ).fetchone()

        if task is None:
            return jsonify({"error": "Task not found"}), 404

    invalidate_tasks()

    return "", 204


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
