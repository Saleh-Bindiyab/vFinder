import React from "react";

type BadgeVariant = "active" | "completed" | "lost" | "occupied" | "free" | "ev" | "standard" | "reserved" | "handicap" | "info";

interface BadgeProps {
  variant: BadgeVariant;
  children: React.ReactNode;
  className?: string;
}

const variantStyles: Record<BadgeVariant, string> = {
  active:    "bg-emerald-500/20 text-emerald-300 border-emerald-500/30",
  completed: "bg-slate-500/20 text-slate-300 border-slate-500/30",
  lost:      "bg-red-500/20 text-red-300 border-red-500/30",
  occupied:  "bg-red-500/20 text-red-300 border-red-500/30",
  free:      "bg-emerald-500/20 text-emerald-300 border-emerald-500/30",
  ev:        "bg-cyan-500/20 text-cyan-300 border-cyan-500/30",
  standard:  "bg-brand-500/20 text-brand-300 border-brand-500/30",
  reserved:  "bg-purple-500/20 text-purple-300 border-purple-500/30",
  handicap:  "bg-amber-500/20 text-amber-300 border-amber-500/30",
  info:      "bg-blue-500/20 text-blue-300 border-blue-500/30",
};

const Badge: React.FC<BadgeProps> = ({ variant, children, className = "" }) => (
  <span
    className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-semibold border ${variantStyles[variant]} ${className}`}
  >
    {children}
  </span>
);

export default Badge;
