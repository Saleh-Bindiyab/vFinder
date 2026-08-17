# ╔══════════════════════════════════════════════════════════════════════════╗
# ║                          vFinder                                        ║
# ║        Vehicle Detection and Tracking System for Parking Areas          ║
# ╚══════════════════════════════════════════════════════════════════════════╝

## Overview

**vFinder** is an intelligent, web-based parking management system that uses
computer vision (OpenCV + YOLO + ByteTrack) to automatically detect, track,
and locate vehicles in large parking areas.

## Problem Statement

In large parking areas, vehicle owners often forget where they parked.
Traditional CCTV systems require manual, time-consuming searches.
vFinder automates the entire process:

```
CCTV / Video → OpenCV → YOLO Detection → ByteTrack Tracking
→ Zone Mapping → ANPR → Database → API → Web Interface
```

## Users

| User | Interface | Primary Action |
|------|-----------|---------------|
| **Vehicle Owner** | Mobile-first web | Search vehicle by plate/ID |
| **Parking Admin** | Desktop dashboard | Monitor cameras, manage zones |

## Technology Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.11, FastAPI, Pydantic, SQLAlchemy, Alembic |
| Database | PostgreSQL 15 |
| Computer Vision | OpenCV, Ultralytics YOLO, ByteTrack, NumPy |
| ANPR (optional) | EasyOCR / PaddleOCR |
| Frontend | React 18, TypeScript, Vite, Tailwind CSS |
| Real-time | FastAPI WebSockets |
| DevOps | Docker, Docker Compose, pytest |

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         vFinder System                      │
├─────────────┬──────────────────────┬────────────────────────┤
│  vision/    │      backend/        │      frontend/         │
│             │                      │                        │
│ detection/  │  FastAPI REST API    │  React + TypeScript    │
│ tracking/   │  WebSocket endpoints │  Vehicle Owner UI      │
│ anpr/       │  SQLAlchemy ORM      │  Admin Dashboard       │
│ zone_mapping│  Alembic migrations  │  Tailwind CSS          │
│ pipeline/   │  PostgreSQL          │  Vite build            │
└─────────────┴──────────────────────┴────────────────────────┘
```

## Project Structure

```
vfinder/
├── backend/              # FastAPI backend
│   ├── app/
│   │   ├── api/          # Route handlers
│   │   ├── core/         # Config, logging
│   │   ├── db/           # Database session, base
│   │   ├── models/       # SQLAlchemy ORM models
│   │   ├── schemas/      # Pydantic request/response schemas
│   │   ├── services/     # Business logic
│   │   └── main.py       # Application entry point
│   ├── tests/            # Backend tests (pytest)
│   └── alembic/          # Database migrations
│
├── vision/               # Computer vision pipeline (CV only)
│   ├── detection/        # YOLO vehicle detection
│   ├── tracking/         # ByteTrack multi-object tracking
│   ├── preprocessing/    # Frame preprocessing utilities
│   ├── anpr/             # License plate recognition
│   ├── zone_mapping/     # Parking zone assignment
│   └── pipeline/         # End-to-end pipeline orchestration
│
├── frontend/             # React web application
│   ├── src/
│   │   ├── components/   # Reusable UI components
│   │   ├── pages/        # Page-level components
│   │   ├── layouts/      # Layout wrappers
│   │   ├── services/     # API client services
│   │   ├── hooks/        # Custom React hooks
│   │   ├── types/        # TypeScript type definitions
│   │   └── utils/        # Utility functions
│   └── public/
│
├── models/               # YOLO model weights (.pt files)
├── data/                 # Video/image data for testing
├── scripts/              # Utility scripts
├── tests/                # Integration tests
├── docs/                 # Project documentation
├── docker/               # Dockerfiles
├── .env.example          # Environment variable template
├── docker-compose.yml    # Multi-service orchestration
└── README.md
```

## Setup Instructions

### Prerequisites

- Python 3.11+
- Node.js 18+ and npm
- Docker and Docker Compose

### 1. Clone and Configure

```bash
git clone <repository-url>
cd vfinder
cp .env.example .env
# Edit .env with your actual values
```

### 2. Start PostgreSQL

```bash
docker compose up postgres -d
```

### 3. Run the Backend

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate

pip install -r requirements.txt

# Apply database migrations
alembic upgrade head

# Start the API server
uvicorn app.main:app --reload --port 8000
```

Backend will be available at: `http://localhost:8000`

Health check: `GET http://localhost:8000/api/health`

API docs: `http://localhost:8000/docs`

### 4. Run the Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend will be available at: `http://localhost:5173`

### 5. Run Backend Tests

```bash
cd backend
pytest tests/ -v
```

### 6. Run Everything with Docker Compose

```bash
docker compose up --build
```

## Current Milestone

**Milestone 1 — Project Foundation & Architecture** ✅

- Project structure created
- Backend skeleton (FastAPI)
- Frontend skeleton (React + TypeScript + Vite + Tailwind)
- PostgreSQL configured via Docker Compose
- Health check endpoint working
- Basic tests passing
- Documentation created

## Upcoming Milestones

| Milestone | Description |
|-----------|-------------|
| 2 | OpenCV video processing |
| 3 | YOLO vehicle detection |
| 4 | ByteTrack vehicle tracking |
| 5 | Parking zone mapping |
| 6 | PostgreSQL full schema |
| 7 | Parking session management |
| 8 | ANPR / OCR integration |
| 9 | Full FastAPI REST API |
| 10 | React frontend (complete) |
| 11 | Real-time WebSocket monitoring |
| 12 | Parking map & vehicle location UI |
| 13 | Testing and evaluation |
| 14 | Dockerization |
| 15 | Final deployment and documentation |

## API Reference

See [`docs/api.md`](docs/api.md) for the full API reference.

## Architecture Details

See [`docs/architecture.md`](docs/architecture.md) for detailed architecture documentation.

## Development Plan

See [`docs/development-plan.md`](docs/development-plan.md) for the full development roadmap.

---

*vFinder — Intelligent Parking, Powered by Computer Vision*
