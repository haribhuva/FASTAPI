"use client";

import { useState } from "react";
import { cn } from "@/lib/utils";

export function SparkArea({
  data,
  stroke = "#1b1a18",
  fill = "rgba(27, 26, 24, 0.12)",
  height = 46,
  className,
}: {
  data: number[];
  stroke?: string;
  fill?: string;
  height?: number;
  className?: string;
}) {
  const width = 180;
  const max = Math.max(...data, 1);
  const min = Math.min(...data, 0);
  const range = max - min || 1;
  const stepX = data.length > 1 ? width / (data.length - 1) : width;

  const pts = data.map((v, i) => {
    const x = i * stepX;
    const y = height - 4 - ((v - min) / range) * (height - 10);
    return `${x.toFixed(1)},${y.toFixed(1)}`;
  });

  const linePath = `M ${pts.join(" L ")}`;
  const areaPath = `${linePath} L ${width},${height} L 0,${height} Z`;

  return (
    <svg
      viewBox={`0 0 ${width} ${height}`}
      className={cn("w-full overflow-visible", className)}
      preserveAspectRatio="none"
      aria-hidden="true"
    >
      <path d={areaPath} fill={fill} />
      <path
        d={linePath}
        fill="none"
        stroke={stroke}
        strokeWidth="2.4"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      {data.length > 0 && (
        <circle
          cx={width}
          cy={height - 4 - ((data[data.length - 1] - min) / range) * (height - 10)}
          r="3.2"
          fill={stroke}
        />
      )}
    </svg>
  );
}

export function SparkBars({
  data,
  color = "#1b1a18",
  highlightColor = "#ff7a29",
  height = 42,
  className,
}: {
  data: number[];
  color?: string;
  highlightColor?: string;
  height?: number;
  className?: string;
}) {
  const max = Math.max(...data, 1);
  return (
    <div
      className={cn("flex items-end gap-1", className)}
      style={{ height }}
      aria-hidden="true"
    >
      {data.map((value, idx) => {
        const pct = Math.max(18, Math.round((value / max) * 100));
        const isLast = idx === data.length - 1;
        return (
          <div
            key={idx}
            className="flex-1 rounded-full transition-all duration-300"
            style={{
              height: `${pct}%`,
              backgroundColor: isLast ? highlightColor : color,
              opacity: isLast ? 1 : 0.35 + (idx / Math.max(data.length, 1)) * 0.45,
            }}
          />
        );
      })}
    </div>
  );
}

export function RingGauge({
  value,
  size = 88,
  strokeWidth = 9,
  color = "#ff7a29",
  trackColor = "rgba(255,255,255,0.14)",
  label,
}: {
  value: number;
  size?: number;
  strokeWidth?: number;
  color?: string;
  trackColor?: string;
  label?: string;
}) {
  const clamped = Math.max(0, Math.min(100, value));
  const r = (size - strokeWidth) / 2;
  const circ = 2 * Math.PI * r;
  const offset = circ - (clamped / 100) * circ;

  return (
    <div className="relative inline-flex items-center justify-center" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90">
        <circle
          cx={size / 2}
          cy={size / 2}
          r={r}
          fill="none"
          stroke={trackColor}
          strokeWidth={strokeWidth}
        />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={r}
          fill="none"
          stroke={color}
          strokeWidth={strokeWidth}
          strokeLinecap="round"
          strokeDasharray={circ}
          strokeDashoffset={offset}
          className="transition-all duration-500"
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className="font-display text-lg font-bold tabular-nums leading-none">
          {clamped}%
        </span>
        {label && (
          <span className="mt-0.5 text-[10px] uppercase tracking-wider opacity-70">
            {label}
          </span>
        )}
      </div>
    </div>
  );
}

export interface OverviewPoint {
  label: string;
  present: number;
  remote: number;
  late: number;
  absent: number;
}

