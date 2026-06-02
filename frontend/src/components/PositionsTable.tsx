import type { Angle, ChartResponse, PlanetName } from "../types";

interface PositionsTableProps {
  chart: ChartResponse;
}

interface AngleRow {
  key: "ascendant" | "mc";
  label: string;
  symbol: string;
  house: number;
  angle: Angle;
}

function formatDegree(value: number) {
  return `${Math.round(value)}°`;
}

function PositionsTable({ chart }: PositionsTableProps) {
  const planetNames = new Map<PlanetName, string>(
    chart.planets.map((planet) => [planet.name, planet.name_vi]),
  );
  const angleRows: AngleRow[] = [
    {
      key: "ascendant",
      label: "Ascendant",
      symbol: "ASC",
      house: 1,
      angle: chart.angles.ascendant,
    },
    {
      key: "mc",
      label: "MC",
      symbol: "MC",
      house: 10,
      angle: chart.angles.mc,
    },
  ];

  return (
    <section className="space-y-5" data-testid="positions-table">
      <div>
        <h3 className="text-lg font-semibold text-amber-100">
          Bảng vị trí hành tinh
        </h3>
        <p className="mt-1 text-sm text-slate-400">
          Cung, độ trong cung, nhà và trạng thái nghịch hành theo dữ liệu đã
          tính.
        </p>
      </div>

      <div className="overflow-x-auto rounded-2xl border border-slate-800">
        <table className="min-w-full divide-y divide-slate-800 text-left text-sm">
          <thead className="bg-slate-950/80 text-xs uppercase tracking-[0.2em] text-slate-500">
            <tr>
              <th className="px-4 py-3 font-semibold" scope="col">
                Điểm
              </th>
              <th className="px-4 py-3 font-semibold" scope="col">
                Cung
              </th>
              <th className="px-4 py-3 font-semibold" scope="col">
                Độ
              </th>
              <th className="px-4 py-3 font-semibold" scope="col">
                Nhà
              </th>
              <th className="px-4 py-3 font-semibold" scope="col">
                Nghịch hành
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800 bg-slate-900/50">
            {chart.planets.map((planet) => (
              <tr className="text-slate-200" key={planet.name}>
                <th className="px-4 py-3 font-medium" scope="row">
                  <span className="mr-3 inline-flex h-8 w-8 items-center justify-center rounded-full bg-amber-300/10 text-lg text-amber-200">
                    {planet.symbol}
                  </span>
                  <span>{planet.name_vi}</span>
                  <span className="ml-2 text-xs uppercase tracking-wide text-slate-500">
                    {planet.name}
                  </span>
                </th>
                <td className="px-4 py-3">{planet.sign_vi}</td>
                <td className="px-4 py-3 tabular-nums">
                  {formatDegree(planet.deg_in_sign)}
                </td>
                <td className="px-4 py-3 tabular-nums">{planet.house}</td>
                <td className="px-4 py-3 text-center text-amber-200">
                  {planet.retrograde ? "✓" : "—"}
                </td>
              </tr>
            ))}

            {angleRows.map((row) => (
              <tr className="bg-slate-950/40 text-slate-200" key={row.key}>
                <th className="px-4 py-3 font-medium" scope="row">
                  <span className="mr-3 inline-flex h-8 min-w-8 items-center justify-center rounded-full bg-sky-300/10 px-2 text-xs font-bold text-sky-200">
                    {row.symbol}
                  </span>
                  <span>{row.label}</span>
                </th>
                <td className="px-4 py-3">{row.angle.sign_vi}</td>
                <td className="px-4 py-3 tabular-nums">
                  {formatDegree(row.angle.deg_in_sign)}
                </td>
                <td className="px-4 py-3 tabular-nums">{row.house}</td>
                <td className="px-4 py-3 text-center text-slate-500">—</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {chart.aspects.length > 0 ? (
        <div className="rounded-2xl border border-slate-800 bg-slate-950/50 p-4">
          <h4 className="text-sm font-semibold uppercase tracking-[0.2em] text-slate-500">
            Góc hợp chính
          </h4>
          <div className="mt-3 flex flex-wrap gap-2">
            {chart.aspects.map((aspect) => (
              <span
                className="rounded-full border border-slate-700 bg-slate-900 px-3 py-1 text-xs text-slate-300"
                key={`${aspect.p1}-${aspect.p2}-${aspect.type}-${aspect.orb}`}
              >
                {planetNames.get(aspect.p1) ?? aspect.p1} ·{" "}
                {planetNames.get(aspect.p2) ?? aspect.p2}: {aspect.type_vi} (
                {formatDegree(aspect.orb)} orb)
              </span>
            ))}
          </div>
        </div>
      ) : null}
    </section>
  );
}

export default PositionsTable;
