import React, { useEffect, useRef, useState } from "react";
import Badge from "../ui/Badge";
import type { Camera } from "../../types/api";

interface CameraFeedPlayerProps {
  camera: Camera;
  onClose: () => void;
}

const CameraFeedPlayer: React.FC<CameraFeedPlayerProps> = ({ camera, onClose }) => {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const [timeStr, setTimeStr] = useState<string>("");

  // Live timestamp overlay generator
  useEffect(() => {
    const timer = setInterval(() => {
      setTimeStr(new Date().toISOString().replace("T", " ").substring(0, 19));
    }, 1000);
    return () => clearInterval(timer);
  }, []);

  // Animated CCTV Canvas simulator (draws parking lot grid, moving bounding boxes)
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    let animId: number;
    let frame = 0;

    const render = () => {
      frame += 1;
      const w = canvas.width;
      const h = canvas.height;

      // Dark CCTV background
      ctx.fillStyle = "#090d16";
      ctx.fillRect(0, 0, w, h);

      // Parking bays grid
      ctx.strokeStyle = "rgba(255, 255, 255, 0.1)";
      ctx.lineWidth = 2;
      ctx.setLineDash([8, 8]);

      // Slot A1
      ctx.strokeRect(60, 120, 160, 220);
      ctx.fillStyle = "rgba(255, 255, 255, 0.2)";
      ctx.font = "14px monospace";
      ctx.fillText("SLOT A1", 70, 145);

      // Slot A2
      ctx.strokeRect(260, 120, 160, 220);
      ctx.fillText("SLOT A2", 270, 145);

      // Slot EV
      ctx.strokeRect(460, 120, 160, 220);
      ctx.fillStyle = "rgba(6, 182, 212, 0.5)";
      ctx.fillText("EV FAST", 470, 145);

      ctx.setLineDash([]);

      // Vehicle 1: Parked in Slot A1
      ctx.strokeStyle = "#38bdf8";
      ctx.lineWidth = 2.5;
      ctx.strokeRect(80, 160, 120, 150);
      // Label tag
      ctx.fillStyle = "#0f172a";
      ctx.fillRect(80, 135, 120, 22);
      ctx.fillStyle = "#38bdf8";
      ctx.font = "bold 11px monospace";
      ctx.fillText("MH12AB1234 96%", 84, 150);

      // Vehicle 2: Parked in Slot EV
      ctx.strokeStyle = "#06b6d4";
      ctx.strokeRect(480, 160, 120, 150);
      ctx.fillStyle = "#0f172a";
      ctx.fillRect(480, 135, 120, 22);
      ctx.fillStyle = "#06b6d4";
      ctx.fillText("DL02C1234 98%", 484, 150);

      // Vehicle 3: Moving vehicle across lane
      const vx = (frame * 2.5) % (w + 200) - 100;
      ctx.strokeStyle = "#10b981";
      ctx.strokeRect(vx, 380, 140, 70);
      ctx.fillStyle = "#0f172a";
      ctx.fillRect(vx, 355, 140, 22);
      ctx.fillStyle = "#10b981";
      ctx.fillText("KA03MM8888 94%", vx + 4, 370);

      // Scanline effect overlay
      ctx.fillStyle = "rgba(255, 255, 255, 0.02)";
      for (let y = 0; y < h; y += 4) {
        ctx.fillRect(0, y, w, 1);
      }

      // Vignette effect
      const grad = ctx.createRadialGradient(w / 2, h / 2, w / 4, w / 2, h / 2, w / 1.4);
      grad.addColorStop(0, "rgba(0,0,0,0)");
      grad.addColorStop(1, "rgba(0,0,0,0.6)");
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, w, h);

      animId = requestAnimationFrame(render);
    };

    render();

    return () => cancelAnimationFrame(animId);
  }, []);

  return (
    <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-md flex items-center justify-center p-4 animate-fade-in">
      <div className="bg-surface-900 border border-white/15 rounded-3xl max-w-4xl w-full overflow-hidden shadow-2xl space-y-0">
        {/* Header */}
        <div className="bg-surface-800 border-b border-white/10 px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-3 h-3 rounded-full bg-red-500 animate-pulse" />
            <span className="font-bold text-white tracking-wide text-lg">{camera.name}</span>
            <Badge variant="active">LIVE STREAM</Badge>
          </div>
          <button
            onClick={onClose}
            className="w-9 h-9 rounded-xl bg-white/5 hover:bg-white/10 flex items-center justify-center text-slate-400 hover:text-white transition-colors"
          >
            ✕
          </button>
        </div>

        {/* Video Canvas Container */}
        <div className="relative bg-black aspect-[16/9] w-full flex items-center justify-center overflow-hidden">
          <canvas
            ref={canvasRef}
            width={800}
            height={450}
            className="w-full h-full object-contain"
          />

          {/* OSD (On-Screen Display) Overlay */}
          <div className="absolute top-4 left-4 font-mono text-xs text-emerald-400 bg-black/60 px-3 py-1.5 rounded-lg border border-emerald-500/30 flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-red-500 animate-ping" />
            <span>REC</span>
            <span className="text-slate-400">|</span>
            <span>{timeStr}</span>
          </div>

          <div className="absolute top-4 right-4 font-mono text-xs text-slate-300 bg-black/60 px-3 py-1.5 rounded-lg border border-white/10">
            {camera.resolution ?? "1080p"} @ {camera.fps} FPS
          </div>

          <div className="absolute bottom-4 left-4 font-mono text-xs text-slate-400 bg-black/60 px-3 py-1.5 rounded-lg border border-white/10">
            CAM: <span className="text-white font-bold">{camera.id}</span> | LOC: <span className="text-white">{camera.location}</span>
          </div>
        </div>

        {/* Stream Details Footer */}
        <div className="bg-surface-800 border-t border-white/10 px-6 py-4 flex flex-wrap items-center justify-between gap-4 text-xs">
          <div className="flex items-center gap-2 font-mono text-slate-400">
            <span>RTSP URL:</span>
            <span className="text-brand-300 bg-surface-900 px-2.5 py-1 rounded-lg border border-white/10">
              {camera.stream_url}
            </span>
          </div>
          <button
            onClick={onClose}
            className="px-5 py-2 rounded-xl text-sm font-medium bg-brand-500 hover:bg-brand-600 text-white transition-all shadow-lg shadow-brand-500/20"
          >
            Close Feed
          </button>
        </div>
      </div>
    </div>
  );
};

export default CameraFeedPlayer;
