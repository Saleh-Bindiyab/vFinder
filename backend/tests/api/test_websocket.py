"""
tests/api/test_websocket.py
===========================
Integration tests for the WebSocket server endpoints and real-time broadcasting.
"""

import pytest
from fastapi.testclient import TestClient


def test_websocket_connection_and_broadcast(client: TestClient, sample_camera):
    """
    Test that a client can connect to the WebSocket endpoint,
    and when a track observation is posted, the client receives the broadcast message.
    """
    # Establish WebSocket connection
    with client.websocket_connect("/ws/monitor") as websocket:
        # Send an observation post request
        payload = {
            "camera_id": "cam_test",
            "track_id": 123,
            "bbox": {"x1": 50, "y1": 50, "x2": 150, "y2": 150},
            "plate_number": "KA03MM8888",
            "vehicle_type": "car",
            "confidence": 0.99,
            "frame_index": 200,
        }
        resp = client.post("/api/sessions/observation", json=payload)
        assert resp.status_code == 201

        # Receive data from the websocket and verify
        data = websocket.receive_json()
        assert data["event_type"] == "track_observation"
        assert data["camera_id"] == "cam_test"
        assert data["track_id"] == 123
        assert data["plate_number"] == "KA03MM8888"
        assert data["vehicle_type"] == "car"
        assert data["confidence"] == 0.99
        assert data["frame_index"] == 200
        assert "frame_timestamp" in data
        assert "id" in data


def test_websocket_multiple_clients(client: TestClient, sample_camera):
    """
    Test that multiple clients can connect and all receive the broadcast message.
    """
    with client.websocket_connect("/ws/monitor") as ws1:
        with client.websocket_connect("/ws/monitor") as ws2:
            payload = {
                "camera_id": "cam_test",
                "track_id": 456,
                "bbox": {"x1": 0, "y1": 0, "x2": 10, "y2": 10},
                "plate_number": "DL02C1234",
            }
            resp = client.post("/api/sessions/observation", json=payload)
            assert resp.status_code == 201

            data1 = ws1.receive_json()
            data2 = ws2.receive_json()

            assert data1["track_id"] == 456
            assert data2["track_id"] == 456
