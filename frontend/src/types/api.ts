/**
 * vFinder — API TypeScript Types
 * Mirrors the FastAPI Pydantic response schemas.
 */

export interface Vehicle {
  id: string;
  plate_number: string | null;
  vehicle_type: string;
  color: string | null;
  make_model: string | null;
  is_active: boolean;
  first_seen: string;
  last_seen: string;
  created_at: string;
  updated_at: string;
}

export interface VehicleLookupResponse extends Vehicle {
  active_session_id: string | null;
  current_zone_id: string | null;
  current_camera_id: string | null;
  last_anchor_point: [number, number] | null;
}

export interface ParkingZone {
  id: string;
  name: string;
  camera_id: string;
  polygon_coords: number[][];
  capacity: number;
  zone_type: string;
  floor_number: number;
  section: string | null;
  is_occupied: boolean;
  extra_metadata: Record<string, unknown>;
  created_at: string;
  updated_at: string;
}

export interface Camera {
  id: string;
  name: string;
  location: string;
  stream_url: string;
  fps: number;
  resolution: string | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface ParkingSession {
  id: string;
  vehicle_id: string;
  camera_id: string;
  zone_id: string | null;
  track_id: number | null;
  status: string;
  confidence: number;
  entry_time: string;
  exit_time: string | null;
  last_anchor_point: [number, number] | null;
  created_at: string;
  updated_at: string;
  vehicle?: Vehicle;
  zone?: ParkingZone | null;
  camera?: Camera;
}

export interface ActivePin {
  session_id: string;
  vehicle_id: string;
  plate_number: string | null;
  vehicle_type: string;
  camera_id: string;
  zone_id: string | null;
  anchor_point: [number, number] | null;
}

export interface ZoneStats {
  total_slots: number;
  occupied_slots: number;
  free_slots: number;
  occupancy_rate_pct: number;
}

export interface SystemStats {
  total_vehicles: number;
  active_sessions: number;
  total_zones: number;
  occupied_zones: number;
  free_zones: number;
  occupancy_rate_pct: number;
  active_cameras: number;
}

export interface ApiError {
  detail: string;
}
