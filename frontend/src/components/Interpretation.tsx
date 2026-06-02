import { useEffect, useMemo, useRef, useState } from "react";

import { interpret } from "../api";
import type {
  ChartResponse,
  InterpretResponse,
  InterpretSection,
  InterpretSectionKey,
} from "../types";

interface InterpretationProps {
  chart: ChartResponse | null;
}

const SECTION_ORDER: InterpretSectionKey[] = [
  "sun",
  "moon",
  "rising",
  "venus",
  "mars",
];

const SECTION_ICONS: Record<InterpretSectionKey, string> = {
  sun: "☉",
  moon: "☽",
  rising: "Asc",
  venus: "♀",
  mars: "♂",
};

function isUnavailableResponse(result: InterpretResponse | null) {
  if (!result) {
    return false;
  }

  const normalizedSummary = result.summary.toLocaleLowerCase("vi-VN");
  const hasExpectedSections = SECTION_ORDER.every((key) =>
    result.sections.some((section) => section.key === key && section.text.trim()),
  );

  return (
    !hasExpectedSections ||
    normalizedSummary.includes("ai_unavailable") ||
    normalizedSummary.includes("chưa luận giải") ||
    normalizedSummary.includes("chua luan giai") ||
    (normalizedSummary.includes("ai") &&
      (normalizedSummary.includes("không khả dụng") ||
        normalizedSummary.includes("tam thoi") ||
        normalizedSummary.includes("tạm thời") ||
        normalizedSummary.includes("chưa thể") ||
        normalizedSummary.includes("không thể")))
  );
}

function orderSections(sections: InterpretSection[]) {
  const indexedSections = new Map(
    sections.map((section) => [section.key, section] as const),
  );

  return SECTION_ORDER.flatMap((key) => {
    const section = indexedSections.get(key);
    return section ? [section] : [];
  });
}

export default function Interpretation({ chart }: InterpretationProps) {
  const [result, setResult] = useState<InterpretResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const requestIdRef = useRef(0);

  useEffect(() => {
    requestIdRef.current += 1;
    setResult(null);
    setError(null);
    setIsLoading(false);
  }, [chart]);

  const orderedSections = useMemo(
    () => orderSections(result?.sections ?? []),
    [result],
  );
  const isUnavailable = isUnavailableResponse(result);
  const canInterpret = Boolean(chart) && !isLoading;

  async function handleInterpret() {
    if (!chart) {
      return;
    }

    const requestId = requestIdRef.current + 1;
    requestIdRef.current = requestId;
    setIsLoading(true);
    setError(null);
    setResult(null);

    try {
      const nextResult = await interpret(chart);
      if (requestIdRef.current === requestId) {
        setResult(nextResult);
      }
    } catch (requestError) {
      if (requestIdRef.current === requestId) {
        setResult(null);
        setError(
          requestError instanceof Error
            ? requestError.message
            : "Chưa thể tạo luận giải lúc này. Vui lòng thử lại.",
        );
      }
    } finally {
      if (requestIdRef.current === requestId) {
        setIsLoading(false);
      }
    }
  }

  return (
    <article className="rounded-lg border border-slate-700/70 bg-slate-900/65 p-4 shadow-xl shadow-slate-950/20 backdrop-blur sm:p-5 lg:p-6">
      <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
        <div className="max-w-3xl">
          <p className="text-xs font-semibold uppercase tracking-[0.2em] text-amber-300">
            Luận giải & phân tích bởi AI
          </p>
          <h2 className="mt-2 text-xl font-semibold text-slate-50">
            Luận giải lá số
          </h2>
          <p className="mt-2 text-sm leading-6 text-slate-400">
            {chart
              ? "Bấm nút để tạo phần luận giải tiếng Việt dựa trên lá số hiện tại."
              : "Hãy lập lá số trước, rồi phần luận giải sẽ sẵn sàng để tạo."}
          </p>
        </div>

        <button
          className="inline-flex w-full items-center justify-center rounded-lg border border-amber-200/30 bg-amber-300 px-4 py-2.5 text-sm font-bold text-slate-950 shadow-lg shadow-amber-950/20 transition hover:bg-amber-200 focus:outline-none focus:ring-2 focus:ring-amber-200 focus:ring-offset-2 focus:ring-offset-slate-950 disabled:cursor-not-allowed disabled:border-slate-700 disabled:bg-slate-800 disabled:text-slate-500 disabled:shadow-none sm:w-auto"
          disabled={!canInterpret}
          onClick={handleInterpret}
          type="button"
        >
          {isLoading ? (
            <>
              <span
                aria-hidden="true"
                className="mr-2 h-4 w-4 animate-spin rounded-full border-2 border-slate-950/30 border-t-slate-950"
              />
              Đang luận giải...
            </>
          ) : result || error ? (
            "Thử luận giải lại"
          ) : (
            "Phân tích lá số"
          )}
        </button>
      </div>

      {error ? (
        <div
          className="mt-5 rounded-lg border border-rose-500/40 bg-rose-950/30 px-4 py-3 text-sm leading-6 text-rose-100"
          role="alert"
        >
          {error}
        </div>
      ) : null}

      {isUnavailable && result ? (
        <div className="mt-5 rounded-lg border border-amber-400/40 bg-amber-950/25 px-4 py-3 text-sm leading-6 text-amber-100">
          {result.summary ||
            "AI tạm thời chưa thể tạo luận giải. Bạn có thể thử lại sau ít phút."}
        </div>
      ) : null}

      {isLoading ? (
        <div className="mt-6 grid gap-4 md:grid-cols-2" aria-live="polite">
          {SECTION_ORDER.map((key) => (
            <div
              className="rounded-lg border border-slate-800 bg-slate-950/30 p-4"
              key={key}
            >
              <div className="mb-4 h-4 w-40 animate-pulse rounded bg-slate-700" />
              <div className="space-y-2">
                <div className="h-3 animate-pulse rounded bg-slate-800" />
                <div className="h-3 w-11/12 animate-pulse rounded bg-slate-800" />
                <div className="h-3 w-2/3 animate-pulse rounded bg-slate-800" />
              </div>
            </div>
          ))}
        </div>
      ) : null}

      {result && !isUnavailable ? (
        <div className="mt-6 space-y-4">
          <section className="rounded-lg border border-amber-300/30 bg-amber-300/10 p-4 sm:p-5">
            <h3 className="text-sm font-semibold uppercase tracking-[0.2em] text-amber-200">
              Tổng quan
            </h3>
            <p className="mt-3 max-w-5xl text-sm leading-7 text-slate-100">
              {result.summary}
            </p>
          </section>

          <div className="grid gap-4 lg:grid-cols-2">
            {orderedSections.map((section) => (
              <section
                className="rounded-lg border border-slate-800 bg-slate-950/30 p-4"
                key={section.key}
              >
                <div className="flex items-start gap-3">
                  <span className="mt-1 inline-flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-amber-300/15 text-sm font-semibold text-amber-200">
                    {SECTION_ICONS[section.key]}
                  </span>
                  <div>
                    <h3 className="font-semibold text-slate-100">
                      {section.title}
                    </h3>
                    <p className="mt-2 text-sm leading-7 text-slate-300">
                      {section.text}
                    </p>
                  </div>
                </div>
              </section>
            ))}
          </div>
        </div>
      ) : null}
    </article>
  );
}
