import React from "react";

const MapLegend: React.FC = () => {
  return (
    <div className="flex flex-wrap items-center gap-4 text-xs text-slate-400 bg-surface-800/60 border border-white/8 rounded-xl px-4 py-2.5">
      <span className="font-semibold text-slate-300">Legend:</span>
      <div className="flex items-center gap-1.5">
        <span className="w-3 h-3 rounded bg-emerald-500/30 border border-emerald-500" />
        <span>Free Zone</span>
      </div>
      <div className="flex items-center gap-1.5">
        <span className="w-3 h-3 rounded bg-red-500/40 border border-red-500" />
        <span>Occupied Zone</span>
      </div>
      <div className="flex items-center gap-1.5">
        <span className="w-3 h-3 rounded bg-cyan-500/30 border border-cyan-400" />
        <span>EV Charging</span>
      </div>
      <div className="flex items-center gap-1.5">
        <span className="w-3 h-3 rounded bg-amber-500/30 border border-amber-400" />
        <span>Handicap</span>
      </div>
      <div className="flex items-center gap-1.5">
        <span className="w-3 h-3 rounded-full bg-brand-400 border border-white shadow-sm" />
        <span>Vehicle Location</span>
      </div>
    </div>
  );
};

export default MapLegend;
