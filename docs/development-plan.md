# vFinder — Development Plan

## Milestone Overview

| # | Milestone | Status | Description |
|---|-----------|--------|-------------|
| 1 | Project Foundation | ✅ **Complete** | Structure, backend skeleton, frontend skeleton, Docker, docs |
| 2 | OpenCV Video Processing | ✅ **Complete** | Frame capture, preprocessing, video source abstraction |
| 3 | YOLO Vehicle Detection | ✅ **Complete** | YOLOv8 inference, bounding-box output, detection service |
| 4 | ByteTrack Tracking | ✅ **Complete** | Multi-object tracking, persistent track IDs |
| 5 | Parking Zone Mapping | ✅ **Complete** | Geometric zone assignment, zone configuration |
| 6 | PostgreSQL Full Schema | ✅ **Complete** | ORM models, Alembic migrations, seed data |
| 7 | Parking Session Management | ✅ **Complete** | Session open/close, vehicle history |
| 8 | ANPR / OCR | ✅ **Complete** | Plate detection, EasyOCR/PaddleOCR integration |
| 9 | FastAPI REST API | ✅ **Complete** | Full CRUD endpoints, vehicle search API, vision pipeline ingestion |
| 10 | React Frontend (Complete) | ✅ **Complete** | Owner search UI, admin dashboard |
| 11 | Real-time WebSocket | ✅ **Complete** | Live frame events, admin live monitor |
| 12 | Parking Map & Location UI | ✅ **Complete** | Visual zone map, vehicle pin on map |
| 13 | Testing & Evaluation | ✅ **Complete** | Detection accuracy, API tests, E2E tests |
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

**Deliverables**:
- [x] `ByteTracker` engine integrating `Detection` objects from Milestone 3
- [x] Track lifecycle state management (`NEW` → `ACTIVE` → `LOST` → `REMOVED`)
- [x] 8D Kalman filter for bounding box motion prediction
- [x] Two-stage ByteTrack association (high-score & low-score recovery)
- [x] Typed `Track` and `TrackState` dataclasses with trajectory history
- [x] Comprehensive test suite (`TestByteTracker`, `TestKalmanFilter`, `TestMatching`)

---

## Milestone 5 — Parking Zone Mapping

**Goal**: Map track positions to named parking zones.

**Deliverables**:
- [x] Structured `Zone` and `ZoneAssignment` dataclasses
- [x] Fast 2D point-in-polygon algorithm (ray casting & OpenCV acceleration)
- [x] `ZoneMapper` with bottom-center anchor vehicle localization
- [x] Multi-camera zone isolation and live occupancy aggregation
- [x] JSON configuration loading and saving (`data/zones/sample_zones.json`)
- [x] Comprehensive test suite (`TestGeometry`, `TestZoneDatatypes`, `TestZoneMapper`)

---

## Milestone 6 — PostgreSQL Full Schema

**Goal**: Design and migrate the production database schema.

**Deliverables**:
- [x] SQLAlchemy 2.0 ORM models: `Camera`, `ParkingZone`, `Vehicle`, `ParkingSession`, `TrackingEvent`
- [x] Relational integrity with cascading foreign keys and indexes
- [x] Initial Alembic migration (`0001_initial_schema.py`)
- [x] Database seed script (`scripts/seed_database.py`)
- [x] Comprehensive unit tests (`TestCameraModel`, `TestParkingZoneModel`, `TestVehicleModel`, `TestParkingSessionModel`, `TestTrackingEventModel`, `TestCascadeDeletions`)

---

## Milestone 7 — Parking Session Management

**Goal**: Persist vehicle sightings as structured parking sessions.

**Deliverables**:
- [x] Pydantic schemas for Vehicle, ParkingZone, Camera, and ParkingSession
- [x] `VehicleService` with plate search and entity resolution
- [x] `ParkingZoneService` with occupancy tracking and slot analytics
- [x] `ParkingSessionService` with track-to-session bridge (`process_track_observation`)
- [x] Automated session timeout cleanup for lost vehicle tracks
- [x] Unit test suite (`TestVehicleService`, `TestParkingSessionService`)

---

## Milestone 8 — ANPR / OCR

**Goal**: Read licence plate numbers from vehicle crops.

**Deliverables**:
- [x] `PlateDetection` and `ANPRResult` typed result dataclasses
- [x] `extract_vehicle_crop` with configurable padding, boundary clamping
- [x] `preprocess_crop_for_ocr` — CLAHE + bilateral filter + Otsu binarisation
- [x] `text_processor` — plate cleaning, Indian + generic regex validators, confidence scoring, OCR char substitution correction
- [x] `ANPREngine` with lazy EasyOCR loading, per-track rate limiting, confidence locking
- [x] ANPR settings added to `backend/app/core/config.py`
- [x] Comprehensive unit test suite (`TestCrop`, `TestTextProcessor`, `TestDatatypes`, `TestANPREngine`) — 34 tests, mocked EasyOCR

---

## Milestone 9 — FastAPI REST API (Full)

**Goal**: Expose all backend capabilities through a clean REST API.

**Deliverables**:
- [x] `CameraService` — full CRUD for camera entities
- [x] `GET  /api/vehicles/{plate}` — vehicle location lookup with active session/zone
- [x] `GET  /api/vehicles` — list and search vehicles by partial plate
- [x] `GET  /api/vehicles/{id}/history` — vehicle parking history
- [x] `GET  /api/zones` — list/filter zones; `POST`, `PUT`, `DELETE` CRUD
- [x] `GET  /api/zones/stats/occupancy` — real-time occupancy analytics
- [x] `GET  /api/cameras` — list/filter cameras; `POST`, `PUT`, `DELETE` CRUD
- [x] `GET  /api/sessions` — list sessions with status/camera/zone filters
- [x] `POST /api/sessions/observation` — vision pipeline ingestion bridge
- [x] `POST /api/sessions/{id}/close` — close active session
- [x] `POST /api/sessions/timeout` — timeout stale sessions
- [x] `GET  /api/stats` — system-wide statistics
- [x] Comprehensive API test suite (49 tests, all pass) using SQLite in-memory + StaticPool
- [x] `docs/api.md` fully updated with all endpoints, request/response examples

---

## Milestone 10 — React Frontend (Complete)

**Goal**: Build both user-facing interfaces.

**Deliverables**:
- [x] Client-side routing with `react-router-dom` (`/`, `/find`, `/admin`, `/admin/sessions`, `/admin/zones`, `/admin/cameras`)
- [x] Fully typed API service layer mirroring backend responses and handling errors
- [x] Reusable glassmorphic UI components (Spinner, Badge, StatCard, Sidebar, AdminLayout)
- [x] Responsive Vehicle Owner Search page (`/find`) with interactive plate input, status indicator, and parking history
- [x] Admin Dashboard (`/admin`) displaying aggregated live statistics and active session overview
- [x] Admin Zones view (`/admin/zones`) with deletion, real-time occupancy statistics, and visual mini-grid
- [x] Admin Cameras view (`/admin/cameras`) with stream details, enable/disable toggles, and register deletion
- [x] Admin Sessions view (`/admin/sessions`) with filterable status tabs and manually closing sessions
- [x] Confirmed clean compilation with TypeScript build pipeline (`npm run build` succeeds)
- [x] Local development environment configured and serving on `http://localhost:5173/`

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
