# vFinder — API Reference

> **Status**: Milestone 9 — Full REST API implemented.

## Base URL

```
http://localhost:8000
```

## Interactive Docs

| Interface | URL |
|-----------|-----|
| Swagger UI | `http://localhost:8000/docs` |
| ReDoc | `http://localhost:8000/redoc` |
| OpenAPI JSON | `http://localhost:8000/openapi.json` |

---

## Endpoints

### Health

#### `GET /api/health`

Returns the API health status.

**Response — 200 OK**
```json
{ "status": "ok", "service": "vFinder API" }
```

---

### Vehicles

#### `GET /api/vehicles`

List vehicles with optional filters.

| Query Param | Type | Description |
|-------------|------|-------------|
| `is_active` | bool | Filter by active status |
| `q` | string | Partial plate number search |
| `skip` | int | Pagination offset (default 0) |
| `limit` | int | Max results (default 50) |

#### `GET /api/vehicles/{plate}`

Look up a vehicle by exact license plate (case-insensitive). Returns location data if currently parked.

**Response — 200 OK** (`VehicleLookupResponse`)
```json
{
  "id": "uuid",
  "plate_number": "MH12AB1234",
  "vehicle_type": "car",
  "color": "White",
  "make_model": "Toyota Camry",
  "is_active": true,
  "first_seen": "2026-01-01T10:00:00Z",
  "last_seen": "2026-08-30T18:00:00Z",
  "active_session_id": "uuid",
  "current_zone_id": "zone_a1",
  "current_camera_id": "cam_01",
  "last_anchor_point": [250, 480]
}
```

| HTTP Code | Meaning |
|-----------|---------|
| 200 | Vehicle found |
| 404 | Vehicle not found |

#### `GET /api/vehicles/{vehicle_id}/history`

Get parking session history for a vehicle.

| Query Param | Type | Description |
|-------------|------|-------------|
| `skip` | int | Pagination offset |
| `limit` | int | Max results (default 20) |

---

### Parking Zones

#### `GET /api/zones`

List parking zones.

| Query Param | Type | Description |
|-------------|------|-------------|
| `camera_id` | string | Filter by camera |
| `zone_type` | string | Filter by type (`standard`, `ev`, `handicap`, `reserved`) |
| `is_occupied` | bool | Filter by occupancy |

#### `GET /api/zones/stats/occupancy`

Real-time aggregated occupancy statistics.

**Response — 200 OK**
```json
{
  "total_slots": 50,
  "occupied_slots": 12,
  "free_slots": 38,
  "occupancy_rate_pct": 24.0
}
```

#### `GET /api/zones/{zone_id}`

Get a single zone.

#### `POST /api/zones`

Create a parking zone. **Body**: `ZoneCreate`

#### `PUT /api/zones/{zone_id}`

Update a zone. **Body**: `ZoneUpdate`

#### `DELETE /api/zones/{zone_id}`

Delete a zone (204 No Content).

---

### Cameras

#### `GET /api/cameras`

List cameras.

| Query Param | Type | Description |
|-------------|------|-------------|
| `is_active` | bool | Filter by active status |
| `skip` | int | Pagination offset |
| `limit` | int | Max results |

#### `GET /api/cameras/{camera_id}`

Get camera details.

#### `POST /api/cameras`

Register a new camera. **Body**: `CameraCreate`

```json
{
  "id": "cam_01",
  "name": "North Gate Camera",
  "location": "North Lot, Pole #4",
  "stream_url": "rtsp://192.168.1.50:554/live",
  "fps": 30.0,
  "resolution": "1280x720",
  "is_active": true
}
```

#### `PUT /api/cameras/{camera_id}`

Update camera configuration. **Body**: `CameraUpdate`

#### `DELETE /api/cameras/{camera_id}`

Delete a camera (cascades to zones and events).

---

### Sessions

#### `GET /api/sessions`

List parking sessions.

| Query Param | Type | Description |
|-------------|------|-------------|
| `status` | string | `active`, `completed`, `lost` |
| `camera_id` | string | Filter by camera |
| `zone_id` | string | Filter by zone |
| `skip` | int | Pagination offset |
| `limit` | int | Max results |

#### `GET /api/sessions/{session_id}`

Get detailed session including vehicle, zone, and camera relations.

#### `POST /api/sessions`

Manually create a session. **Body**: `SessionCreate`

#### `POST /api/sessions/{session_id}/close`

Close an active session (marks as `completed`).

#### `POST /api/sessions/timeout`

Trigger cleanup of stale sessions.

| Query Param | Type | Description |
|-------------|------|-------------|
| `timeout_minutes` | int | Inactivity threshold (default 15) |

**Response**
```json
{ "timed_out": 3, "timeout_minutes": 15 }
```

#### `POST /api/sessions/observation`

**Vision pipeline ingestion endpoint.** Ingest a real-time track observation from YOLO + ByteTrack + ANPR pipeline. Automatically creates or updates sessions.

**Body**: `TrackObservationRequest`
```json
{
  "camera_id": "cam_01",
  "track_id": 42,
  "bbox": {"x1": 120, "y1": 300, "x2": 280, "y2": 480},
  "zone_id": "zone_a1",
  "anchor_point": [200, 480],
  "plate_number": "MH12AB1234",
  "vehicle_type": "car",
  "confidence": 0.92,
  "frame_index": 1500
}
```

---

### Stats

#### `GET /api/stats`

Overall system statistics.

**Response — 200 OK** (`SystemStatsResponse`)
```json
{
  "total_vehicles": 247,
  "active_sessions": 42,
  "total_zones": 100,
  "occupied_zones": 42,
  "free_zones": 58,
  "occupancy_rate_pct": 42.0,
  "active_cameras": 6
}
```

---

## WebSocket (Milestone 11)

| Path | Description |
|------|-------------|
| `WS /ws/monitor` | Real-time tracking events stream |

---

## Error Responses

All errors follow this format:

```json
{ "detail": "Human-readable error message" }
```

| HTTP Code | Meaning |
|-----------|---------|
| 400 | Bad Request |
| 404 | Not Found |
| 409 | Conflict (duplicate resource) |
| 422 | Unprocessable Entity — validation error |
| 500 | Internal Server Error |
