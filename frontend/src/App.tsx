import { useState } from "react";

import { getChart } from "./api";
import BirthForm from "./components/BirthForm";
import ChartWheel from "./components/ChartWheel";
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
    <main className="mx-auto min-h-screen max-w-6xl px-6 py-12">
      <header className="mb-10">
        <p className="mb-3 text-sm font-semibold uppercase tracking-[0.3em] text-amber-300">
          Chiêm tinh cá nhân
        </p>
        <h1 className="text-4xl font-bold text-white">Bản Đồ Sao</h1>
        <p className="mt-4 max-w-2xl text-slate-300">
          Nhập thông tin sinh để lập lá số và khám phá những nét nổi bật trong
          bản đồ sao của bạn.
        </p>
      </header>

      <section className="grid gap-6 lg:grid-cols-[minmax(0,0.9fr)_minmax(0,1.1fr)]">
        <article className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6 shadow-xl shadow-slate-950/20">
          <h2 className="text-xl font-semibold text-amber-200">
            Thông tin sinh
          </h2>
          <p className="mb-6 mt-2 text-sm leading-6 text-slate-400">
            Chọn đúng địa điểm trong danh sách gợi ý để xác định tọa độ và múi
            giờ.
          </p>
          <BirthForm isSubmitting={isLoading} onSubmit={handleSubmit} />
        </article>

        <div className="space-y-6">
          {error ? (
            <div
              className="rounded-2xl border border-rose-500/40 bg-rose-950/30 px-5 py-4 text-sm text-rose-200"
              role="alert"
            >
              {error}
            </div>
          ) : null}

          <article className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6">
            <h2 className="text-xl font-semibold text-amber-200">Lá số</h2>
            <p className="mt-3 text-sm leading-6 text-slate-400">
              {isLoading
                ? "Đang tính toán vị trí các hành tinh..."
                : chart
                  ? `Đã lập lá số cho ${chart.input.name}.`
                  : "Vòng tròn bản đồ sao sẽ hiển thị tại đây sau khi bạn hoàn tất biểu mẫu."}
            </p>
            {chart ? (
              <div className="mt-6 space-y-6">
                <ChartWheel chart={chart} />
                <PositionsTable chart={chart} />
              </div>
            ) : null}
          </article>

          <article className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6">
            <h2 className="text-xl font-semibold text-amber-200">Luận giải</h2>
            <p className="mt-3 text-sm leading-6 text-slate-400">
              Phần luận giải tiếng Việt sẽ được bổ sung ở Phase 2 sau khi lá số
              được tính thành công.
            </p>
          </article>
        </div>
      </section>
    </main>
  );
}

export default App;