export function AttendanceOverviewChart({ data }: { data: OverviewPoint[] }) {
  const [hoverIdx, setHoverIdx] = useState<number | null>(null);
  const maxTotal = Math.max(
    ...data.map((d) => d.present + d.remote + d.late + d.absent),
    1
  );

  const activePoint = hoverIdx !== null ? data[hoverIdx] : data[data.length - 1];

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-3 text-xs font-medium text-[#5c5952]">
          <span className="inline-flex items-center gap-1.5">
            <span className="h-2.5 w-2.5 rounded-full bg-[#1b1a18]" /> Present
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="h-2.5 w-2.5 rounded-full bg-[#ff7a29]" /> Remote
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="h-2.5 w-2.5 rounded-full bg-[#e6b24d]" /> Late
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="h-2.5 w-2.5 rounded-full bg-[#e89d97]" /> Absent
          </span>
        </div>

        {activePoint && (
          <div className="inline-flex items-center gap-2 rounded-full border border-[#e7e4dc] bg-[#f7f6f3] px-3 py-1 text-xs font-medium text-[#1b1a18] tabular-nums">
            <span className="font-semibold">{activePoint.label}</span>
            <span className="text-[#5c5952]">·</span>
            <span>{activePoint.present} in</span>
            <span className="text-[#9a3c00]">{activePoint.remote} wfh</span>
            <span className="text-[#8a5a00]">{activePoint.late} late</span>
            <span className="text-[#8f2d27]">{activePoint.absent} off</span>
          </div>
        )}
      </div>

      <div className="relative h-56 w-full">
        {/* Horizontal guides */}
        <div className="pointer-events-none absolute inset-0 flex flex-col justify-between pb-7">
          {[100, 75, 50, 25, 0].map((mark) => (
            <div key={mark} className="flex items-center gap-2">
              <span className="w-6 text-right text-[10px] font-medium text-[#9a968e] tabular-nums">
                {Math.round((maxTotal * mark) / 100)}
              </span>
              <div className="h-px flex-1 border-t border-dashed border-[#e7e4dc]" />
            </div>
          ))}
        </div>

        {/* Stacked bars */}
        <div className="relative z-10 flex h-full items-end gap-2 pl-8 pb-7 sm:gap-3">
          {data.map((d, i) => {
            const total = d.present + d.remote + d.late + d.absent;
            const heightPct = Math.max(8, (total / maxTotal) * 100);
            const pPct = total ? (d.present / total) * 100 : 0;
            const rPct = total ? (d.remote / total) * 100 : 0;
            const lPct = total ? (d.late / total) * 100 : 0;
            const aPct = total ? (d.absent / total) * 100 : 0;
            const isActive = hoverIdx === i;

            return (
              <button
                key={d.label}
                type="button"
                onMouseEnter={() => setHoverIdx(i)}
                onMouseLeave={() => setHoverIdx(null)}
                onFocus={() => setHoverIdx(i)}
                onBlur={() => setHoverIdx(null)}
                className="group flex h-full flex-1 flex-col items-center justify-end outline-none"
                aria-label={`${d.label}: ${d.present} present, ${d.remote} remote, ${d.late} late, ${d.absent} absent`}
              >
                <div
                  className={cn(
                    "flex w-full max-w-[38px] flex-col-reverse overflow-hidden rounded-full transition-all duration-200",
                    isActive
                      ? "ring-2 ring-[#1b1a18] ring-offset-2 ring-offset-white scale-[1.04]"
                      : "opacity-90 group-hover:opacity-100"
                  )}
                  style={{ height: `${heightPct}%` }}
                >
                  <div style={{ height: `${pPct}%` }} className="bg-[#1b1a18]" />
                  <div style={{ height: `${rPct}%` }} className="bg-[#ff7a29]" />
                  <div style={{ height: `${lPct}%` }} className="bg-[#e6b24d]" />
                  <div style={{ height: `${aPct}%` }} className="bg-[#e89d97]" />
                </div>
                <span
                  className={cn(
                    "absolute bottom-0 text-[11px] font-medium transition-colors tabular-nums",
                    isActive ? "text-[#1b1a18] font-semibold" : "text-[#5c5952]"
                  )}
                >
                  {d.label}
                </span>
              </button>
            );
          })}
        </div>
      </div>
    </div>
  );
}
