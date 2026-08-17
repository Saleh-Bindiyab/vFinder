# vFinder — System Architecture

## Overview

vFinder is built as a **modular monorepo** with three primary layers that are
strictly separated at the import level:

```
┌──────────────────────────────────────────────────────────────────────────┐
│                            vFinder Monorepo                              │
├──────────────────┬───────────────────────────┬───────────────────────────┤
│   vision/        │        backend/            │       frontend/           │
│   (Pure Python + │   (FastAPI + SQLAlchemy)   │  (React + TypeScript +    │
│    OpenCV/YOLO)  │                            │   Vite + Tailwind CSS)    │
└──────────────────┴───────────────────────────┴───────────────────────────┘
         │                    │                            │
         └──────────────→  REST / WebSocket ──────────────┘
                         (JSON over HTTP)
```

---

## Layer Responsibilities

### `vision/` — Computer Vision Pipeline

- **No** imports from `backend/` or `frontend/`.
- Each sub-module has a single responsibility.
- Outputs structured Python objects (dataclasses/dicts), never ORM instances.

| Sub-module | Responsibility |
|------------|---------------|
| `preprocessing/` | Frame capture, resize, denoise |
| `detection/` | YOLO inference → bounding boxes |
| `tracking/` | ByteTrack → track IDs per frame |
| `zone_mapping/` | Map track position → parking zone |
| `anpr/` | OCR on cropped licence-plate regions |
| `pipeline/` | Orchestrate full CV chain |

### `backend/` — FastAPI Application

- Receives results from the vision pipeline via internal service calls or
  a message queue (to be decided in Milestone 9).
- Persists data to PostgreSQL via SQLAlchemy.
- Exposes REST endpoints and WebSocket channels.
- **No** OpenCV or YOLO imports inside `backend/`.

| Sub-package | Responsibility |
|-------------|---------------|
| `api/` | FastAPI route handlers |
| `core/` | Config, logging |
| `db/` | Engine, session factory |
| `models/` | SQLAlchemy ORM models |
| `schemas/` | Pydantic request/response schemas |
| `services/` | Business logic (between API and DB) |

### `frontend/` — React Web Application

- Communicates **only** through the FastAPI REST/WebSocket API.
- No direct database access.
- Two primary UX surfaces: vehicle-owner search & admin dashboard.

---

## Data Flow

```
CCTV / Video File
       │
       ▼
vision/preprocessing/
  Frame capture → resize → colour normalisation
       │
       ▼
vision/detection/
  YOLO inference → [BoundingBox(x,y,w,h, class, confidence), ...]
       │
       ▼
vision/tracking/
  ByteTrack → [Track(id, bbox, class), ...]
       │
       ▼
vision/zone_mapping/
  Geometric zone test → Track + zone_id
       │
       ▼
vision/anpr/   (optional)
  Crop → OCR → plate_number
       │
       ▼
backend/services/
  ParkingSessionService → upsert parking session in PostgreSQL
       │
       ▼
backend/api/
  REST GET /vehicles/{plate}  →  JSON response
  WebSocket /ws/monitor       →  real-time frame events
       │
       ▼
frontend/
  Vehicle Owner: search by plate → view location on map
  Admin: live monitor → zone view → session history
```

---

## Architectural Rules (enforced)

1. `vision/` never imports from `app/` (backend).
2. `app/models/` never imports from `vision/`.
3. Configuration is read only from `app/core/config.py` (backend) and
   Vite env vars (frontend). No hardcoded secrets.
4. Each vision module is independently importable and testable.
5. The FastAPI service layer (`services/`) is the only place that
   coordinates between database and pipeline results.

---

## Technology Versions (locked for this project)

| Technology | Version |
|-----------|---------|
| Python | 3.11 |
| FastAPI | 0.111.x |
| SQLAlchemy | 2.0.x |
| Alembic | 1.13.x |
| PostgreSQL | 15 |
| Node.js | 20 LTS |
| React | 18 |
| TypeScript | 5.x |
| Vite | 5.x |
| Tailwind CSS | 3.x |
| Docker Compose | v2 |
