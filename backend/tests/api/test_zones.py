"""
tests/api/test_zones.py
========================
Integration tests for the /api/zones endpoints.
"""


class TestListZones:

    def test_list_zones_empty(self, client):
        resp = client.get("/api/zones")
        assert resp.status_code == 200
        assert resp.json() == []

    def test_list_zones_returns_zone(self, client, sample_zone):
        resp = client.get("/api/zones")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 1
        assert data[0]["id"] == "zone_test"

    def test_filter_by_camera(self, client, sample_zone):
        resp = client.get("/api/zones?camera_id=cam_test")
        assert resp.status_code == 200
        assert len(resp.json()) == 1

        resp2 = client.get("/api/zones?camera_id=nonexistent")
        assert resp2.status_code == 200
        assert len(resp2.json()) == 0

    def test_filter_by_is_occupied(self, client, sample_zone):
        resp = client.get("/api/zones?is_occupied=false")
        assert resp.status_code == 200
        assert len(resp.json()) == 1

        resp2 = client.get("/api/zones?is_occupied=true")
        assert resp2.status_code == 200
        assert len(resp2.json()) == 0


class TestGetZone:

    def test_get_existing_zone(self, client, sample_zone):
        resp = client.get("/api/zones/zone_test")
        assert resp.status_code == 200
        data = resp.json()
        assert data["id"] == "zone_test"
        assert data["zone_type"] == "standard"

    def test_get_nonexistent_zone(self, client):
        resp = client.get("/api/zones/ghost")
        assert resp.status_code == 404


class TestCreateZone:

    def test_create_zone_success(self, client, sample_camera):
        payload = {
            "id": "zone_new",
            "name": "Zone B - Slot 1",
            "camera_id": "cam_test",
            "polygon_coords": [[0.0, 0.0], [100.0, 0.0], [100.0, 100.0], [0.0, 100.0]],
            "capacity": 1,
            "zone_type": "ev",
            "floor_number": 2,
            "section": "B",
            "extra_metadata": {},
        }
        resp = client.post("/api/zones", json=payload)
        assert resp.status_code == 201
        data = resp.json()
        assert data["id"] == "zone_new"
        assert data["zone_type"] == "ev"

    def test_create_zone_duplicate(self, client, sample_zone):
        payload = {
            "id": "zone_test",
            "name": "Dup",
            "camera_id": "cam_test",
            "polygon_coords": [[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]],
        }
        resp = client.post("/api/zones", json=payload)
        assert resp.status_code == 409


class TestUpdateZone:

    def test_update_zone(self, client, sample_zone):
        resp = client.put("/api/zones/zone_test", json={"name": "Updated Zone", "capacity": 3})
        assert resp.status_code == 200
        data = resp.json()
        assert data["name"] == "Updated Zone"
        assert data["capacity"] == 3

    def test_update_nonexistent(self, client):
        resp = client.put("/api/zones/ghost", json={"name": "X"})
        assert resp.status_code == 404


class TestDeleteZone:

    def test_delete_zone(self, client, sample_zone):
        resp = client.delete("/api/zones/zone_test")
        assert resp.status_code == 204

        get_resp = client.get("/api/zones/zone_test")
        assert get_resp.status_code == 404

    def test_delete_nonexistent(self, client):
        resp = client.delete("/api/zones/ghost")
        assert resp.status_code == 404


class TestOccupancyStats:

    def test_occupancy_stats_empty(self, client):
        resp = client.get("/api/zones/stats/occupancy")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_slots"] == 0
        assert data["occupied_slots"] == 0
        assert data["free_slots"] == 0
        assert data["occupancy_rate_pct"] == 0.0

    def test_occupancy_stats_with_zone(self, client, sample_zone):
        resp = client.get("/api/zones/stats/occupancy")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_slots"] == 1
        assert data["occupied_slots"] == 0
        assert data["free_slots"] == 1
