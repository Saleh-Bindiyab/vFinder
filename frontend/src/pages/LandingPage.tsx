import React from "react";
import Button from "../components/ui/Button";

// ── Sub-components ────────────────────────────────────────────────────────────

const FloatingOrb: React.FC<{
  className?: string;
  size?: string;
}> = ({ className = "", size = "w-72 h-72" }) => (
  <div
    className={`absolute rounded-full blur-3xl opacity-20 animate-pulse-slow pointer-events-none ${size} ${className}`}
  />
);

const FeaturePill: React.FC<{ icon: string; label: string }> = ({
  icon,
  label,
}) => (
  <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-surface-700/60 border border-white/10 text-sm text-slate-300">
    <span>{icon}</span>
    <span>{label}</span>
  </div>
);

const StatCard: React.FC<{ value: string; label: string }> = ({
  value,
  label,
}) => (
  <div className="glass-card p-4 text-center min-w-[100px]">
    <div className="text-2xl font-bold gradient-text">{value}</div>
    <div className="text-xs text-slate-400 mt-0.5">{label}</div>
  </div>
);

// ── Main Landing Page ─────────────────────────────────────────────────────────

const LandingPage: React.FC = () => {
  return (
    <div className="min-h-screen bg-hero-gradient relative overflow-hidden flex flex-col">
      {/* ── Background orbs ───────────────────────────────────────────────── */}
      <FloatingOrb
        className="bg-brand-600 -top-16 -left-16"
        size="w-80 h-80"
      />
      <FloatingOrb
        className="bg-accent-500 bottom-32 right-0 translate-x-1/2 animate-float"
        size="w-96 h-96"
      />
      <FloatingOrb
        className="bg-brand-800 top-1/2 left-1/3"
        size="w-64 h-64"
      />

      {/* ── Header ────────────────────────────────────────────────────────── */}
      <header className="relative z-10 flex items-center justify-between px-6 py-5 max-w-6xl mx-auto w-full">
        <div className="flex items-center gap-2.5">
          {/* Logo mark */}
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-brand-500 to-accent-500 flex items-center justify-center shadow-lg shadow-brand-500/30">
            <svg
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
              className="w-5 h-5 text-white"
            >
              <circle cx="12" cy="12" r="3" />
              <path d="M12 2v3M12 19v3M4.22 4.22l2.12 2.12M17.66 17.66l2.12 2.12M2 12h3M19 12h3M4.22 19.78l2.12-2.12M17.66 6.34l2.12-2.12" />
            </svg>
          </div>
          <span className="text-xl font-bold tracking-tight">
            v<span className="gradient-text">Finder</span>
          </span>
        </div>

        <nav className="hidden md:flex items-center gap-1">
          <a
            href="#features"
            className="px-3 py-1.5 text-sm text-slate-400 hover:text-white transition-colors rounded-lg hover:bg-white/5"
          >
            Features
          </a>
          <a
            href="#about"
            className="px-3 py-1.5 text-sm text-slate-400 hover:text-white transition-colors rounded-lg hover:bg-white/5"
          >
            About
          </a>
          <a
            href="/admin"
            className="ml-2 px-4 py-1.5 text-sm font-medium text-white rounded-lg bg-surface-700 hover:bg-surface-600 border border-white/10 transition-all"
          >
            Admin Login
          </a>
        </nav>
      </header>

      {/* ── Hero ──────────────────────────────────────────────────────────── */}
      <main className="relative z-10 flex-1 flex flex-col items-center justify-center px-6 py-16 text-center max-w-4xl mx-auto w-full">
        {/* Badge */}
        <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-brand-900/60 border border-brand-700/50 text-brand-300 text-sm font-medium mb-8 animate-fade-in">
          <span className="w-2 h-2 rounded-full bg-accent-400 animate-pulse" />
          Powered by OpenCV · YOLO · ByteTrack
        </div>

        {/* Headline */}
        <h1 className="text-5xl md:text-6xl lg:text-7xl font-black tracking-tight leading-[1.05] mb-6 animate-slide-up">
          Find your
          <br />
          <span className="gradient-text">parked vehicle</span>
          <br />
          instantly.
        </h1>

        <p className="text-lg md:text-xl text-slate-400 max-w-2xl mx-auto mb-10 leading-relaxed animate-fade-in">
          vFinder uses computer vision to automatically detect, track, and
          locate vehicles in large parking areas — so you never have to wander
          again.
        </p>

        {/* Feature pills */}
        <div className="flex flex-wrap justify-center gap-2 mb-12 animate-fade-in">
          <FeaturePill icon="🎯" label="Vehicle Detection" />
          <FeaturePill icon="🔄" label="Real-time Tracking" />
          <FeaturePill icon="📍" label="Zone Mapping" />
          <FeaturePill icon="🔍" label="Plate Recognition" />
        </div>

        {/* CTA Buttons */}
        <div className="flex flex-col sm:flex-row items-center justify-center gap-4 w-full max-w-md animate-slide-up">
          <Button
            id="find-vehicle-btn"
            variant="primary"
            size="lg"
            fullWidth
            onClick={() => {
              /* Milestone 10: navigate to /find */
              alert("Vehicle search coming in Milestone 10!");
            }}
          >
            <svg
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
              className="w-5 h-5"
            >
              <circle cx="11" cy="11" r="8" />
              <path d="m21 21-4.35-4.35" />
            </svg>
            Find My Vehicle
          </Button>

          <Button
            id="admin-login-btn"
            variant="secondary"
            size="lg"
            fullWidth
            onClick={() => {
              /* Milestone 10: navigate to /admin */
              alert("Admin dashboard coming in Milestone 10!");
            }}
          >
            <svg
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
              className="w-5 h-5"
            >
              <rect width="20" height="14" x="2" y="3" rx="2" />
              <path d="M8 21h8M12 17v4" />
            </svg>
            Parking Admin
          </Button>
        </div>

        {/* Stats row */}
        <div className="flex flex-wrap justify-center gap-4 mt-16 animate-fade-in">
          <StatCard value="YOLOv8" label="Detection Model" />
          <StatCard value="ByteTrack" label="Tracking Engine" />
          <StatCard value="Real-time" label="Processing" />
          <StatCard value="OpenCV" label="Vision Backend" />
        </div>
      </main>

      {/* ── Footer ────────────────────────────────────────────────────────── */}
      <footer className="relative z-10 text-center py-6 text-slate-600 text-sm">
        <p>
          vFinder &mdash; Vehicle Detection and Tracking System &mdash; Milestone 1
        </p>
      </footer>
    </div>
  );
};

export default LandingPage;
