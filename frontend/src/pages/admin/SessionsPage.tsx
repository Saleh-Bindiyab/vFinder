import React, { useEffect, useState } from "react";
import Badge from "../../components/ui/Badge";
import Spinner from "../../components/ui/Spinner";
import { closeSession, listSessions } from "../../services/api";
import type { ParkingSession } from "../../types/api";

type StatusFilter = "all" | "active" | "completed" | "lost";

function formatDate(iso: string) {
  return new Date(iso).toLocaleString("en-IN", { dateStyle: "short", timeStyle: "short" });
}

function formatDuration(entry: string, exit?: string | null) {
  const ms = (exit ? new Date(exit) : new Date()).getTime() - new Date(entry).getTime();
  const mins = Math.floor(ms / 60000);
  if (mins < 60) return `${mins}m`;
  return `${Math.floor(mins / 60)}h ${mins % 60}m`;
}

const TABS: { label: string; value: StatusFilter }[] = [
  { label: "All", value: "all" },
  { label: "Active", value: "active" },
  { label: "Completed", value: "completed" },
  { label: "Lost", value: "lost" },
];

const SessionsPage: React.FC = () => {
  const [filter, setFilter] = useState<StatusFilter>("all");
  const [sessions, setSessions] = useState<ParkingSession[]>([]);
  const [loading, setLoading] = useState(true);
  const [closingId, setClosingId] = useState<string | null>(null);

  const fetchData = async (status?: string) => {
    setLoading(true);
    try {
      const data = await listSessions(status === "all" ? undefined : status);
      setSessions(data);
    } catch { /* offline */ }
    setLoading(false);
  };

  useEffect(() => { void fetchData(filter); }, [filter]);

  const handleClose = async (id: string) => {
    if (!confirm("Close this session?")) return;
    setClosingId(id);
    try {
      await closeSession(id);
      setSessions((prev) =>
        prev.map((s) => (s.id === id ? { ...s, status: "completed" } : s))
      );
    } catch (e: unknown) {
      alert(e instanceof Error ? e.message : "Error closing session");
    }
    setClosingId(null);
  };

  const filtered = filter === "all" ? sessions : sessions.filter((s) => s.status === filter);

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Sessions</h1>
          <p className="text-slate-500 text-sm mt-0.5">Parking session management</p>
        </div>
        <button
          id="refresh-sessions-btn"
          onClick={() => fetchData(filter)}
          className="px-4 py-2 rounded-xl text-sm font-medium bg-surface-700 border border-white/10 text-slate-300 hover:text-white transition-all"
        >
          ↻ Refresh
        </button>
      </div>

      {/* Filter tabs */}
      <div className="flex gap-1 bg-surface-800/60 border border-white/8 rounded-xl p-1 w-fit">
        {TABS.map(({ label, value }) => (
          <button
            key={value}
            id={`tab-${value}`}
            onClick={() => setFilter(value)}
            className={`px-4 py-1.5 rounded-lg text-sm font-medium transition-all ${
              filter === value
                ? "bg-brand-600/40 text-brand-300 border border-brand-500/30"
                : "text-slate-400 hover:text-white"
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {/* Table */}
      {loading ? (
        <div className="flex justify-center py-12"><Spinner size="lg" /></div>
      ) : filtered.length === 0 ? (
        <div className="text-center py-12 text-slate-500 text-sm">No sessions found.</div>
      ) : (
        <div className="bg-surface-800/50 border border-white/8 rounded-2xl overflow-hidden">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-white/5 text-xs uppercase tracking-wide text-slate-500">
                <th className="px-5 py-3 text-left">Plate</th>
                <th className="px-5 py-3 text-left">Zone</th>
                <th className="px-5 py-3 text-left">Camera</th>
                <th className="px-5 py-3 text-left">Entry</th>
                <th className="px-5 py-3 text-left">Duration</th>
                <th className="px-5 py-3 text-left">Status</th>
                <th className="px-5 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((s, i) => (
                <tr
                  key={s.id}
                  className={`border-b border-white/5 hover:bg-white/2 transition-colors ${i === filtered.length - 1 ? "border-b-0" : ""}`}
                >
                  <td className="px-5 py-3 font-mono text-white font-medium">
                    {s.vehicle?.plate_number ?? <span className="text-slate-500">—</span>}
                  </td>
                  <td className="px-5 py-3 text-slate-300">{s.zone_id ?? "—"}</td>
                  <td className="px-5 py-3 text-slate-400">{s.camera_id}</td>
                  <td className="px-5 py-3 text-slate-400">{formatDate(s.entry_time)}</td>
                  <td className="px-5 py-3 text-slate-500">{formatDuration(s.entry_time, s.exit_time)}</td>
                  <td className="px-5 py-3">
                    <Badge variant={s.status as "active" | "completed" | "lost"}>{s.status}</Badge>
                  </td>
                  <td className="px-5 py-3 text-right">
                    {s.status === "active" && (
                      <button
                        onClick={() => handleClose(s.id)}
                        disabled={closingId === s.id}
                        className="text-xs text-amber-400 hover:text-amber-300 disabled:opacity-40 transition-colors px-2 py-1 rounded hover:bg-amber-500/10"
                      >
                        {closingId === s.id ? <Spinner size="sm" /> : "Close"}
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

export default SessionsPage;
