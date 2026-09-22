import React, { useEffect, useState } from "react";
import Badge from "../../components/ui/Badge";
import StatCard from "../../components/ui/StatCard";
import Spinner from "../../components/ui/Spinner";
import { getSystemStats, listSessions, triggerTimeout } from "../../services/api";
import type { ParkingSession, SystemStats } from "../../types/api";

function formatDate(iso: string) {
  return new Date(iso).toLocaleString("en-IN", { dateStyle: "short", timeStyle: "short" });
}

const DashboardPage: React.FC = () => {
  const [stats, setStats] = useState<SystemStats | null>(null);
  const [sessions, setSessions] = useState<ParkingSession[]>([]);
  const [loading, setLoading] = useState(true);
  const [timeoutMsg, setTimeoutMsg] = useState<string | null>(null);

  const fetchAll = async () => {
    setLoading(true);
    try {
      const [s, sess] = await Promise.all([getSystemStats(), listSessions()]);
      setStats(s);
      setSessions(sess.slice(0, 20));
    } catch { /* offline — keep old data */ }
    setLoading(false);
  };

  useEffect(() => { void fetchAll(); }, []);

  const handleTimeout = async () => {
    try {
      const res = await triggerTimeout(15);
      setTimeoutMsg(`Timed out ${res.timed_out} lost session(s).`);
      void fetchAll();
    } catch (e: unknown) {
      setTimeoutMsg(e instanceof Error ? e.message : "Error");
    }
    setTimeout(() => setTimeoutMsg(null), 4000);
  };

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Dashboard</h1>
          <p className="text-slate-500 text-sm mt-0.5">Live parking system overview</p>
        </div>
        <div className="flex items-center gap-3">
          {timeoutMsg && (
            <span className="text-sm text-emerald-400 animate-fade-in">{timeoutMsg}</span>
          )}
          <button
            id="timeout-btn"
            onClick={handleTimeout}
            className="px-4 py-2 rounded-xl text-sm font-medium bg-amber-500/10 border border-amber-500/20 text-amber-300 hover:bg-amber-500/20 transition-all"
          >
            ⏱ Timeout Lost Sessions
          </button>
          <button
            id="refresh-btn"
            onClick={fetchAll}
            className="px-4 py-2 rounded-xl text-sm font-medium bg-surface-700 border border-white/10 text-slate-300 hover:text-white hover:bg-surface-600 transition-all"
          >
            ↻ Refresh
          </button>
        </div>
      </div>

      {/* Stats */}
      {loading && !stats ? (
        <div className="flex justify-center py-12"><Spinner size="lg" /></div>
      ) : stats ? (
        <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-4 gap-4">
          <StatCard label="Total Vehicles" value={stats.total_vehicles} icon="🚗" accent="brand" />
          <StatCard label="Active Sessions" value={stats.active_sessions} icon="🟢" accent="emerald" />
          <StatCard label="Total Zones" value={stats.total_zones} icon="🗺️" accent="cyan" />
          <StatCard
            label="Occupancy"
            value={`${stats.occupancy_rate_pct}%`}
            sub={`${stats.occupied_zones} / ${stats.total_zones} occupied`}
            icon="📊"
            accent={stats.occupancy_rate_pct > 80 ? "red" : stats.occupancy_rate_pct > 50 ? "amber" : "emerald"}
          />
          <StatCard label="Free Zones" value={stats.free_zones} icon="✅" accent="emerald" />
          <StatCard label="Active Cameras" value={stats.active_cameras} icon="📷" accent="cyan" />
        </div>
      ) : null}

      {/* Occupancy bar */}
      {stats && (
        <div className="bg-surface-800/60 border border-white/8 rounded-2xl p-5">
          <div className="flex items-center justify-between mb-3">
            <p className="text-sm font-semibold text-slate-300">Parking Occupancy</p>
            <span className="text-sm text-slate-400">{stats.occupied_zones} / {stats.total_zones} slots</span>
          </div>
          <div className="h-3 bg-surface-700 rounded-full overflow-hidden">
            <div
              className={`h-full rounded-full transition-all duration-700 ${
                stats.occupancy_rate_pct > 80 ? "bg-red-500" : stats.occupancy_rate_pct > 50 ? "bg-amber-500" : "bg-emerald-500"
              }`}
              style={{ width: `${stats.occupancy_rate_pct}%` }}
            />
          </div>
        </div>
      )}

      {/* Recent sessions */}
      <div>
        <h2 className="text-base font-semibold text-white mb-4">Recent Sessions</h2>
        {loading && sessions.length === 0 ? (
          <div className="flex justify-center py-8"><Spinner /></div>
        ) : sessions.length === 0 ? (
          <div className="text-center py-12 text-slate-500 text-sm">No sessions yet.</div>
        ) : (
          <div className="bg-surface-800/50 border border-white/8 rounded-2xl overflow-hidden">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-white/5 text-xs uppercase tracking-wide text-slate-500">
                  <th className="px-5 py-3 text-left">Plate</th>
                  <th className="px-5 py-3 text-left">Zone</th>
                  <th className="px-5 py-3 text-left">Camera</th>
                  <th className="px-5 py-3 text-left">Entry</th>
                  <th className="px-5 py-3 text-left">Status</th>
                </tr>
              </thead>
              <tbody>
                {sessions.map((s, i) => (
                  <tr
                    key={s.id}
                    className={`border-b border-white/5 hover:bg-white/2 transition-colors ${i === sessions.length - 1 ? "border-b-0" : ""}`}
                  >
                    <td className="px-5 py-3 font-mono text-white font-medium">
                      {s.vehicle?.plate_number ?? <span className="text-slate-500">Unknown</span>}
                    </td>
                    <td className="px-5 py-3 text-slate-300">{s.zone_id ?? "—"}</td>
                    <td className="px-5 py-3 text-slate-400">{s.camera_id}</td>
                    <td className="px-5 py-3 text-slate-400">{formatDate(s.entry_time)}</td>
                    <td className="px-5 py-3">
                      <Badge variant={s.status as "active" | "completed" | "lost"}>{s.status}</Badge>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};

export default DashboardPage;
