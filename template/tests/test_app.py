"""Integration tests for the Litestar application."""

from litestar.testing import TestClient

from {{ project_slug }}.app import create_app


def test_health_returns_ok() -> None:
    with TestClient(app=create_app()) as client:
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.json() == {"status": "ok"}


def test_version_endpoint() -> None:
    with TestClient(app=create_app()) as client:
        resp = client.get("/api/v1/version")
        assert resp.status_code == 200
        assert "version" in resp.json()


def test_index_returns_html() -> None:
    with TestClient(app=create_app()) as client:
        resp = client.get("/")
        assert resp.status_code == 200
        assert "text/html" in resp.headers["content-type"]
