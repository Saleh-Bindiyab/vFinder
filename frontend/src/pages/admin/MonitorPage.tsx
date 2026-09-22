import React, { useState } from "react";
import Badge from "../../components/ui/Badge";
import Spinner from "../../components/ui/Spinner";
import { useWebSocket } from "../../hooks/useWebSocket";

interface TrackObservation {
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
  frame_index: number | null;
  frame_timestamp: string;
}

const MonitorPage: React.FC = () => {
  const [events, setEvents] = useState<TrackObservation[]>([]);
  const [filterCamera, setFilterCamera] = useState("");
  const [filterPlate, setFilterPlate] = useState("");

  // Connect to live WebSocket stream
  const { status } = useWebSocket<TrackObservation>("/ws/monitor", {
    onMessage: (newEvent) => {
      // Add new event to the top, limit to last 50 events to avoid memory bloat
      setEvents((prev) => [newEvent, ...prev].slice(0, 50));
    },
  });

  const clearLog = () => {
    setEvents([]);
  };

  // Filter logic
  const filteredEvents = events.filter((e) => {
    const matchesCam = filterCamera ? e.camera_id.toLowerCase().includes(filterCamera.toLowerCase()) : true;
    const matchesPlate = filterPlate ? (e.plate_number?.toLowerCase() ?? "").includes(filterPlate.toLowerCase()) : true;
    return matchesCam && matchesPlate;
  });

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white flex items-center gap-3">
            Live Traffic Monitor
            <span className="relative flex h-3 w-3">
              <span
                className={`animate-ping absolute inline-flex h-full w-full rounded-full opacity-75 ${
                  status === "open" ? "bg-emerald-400" : status === "connecting" ? "bg-amber-400" : "bg-red-400"
                }`}
              />
              <span
                className={`relative inline-flex rounded-full h-3 w-3 ${
                  status === "open" ? "bg-emerald-500" : status === "connecting" ? "bg-amber-500" : "bg-red-500"
                }`}
              />
            </span>
          </h1>
          <p className="text-slate-500 text-sm mt-0.5">Real-time tracking and ANPR observation stream</p>
        </div>
        <div className="flex items-center gap-3">
          <Badge variant={status === "open" ? "active" : status === "connecting" ? "info" : "lost"}>
            WebSocket: {status.toUpperCase()}
          </Badge>
          <button
            id="clear-log-btn"
            onClick={clearLog}
            className="px-4 py-2 rounded-xl text-sm font-medium bg-surface-700 hover:bg-surface-600 border border-white/10 text-slate-300 hover:text-white transition-all"
          >
            Clear Feed
          </button>
        </div>
      </div>

      {/* Filter panel */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 bg-surface-800/60 border border-white/8 rounded-2xl p-5">
        <div>
          <label className="block text-xs font-semibold text-slate-400 uppercase mb-2">Filter by Camera</label>
          <input
            id="filter-camera-input"
            type="text"
            placeholder="e.g. cam_01"
            value={filterCamera}
            onChange={(e) => setFilterCamera(e.target.value)}
            className="w-full px-4 py-2 bg-surface-900 border border-white/10 rounded-xl text-white placeholder-slate-600 focus:outline-none focus:border-brand-500 transition-all"
          />
        </div>
        <div>
          <label className="block text-xs font-semibold text-slate-400 uppercase mb-2">Filter by License Plate</label>
          <input
            id="filter-plate-input"
            type="text"
            placeholder="e.g. MH12"
            value={filterPlate}
            onChange={(e) => setFilterPlate(e.target.value.toUpperCase())}
            className="w-full px-4 py-2 bg-surface-900 border border-white/10 rounded-xl text-white placeholder-slate-600 focus:outline-none focus:border-brand-500 transition-all"
          />
        </div>
      </div>

      {/* Main Feed Container */}
      <div className="space-y-4">
        {status === "connecting" && events.length === 0 && (
          <div className="flex flex-col items-center justify-center py-20 text-center space-y-4">
            <Spinner size="lg" />
            <p className="text-slate-400 text-sm">Establishing connection to WebSocket monitor stream...</p>
          </div>
        )}

        {status === "closed" && events.length === 0 && (
          <div className="bg-red-500/10 border border-red-500/20 rounded-2xl p-8 text-center">
            <p className="text-3xl mb-2">⚠️</p>
            <p className="text-red-300 font-semibold">WebSocket Connection Offline</p>
            <p className="text-slate-400 text-sm mt-1">Make sure the FastAPI backend is running.</p>
          </div>
        )}

        {status === "open" && events.length === 0 && (
          <div className="bg-surface-800/40 border border-dashed border-white/10 rounded-2xl py-20 text-center">
            <p className="text-3xl mb-3">📡</p>
            <p className="text-slate-300 font-semibold">Awaiting Live Detections...</p>
            <p className="text-slate-500 text-sm mt-1">Observations will appear here automatically when vehicles are detected.</p>
          </div>
        )}

        {filteredEvents.length > 0 && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {filteredEvents.map((e) => (
              <div
                key={e.id + "-" + e.frame_timestamp + "-" + e.track_id}
                className="bg-surface-800/60 border border-white/8 rounded-2xl p-5 hover:border-brand-500/20 transition-all duration-300 flex flex-col justify-between gap-4 animate-slide-up"
              >
                {/* Header */}
                <div className="flex items-start justify-between gap-3">
                  <div>
                    {e.plate_number ? (
                      <span className="inline-block px-3 py-1.5 rounded-lg bg-surface-900 border border-white/15 text-white font-mono font-bold tracking-widest text-lg shadow-sm">
                        {e.plate_number}
                      </span>
                    ) : (
                      <span className="inline-block px-3 py-1.5 rounded-lg bg-slate-800/40 border border-slate-700/50 text-slate-500 font-mono font-semibold tracking-wider text-sm">
                        [ NO PLATE READ ]
                      </span>
                    )}
                  </div>
                  <Badge variant={e.zone_id ? "occupied" : "standard"}>
                    {e.zone_id ? `Zone: ${e.zone_id}` : "Unmapped Area"}
                  </Badge>
                </div>

                {/* Details Grid */}
                <div className="grid grid-cols-2 gap-3 text-sm border-t border-b border-white/5 py-3 my-1">
                  <div>
                    <p className="text-slate-500 text-xs uppercase tracking-wider mb-0.5">Camera</p>
                    <p className="font-semibold text-white truncate">{e.camera_id}</p>
                  </div>
                  <div>
                    <p className="text-slate-500 text-xs uppercase tracking-wider mb-0.5">Track ID / Class</p>
                    <p className="font-semibold text-white capitalize">
                      #{e.track_id} · {e.vehicle_type}
                    </p>
                  </div>
                  <div>
                    <p className="text-slate-500 text-xs uppercase tracking-wider mb-0.5">Confidence</p>
                    <p className="font-semibold text-white">{Math.round(e.confidence * 100)}%</p>
                  </div>
                  <div>
                    <p className="text-slate-500 text-xs uppercase tracking-wider mb-0.5">Frame Index</p>
                    <p className="font-semibold text-white font-mono">{e.frame_index ?? "—"}</p>
                  </div>
                </div>

                {/* Bottom row */}
                <div className="flex items-center justify-between text-xs text-slate-500">
                  <span className="truncate">
                    TS: {new Date(e.frame_timestamp).toLocaleTimeString()}
                  </span>
                  {e.anchor_point && (
                    <span className="font-mono">
                      Pos: [{e.anchor_point[0]}, {e.anchor_point[1]}]
                    </span>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default MonitorPage;
