"""
tests/api/test_cameras.py
==========================
Integration tests for the /api/cameras endpoints.
"""

import pytest


class TestListCameras:

    def test_list_cameras_empty(self, client):
        resp = client.get("/api/cameras")
        assert resp.status_code == 200
        assert resp.json() == []

    def test_list_cameras_returns_registered(self, client, sample_camera):
        resp = client.get("/api/cameras")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 1
        assert data[0]["id"] == "cam_test"
        assert data[0]["name"] == "Test Camera"

    def test_list_cameras_filter_active(self, client, sample_camera):
        resp = client.get("/api/cameras?is_active=true")
        assert resp.status_code == 200
        assert len(resp.json()) == 1

        resp2 = client.get("/api/cameras?is_active=false")
        assert resp2.status_code == 200
        assert len(resp2.json()) == 0


class TestGetCamera:

    def test_get_existing_camera(self, client, sample_camera):
        resp = client.get("/api/cameras/cam_test")
        assert resp.status_code == 200
        data = resp.json()
        assert data["id"] == "cam_test"
        assert data["stream_url"] == "rtsp://192.168.1.10:554/live"

    def test_get_nonexistent_camera(self, client):
        resp = client.get("/api/cameras/nonexistent")
        assert resp.status_code == 404
        assert resp.json()["detail"] == "Camera not found"


class TestCreateCamera:

    def test_create_camera_success(self, client):
        payload = {
            "id": "cam_new",
            "name": "New Camera",
            "location": "East Lot, Pole #2",
            "stream_url": "rtsp://192.168.1.20:554/live",
            "fps": 25.0,
            "resolution": "1920x1080",
            "is_active": True,
        }
        resp = client.post("/api/cameras", json=payload)
        assert resp.status_code == 201
        data = resp.json()
        assert data["id"] == "cam_new"
        assert data["fps"] == 25.0

    def test_create_camera_duplicate(self, client, sample_camera):
        payload = {
            "id": "cam_test",
            "name": "Duplicate",
            "location": "X",
            "stream_url": "rtsp://x",
        }
        resp = client.post("/api/cameras", json=payload)
        assert resp.status_code == 409

    def test_create_camera_missing_required(self, client):
        resp = client.post("/api/cameras", json={"id": "cam_missing"})
        assert resp.status_code == 422


class TestUpdateCamera:

    def test_update_camera(self, client, sample_camera):
        resp = client.put("/api/cameras/cam_test", json={"name": "Updated Camera", "fps": 15.0})
        assert resp.status_code == 200
        data = resp.json()
        assert data["name"] == "Updated Camera"
        assert data["fps"] == 15.0

    def test_update_nonexistent_camera(self, client):
        resp = client.put("/api/cameras/ghost", json={"name": "X"})
        assert resp.status_code == 404


class TestDeleteCamera:

    def test_delete_camera(self, client, sample_camera):
        resp = client.delete("/api/cameras/cam_test")
        assert resp.status_code == 204

        get_resp = client.get("/api/cameras/cam_test")
        assert get_resp.status_code == 404

    def test_delete_nonexistent_camera(self, client):
        resp = client.delete("/api/cameras/ghost")
        assert resp.status_code == 404
