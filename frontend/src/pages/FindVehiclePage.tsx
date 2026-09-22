import React, { useCallback, useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import Badge from "../components/ui/Badge";
import Spinner from "../components/ui/Spinner";
import { getVehicleHistory, lookupVehicle } from "../services/api";
import type { ParkingSession, VehicleLookupResponse } from "../types/api";

// ── Helpers ───────────────────────────────────────────────────────────────────

function formatDate(iso: string) {
  return new Date(iso).toLocaleString("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

function formatDuration(entry: string, exit?: string | null) {
  const ms = (exit ? new Date(exit) : new Date()).getTime() - new Date(entry).getTime();
  const mins = Math.floor(ms / 60000);
  if (mins < 60) return `${mins}m`;
  return `${Math.floor(mins / 60)}h ${mins % 60}m`;
}

// ── Sub-components ────────────────────────────────────────────────────────────

const FloatingOrb: React.FC<{ className?: string }> = ({ className = "" }) => (
  <div className={`absolute rounded-full blur-3xl opacity-15 pointer-events-none animate-pulse-slow ${className}`} />
);

const VehicleResultCard: React.FC<{
  data: VehicleLookupResponse;
  onShowHistory: () => void;
  historyLoading: boolean;
}> = ({ data, onShowHistory, historyLoading }) => (
  <div className="w-full max-w-xl mx-auto animate-slide-up">
    {/* Status banner */}
    <div
      className={`rounded-t-2xl px-5 py-3 flex items-center gap-3 ${
        data.active_session_id
          ? "bg-emerald-500/15 border border-emerald-500/20"
          : "bg-slate-700/40 border border-white/10"
      }`}
    >
      <span
        className={`w-2.5 h-2.5 rounded-full shrink-0 ${
          data.active_session_id ? "bg-emerald-400 animate-pulse" : "bg-slate-500"
        }`}
      />
      <span className="text-sm font-semibold text-white">
        {data.active_session_id ? "Currently Parked" : "Not Currently Parked"}
      </span>
    </div>

    {/* Main card */}
    <div className="bg-surface-800/80 backdrop-blur-md border border-white/10 border-t-0 rounded-b-2xl p-6 space-y-5">
      {/* Plate + type */}
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="text-3xl font-black tracking-widest text-white font-mono">
            {data.plate_number ?? "Unknown Plate"}
          </p>
          <p className="text-sm text-slate-400 mt-1 capitalize">
            {data.vehicle_type}
            {data.color ? ` · ${data.color}` : ""}
            {data.make_model ? ` · ${data.make_model}` : ""}
          </p>
        </div>
        <Badge variant={data.active_session_id ? "active" : "completed"}>
          {data.active_session_id ? "Active" : "Inactive"}
        </Badge>
      </div>

      {/* Location grid — only if active */}
      {data.active_session_id && (
        <div className="grid grid-cols-2 gap-3">
          <div className="bg-surface-700/50 rounded-xl p-3">
            <p className="text-xs text-slate-500 uppercase tracking-wide mb-0.5">Zone</p>
            <p className="text-sm font-semibold text-white">
              {data.current_zone_id ?? <span className="text-slate-500">—</span>}
            </p>
          </div>
          <div className="bg-surface-700/50 rounded-xl p-3">
            <p className="text-xs text-slate-500 uppercase tracking-wide mb-0.5">Camera</p>
            <p className="text-sm font-semibold text-white">
              {data.current_camera_id ?? <span className="text-slate-500">—</span>}
            </p>
          </div>
          {data.last_anchor_point && (
            <div className="col-span-2 bg-surface-700/50 rounded-xl p-3">
              <p className="text-xs text-slate-500 uppercase tracking-wide mb-0.5">Last Known Coordinates</p>
              <p className="text-sm font-semibold text-white font-mono">
                ({data.last_anchor_point[0]}, {data.last_anchor_point[1]})
              </p>
            </div>
          )}
        </div>
      )}

      {/* Timestamps */}
      <div className="flex gap-4 text-xs text-slate-500 border-t border-white/5 pt-4">
        <span>First seen: <span className="text-slate-400">{formatDate(data.first_seen)}</span></span>
        <span>Last seen: <span className="text-slate-400">{formatDate(data.last_seen)}</span></span>
      </div>

      {/* History button */}
      <button
        id="show-history-btn"
        onClick={onShowHistory}
        disabled={historyLoading}
        className="w-full flex items-center justify-center gap-2 py-2.5 rounded-xl text-sm font-medium text-brand-300 border border-brand-500/20 hover:bg-brand-500/10 transition-all disabled:opacity-50"
      >
        {historyLoading ? <Spinner size="sm" /> : (
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-4 h-4">
            <path d="M12 8v4l3 3m6-3a9 9 0 1 1-18 0 9 9 0 0 1 18 0z" />
          </svg>
        )}
        View Parking History
      </button>
    </div>
  </div>
);

const HistoryList: React.FC<{ sessions: ParkingSession[] }> = ({ sessions }) => {
  if (sessions.length === 0) {
    return (
      <div className="w-full max-w-xl mx-auto mt-4 text-center py-8 text-slate-500 text-sm">
        No parking history found.
      </div>
    );
  }
  return (
    <div className="w-full max-w-xl mx-auto mt-4 space-y-2 animate-fade-in">
      <p className="text-xs uppercase tracking-widest text-slate-500 font-semibold px-1 mb-3">
        Parking History ({sessions.length} sessions)
      </p>
      {sessions.map((s) => (
        <div
          key={s.id}
          className="bg-surface-800/60 border border-white/8 rounded-xl px-4 py-3 flex items-center gap-4"
        >
          <Badge variant={s.status as "active" | "completed" | "lost"}>
            {s.status}
          </Badge>
          <div className="flex-1 min-w-0">
            <p className="text-sm text-slate-300 truncate">
              Zone: <span className="text-white font-medium">{s.zone_id ?? "—"}</span>
            </p>
            <p className="text-xs text-slate-500 mt-0.5">{formatDate(s.entry_time)}</p>
          </div>
          <span className="text-xs text-slate-500 shrink-0">
            {formatDuration(s.entry_time, s.exit_time)}
          </span>
        </div>
      ))}
    </div>
  );
};

// ── Main Page ─────────────────────────────────────────────────────────────────

const FindVehiclePage: React.FC = () => {
  const navigate = useNavigate();
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<VehicleLookupResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [history, setHistory] = useState<ParkingSession[] | null>(null);
  const [historyLoading, setHistoryLoading] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => { inputRef.current?.focus(); }, []);

  const search = useCallback(async (plate: string) => {
    if (!plate.trim()) return;
    setLoading(true);
    setError(null);
    setResult(null);
    setHistory(null);
    try {
      const data = await lookupVehicle(plate.trim());
      setResult(data);
    } catch (e: unknown) {
      const msg = e instanceof Error ? e.message : "Unknown error";
      setError(msg.includes("404") ? "Vehicle not found. Check the plate number and try again." : msg);
    } finally {
      setLoading(false);
    }
  }, []);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    search(query);
  };

  const handleShowHistory = async () => {
    if (!result) return;
    setHistoryLoading(true);
    try {
      const h = await getVehicleHistory(result.id);
      setHistory(h);
    } catch {
      setHistory([]);
    } finally {
      setHistoryLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-hero-gradient relative overflow-hidden flex flex-col">
      {/* Background orbs */}
      <FloatingOrb className="bg-brand-600 w-96 h-96 -top-24 -left-24" />
      <FloatingOrb className="bg-accent-500 w-80 h-80 bottom-0 right-0 translate-x-1/3 translate-y-1/3" />

      {/* Header */}
      <header className="relative z-10 flex items-center justify-between px-6 py-5 max-w-6xl mx-auto w-full">
        <button
          onClick={() => navigate("/")}
          className="flex items-center gap-2.5 group"
          id="back-home-btn"
        >
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-brand-500 to-accent-500 flex items-center justify-center shadow-lg shadow-brand-500/30 group-hover:scale-105 transition-transform">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="w-5 h-5 text-white">
              <circle cx="12" cy="12" r="3" />
              <path d="M12 2v3M12 19v3M4.22 4.22l2.12 2.12M17.66 17.66l2.12 2.12M2 12h3M19 12h3M4.22 19.78l2.12-2.12M17.66 6.34l2.12-2.12" />
            </svg>
          </div>
          <span className="text-xl font-bold tracking-tight">
            v<span className="gradient-text">Finder</span>
          </span>
        </button>
        <button
          id="admin-link-btn"
          onClick={() => navigate("/admin")}
          className="px-4 py-1.5 text-sm font-medium text-white rounded-lg bg-surface-700 hover:bg-surface-600 border border-white/10 transition-all"
        >
          Admin →
        </button>
      </header>

      {/* Main content */}
      <main className="relative z-10 flex-1 flex flex-col items-center px-6 py-10">
        {/* Title */}
        <div className="text-center mb-10 animate-fade-in">
          <h1 className="text-4xl md:text-5xl font-black tracking-tight mb-3">
            Find Your <span className="gradient-text">Vehicle</span>
          </h1>
          <p className="text-slate-400 text-base max-w-md">
            Enter a license plate number to instantly locate your vehicle in the parking area.
          </p>
        </div>

        {/* Search form */}
        <form
          onSubmit={handleSubmit}
          className="w-full max-w-xl flex gap-3 animate-slide-up mb-8"
          id="vehicle-search-form"
        >
          <div className="flex-1 relative">
            <svg
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
              className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-500 pointer-events-none"
            >
              <circle cx="11" cy="11" r="8" /><path d="m21 21-4.35-4.35" />
            </svg>
            <input
              ref={inputRef}
              id="plate-input"
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value.toUpperCase())}
              placeholder="MH12AB1234"
              autoComplete="off"
              spellCheck={false}
              className="w-full pl-11 pr-4 py-3.5 bg-surface-800/80 backdrop-blur border border-white/10 rounded-xl text-white placeholder-slate-600 font-mono text-lg tracking-widest focus:outline-none focus:border-brand-500/60 focus:ring-1 focus:ring-brand-500/30 transition-all"
            />
          </div>
          <button
            id="search-submit-btn"
            type="submit"
            disabled={loading || !query.trim()}
            className="btn-primary px-6 disabled:opacity-50 disabled:cursor-not-allowed shrink-0"
          >
            {loading ? <Spinner size="sm" /> : "Search"}
          </button>
        </form>

        {/* Results */}
        {error && (
          <div className="w-full max-w-xl mx-auto animate-fade-in">
            <div className="bg-red-500/10 border border-red-500/20 rounded-2xl p-5 text-center">
              <p className="text-2xl mb-2">🔍</p>
              <p className="text-red-300 font-semibold">{error}</p>
              <button
                onClick={() => { setError(null); setQuery(""); inputRef.current?.focus(); }}
                className="mt-3 text-sm text-slate-400 hover:text-white underline transition-colors"
              >
                Try another plate
              </button>
            </div>
          </div>
        )}

        {result && (
          <VehicleResultCard
            data={result}
            onShowHistory={handleShowHistory}
            historyLoading={historyLoading}
          />
        )}

        {history !== null && <HistoryList sessions={history} />}
      </main>

      <footer className="relative z-10 text-center py-5 text-slate-700 text-xs">
        vFinder — Vehicle Detection & Tracking System
      </footer>
    </div>
  );
};

export default FindVehiclePage;
