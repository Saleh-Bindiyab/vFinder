"""
tests/api/test_vehicles.py
===========================
Integration tests for the /api/vehicles endpoints.
"""


class TestListVehicles:

    def test_list_vehicles_empty(self, client):
        resp = client.get("/api/vehicles")
        assert resp.status_code == 200
        assert resp.json() == []

    def test_list_vehicles_returns_created(self, client, sample_camera):
        # Ingest a track observation to create a vehicle
        payload = {
            "camera_id": "cam_test",
            "track_id": 1,
            "bbox": {"x1": 10, "y1": 20, "x2": 100, "y2": 150},
            "plate_number": "MH12AB1234",
            "vehicle_type": "car",
        }
        client.post("/api/sessions/observation", json=payload)

        resp = client.get("/api/vehicles")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 1
        assert data[0]["plate_number"] == "MH12AB1234"

    def test_list_vehicles_search_by_plate(self, client, sample_camera):
        for plate in ["MH12AB1234", "MH12CD5678", "KA01EF9999"]:
            client.post("/api/sessions/observation", json={
                "camera_id": "cam_test",
                "track_id": ord(plate[6]),
                "bbox": {"x1": 0, "y1": 0, "x2": 10, "y2": 10},
                "plate_number": plate,
            })
        resp = client.get("/api/vehicles?q=MH12")
        assert resp.status_code == 200
        assert len(resp.json()) == 2


class TestLookupVehicle:

    def test_lookup_existing_vehicle(self, client, sample_camera):
        client.post("/api/sessions/observation", json={
            "camera_id": "cam_test",
            "track_id": 42,
            "bbox": {"x1": 0, "y1": 0, "x2": 10, "y2": 10},
            "plate_number": "KA05ZZ1111",
        })
        resp = client.get("/api/vehicles/KA05ZZ1111")
        assert resp.status_code == 200
        data = resp.json()
        assert data["plate_number"] == "KA05ZZ1111"
        assert data["active_session_id"] is not None
        assert data["current_camera_id"] == "cam_test"

    def test_lookup_case_insensitive(self, client, sample_camera):
        client.post("/api/sessions/observation", json={
            "camera_id": "cam_test",
            "track_id": 99,
            "bbox": {"x1": 0, "y1": 0, "x2": 10, "y2": 10},
            "plate_number": "DL01XY9999",
        })
        resp = client.get("/api/vehicles/dl01xy9999")
        assert resp.status_code == 200
        assert resp.json()["plate_number"] == "DL01XY9999"

    def test_lookup_nonexistent_vehicle(self, client):
        resp = client.get("/api/vehicles/NOTEXIST")
        assert resp.status_code == 404

    def test_lookup_vehicle_history(self, client, sample_camera):
        obs = client.post("/api/sessions/observation", json={
            "camera_id": "cam_test",
            "track_id": 77,
            "bbox": {"x1": 0, "y1": 0, "x2": 10, "y2": 10},
            "plate_number": "GJ06HH0001",
        })
        session_data = obs.json()
        vehicle_id = session_data["vehicle_id"]

        resp = client.get(f"/api/vehicles/{vehicle_id}/history")
        assert resp.status_code == 200
        history = resp.json()
        assert len(history) >= 1

    def test_lookup_unknown_vehicle_history(self, client):
        resp = client.get("/api/vehicles/00000000-0000-0000-0000-000000000000/history")
        assert resp.status_code == 404
