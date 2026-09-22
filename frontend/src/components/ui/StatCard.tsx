import React from "react";

interface StatCardProps {
  label: string;
  value: string | number;
  sub?: string;
  icon?: React.ReactNode;
  accent?: "brand" | "emerald" | "amber" | "red" | "cyan";
}

const accentMap = {
  brand:   "from-brand-500/20 to-brand-600/5 border-brand-500/20 text-brand-300",
  emerald: "from-emerald-500/20 to-emerald-600/5 border-emerald-500/20 text-emerald-300",
  amber:   "from-amber-500/20 to-amber-600/5 border-amber-500/20 text-amber-300",
  red:     "from-red-500/20 to-red-600/5 border-red-500/20 text-red-300",
  cyan:    "from-cyan-500/20 to-cyan-600/5 border-cyan-500/20 text-cyan-300",
};

const StatCard: React.FC<StatCardProps> = ({
  label,
  value,
  sub,
  icon,
  accent = "brand",
}) => (
  <div
    className={`relative overflow-hidden rounded-2xl border bg-gradient-to-br p-5 ${accentMap[accent]}`}
  >
    <div className="flex items-start justify-between gap-3">
      <div>
        <p className="text-xs font-medium text-slate-400 uppercase tracking-wide mb-1">
          {label}
        </p>
        <p className="text-3xl font-bold text-white">{value}</p>
        {sub && <p className="text-xs text-slate-500 mt-0.5">{sub}</p>}
      </div>
      {icon && (
        <div className="shrink-0 w-10 h-10 rounded-xl bg-white/5 flex items-center justify-center text-xl">
          {icon}
        </div>
      )}
    </div>
  </div>
);

export default StatCard;
