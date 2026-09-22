import React, { useEffect, useState } from "react";
import Badge from "../../components/ui/Badge";
import Spinner from "../../components/ui/Spinner";
import MapLegend from "../../components/map/MapLegend";
import ParkingMap from "../../components/map/ParkingMap";
import { useWebSocket } from "../../hooks/useWebSocket";
import { getActivePins, listZones } from "../../services/api";
import type { ActivePin, ParkingZone } from "../../types/api";

interface TrackObservationWS {
  event_type: "track_observation";
  id: string;
  camera_id: string;
  track_id: number;
  bbox: { x1: number; y1: number; x2: number; y2: number };
  zone_id: string | null;
  anchor_point: [number, number] | null;
  plate_number: string | null;
  vehicle_type: string;
  confidence: number;
  frame_timestamp: string;
}

const MapPage: React.FC = () => {
  const [zones, setZones] = useState<ParkingZone[]>([]);
  const [pins, setPins] = useState<ActivePin[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedCam, setSelectedCam] = useState<string>("all");
  const [selectedZone, setSelectedZone] = useState<ParkingZone | null>(null);

  // Load initial data
  const fetchData = async () => {
    setLoading(true);
    try {
      const [zList, pList] = await Promise.all([listZones(), getActivePins()]);
      setZones(zList);
      setPins(pList);
    } catch (e) {
      console.error("Failed to load map data:", e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void fetchData();
  }, []);

  // Real-time updates via WebSocket
  const { status: wsStatus } = useWebSocket<TrackObservationWS>("/ws/monitor", {
    onMessage: (event) => {
      if (event.event_type !== "track_observation") return;

      // Update or add live vehicle pin
      if (event.anchor_point) {
        setPins((prevPins) => {
          const existingIdx = prevPins.findIndex((p) => p.session_id === event.id);
          const newPin: ActivePin = {
            session_id: event.id,
            vehicle_id: event.id,
            plate_number: event.plate_number,
            vehicle_type: event.vehicle_type,
            camera_id: event.camera_id,
            zone_id: event.zone_id,
            anchor_point: event.anchor_point,
          };
          if (existingIdx >= 0) {
            const updated = [...prevPins];
            updated[existingIdx] = newPin;
            return updated;
          } else {
            return [newPin, ...prevPins];
          }
        });
      }

      // Flip zone occupancy live if event is in a zone
      if (event.zone_id) {
        setZones((prevZones) =>
          prevZones.map((z) =>
            z.id === event.zone_id ? { ...z, is_occupied: true } : z
          )
        );
      }
    },
  });

  // Extract unique camera IDs
  const cameraIds = Array.from(new Set(zones.map((z) => z.camera_id)));

  // Filtered zones & pins by selected camera
  const displayZones = selectedCam === "all" ? zones : zones.filter((z) => z.camera_id === selectedCam);
  const displayPins = selectedCam === "all" ? pins : pins.filter((p) => p.camera_id === selectedCam);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white flex items-center gap-3">
            Interactive Parking Map
            <Badge variant={wsStatus === "open" ? "active" : "info"}>
              {wsStatus === "open" ? "LIVE SYNC" : wsStatus.toUpperCase()}
            </Badge>
          </h1>
          <p className="text-slate-500 text-sm mt-0.5">
            Visual zone geometry, occupancy states, and vehicle location pins
          </p>
        </div>

        <button
          onClick={fetchData}
          className="px-4 py-2 rounded-xl text-sm font-medium bg-surface-700 hover:bg-surface-600 border border-white/10 text-slate-300 hover:text-white transition-all self-start sm:self-auto"
        >
          ↻ Refresh Map
        </button>
      </div>

      {/* Legend & Camera Tabs */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <MapLegend />

        {/* Camera Selector */}
        <div className="flex items-center gap-1.5 bg-surface-800/60 border border-white/8 rounded-xl p-1 overflow-x-auto shrink-0">
          <button
            onClick={() => setSelectedCam("all")}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
              selectedCam === "all"
                ? "bg-brand-600/30 text-brand-300 border border-brand-500/30"
                : "text-slate-400 hover:text-white"
            }`}
          >
            All Cameras ({zones.length} Zones)
          </button>
          {cameraIds.map((camId) => (
            <button
              key={camId}
              onClick={() => setSelectedCam(camId)}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                selectedCam === camId
                  ? "bg-brand-600/30 text-brand-300 border border-brand-500/30"
                  : "text-slate-400 hover:text-white"
              }`}
            >
              📷 {camId}
            </button>
          ))}
        </div>
      </div>

      {/* Main Map + Side Panel Grid */}
      {loading ? (
        <div className="flex justify-center py-20">
          <Spinner size="lg" />
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* SVG Map Canvas */}
          <div className="lg:col-span-3">
            {displayZones.length === 0 ? (
              <div className="bg-surface-800/40 border border-dashed border-white/10 rounded-2xl py-20 text-center">
                <p className="text-3xl mb-3">🗺️</p>
                <p className="text-slate-300 font-semibold">No Zones Mapped</p>
                <p className="text-slate-500 text-sm mt-1">Configure zones for this camera under Admin &gt; Zones.</p>
              </div>
            ) : (
              <ParkingMap
                zones={displayZones}
                pins={displayPins}
                selectedZoneId={selectedZone?.id}
                onSelectZone={(z) => setSelectedZone(z)}
              />
            )}
          </div>

          {/* Side Panel: Active Vehicles & Selected Zone Details */}
          <div className="space-y-4">
            {/* Selected Zone Card */}
            {selectedZone && (
              <div className="bg-surface-800/80 border border-brand-500/30 rounded-2xl p-4 animate-fade-in space-y-3">
                <div className="flex items-center justify-between">
                  <h3 className="font-bold text-white text-sm">{selectedZone.name}</h3>
                  <button
                    onClick={() => setSelectedZone(null)}
                    className="text-slate-500 hover:text-white text-xs"
                  >
                    ✕
                  </button>
                </div>
                <div className="space-y-1.5 text-xs text-slate-300">
                  <p>Type: <span className="text-white capitalize font-medium">{selectedZone.zone_type}</span></p>
                  <p>Camera: <span className="text-white font-mono">{selectedZone.camera_id}</span></p>
                  <p>Status: <span className={selectedZone.is_occupied ? "text-red-400 font-bold" : "text-emerald-400 font-bold"}>{selectedZone.is_occupied ? "Occupied" : "Free"}</span></p>
                  <p>Floor: <span className="text-white">{selectedZone.floor_number}</span></p>
                </div>
              </div>
            )}

            {/* Active Parked Vehicles List */}
            <div className="bg-surface-800/60 border border-white/8 rounded-2xl p-4 space-y-3">
              <h3 className="text-xs uppercase tracking-wider text-slate-400 font-bold flex items-center justify-between">
                Active Vehicles
                <span className="px-2 py-0.5 rounded-full bg-brand-500/20 text-brand-300 text-xs">
                  {displayPins.length}
                </span>
              </h3>

              {displayPins.length === 0 ? (
                <p className="text-xs text-slate-500 py-4 text-center">No active vehicle pins on map.</p>
              ) : (
                <div className="space-y-2 max-h-[400px] overflow-y-auto pr-1">
                  {displayPins.map((p) => (
                    <div
                      key={p.session_id}
                      className="bg-surface-900/60 border border-white/5 rounded-xl p-2.5 flex items-center justify-between text-xs hover:border-white/20 transition-all"
                    >
                      <div>
                        <p className="font-mono font-bold text-white">{p.plate_number ?? "Unregistered"}</p>
                        <p className="text-slate-500 capitalize">{p.vehicle_type} · {p.camera_id}</p>
                      </div>
                      <Badge variant={p.zone_id ? "occupied" : "standard"}>
                        {p.zone_id ?? "Unmapped"}
                      </Badge>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default MapPage;
