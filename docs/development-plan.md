# vFinder — Development Plan

## Milestone Overview

| # | Milestone | Status | Description |
|---|-----------|--------|-------------|
| 1 | Project Foundation | ✅ **Complete** | Structure, backend skeleton, frontend skeleton, Docker, docs |
| 2 | OpenCV Video Processing | ⬜ Pending | Frame capture, preprocessing, video source abstraction |
| 3 | YOLO Vehicle Detection | ⬜ Pending | YOLOv8 inference, bounding-box output, detection service |
| 4 | ByteTrack Tracking | ⬜ Pending | Multi-object tracking, persistent track IDs |
| 5 | Parking Zone Mapping | ⬜ Pending | Geometric zone assignment, zone configuration |
| 6 | PostgreSQL Full Schema | ⬜ Pending | ORM models, Alembic migrations, seed data |
| 7 | Parking Session Management | ⬜ Pending | Session open/close, vehicle history |
| 8 | ANPR / OCR | ⬜ Pending | Plate detection, EasyOCR/PaddleOCR integration |
| 9 | FastAPI REST API | ⬜ Pending | Full CRUD endpoints, vehicle search API |
| 10 | React Frontend (Complete) | ⬜ Pending | Owner search UI, admin dashboard |
| 11 | Real-time WebSocket | ⬜ Pending | Live frame events, admin live monitor |
| 12 | Parking Map & Location UI | ⬜ Pending | Visual zone map, vehicle pin on map |
| 13 | Testing & Evaluation | ⬜ Pending | Detection accuracy, API tests, E2E tests |
| 14 | Dockerization | ⬜ Pending | Production Dockerfiles, compose hardening |
| 15 | Deployment & Docs | ⬜ Pending | Final deployment, user guide, academic report |

---

## Milestone 1 — Project Foundation (Current)

**Goal**: Establish the entire project skeleton so every team member can
work in parallel on their component without blocking others.

**Deliverables**:
- [x] Monorepo folder structure
- [x] Backend Python environment (FastAPI, SQLAlchemy, Alembic)
- [x] `GET /api/health` endpoint (returns `{"status":"ok","service":"vFinder API"}`)
- [x] Frontend React + TypeScript + Vite scaffold
- [x] Tailwind CSS configured
- [x] PostgreSQL via Docker Compose
- [x] `.env.example` with all anticipated env vars
- [x] `.gitignore`
- [x] `README.md`
- [x] `docs/architecture.md`, `docs/development-plan.md`, `docs/api.md`
- [x] pytest test for health endpoint (must pass)
- [x] Frontend dev server starts cleanly

---

## Milestone 2 — OpenCV Video Processing

**Goal**: Implement the video ingestion and preprocessing layer.

**Planned work**:
- `VideoCapture` wrapper (file + RTSP + webcam)
- Frame iterator with configurable FPS
- Frame preprocessing: resize, BGR→RGB, normalise
- Unit tests with a sample video clip

---

## Milestone 3 — YOLO Vehicle Detection

**Goal**: Integrate YOLOv8 to detect vehicles in preprocessed frames.

**Planned work**:
- `YOLODetector` class wrapping `ultralytics.YOLO`
- Filter by vehicle classes (car, truck, motorbike, bus)
- Configurable confidence threshold (from `settings.CONFIDENCE_THRESHOLD`)
- Return typed `Detection` dataclass
- Unit tests with static images

---

## Milestone 4 — ByteTrack Multi-Object Tracking

**Goal**: Assign persistent track IDs to detected vehicles across frames.

**Planned work**:
- `ByteTracker` wrapper integrating detections from Milestone 3
- Track lifecycle: new → active → lost → removed
- Return typed `Track` dataclass per frame
- Unit tests

---

## Milestone 5 — Parking Zone Mapping

**Goal**: Map track positions to named parking zones.

**Planned work**:
- Zone definition format (JSON polygon coordinates per camera)
- `ZoneMapper` that does point-in-polygon tests
- Configurable zones (editable from admin dashboard later)
- Unit tests with synthetic coordinates

---

## Milestone 6 — PostgreSQL Full Schema

**Goal**: Design and migrate the production database schema.

**Planned models**:
- `Vehicle` (id, plate, vehicle_type, first_seen, last_seen)
- `Camera` (id, name, location, stream_url, zone_id)
- `ParkingZone` (id, name, camera_id, polygon_coords)
- `ParkingSession` (id, vehicle_id, zone_id, entry_time, exit_time)
- `TrackingEvent` (id, session_id, track_id, frame_ts, bbox)

---

## Milestone 7 — Parking Session Management

**Goal**: Persist vehicle sightings as structured parking sessions.

**Planned work**:
- `ParkingSessionService` — open/update/close sessions
- Vehicle CRUD (`VehicleService`)
- Background task: session timeout for lost tracks

---

## Milestone 8 — ANPR / OCR

**Goal**: Read licence plate numbers from vehicle crops.

**Planned work**:
- Plate region detector (secondary YOLO model or OpenCV heuristics)
- EasyOCR integration with post-processing
- PaddleOCR as optional alternative
- Confidence threshold + fallback to tracker ID

---

## Milestone 9 — FastAPI REST API (Full)

**Goal**: Expose all backend capabilities through a clean REST API.

**Planned endpoints**:
- `GET  /api/vehicles/{plate}` — vehicle location lookup
- `GET  /api/sessions` — list parking sessions
- `GET  /api/zones` — list parking zones
- `GET  /api/cameras` — list cameras
- `POST /api/cameras` — register a camera
- `WS   /ws/monitor` — real-time tracking events

---

## Milestone 10 — React Frontend (Complete)

**Goal**: Build both user-facing interfaces.

**Planned work**:
- Vehicle owner: search bar → result card → map pin
- Admin dashboard: sidebar navigation, overview cards
- Responsive layouts (mobile-first for owner, desktop for admin)
- API client service layer (Axios or fetch)

---

## Milestone 11 — Real-time WebSocket

**Goal**: Push live tracking events to the admin dashboard.

**Planned work**:
- FastAPI WebSocket endpoint
- React `useWebSocket` hook
- Live frame event cards in admin monitor view

---

## Milestone 12 — Parking Map & Location UI

**Goal**: Visualise parking zones and vehicle locations on an interactive map.

**Planned work**:
- SVG or Canvas-based parking lot map
- Zone polygons drawn from database config
- Vehicle pin placed in correct zone on search result

---

## Milestone 13 — Testing & Evaluation

**Goal**: Validate the full system end-to-end.

**Planned work**:
- Detection accuracy evaluation (mAP on test dataset)
- Tracking evaluation (MOTA/IDF1 metrics)
- API integration tests (pytest + httpx)
- Frontend E2E tests (Playwright)

---

## Milestone 14 — Dockerization

**Goal**: Production-grade containerisation.

**Planned work**:
- Multi-stage backend Dockerfile (build + runtime layers)
- Nginx reverse proxy container
- Production docker-compose with secrets management
- Health checks on all containers

---

## Milestone 15 — Deployment & Documentation

**Goal**: Deploy and document the complete system.

**Planned work**:
- Deployment guide (VPS / on-premises server)
- User guide for vehicle owners
- Admin guide
- Academic report (system description, results, evaluation)
