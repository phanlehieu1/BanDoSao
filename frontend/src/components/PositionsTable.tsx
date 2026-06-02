import type {
  Angle,
  AspectType,
  ChartResponse,
  PlanetName,
} from "../types";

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

const ASPECT_STYLES: Record<AspectType, string> = {
  Conjunction: "border-amber-300/35 bg-amber-300/10 text-amber-200",
  Sextile: "border-cyan-300/35 bg-cyan-300/10 text-cyan-200",
  Square: "border-rose-300/35 bg-rose-300/10 text-rose-200",
  Trine: "border-emerald-300/35 bg-emerald-300/10 text-emerald-200",
  Opposition: "border-indigo-300/35 bg-indigo-300/10 text-indigo-200",
};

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
      label: "Cung Mọc",
      symbol: "ASC",
      house: 1,
      angle: chart.angles.ascendant,
    },
    {
      key: "mc",
      label: "Thiên Đỉnh",
      symbol: "MC",
      house: 10,
      angle: chart.angles.mc,
    },
  ];

  return (
    <section
      className="grid gap-4 xl:grid-cols-[minmax(0,1.12fr)_minmax(330px,0.88fr)]"
      data-testid="positions-table"
    >
      <article className="min-w-0 rounded-lg border border-slate-700/70 bg-slate-900/65 p-4 shadow-xl shadow-slate-950/20">
        <div className="flex flex-col gap-1 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <h3 className="text-base font-semibold text-slate-50">
              Vị trí các hành tinh
            </h3>
            <p className="mt-1 text-sm leading-6 text-slate-400">
              Cung, độ trong cung, nhà và trạng thái nghịch hành.
            </p>
          </div>
          <span className="text-xs font-semibold uppercase tracking-[0.16em] text-amber-300">
            {chart.planets.length + angleRows.length} điểm
          </span>
        </div>

        <div className="mt-4 overflow-x-auto rounded-lg border border-slate-800/90">
          <table className="min-w-[680px] w-full divide-y divide-slate-800 text-left text-sm">
            <thead className="bg-slate-950/75 text-xs uppercase tracking-[0.16em] text-slate-400">
              <tr>
                <th className="px-3 py-2.5 font-semibold" scope="col">
                  Điểm
                </th>
                <th className="px-3 py-2.5 font-semibold" scope="col">
                  Cung
                </th>
                <th className="px-3 py-2.5 font-semibold" scope="col">
                  Độ
                </th>
                <th className="px-3 py-2.5 font-semibold" scope="col">
                  Nhà
                </th>
                <th className="px-3 py-2.5 font-semibold" scope="col">
                  Nghịch hành
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/80 bg-slate-900/35">
              {chart.planets.map((planet) => (
                <tr className="text-slate-200" key={planet.name}>
                  <th
                    className="whitespace-nowrap px-3 py-2.5 font-medium"
                    scope="row"
                  >
                    <span className="mr-2 inline-flex h-7 w-7 items-center justify-center rounded-full bg-amber-300/10 text-base text-amber-200">
                      {planet.symbol}
                    </span>
                    <span>{planet.name_vi}</span>
                    <span className="ml-2 text-[11px] uppercase tracking-wide text-slate-400">
                      {planet.name}
                    </span>
                  </th>
                  <td className="px-3 py-2.5">{planet.sign_vi}</td>
                  <td className="px-3 py-2.5 tabular-nums">
                    {formatDegree(planet.deg_in_sign)}
                  </td>
                  <td className="px-3 py-2.5 tabular-nums">{planet.house}</td>
                  <td className="px-3 py-2.5 text-slate-300">
                    {planet.retrograde ? "Có" : "Không"}
                  </td>
                </tr>
              ))}

              {angleRows.map((row) => (
                <tr className="bg-slate-950/35 text-slate-200" key={row.key}>
                  <th
                    className="whitespace-nowrap px-3 py-2.5 font-medium"
                    scope="row"
                  >
                    <span className="mr-2 inline-flex h-7 min-w-7 items-center justify-center rounded-full bg-cyan-300/10 px-2 text-[11px] font-bold text-cyan-200">
                      {row.symbol}
                    </span>
                    <span>{row.label}</span>
                  </th>
                  <td className="px-3 py-2.5">{row.angle.sign_vi}</td>
                  <td className="px-3 py-2.5 tabular-nums">
                    {formatDegree(row.angle.deg_in_sign)}
                  </td>
                  <td className="px-3 py-2.5 tabular-nums">{row.house}</td>
                  <td className="px-3 py-2.5 text-slate-400">—</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </article>

      <article className="min-w-0 rounded-lg border border-slate-700/70 bg-slate-900/65 p-4 shadow-xl shadow-slate-950/20">
        <div className="flex items-end justify-between gap-3">
          <div>
            <h3 className="text-base font-semibold text-slate-50">
              Góc hợp chính
            </h3>
            <p className="mt-1 text-sm leading-6 text-slate-400">
              Các liên kết nổi bật giữa những hành tinh trong lá số.
            </p>
          </div>
          <span className="text-xs font-semibold uppercase tracking-[0.16em] text-amber-300">
            {chart.aspects.length}
          </span>
        </div>

        {chart.aspects.length > 0 ? (
          <div className="mt-4 divide-y divide-slate-800/80 rounded-lg border border-slate-800/90 bg-slate-950/30">
            {chart.aspects.map((aspect) => (
              <div
                className="grid gap-2 px-3 py-2.5 sm:grid-cols-[minmax(0,1fr)_auto_auto] sm:items-center"
                key={`${aspect.p1}-${aspect.p2}-${aspect.type}-${aspect.orb}`}
              >
                <p className="min-w-0 text-sm font-medium leading-6 text-slate-100">
                  <span>{planetNames.get(aspect.p1) ?? aspect.p1}</span>
                  <span className="mx-2 text-slate-400">với</span>
                  <span>{planetNames.get(aspect.p2) ?? aspect.p2}</span>
                </p>
                <span
                  className={`inline-flex w-fit items-center rounded-md border px-2 py-1 text-xs font-semibold ${ASPECT_STYLES[aspect.type]}`}
                >
                  {aspect.type_vi}
                </span>
                <span className="text-xs leading-5 text-slate-400 sm:text-right">
                  Sai số {formatDegree(aspect.orb)}
                </span>
              </div>
            ))}
          </div>
        ) : (
          <p className="mt-4 rounded-lg border border-slate-800/90 bg-slate-950/30 px-3 py-3 text-sm leading-6 text-slate-400">
            Không có góc hợp chính trong dữ liệu hiện tại.
          </p>
        )}
      </article>
    </section>
  );
}

export default PositionsTable;
