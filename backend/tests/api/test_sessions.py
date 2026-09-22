"""
tests/api/test_sessions.py
===========================
Integration tests for the /api/sessions endpoints.
"""

import pytest


class TestListSessions:

    def test_list_sessions_empty(self, client):
        resp = client.get("/api/sessions")
        assert resp.status_code == 200
        assert resp.json() == []

    def test_list_sessions_returns_active(self, client, sample_camera):
        client.post("/api/sessions/observation", json={
            "camera_id": "cam_test",
            "track_id": 1,
            "bbox": {"x1": 0, "y1": 0, "x2": 10, "y2": 10},
            "plate_number": "MH12AA0001",
        })
        resp = client.get("/api/sessions?status=active")
        assert resp.status_code == 200
        assert len(resp.json()) >= 1


class TestGetSession:

    def test_get_existing_session(self, client, sample_camera):
        obs_resp = client.post("/api/sessions/observation", json={
            "camera_id": "cam_test",
            "track_id": 5,
            "bbox": {"x1": 0, "y1": 0, "x2": 10, "y2": 10},
        })
        session_id = obs_resp.json()["id"]

        resp = client.get(f"/api/sessions/{session_id}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["id"] == session_id
        assert data["status"] == "active"

    def test_get_nonexistent_session(self, client):
        resp = client.get("/api/sessions/00000000-0000-0000-0000-000000000000")
        assert resp.status_code == 404


class TestCloseSession:

    def test_close_session(self, client, sample_camera):
        obs = client.post("/api/sessions/observation", json={
            "camera_id": "cam_test",
            "track_id": 10,
            "bbox": {"x1": 0, "y1": 0, "x2": 10, "y2": 10},
        })
        session_id = obs.json()["id"]

        close_resp = client.post(f"/api/sessions/{session_id}/close")
        assert close_resp.status_code == 200
        assert close_resp.json()["status"] == "completed"

    def test_close_nonexistent_session(self, client):
        resp = client.post("/api/sessions/ghost/close")
        assert resp.status_code == 404


class TestTimeoutSessions:

    def test_timeout_endpoint_returns_count(self, client):
        resp = client.post("/api/sessions/timeout?timeout_minutes=60")
        assert resp.status_code == 200
        data = resp.json()
        assert "timed_out" in data
        assert data["timeout_minutes"] == 60


class TestObservationIngestion:

    def test_ingest_creates_new_session(self, client, sample_camera):
        payload = {
            "camera_id": "cam_test",
            "track_id": 999,
            "bbox": {"x1": 10, "y1": 20, "x2": 100, "y2": 150},
            "plate_number": "RJ14AB0000",
            "vehicle_type": "car",
            "confidence": 0.95,
        }
        resp = client.post("/api/sessions/observation", json=payload)
        assert resp.status_code == 201
        data = resp.json()
        assert data["status"] == "active"
        assert data["camera_id"] == "cam_test"
        assert data["track_id"] == 999

    def test_ingest_updates_existing_session(self, client, sample_camera):
        payload = {
            "camera_id": "cam_test",
            "track_id": 7,
            "bbox": {"x1": 0, "y1": 0, "x2": 10, "y2": 10},
            "plate_number": "TN01ZZ1234",
        }
        resp1 = client.post("/api/sessions/observation", json=payload)
        id1 = resp1.json()["id"]

        # Same camera + track_id → should update, not create a second session
        resp2 = client.post("/api/sessions/observation", json=payload)
        id2 = resp2.json()["id"]

        assert id1 == id2  # same session

    def test_ingest_with_zone(self, client, sample_camera, sample_zone):
        payload = {
            "camera_id": "cam_test",
            "track_id": 88,
            "bbox": {"x1": 0, "y1": 0, "x2": 10, "y2": 10},
            "zone_id": "zone_test",
        }
        resp = client.post("/api/sessions/observation", json=payload)
        assert resp.status_code == 201
        assert resp.json()["zone_id"] == "zone_test"
