"""
vFinder — Health Endpoint Tests
================================
Tests for GET /api/health.

Run with:
    cd backend
    pytest tests/test_health.py -v
"""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


class TestHealthEndpoint:
    """Test suite for the /api/health endpoint."""

    def test_health_returns_200(self) -> None:
        """The health endpoint must return HTTP 200."""
        response = client.get("/api/health")
        assert response.status_code == 200, (
            f"Expected 200, got {response.status_code}"
        )

    def test_health_returns_correct_status(self) -> None:
        """The response body must contain status='ok'."""
        response = client.get("/api/health")
        data = response.json()
        assert data["status"] == "ok", f"Expected 'ok', got {data['status']!r}"

    def test_health_returns_correct_service_name(self) -> None:
        """The response body must identify the service as 'vFinder API'."""
        response = client.get("/api/health")
        data = response.json()
        assert data["service"] == "vFinder API", (
            f"Expected 'vFinder API', got {data['service']!r}"
        )

    def test_health_response_schema(self) -> None:
        """The response must contain exactly the expected keys."""
        response = client.get("/api/health")
        data = response.json()
        assert "status" in data, "Response missing 'status' key"
        assert "service" in data, "Response missing 'service' key"

    def test_health_content_type_is_json(self) -> None:
        """The response Content-Type must be application/json."""
        response = client.get("/api/health")
        assert "application/json" in response.headers["content-type"]
