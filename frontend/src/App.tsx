import { useState } from "react";

import { getChart } from "./api";
import BirthForm from "./components/BirthForm";
import ChartWheel from "./components/ChartWheel";
import Interpretation from "./components/Interpretation";
import PositionsTable from "./components/PositionsTable";
import type { ChartRequest, ChartResponse } from "./types";

function App() {
  const [chart, setChart] = useState<ChartResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(request: ChartRequest) {
    setChart(null);
    setError(null);
    setIsLoading(true);

    try {
      setChart(await getChart(request));
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Không thể lập bản đồ sao. Vui lòng thử lại.",
      );
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <main className="min-h-screen">
      <div className="mx-auto flex w-full max-w-[1520px] flex-col px-4 py-4 sm:px-6 lg:px-8">
        <header className="mb-4 flex flex-col gap-3 border-b border-white/10 pb-4 md:flex-row md:items-center md:justify-between">
          <div className="flex items-center gap-3">
            <span
              aria-hidden="true"
              className="inline-flex h-9 w-9 shrink-0 items-center justify-center rounded-lg border border-amber-300/25 bg-amber-300/10 text-lg text-amber-200 shadow-sm shadow-amber-950/30"
            >
              ✦
            </span>
            <div className="flex flex-col gap-1 md:flex-row md:items-baseline md:gap-6">
              <h1 className="text-2xl font-bold text-amber-200">
                Bản Đồ Sao
              </h1>
              <p className="max-w-2xl text-sm leading-6 text-slate-300">
                Khám phá cấu trúc tính cách, tiềm năng và hành trình cuộc đời
                của bạn.
              </p>
            </div>
          </div>
        </header>

        {error ? (
          <div
            className="mb-4 rounded-lg border border-rose-400/40 bg-rose-950/35 px-4 py-3 text-sm leading-6 text-rose-100 shadow-sm shadow-rose-950/20"
            role="alert"
          >
            {error}
          </div>
        ) : null}

        <section className="grid gap-4 lg:grid-cols-[minmax(340px,390px)_minmax(0,1fr)] lg:items-start xl:grid-cols-[minmax(360px,400px)_minmax(0,1fr)]">
          <aside className="rounded-lg border border-slate-700/70 bg-slate-900/70 p-4 shadow-xl shadow-slate-950/20 backdrop-blur lg:sticky lg:top-4 lg:self-start">
            <div className="mb-4">
              <p className="text-xs font-semibold uppercase tracking-[0.2em] text-amber-300">
                Thông tin sinh
              </p>
              <h2 className="mt-2 text-lg font-semibold text-slate-50">
                Nhập dữ liệu lá số
              </h2>
              <p className="mt-2 text-sm leading-6 text-slate-400">
                Chọn đúng địa điểm trong danh sách gợi ý để xác định tọa độ và
                múi giờ.
              </p>
            </div>
            <BirthForm isSubmitting={isLoading} onSubmit={handleSubmit} />
          </aside>

          <section className="min-w-0 rounded-lg border border-slate-700/70 bg-slate-900/65 p-4 shadow-xl shadow-slate-950/20 backdrop-blur sm:p-5">
            <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
              <div>
                <p className="text-xs font-semibold uppercase tracking-[0.2em] text-amber-300">
                  Lá số
                </p>
                <h2 className="mt-2 text-lg font-semibold text-slate-50">
                  Vòng tròn chiêm tinh
                </h2>
              </div>
              <p
                aria-live="polite"
                className="inline-flex max-w-full items-center gap-2 rounded-lg border border-slate-700/80 bg-slate-950/35 px-3 py-2 text-xs leading-5 text-slate-300"
              >
                <span
                  aria-hidden="true"
                  className={`h-2 w-2 rounded-full ${
                    isLoading
                      ? "bg-amber-300"
                      : chart
                        ? "bg-emerald-300"
                        : "bg-slate-500"
                  }`}
                />
                {isLoading
                  ? "Đang tính toán vị trí các hành tinh..."
                  : chart
                    ? `Đã lập lá số cho ${chart.input.name}.`
                    : "Sẵn sàng lập lá số sau khi nhập đủ thông tin."}
              </p>
            </div>

            {chart ? (
              <ChartWheel chart={chart} />
            ) : (
              <div className="flex min-h-[320px] items-center justify-center rounded-lg border border-dashed border-slate-700/80 bg-slate-950/30 px-6 py-12 text-center lg:min-h-[520px]">
                <p className="max-w-md text-sm leading-7 text-slate-400">
                  Vòng tròn bản đồ sao sẽ hiển thị tại đây. Biểu mẫu bên trái
                  vẫn nằm gọn trên màn hình để bạn có thể nhập và sửa dữ liệu.
                </p>
              </div>
            )}
          </section>
        </section>

        {chart ? (
          <section
            aria-labelledby="results-heading"
            className="mt-4 space-y-4"
          >
            <div className="flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
              <div>
                <p className="text-xs font-semibold uppercase tracking-[0.2em] text-amber-300">
                  Dữ liệu chiêm tinh
                </p>
                <h2
                  className="mt-2 text-xl font-semibold text-slate-50"
                  id="results-heading"
                >
                  Vị trí và góc hợp
                </h2>
              </div>
              <p className="max-w-2xl text-sm leading-6 text-slate-400">
                Các vị trí hành tinh, cung, nhà và góc hợp chính được tách ra
                để dễ đọc sau khi lá số được lập.
              </p>
            </div>
            <PositionsTable chart={chart} />
          </section>
        ) : null}

        <section className="mt-4 pb-8">
          <Interpretation chart={chart} />
        </section>
      </div>
    </main>
  );
}

export default App;
