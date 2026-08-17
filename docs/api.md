# vFinder — API Reference

> **Status**: Milestone 1 — Only the health endpoint is implemented.
> This document will grow with each milestone.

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

### `GET /api/health`

Returns the current health status of the vFinder API.

**Authentication**: None required.

**Request**

```http
GET /api/health HTTP/1.1
Host: localhost:8000
```

**Response — 200 OK**

```json
{
  "status": "ok",
  "service": "vFinder API"
}
```

| Field | Type | Description |
|-------|------|-------------|
| `status` | `string` | Always `"ok"` when the service is running |
| `service` | `string` | Service identifier |

---

## Planned Endpoints (Future Milestones)

### Milestone 9+

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/api/vehicles/{plate}` | Look up a vehicle by plate number |
| `GET` | `/api/vehicles` | List all known vehicles (admin) |
| `GET` | `/api/sessions` | List parking sessions |
| `GET` | `/api/sessions/{id}` | Get a specific session |
| `GET` | `/api/zones` | List parking zones |
| `POST` | `/api/zones` | Create a parking zone |
| `PUT` | `/api/zones/{id}` | Update a parking zone |
| `DELETE` | `/api/zones/{id}` | Delete a parking zone |
| `GET` | `/api/cameras` | List registered cameras |
| `POST` | `/api/cameras` | Register a camera |
| `GET` | `/api/stats` | System statistics |

### WebSocket (Milestone 11+)

| Path | Description |
|------|-------------|
| `WS /ws/monitor` | Real-time tracking events stream |

---

## Error Responses

All error responses follow this format:

```json
{
  "detail": "Human-readable error message"
}
```

| HTTP Code | Meaning |
|-----------|---------|
| 400 | Bad Request — invalid input |
| 404 | Not Found — resource does not exist |
| 422 | Unprocessable Entity — validation error |
| 500 | Internal Server Error |
