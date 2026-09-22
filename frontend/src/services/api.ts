/**
 * vFinder — API Service Layer (Milestone 10)
 * Typed HTTP client functions for the FastAPI backend.
 */

import type {
  ActivePin,
  Camera,
  ParkingSession,
  ParkingZone,
  SystemStats,
  Vehicle,
  VehicleLookupResponse,
  ZoneStats,
} from "../types/api";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

// ── Core helpers ──────────────────────────────────────────────────────────────

async function apiGet<T>(path: string): Promise<T> {
  const res = await fetch(`${API_BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(body.detail ?? `HTTP ${res.status}`);
  }
  return res.json() as Promise<T>;
}

async function apiPost<T>(path: string, body?: unknown): Promise<T> {
  const res = await fetch(`${API_BASE_URL}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail ?? `HTTP ${res.status}`);
  }
  return res.json() as Promise<T>;
}

async function apiPut<T>(path: string, body?: unknown): Promise<T> {
  const res = await fetch(`${API_BASE_URL}${path}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail ?? `HTTP ${res.status}`);
  }
  return res.json() as Promise<T>;
}

async function apiDelete(path: string): Promise<void> {
  const res = await fetch(`${API_BASE_URL}${path}`, { method: "DELETE" });
  if (!res.ok && res.status !== 204) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail ?? `HTTP ${res.status}`);
  }
}

// ── Vehicles ──────────────────────────────────────────────────────────────────

export const lookupVehicle = (plate: string): Promise<VehicleLookupResponse> =>
  apiGet(`/api/vehicles/${encodeURIComponent(plate.toUpperCase())}`);

export const listVehicles = (q?: string, isActive?: boolean): Promise<Vehicle[]> => {
  const params = new URLSearchParams();
  if (q) params.set("q", q);
  if (isActive !== undefined) params.set("is_active", String(isActive));
  const qs = params.toString();
  return apiGet(`/api/vehicles${qs ? `?${qs}` : ""}`);
};

export const getVehicleHistory = (vehicleId: string): Promise<ParkingSession[]> =>
  apiGet(`/api/vehicles/${vehicleId}/history?limit=20`);

// ── Zones ─────────────────────────────────────────────────────────────────────

export const listZones = (cameraId?: string): Promise<ParkingZone[]> => {
  const qs = cameraId ? `?camera_id=${cameraId}` : "";
  return apiGet(`/api/zones${qs}`);
};

export const getZoneStats = (cameraId?: string): Promise<ZoneStats> => {
  const qs = cameraId ? `?camera_id=${cameraId}` : "";
  return apiGet(`/api/zones/stats/occupancy${qs}`);
};

export const deleteZone = (zoneId: string): Promise<void> =>
  apiDelete(`/api/zones/${zoneId}`);

// ── Cameras ───────────────────────────────────────────────────────────────────

export const listCameras = (isActive?: boolean): Promise<Camera[]> => {
  const qs = isActive !== undefined ? `?is_active=${isActive}` : "";
  return apiGet(`/api/cameras${qs}`);
};

export const updateCamera = (id: string, data: Partial<Camera>): Promise<Camera> =>
  apiPut(`/api/cameras/${id}`, data);

export const deleteCamera = (id: string): Promise<void> =>
  apiDelete(`/api/cameras/${id}`);

// ── Sessions ──────────────────────────────────────────────────────────────────

export const listSessions = (status?: string): Promise<ParkingSession[]> => {
  const qs = status ? `?status=${status}` : "";
  return apiGet(`/api/sessions${qs}`);
};

export const closeSession = (sessionId: string): Promise<ParkingSession> =>
  apiPost(`/api/sessions/${sessionId}/close`);

export const triggerTimeout = (minutes = 15): Promise<{ timed_out: number }> =>
  apiPost(`/api/sessions/timeout?timeout_minutes=${minutes}`);

export const getActivePins = (cameraId?: string): Promise<ActivePin[]> => {
  const qs = cameraId ? `?camera_id=${cameraId}` : "";
  return apiGet(`/api/sessions/active-pins${qs}`);
};

// ── Stats ─────────────────────────────────────────────────────────────────────

export const getSystemStats = (): Promise<SystemStats> => apiGet("/api/stats");

// ── Vision Video Upload ───────────────────────────────────────────────────────

export const uploadCctvVideo = async (
  file: File,
  cameraId = "cam_01"
): Promise<{
  filename: string;
  frames_processed: number;
  total_detections: number;
  unique_plates_identified: string[];
  status: string;
}> => {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("camera_id", cameraId);

  const res = await fetch(`${import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000"}/api/vision/upload-video`, {
    method: "POST",
    body: formData,
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail ?? `HTTP ${res.status}`);
  }

  return res.json();
};

