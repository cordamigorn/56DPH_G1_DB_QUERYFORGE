"""
Smoke tests: the app starts and serves its main pages
"""
from fastapi.testclient import TestClient

from app.main import app


def test_app_starts_and_serves_pages():
    with TestClient(app) as client:  # runs the startup code too
        assert client.get("/health").json()["status"] == "healthy"
        assert client.get("/web/").status_code == 200
        assert client.get("/docs").status_code == 200
        assert client.get("/pipeline/").status_code == 200


def test_unknown_pipeline_logs_do_not_crash():
    with TestClient(app) as client:
        assert client.get("/pipeline/999999/logs").status_code == 404
