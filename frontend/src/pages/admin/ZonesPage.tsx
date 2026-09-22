import React, { useEffect, useState } from "react";
import Badge from "../../components/ui/Badge";
import StatCard from "../../components/ui/StatCard";
import Spinner from "../../components/ui/Spinner";
import { deleteZone, getZoneStats, listZones } from "../../services/api";
import type { ParkingZone, ZoneStats } from "../../types/api";

const ZonesPage: React.FC = () => {
  const [zones, setZones] = useState<ParkingZone[]>([]);
  const [stats, setStats] = useState<ZoneStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [deletingId, setDeletingId] = useState<string | null>(null);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [z, s] = await Promise.all([listZones(), getZoneStats()]);
      setZones(z);
      setStats(s);
    } catch { /* offline */ }
    setLoading(false);
  };

  useEffect(() => { void fetchData(); }, []);

  const handleDelete = async (id: string) => {
    if (!confirm(`Delete zone "${id}"? This cannot be undone.`)) return;
    setDeletingId(id);
    try {
      await deleteZone(id);
      setZones((z) => z.filter((zone) => zone.id !== id));
    } catch (e: unknown) {
      alert(e instanceof Error ? e.message : "Delete failed");
    }
    setDeletingId(null);
  };

  const typeVariant = (t: string): "ev" | "standard" | "reserved" | "handicap" => {
    if (t === "ev") return "ev";
    if (t === "reserved") return "reserved";
    if (t === "handicap") return "handicap";
    return "standard";
  };

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-white">Parking Zones</h1>
        <p className="text-slate-500 text-sm mt-0.5">Manage zone geometry and occupancy</p>
      </div>

      {/* Stats row */}
      {stats && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <StatCard label="Total Zones" value={stats.total_slots} icon="🗺️" accent="brand" />
          <StatCard label="Occupied" value={stats.occupied_slots} icon="🔴" accent="red" />
          <StatCard label="Free" value={stats.free_slots} icon="🟢" accent="emerald" />
          <StatCard label="Occupancy Rate" value={`${stats.occupancy_rate_pct}%`} icon="📊" accent="amber" />
        </div>
      )}

      {/* Occupancy bar */}
      {stats && stats.total_slots > 0 && (
        <div className="bg-surface-800/60 border border-white/8 rounded-2xl p-5">
          <div className="flex items-center justify-between mb-3">
            <p className="text-sm font-semibold text-slate-300">Zone Occupancy</p>
            <button onClick={fetchData} className="text-xs text-slate-500 hover:text-white transition-colors">↻ Refresh</button>
          </div>
          <div className="h-3 bg-surface-700 rounded-full overflow-hidden">
            <div
              className={`h-full rounded-full transition-all duration-700 ${stats.occupancy_rate_pct > 80 ? "bg-red-500" : stats.occupancy_rate_pct > 50 ? "bg-amber-500" : "bg-emerald-500"}`}
              style={{ width: `${stats.occupancy_rate_pct}%` }}
            />
          </div>
          {/* Mini zone pills */}
          <div className="flex flex-wrap gap-1.5 mt-4">
            {zones.map((z) => (
              <div
                key={z.id}
                title={z.name}
                className={`w-6 h-6 rounded-md transition-colors ${z.is_occupied ? "bg-red-500/70" : "bg-emerald-500/40"}`}
              />
            ))}
          </div>
        </div>
      )}

      {/* Table */}
      {loading ? (
        <div className="flex justify-center py-12"><Spinner size="lg" /></div>
      ) : zones.length === 0 ? (
        <div className="text-center py-12 text-slate-500 text-sm">No zones configured yet.</div>
      ) : (
        <div className="bg-surface-800/50 border border-white/8 rounded-2xl overflow-hidden">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-white/5 text-xs uppercase tracking-wide text-slate-500">
                <th className="px-5 py-3 text-left">Zone</th>
                <th className="px-5 py-3 text-left">Camera</th>
                <th className="px-5 py-3 text-left">Type</th>
                <th className="px-5 py-3 text-left">Floor</th>
                <th className="px-5 py-3 text-left">Status</th>
                <th className="px-5 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody>
              {zones.map((z, i) => (
                <tr
                  key={z.id}
                  className={`border-b border-white/5 hover:bg-white/2 transition-colors ${i === zones.length - 1 ? "border-b-0" : ""}`}
                >
                  <td className="px-5 py-3">
                    <p className="text-white font-medium">{z.name}</p>
                    <p className="text-xs text-slate-500 font-mono">{z.id}</p>
                  </td>
                  <td className="px-5 py-3 text-slate-400">{z.camera_id}</td>
                  <td className="px-5 py-3">
                    <Badge variant={typeVariant(z.zone_type)}>{z.zone_type}</Badge>
                  </td>
                  <td className="px-5 py-3 text-slate-400">Floor {z.floor_number}</td>
                  <td className="px-5 py-3">
                    <Badge variant={z.is_occupied ? "occupied" : "free"}>
                      {z.is_occupied ? "Occupied" : "Free"}
                    </Badge>
                  </td>
                  <td className="px-5 py-3 text-right">
                    <button
                      onClick={() => handleDelete(z.id)}
                      disabled={deletingId === z.id}
                      className="text-xs text-red-400 hover:text-red-300 disabled:opacity-40 transition-colors px-2 py-1 rounded hover:bg-red-500/10"
                    >
                      {deletingId === z.id ? <Spinner size="sm" /> : "Delete"}
                    </button>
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

export default ZonesPage;
