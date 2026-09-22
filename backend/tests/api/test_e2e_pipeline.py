"""
tests/api/test_e2e_pipeline.py
==============================
End-to-End integration test validating the entire vFinder pipeline:
Vision Observation Ingest -> Database Session Creation -> WebSocket Broadcast -> Vehicle Owner Lookup -> Active Map Pins -> Session Close.
"""

import pytest
from fastapi.testclient import TestClient


def test_e2e_pipeline_full_workflow(client: TestClient):
    """
    Validates complete end-to-end integration across camera registration,
    zone setup, track observation ingestion, WebSocket event fan-out,
    vehicle owner search lookup, active map pin retrieval, and session close.
    """
    # 1. Register Camera
    cam_resp = client.post(
        "/api/cameras",
        json={
            "id": "cam_e2e_01",
            "name": "E2E Entrance Cam",
            "location": "Gate A",
            "stream_url": "rtsp://192.168.1.100/live",
            "fps": 30,
        },
    )
    assert cam_resp.status_code == 201

    # 2. Register Zone
    zone_resp = client.post(
        "/api/zones",
        json={
            "id": "zone_e2e_01",
            "name": "Slot E2E 1",
            "camera_id": "cam_e2e_01",
            "polygon_coords": [[100, 100], [300, 100], [300, 300], [100, 300]],
            "capacity": 1,
            "zone_type": "standard",
            "floor_number": 1,
        },
    )
    assert zone_resp.status_code == 201

    # 3. Connect WebSocket client & Ingest Track Observation
    with client.websocket_connect("/ws/monitor") as ws:
        obs_payload = {
            "camera_id": "cam_e2e_01",
            "track_id": 999,
            "bbox": {"x1": 150, "y1": 150, "x2": 250, "y2": 250},
            "zone_id": "zone_e2e_01",
            "anchor_point": [200, 200],
            "plate_number": "KA01E2E99",
            "vehicle_type": "car",
            "confidence": 0.98,
            "frame_index": 50,
        }

        ingest_resp = client.post("/api/sessions/observation", json=obs_payload)
        assert ingest_resp.status_code == 201
        session_data = ingest_resp.json()
        session_id = session_data["id"]
        vehicle_id = session_data["vehicle_id"]

        # 4. Verify WebSocket receives live broadcast
        ws_msg = ws.receive_json()
        assert ws_msg["event_type"] == "track_observation"
        assert ws_msg["plate_number"] == "KA01E2E99"
        assert ws_msg["camera_id"] == "cam_e2e_01"
        assert ws_msg["zone_id"] == "zone_e2e_01"

    # 5. Vehicle Owner Search Lookup (/api/vehicles/KA01E2E99)
    lookup_resp = client.get("/api/vehicles/KA01E2E99")
    assert lookup_resp.status_code == 200
    lookup_data = lookup_resp.json()
    assert lookup_data["plate_number"] == "KA01E2E99"
    assert lookup_data["active_session_id"] == session_id
    assert lookup_data["current_zone_id"] == "zone_e2e_01"
    assert lookup_data["current_camera_id"] == "cam_e2e_01"
    assert lookup_data["last_anchor_point"] == [200, 200]

    # 6. Active Map Pins Retrieval (/api/sessions/active-pins)
    pins_resp = client.get("/api/sessions/active-pins?camera_id=cam_e2e_01")
    assert pins_resp.status_code == 200
    pins = pins_resp.json()
    assert len(pins) == 1
    assert pins[0]["plate_number"] == "KA01E2E99"
    assert pins[0]["anchor_point"] == [200, 200]

    # 7. Close Session
    close_resp = client.post(f"/api/sessions/{session_id}/close")
    assert close_resp.status_code == 200
    assert close_resp.json()["status"] == "completed"

    # 8. Verify vehicle active session cleared
    lookup_after_close = client.get("/api/vehicles/KA01E2E99").json()
    assert lookup_after_close["active_session_id"] is None
