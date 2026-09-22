"""
tests/api/test_stats.py
========================
Integration tests for the /api/stats endpoint.
"""


class TestSystemStats:

    def test_stats_all_zeros_when_empty(self, client):
        resp = client.get("/api/stats")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_vehicles"] == 0
        assert data["active_sessions"] == 0
        assert data["total_zones"] == 0
        assert data["occupied_zones"] == 0
        assert data["free_zones"] == 0
        assert data["occupancy_rate_pct"] == 0.0
        assert data["active_cameras"] == 0

    def test_stats_reflect_camera(self, client, sample_camera):
        resp = client.get("/api/stats")
        assert resp.status_code == 200
        data = resp.json()
        assert data["active_cameras"] == 1

    def test_stats_reflect_zone(self, client, sample_zone):
        resp = client.get("/api/stats")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_zones"] == 1
        assert data["occupied_zones"] == 0
        assert data["free_zones"] == 1
        assert data["occupancy_rate_pct"] == 0.0

    def test_stats_reflect_vehicle_and_session(self, client, sample_camera):
        client.post("/api/sessions/observation", json={
            "camera_id": "cam_test",
            "track_id": 55,
            "bbox": {"x1": 0, "y1": 0, "x2": 10, "y2": 10},
            "plate_number": "UP32KX5050",
        })
        resp = client.get("/api/stats")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_vehicles"] == 1
        assert data["active_sessions"] == 1

    def test_stats_keys_present(self, client):
        resp = client.get("/api/stats")
        keys = resp.json().keys()
        for expected in [
            "total_vehicles", "active_sessions", "total_zones",
            "occupied_zones", "free_zones", "occupancy_rate_pct", "active_cameras"
        ]:
            assert expected in keys
