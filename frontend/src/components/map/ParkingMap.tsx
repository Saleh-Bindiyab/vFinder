import React, { useState } from "react";
import type { ActivePin, ParkingZone } from "../../types/api";

interface ParkingMapProps {
  zones: ParkingZone[];
  pins: ActivePin[];
  selectedZoneId?: string | null;
  onSelectZone?: (zone: ParkingZone | null) => void;
}

export const ParkingMap: React.FC<ParkingMapProps> = ({
  zones,
  pins,
  selectedZoneId,
  onSelectZone,
}) => {
  const [hoveredZone, setHoveredZone] = useState<ParkingZone | null>(null);

  // Compute bounding box for auto-scaling coordinate space to SVG viewbox (default 1000x700)
  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;

  zones.forEach((z) => {
    z.polygon_coords.forEach(([x, y]) => {
      if (x < minX) minX = x;
      if (y < minY) minY = y;
      if (x > maxX) maxX = x;
      if (y > maxY) maxY = y;
    });
  });

  pins.forEach((p) => {
    if (p.anchor_point) {
      const [x, y] = p.anchor_point;
      if (x < minX) minX = x;
      if (y < minY) minY = y;
      if (x > maxX) maxX = x;
      if (y > maxY) maxY = y;
    }
  });

  if (minX === Infinity) {
    minX = 0; minY = 0; maxX = 1000; maxY = 600;
  }

  // Padding margin
  const margin = 40;
  const width = Math.max(maxX - minX, 100) + margin * 2;
  const height = Math.max(maxY - minY, 100) + margin * 2;

  const viewBox = `${minX - margin} ${minY - margin} ${width} ${height}`;

  const getZoneFill = (zone: ParkingZone) => {
    if (zone.is_occupied) return "rgba(239, 68, 68, 0.35)"; // red
    if (zone.zone_type === "ev") return "rgba(6, 182, 212, 0.25)"; // cyan
    if (zone.zone_type === "handicap") return "rgba(245, 158, 11, 0.25)"; // amber
    return "rgba(16, 185, 129, 0.25)"; // emerald
  };

  const getZoneStroke = (zone: ParkingZone) => {
    if (zone.is_occupied) return "rgba(239, 68, 68, 0.8)";
    if (zone.zone_type === "ev") return "rgba(6, 182, 212, 0.8)";
    if (zone.zone_type === "handicap") return "rgba(245, 158, 11, 0.8)";
    return "rgba(16, 185, 129, 0.8)";
  };

  return (
    <div className="relative w-full bg-surface-900 border border-white/10 rounded-2xl overflow-hidden shadow-inner flex flex-col">
      {/* SVG Canvas */}
      <div className="w-full aspect-[16/9] min-h-[350px] relative p-4 flex items-center justify-center">
        <svg
          viewBox={viewBox}
          className="w-full h-full object-contain overflow-visible"
        >
          {/* Background grid lines */}
          <defs>
            <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
              <path d="M 40 0 L 0 0 0 40" fill="none" stroke="rgba(255, 255, 255, 0.03)" strokeWidth="1" />
            </pattern>
          </defs>
          <rect x={minX - margin} y={minY - margin} width={width} height={height} fill="url(#grid)" />

          {/* Zones Polygons */}
          {zones.map((zone) => {
            const pointsStr = zone.polygon_coords.map(([x, y]) => `${x},${y}`).join(" ");
            const isSelected = selectedZoneId === zone.id;
            const isHovered = hoveredZone?.id === zone.id;

            // Calculate centroid for zone label
            const centroidX = zone.polygon_coords.reduce((sum, p) => sum + p[0], 0) / zone.polygon_coords.length;
            const centroidY = zone.polygon_coords.reduce((sum, p) => sum + p[1], 0) / zone.polygon_coords.length;

            return (
              <g key={zone.id} className="cursor-pointer transition-all">
                <polygon
                  points={pointsStr}
                  fill={getZoneFill(zone)}
                  stroke={isSelected || isHovered ? "#38bdf8" : getZoneStroke(zone)}
                  strokeWidth={isSelected || isHovered ? "4" : "2"}
                  strokeDasharray={zone.zone_type === "ev" ? "6 3" : undefined}
                  className="transition-all duration-200 hover:opacity-90"
                  onMouseEnter={() => setHoveredZone(zone)}
                  onMouseLeave={() => setHoveredZone(null)}
                  onClick={() => onSelectZone?.(zone)}
                />

                {/* Zone Label */}
                <text
                  x={centroidX}
                  y={centroidY}
                  textAnchor="middle"
                  dominantBaseline="central"
                  fill="#ffffff"
                  fontSize="14"
                  fontWeight="bold"
                  className="pointer-events-none drop-shadow-md select-none"
                >
                  {zone.name.split(" ")[0]}
                </text>
              </g>
            );
          })}

          {/* Vehicle Anchor Points (Pins) */}
          {pins.map((pin) => {
            if (!pin.anchor_point) return null;
            const [px, py] = pin.anchor_point;

            return (
              <g key={pin.session_id} className="cursor-pointer group">
                {/* Radar pulse effect */}
                <circle
                  cx={px}
                  cy={py}
                  r="18"
                  className="fill-brand-500/30 animate-ping opacity-75"
                />

                {/* Main pin marker */}
                <circle
                  cx={px}
                  cy={py}
                  r="10"
                  fill="#6366f1"
                  stroke="#ffffff"
                  strokeWidth="2.5"
                  className="shadow-lg drop-shadow-lg transition-transform group-hover:scale-125"
                />

                {/* Inner dot */}
                <circle cx={px} cy={py} r="3" fill="#ffffff" />

                {/* Plate Tooltip Pin */}
                {pin.plate_number && (
                  <g transform={`translate(${px}, ${py - 22})`}>
                    <rect
                      x="-35"
                      y="-12"
                      width="70"
                      height="18"
                      rx="4"
                      fill="#0f172a"
                      stroke="rgba(255,255,255,0.3)"
                      strokeWidth="1"
                    />
                    <text
                      x="0"
                      y="-1"
                      textAnchor="middle"
                      dominantBaseline="central"
                      fill="#38bdf8"
                      fontSize="10"
                      fontFamily="monospace"
                      fontWeight="bold"
                    >
                      {pin.plate_number}
                    </text>
                  </g>
                )}
              </g>
            );
          })}
        </svg>
      </div>

      {/* Hover Info Footer */}
      {hoveredZone && (
        <div className="bg-surface-800 border-t border-white/10 px-5 py-3 flex items-center justify-between text-xs animate-fade-in">
          <div>
            <span className="font-bold text-white">{hoveredZone.name}</span>
            <span className="text-slate-400 ml-2">Type: <span className="capitalize text-slate-200">{hoveredZone.zone_type}</span></span>
          </div>
          <div className="flex items-center gap-3">
            <span className={`font-semibold ${hoveredZone.is_occupied ? "text-red-400" : "text-emerald-400"}`}>
              {hoveredZone.is_occupied ? "Occupied" : "Free"}
            </span>
            <span className="text-slate-500">Camera: {hoveredZone.camera_id}</span>
          </div>
        </div>
      )}
    </div>
  );
};

export default ParkingMap;
