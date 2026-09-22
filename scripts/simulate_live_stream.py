"""
vFinder — Live Observation Stream Simulator
=============================================
Simulates real-time vision pipeline observations by posting track events
to the API server every 2 seconds. Demonstrates live WebSocket streaming on
the Admin Live Monitor and Parking Map pages.
"""

import json
import random
import time
import urllib.request
import urllib.error

API_URL = "http://localhost:8000/api/sessions/observation"

PLATES = ["MH12AB1234", "KA05EV9999", "DL01XY7777", "GJ06CC4321", "TN07BB5555"]
VEHICLE_TYPES = ["car", "suv", "sedan", "ev"]
ZONES = ["zone_a1", "zone_a2", "zone_ev1", "zone_b1"]
CAMERAS = ["cam_01", "cam_02"]


def run_simulation(interval_sec: float = 2.0):
    print("=" * 60)
    print(" 📡 vFinder Live Stream Simulator Started")
    print(f" Posting live track observations to {API_URL} every {interval_sec}s")
    print(" Open http://localhost:5174/admin/monitor or /admin/map in your browser!")
    print("=" * 60 + "\n", flush=True)

    frame_index = 100

    try:
        while True:
            frame_index += 1
            cam_id = random.choice(CAMERAS)
            zone_id = random.choice(ZONES)
            plate = random.choice(PLATES)
            vtype = random.choice(VEHICLE_TYPES)
            track_id = random.randint(100, 999)

            x1 = random.randint(50, 700)
            y1 = random.randint(100, 400)
            bbox = {"x1": x1, "y1": y1, "x2": x1 + 150, "y2": y1 + 120}
            anchor = [x1 + 75, y1 + 120]

            payload = {
                "camera_id": cam_id,
                "track_id": track_id,
                "bbox": bbox,
                "zone_id": zone_id,
                "anchor_point": anchor,
                "plate_number": plate,
                "vehicle_type": vtype,
                "confidence": round(random.uniform(0.85, 0.99), 2),
                "frame_index": frame_index,
            }

            data_bytes = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(
                API_URL,
                data=data_bytes,
                headers={"Content-Type": "application/json"},
                method="POST",
            )

            try:
                with urllib.request.urlopen(req, timeout=2.0) as resp:
                    print(f" [Frame #{frame_index}] Broadcasted: {plate} ({vtype}) on {cam_id} -> {zone_id}", flush=True)
            except urllib.error.HTTPError as e:
                print(f" [Frame #{frame_index}] HTTP {e.code}: {e.reason}", flush=True)
            except Exception as e:
                print(f" [Frame #{frame_index}] Error: {e}", flush=True)

            time.sleep(interval_sec)

    except KeyboardInterrupt:
        print("\nSimulation stopped.")


if __name__ == "__main__":
    run_simulation(interval_sec=2.0)
