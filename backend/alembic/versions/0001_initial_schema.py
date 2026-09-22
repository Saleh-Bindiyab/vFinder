"""Initial schema for cameras, parking_zones, vehicles, parking_sessions, and tracking_events

Revision ID: 0001_initial_schema
Revises: 
Create Date: 2026-08-30 18:27:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0001_initial_schema'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ── 1. Create cameras table ───────────────────────────────────────────────
    op.create_table(
        'cameras',
        sa.Column('id', sa.String(length=64), primary_key=True),
        sa.Column('name', sa.String(length=128), nullable=False),
        sa.Column('location', sa.String(length=256), nullable=False),
        sa.Column('stream_url', sa.String(length=512), nullable=False),
        sa.Column('fps', sa.Float(), nullable=False, server_default='30.0'),
        sa.Column('resolution', sa.String(length=32), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index(op.f('ix_cameras_id'), 'cameras', ['id'], unique=False)
    op.create_index(op.f('ix_cameras_is_active'), 'cameras', ['is_active'], unique=False)

    # ── 2. Create parking_zones table ─────────────────────────────────────────
    op.create_table(
        'parking_zones',
        sa.Column('id', sa.String(length=64), primary_key=True),
        sa.Column('name', sa.String(length=128), nullable=False),
        sa.Column('camera_id', sa.String(length=64), sa.ForeignKey('cameras.id', ondelete='CASCADE'), nullable=False),
        sa.Column('polygon_coords', sa.JSON(), nullable=False),
        sa.Column('capacity', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('zone_type', sa.String(length=32), nullable=False, server_default='standard'),
        sa.Column('floor_number', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('section', sa.String(length=32), nullable=True),
        sa.Column('is_occupied', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('extra_metadata', sa.JSON(), nullable=False, server_default='{}'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index(op.f('ix_parking_zones_id'), 'parking_zones', ['id'], unique=False)
    op.create_index(op.f('ix_parking_zones_camera_id'), 'parking_zones', ['camera_id'], unique=False)
    op.create_index(op.f('ix_parking_zones_zone_type'), 'parking_zones', ['zone_type'], unique=False)
    op.create_index(op.f('ix_parking_zones_is_occupied'), 'parking_zones', ['is_occupied'], unique=False)

    # ── 3. Create vehicles table ──────────────────────────────────────────────
    op.create_table(
        'vehicles',
        sa.Column('id', sa.String(length=36), primary_key=True),
        sa.Column('plate_number', sa.String(length=32), nullable=True),
        sa.Column('vehicle_type', sa.String(length=32), nullable=False, server_default='car'),
        sa.Column('color', sa.String(length=32), nullable=True),
        sa.Column('make_model', sa.String(length=64), nullable=True),
        sa.Column('first_seen', sa.DateTime(timezone=True), nullable=False),
        sa.Column('last_seen', sa.DateTime(timezone=True), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index(op.f('ix_vehicles_id'), 'vehicles', ['id'], unique=False)
    op.create_index(op.f('ix_vehicles_plate_number'), 'vehicles', ['plate_number'], unique=True)
    op.create_index(op.f('ix_vehicles_vehicle_type'), 'vehicles', ['vehicle_type'], unique=False)
    op.create_index(op.f('ix_vehicles_is_active'), 'vehicles', ['is_active'], unique=False)

    # ── 4. Create parking_sessions table ──────────────────────────────────────
    op.create_table(
        'parking_sessions',
        sa.Column('id', sa.String(length=36), primary_key=True),
        sa.Column('vehicle_id', sa.String(length=36), sa.ForeignKey('vehicles.id', ondelete='CASCADE'), nullable=False),
        sa.Column('zone_id', sa.String(length=64), sa.ForeignKey('parking_zones.id', ondelete='SET NULL'), nullable=True),
        sa.Column('camera_id', sa.String(length=64), sa.ForeignKey('cameras.id', ondelete='CASCADE'), nullable=False),
        sa.Column('track_id', sa.Integer(), nullable=True),
        sa.Column('entry_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('exit_time', sa.DateTime(timezone=True), nullable=True),
        sa.Column('status', sa.String(length=32), nullable=False, server_default='active'),
        sa.Column('confidence', sa.Float(), nullable=False, server_default='1.0'),
        sa.Column('last_anchor_point', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index(op.f('ix_parking_sessions_id'), 'parking_sessions', ['id'], unique=False)
    op.create_index(op.f('ix_parking_sessions_vehicle_id'), 'parking_sessions', ['vehicle_id'], unique=False)
    op.create_index(op.f('ix_parking_sessions_zone_id'), 'parking_sessions', ['zone_id'], unique=False)
    op.create_index(op.f('ix_parking_sessions_camera_id'), 'parking_sessions', ['camera_id'], unique=False)
    op.create_index(op.f('ix_parking_sessions_track_id'), 'parking_sessions', ['track_id'], unique=False)
    op.create_index(op.f('ix_parking_sessions_entry_time'), 'parking_sessions', ['entry_time'], unique=False)
    op.create_index(op.f('ix_parking_sessions_exit_time'), 'parking_sessions', ['exit_time'], unique=False)
    op.create_index(op.f('ix_parking_sessions_status'), 'parking_sessions', ['status'], unique=False)

    # ── 5. Create tracking_events table ───────────────────────────────────────
    op.create_table(
        'tracking_events',
        sa.Column('id', sa.String(length=36), primary_key=True),
        sa.Column('session_id', sa.String(length=36), sa.ForeignKey('parking_sessions.id', ondelete='CASCADE'), nullable=True),
        sa.Column('track_id', sa.Integer(), nullable=False),
        sa.Column('camera_id', sa.String(length=64), sa.ForeignKey('cameras.id', ondelete='CASCADE'), nullable=False),
        sa.Column('zone_id', sa.String(length=64), sa.ForeignKey('parking_zones.id', ondelete='SET NULL'), nullable=True),
        sa.Column('frame_index', sa.Integer(), nullable=True),
        sa.Column('frame_timestamp', sa.DateTime(timezone=True), nullable=False),
        sa.Column('bbox', sa.JSON(), nullable=False),
        sa.Column('confidence', sa.Float(), nullable=False, server_default='1.0'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index(op.f('ix_tracking_events_id'), 'tracking_events', ['id'], unique=False)
    op.create_index(op.f('ix_tracking_events_session_id'), 'tracking_events', ['session_id'], unique=False)
    op.create_index(op.f('ix_tracking_events_track_id'), 'tracking_events', ['track_id'], unique=False)
    op.create_index(op.f('ix_tracking_events_camera_id'), 'tracking_events', ['camera_id'], unique=False)
    op.create_index(op.f('ix_tracking_events_zone_id'), 'tracking_events', ['zone_id'], unique=False)
    op.create_index(op.f('ix_tracking_events_frame_timestamp'), 'tracking_events', ['frame_timestamp'], unique=False)


def downgrade() -> None:
    op.drop_table('tracking_events')
    op.drop_table('parking_sessions')
    op.drop_table('vehicles')
    op.drop_table('parking_zones')
    op.drop_table('cameras')
