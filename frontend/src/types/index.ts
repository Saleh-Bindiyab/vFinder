// vFinder — TypeScript Type Definitions
// These types will grow with each milestone.

// ── API ──────────────────────────────────────────────────────────────────────

export interface HealthResponse {
  status: string;
  service: string;
}

// ── Vehicle (Milestone 9+) ────────────────────────────────────────────────────

export interface Vehicle {
  id: string;
  plate: string;
  vehicleType: string;
  firstSeen: string;
  lastSeen: string;
}

// ── Parking Session (Milestone 9+) ───────────────────────────────────────────

export interface ParkingSession {
  id: string;
  vehicleId: string;
  zoneId: string;
  zoneName: string;
  cameraId: string;
  cameraName: string;
  entryTime: string;
  exitTime: string | null;
}

// ── Zone (Milestone 5+) ───────────────────────────────────────────────────────

export interface ParkingZone {
  id: string;
  name: string;
  section: string;
  cameraId: string;
  capacity: number;
}
