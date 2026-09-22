"""
tests/api/conftest.py
=====================
Shared test fixtures for API endpoint tests.
Overrides the `get_db` dependency with an in-memory SQLite session.

Strategy: patch `app.db.session.engine` and `SessionLocal` so that both
the dependency override AND any service that calls `engine` directly share
the same in-memory SQLite database.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import app.db.session as db_session_module
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.camera import Camera
from app.models.zone import ParkingZone


SQLITE_URL = "sqlite:///:memory:"


@pytest.fixture(scope="function")
def db_engine():
    """
    Create a fresh SQLite in-memory engine using StaticPool so that all
    connections (including those opened internally by SQLAlchemy) share
    the same in-memory database.  Tables created here are visible to the
    FastAPI TestClient's dependency-overridden session.
    """
    from sqlalchemy.pool import StaticPool

    engine = create_engine(
        SQLITE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        echo=False,
    )
    Base.metadata.create_all(bind=engine)

    # Patch the module-level engine and SessionLocal so services use this engine
    original_engine = db_session_module.engine
    original_session_local = db_session_module.SessionLocal

    db_session_module.engine = engine
    db_session_module.SessionLocal = sessionmaker(
        bind=engine, autocommit=False, autoflush=False
    )

    yield engine

    # Restore originals
    db_session_module.engine = original_engine
    db_session_module.SessionLocal = original_session_local

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture(scope="function")
def db_session(db_engine):
    """Isolated database session bound to the test engine."""
    TestSession = sessionmaker(bind=db_engine, autocommit=False, autoflush=False)
    session = TestSession()
    # Ensure the DDL from create_all is visible to this session
    session.commit()
    yield session
    session.close()


@pytest.fixture(scope="function")
def client(db_session):
    """FastAPI TestClient with overridden get_db dependency."""
    def _override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def sample_camera(db_session):
    """A camera pre-inserted into the test database."""
    cam = Camera(
        id="cam_test",
        name="Test Camera",
        location="Test Lot, Pole #1",
        stream_url="rtsp://192.168.1.10:554/live",
        fps=30.0,
        resolution="1280x720",
        is_active=True,
    )
    db_session.add(cam)
    db_session.commit()
    db_session.refresh(cam)
    return cam


@pytest.fixture
def sample_zone(db_session, sample_camera):
    """A parking zone pre-inserted into the test database."""
    zone = ParkingZone(
        id="zone_test",
        name="Zone Test - Slot 1",
        camera_id="cam_test",
        polygon_coords=[[100.0, 300.0], [300.0, 300.0], [320.0, 500.0], [80.0, 500.0]],
        capacity=1,
        zone_type="standard",
        floor_number=1,
        section="A",
        is_occupied=False,
        extra_metadata={},
    )
    db_session.add(zone)
    db_session.commit()
    db_session.refresh(zone)
    return zone

