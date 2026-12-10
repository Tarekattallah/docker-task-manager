#!/usr/bin/env python3
"""Exercise an isolated TaskFlow deployment; remove only tasks created by this run."""
import json
import os
import unittest
import urllib.error
import urllib.request

BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:8080").rstrip("/")


def request(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        BASE_URL + path, data=data, method=method,
        headers={"Content-Type": "application/json"},
    )
    try:
        response = urllib.request.urlopen(req, timeout=10)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        raw = response.read()
        content = json.loads(raw) if raw and "application/json" in response.headers.get("Content-Type", "") else raw
        return response.status, response.headers, content


class TaskFlowSmokeTest(unittest.TestCase):
    def assert_security_headers(self, headers):
        self.assertEqual(headers.get("X-Content-Type-Options"), "nosniff")
        self.assertEqual(headers.get("X-Frame-Options"), "DENY")
        self.assertIn("default-src 'self'", headers.get("Content-Security-Policy", ""))

    def test_health_and_static_assets(self):
        status, headers, body = request("GET", "/health")
        self.assertEqual(status, 200)
        self.assertEqual(body["database"], "connected")
        self.assertEqual(body["redis"], "connected")
        self.assert_security_headers(headers)
        for path in ["/", "/app.js", "/style.css"]:
            status, headers, body = request("GET", path)
            self.assertEqual(status, 200, path)
            self.assertTrue(body)
            self.assert_security_headers(headers)

    def test_crud_cache_and_validation(self):
        title = "TaskFlow release smoke test"
        status, headers, task = request("POST", "/api/tasks", {"title": "  " + title + "  "})
        self.assertEqual(status, 201)
        task_id = task["id"]
        try:
            self.assertEqual(task["title"], title)
            self.assertFalse(task["completed"])
            self.assert_security_headers(headers)
            status, headers, tasks = request("GET", "/api/tasks")
            self.assertEqual(status, 200)
            self.assertEqual(headers.get("X-Cache"), "MISS")
            self.assertTrue(any(t["id"] == task_id for t in tasks))
            self.assertEqual(request("GET", "/api/tasks")[1].get("X-Cache"), "HIT")
            self.assertEqual(request("GET", f"/api/tasks/{task_id}")[2]["title"], title)
            status, _, task = request("PUT", f"/api/tasks/{task_id}", {"title": title + " updated"})
            self.assertEqual(status, 200)
            self.assertTrue(task["title"].endswith(" updated"))
            _, headers, tasks = request("GET", "/api/tasks")
            self.assertEqual(headers.get("X-Cache"), "MISS")
            self.assertEqual(next(t for t in tasks if t["id"] == task_id)["title"], task["title"])
            status, _, task = request("PATCH", f"/api/tasks/{task_id}/toggle")
            self.assertEqual(status, 200)
            self.assertTrue(task["completed"])
            self.assertTrue(next(t for t in request("GET", "/api/tasks")[2] if t["id"] == task_id)["completed"])
            for invalid in [{}, {"title": ""}, {"title": " "}, {"title": "x" * 201}, {"title": 123}, []]:
                self.assertEqual(request("POST", "/api/tasks", invalid)[0], 400)
            self.assertEqual(request("DELETE", f"/api/tasks/{task_id}")[0], 204)
            self.assertFalse(any(t["id"] == task_id for t in request("GET", "/api/tasks")[2]))
            for method in ["GET", "PUT", "PATCH", "DELETE"]:
                path = f"/api/tasks/{task_id}" + ("/toggle" if method == "PATCH" else "")
                status, headers, _ = request(method, path, {"title": title} if method == "PUT" else None)
                self.assertEqual(status, 404)
                self.assert_security_headers(headers)
        finally:
            request("DELETE", f"/api/tasks/{task_id}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
