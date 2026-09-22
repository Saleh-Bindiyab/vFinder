"""
vFinder — Vehicle Service Tests (Milestone 7)
==============================================
Unit tests for VehicleService operations.
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.models.vehicle import Vehicle
from app.services.vehicle_service import VehicleService


@pytest.fixture
def db_session():
    """Isolated in-memory SQLite database session."""
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    session = TestingSession()

    yield session

    session.close()
    Base.metadata.drop_all(bind=engine)


class TestVehicleService:

    def test_get_or_create_new_vehicle(self, db_session):
        """Test creating a new vehicle with plate."""
        v = VehicleService.get_or_create(
            db=db_session,
            plate_number="mh12ab1234",  # lowercase input
            vehicle_type="car",
            color="Red",
            make_model="Toyota Camry"
        )
        assert v.id is not None
        assert v.plate_number == "MH12AB1234"  # converted to uppercase
        assert v.color == "Red"
        assert v.is_active is True

    def test_get_or_create_existing_updates_record(self, db_session):
        """Calling get_or_create with an existing plate should return existing vehicle and update timestamps."""
        v1 = VehicleService.get_or_create(db=db_session, plate_number="DL01XY9999", vehicle_type="car")
        first_id = v1.id

        v2 = VehicleService.get_or_create(db=db_session, plate_number="dl01xy9999", color="Silver")
        assert v2.id == first_id
        assert v2.color == "Silver"

    def test_search_by_plate(self, db_session):
        """Test partial license plate substring search."""
        VehicleService.get_or_create(db=db_session, plate_number="MH12AB1234")
        VehicleService.get_or_create(db=db_session, plate_number="MH12CD5678")
        VehicleService.get_or_create(db=db_session, plate_number="KA01EF9999")

        results = VehicleService.search_by_plate(db=db_session, query="MH12")
        assert len(results) == 2
        plates = [r.plate_number for r in results]
        assert "MH12AB1234" in plates
        assert "MH12CD5678" in plates

    def test_update_vehicle(self, db_session):
        """Test updating vehicle attributes."""
        v = VehicleService.get_or_create(db=db_session, plate_number="KA05ZZ1111")
        updated = VehicleService.update_vehicle(
            db=db_session,
            vehicle_id=v.id,
            color="Midnight Blue",
            make_model="Audi A4",
            is_active=False
        )
        assert updated is not None
        assert updated.color == "Midnight Blue"
        assert updated.make_model == "Audi A4"
        assert updated.is_active is False
