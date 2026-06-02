import { Chart } from "@astrodraw/astrochart";
import { useEffect, useRef, useState } from "react";

import type { ChartResponse } from "../types";

interface ChartWheelProps {
  chart: ChartResponse;
}

const CHART_ELEMENT_ID = "chart";
const CHART_SIZE = 700;
const CHART_SETTINGS = {
  COLOR_BACKGROUND: "#f8fafc",
  CIRCLE_COLOR: "#334155",
  LINE_COLOR: "#64748b",
  POINTS_COLOR: "#0f172a",
  SIGNS_COLOR: "#0f172a",
  CUSPS_FONT_COLOR: "#334155",
  SYMBOL_AXIS_FONT_COLOR: "#334155",
  ASPECTS: {
    conjunction: { degree: 0, orbit: 8, color: "#f59e0b" },
    sextile: { degree: 60, orbit: 6, color: "#38bdf8" },
    square: { degree: 90, orbit: 8, color: "#fb7185" },
    trine: { degree: 120, orbit: 8, color: "#34d399" },
    opposition: { degree: 180, orbit: 8, color: "#a78bfa" },
  },
};

function ChartWheel({ chart }: ChartWheelProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const [drawError, setDrawError] = useState<string | null>(null);

  useEffect(() => {
    const container = containerRef.current;
    if (!container) {
      return;
    }

    container.replaceChildren();
    setDrawError(null);

    try {
      const chartWheel = new Chart(
        CHART_ELEMENT_ID,
        CHART_SIZE,
        CHART_SIZE,
        CHART_SETTINGS,
      );
      const radix = chartWheel.radix({
        planets: chart.chart_data.planets as unknown as Record<string, number[]>,
        cusps: [...chart.chart_data.cusps],
      });
      radix.aspects();

      const svg = container.querySelector("svg");
      if (svg) {
        svg.setAttribute("role", "img");
        svg.setAttribute("aria-label", `Lá số hình tròn của ${chart.input.name}`);
        svg.setAttribute("viewBox", `0 0 ${CHART_SIZE} ${CHART_SIZE}`);
        svg.style.display = "block";
        svg.style.height = "auto";
        svg.style.maxWidth = `${CHART_SIZE}px`;
        svg.style.width = "100%";
      }
    } catch (error) {
      container.replaceChildren();
      setDrawError(
        error instanceof Error
          ? error.message
          : "Không thể vẽ lá số từ dữ liệu hiện tại.",
      );
    }

    return () => {
      container.replaceChildren();
    };
  }, [chart]);

  return (
    <section className="space-y-4" data-testid="chart-wheel">
      <div className="rounded-2xl border border-slate-800 bg-slate-950/60 p-3">
        <div
          aria-label={`Khu vực vẽ lá số của ${chart.input.name}`}
          className="mx-auto aspect-square w-full max-w-[700px] overflow-hidden rounded-full bg-slate-50"
          id={CHART_ELEMENT_ID}
          ref={containerRef}
        />
      </div>

      {drawError ? (
        <p
          className="rounded-xl border border-rose-500/40 bg-rose-950/30 px-4 py-3 text-sm text-rose-200"
          role="alert"
        >
          {drawError}
        </p>
      ) : null}

      <p className="text-xs leading-5 text-slate-500">
        Lá số dùng 10 hành tinh, 12 nhà và các góc hợp chính từ dữ liệu chart.
      </p>
    </section>
  );
}

export default ChartWheel;
