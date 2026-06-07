import { useEffect, useMemo, useRef, useState } from "react";
import type { FormEvent } from "react";

import { askInterpretation, interpret } from "../api";
import type {
  AskInterpretResponse,
  AskTopic,
  ChartResponse,
  ChatMessage,
  InterpretResponse,
  InterpretSection,
  InterpretSectionKey,
} from "../types";

interface InterpretationProps {
  chart: ChartResponse | null;
}

interface DetailListProps {
  title: string;
  items?: string[];
}

interface SectionReaderProps {
  activeSection: InterpretSection | undefined;
  activeSectionKey: InterpretSectionKey | null;
  orderedSections: InterpretSection[];
  setActiveSection: (key: InterpretSectionKey) => void;
}

interface AskPanelProps {
  askError: string | null;
  followups: string[];
  isAsking: boolean;
  messages: ChatMessage[];
  onClear: () => void;
  onQuestionChange: (question: string) => void;
  onSubmit: (event: FormEvent<HTMLFormElement>) => void;
  onTopicChange: (topic: AskTopic) => void;
  question: string;
  topic: AskTopic;
}

const SECTION_ORDER: InterpretSectionKey[] = [
  "overview",
  "love",
  "career",
  "inner",
  "drive",
  "guidance",
];

const LEGACY_SECTION_ORDER: InterpretSectionKey[] = [
  "sun",
  "moon",
  "rising",
  "venus",
  "mars",
];

const SECTION_LABELS: Record<InterpretSectionKey, string> = {
  overview: "Tổng quan",
  love: "Tình duyên",
  career: "Sự nghiệp",
  inner: "Nội tâm",
  drive: "Hành động",
  guidance: "Gợi ý",
  sun: "Mặt Trời",
  moon: "Mặt Trăng",
  rising: "Cung mọc",
  venus: "Kim Tinh",
  mars: "Hỏa Tinh",
};

const SECTION_ICONS: Record<InterpretSectionKey, string> = {
  overview: "◎",
  love: "♀",
  career: "MC",
  inner: "☽",
  drive: "♂",
  guidance: "✦",
  sun: "☉",
  moon: "☽",
  rising: "Asc",
  venus: "♀",
  mars: "♂",
};

const TOPIC_OPTIONS: Array<{ label: string; value: AskTopic }> = [
  { label: "Tình duyên", value: "love" },
  { label: "Sự nghiệp", value: "career" },
  { label: "Gia đình", value: "family" },
  { label: "Tiền bạc", value: "money" },
  { label: "Tính cách", value: "personality" },
  { label: "Thời điểm", value: "timing" },
  { label: "Khác", value: "other" },
];

function sectionHasContent(section: InterpretSection) {
  return Boolean(
    section.text.trim() ||
      section.overview?.trim() ||
      section.strengths?.length ||
      section.challenges?.length ||
      section.advice?.length ||
      section.keywords?.length,
  );
}

function isUnavailableResponse(result: InterpretResponse | null) {
  if (!result) {
    return false;
  }

  const normalizedSummary = result.summary.toLocaleLowerCase("vi-VN");
  const hasRenderableContent = result.sections.some(sectionHasContent);

  return (
    !hasRenderableContent ||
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
  const usedKeys = new Set<InterpretSectionKey>();
  const ordered: InterpretSection[] = [];

  [...SECTION_ORDER, ...LEGACY_SECTION_ORDER].forEach((key) => {
    const section = indexedSections.get(key);
    if (section && sectionHasContent(section)) {
      ordered.push(section);
      usedKeys.add(key);
    }
  });

  sections.forEach((section) => {
    if (!usedKeys.has(section.key) && sectionHasContent(section)) {
      ordered.push(section);
    }
  });

  return ordered;
}

function DetailList({ title, items }: DetailListProps) {
  if (!items?.length) {
    return null;
  }

  return (
    <section className="rounded-lg border border-slate-800 bg-slate-950/35 p-4">
      <h4 className="text-xs font-semibold uppercase tracking-[0.16em] text-amber-200">
        {title}
      </h4>
      <ul className="mt-3 space-y-2 text-sm leading-6 text-slate-300">
        {items.map((item) => (
          <li className="flex gap-2" key={item}>
            <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-amber-300/80" />
            <span>{item}</span>
          </li>
        ))}
      </ul>
    </section>
  );
}

function KeywordList({ items }: { items?: string[] }) {
  if (!items?.length) {
    return null;
  }

  return (
    <div className="flex flex-wrap gap-2">
      {items.map((item) => (
        <span
          className="rounded-lg border border-amber-300/25 bg-amber-300/10 px-2.5 py-1 text-xs font-semibold text-amber-100"
          key={item}
        >
          {item}
        </span>
      ))}
    </div>
  );
}

function SectionReader({
  activeSection,
  activeSectionKey,
  orderedSections,
  setActiveSection,
}: SectionReaderProps) {
  if (!orderedSections.length) {
    return null;
  }

  return (
    <section className="rounded-lg border border-slate-800 bg-slate-950/25 p-3 sm:p-4">
      <div
        aria-label="Chọn phần luận giải"
        className="flex flex-wrap gap-2"
        role="tablist"
      >
        {orderedSections.map((section) => {
          const isActive = section.key === activeSectionKey;

          return (
            <button
              aria-selected={isActive}
              className={`inline-flex min-h-10 items-center gap-2 rounded-lg border px-3 py-2 text-sm font-semibold transition focus:outline-none focus:ring-2 focus:ring-amber-200 focus:ring-offset-2 focus:ring-offset-slate-950 ${
                isActive
                  ? "border-amber-300/60 bg-amber-300 text-slate-950"
                  : "border-slate-700 bg-slate-900/80 text-slate-300 hover:border-amber-300/40 hover:text-amber-100"
              }`}
              key={section.key}
              onClick={() => setActiveSection(section.key)}
              role="tab"
              type="button"
            >
              <span aria-hidden="true" className="text-xs">
                {SECTION_ICONS[section.key]}
              </span>
              {SECTION_LABELS[section.key] ?? section.title}
            </button>
          );
        })}
      </div>

      {activeSection ? (
        <div className="mt-4 space-y-4" role="tabpanel">
          <div>
            <div className="flex items-center gap-3">
              <span className="inline-flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-amber-300/15 text-sm font-semibold text-amber-200">
                {SECTION_ICONS[activeSection.key]}
              </span>
              <div>
                <p className="text-xs font-semibold uppercase tracking-[0.18em] text-slate-500">
                  {SECTION_LABELS[activeSection.key] ?? "Luận giải"}
                </p>
                <h3 className="mt-1 text-lg font-semibold text-slate-50">
                  {activeSection.title}
                </h3>
              </div>
            </div>
            <p className="mt-4 text-sm leading-7 text-slate-300">
              {activeSection.overview || activeSection.text}
            </p>
          </div>

          <KeywordList items={activeSection.keywords} />

          <div className="grid gap-3 lg:grid-cols-3">
            <DetailList title="Điểm mạnh" items={activeSection.strengths} />
            <DetailList title="Thử thách" items={activeSection.challenges} />
            <DetailList title="Lời khuyên" items={activeSection.advice} />
          </div>
        </div>
      ) : null}
    </section>
  );
}

function AskPanel({
  askError,
  followups,
  isAsking,
  messages,
  onClear,
  onQuestionChange,
  onSubmit,
  onTopicChange,
  question,
  topic,
}: AskPanelProps) {
  return (
    <section className="rounded-lg border border-slate-800 bg-slate-950/25 p-4 sm:p-5">
      <div className="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.2em] text-amber-300">
            Hỏi sâu
          </p>
          <h3 className="mt-2 text-lg font-semibold text-slate-50">
            Đặt câu hỏi theo lá số hiện tại
          </h3>
        </div>
        <button
          className="inline-flex min-h-10 items-center justify-center rounded-lg border border-slate-700 px-3 py-2 text-sm font-semibold text-slate-300 transition hover:border-amber-300/40 hover:text-amber-100 disabled:cursor-not-allowed disabled:text-slate-600"
          disabled={!messages.length || isAsking}
          onClick={onClear}
          type="button"
        >
          Xóa hội thoại
        </button>
      </div>

      <form className="mt-4 space-y-4" onSubmit={onSubmit}>
        <div>
          <label
            className="text-xs font-semibold uppercase tracking-[0.16em] text-slate-500"
            htmlFor="ask-topic"
          >
            Chủ đề
          </label>
          <select
            className="mt-2 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2.5 text-sm text-slate-100 outline-none transition focus:border-amber-300 focus:ring-2 focus:ring-amber-200/30"
            disabled={isAsking}
            id="ask-topic"
            onChange={(event) => onTopicChange(event.target.value as AskTopic)}
            value={topic}
          >
            {TOPIC_OPTIONS.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label
            className="text-xs font-semibold uppercase tracking-[0.16em] text-slate-500"
            htmlFor="ask-question"
          >
            Câu hỏi
          </label>
          <textarea
            className="mt-2 min-h-28 w-full resize-y rounded-lg border border-slate-700 bg-slate-950 px-3 py-3 text-sm leading-6 text-slate-100 outline-none transition placeholder:text-slate-600 focus:border-amber-300 focus:ring-2 focus:ring-amber-200/30 disabled:cursor-not-allowed disabled:text-slate-500"
            disabled={isAsking}
            id="ask-question"
            onChange={(event) => onQuestionChange(event.target.value)}
            placeholder="Ví dụ: Chuyện tình cảm của mình nên chú ý điều gì trong giai đoạn này?"
            value={question}
          />
        </div>

        {askError ? (
          <div
            className="rounded-lg border border-rose-500/40 bg-rose-950/30 px-4 py-3 text-sm leading-6 text-rose-100"
            role="alert"
          >
            {askError}
          </div>
        ) : null}

        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <button
            className="inline-flex min-h-11 w-full items-center justify-center rounded-lg border border-amber-200/30 bg-amber-300 px-4 py-2.5 text-sm font-bold text-slate-950 shadow-lg shadow-amber-950/20 transition hover:bg-amber-200 focus:outline-none focus:ring-2 focus:ring-amber-200 focus:ring-offset-2 focus:ring-offset-slate-950 disabled:cursor-not-allowed disabled:border-slate-700 disabled:bg-slate-800 disabled:text-slate-500 disabled:shadow-none sm:w-auto"
            disabled={isAsking || !question.trim()}
            type="submit"
          >
            {isAsking ? (
              <>
                <span
                  aria-hidden="true"
                  className="mr-2 h-4 w-4 animate-spin rounded-full border-2 border-slate-950/30 border-t-slate-950"
                />
                Đang hỏi...
              </>
            ) : (
              "Gửi câu hỏi"
            )}
          </button>
        </div>
      </form>

      {followups.length ? (
        <div className="mt-5">
          <p className="text-xs font-semibold uppercase tracking-[0.16em] text-slate-500">
            Gợi ý hỏi tiếp
          </p>
          <div className="mt-3 flex flex-wrap gap-2">
            {followups.map((followup) => (
              <button
                className="rounded-lg border border-amber-300/25 bg-amber-300/10 px-3 py-2 text-left text-sm text-amber-100 transition hover:border-amber-300/50 hover:bg-amber-300/15 disabled:cursor-not-allowed disabled:text-slate-500"
                disabled={isAsking}
                key={followup}
                onClick={() => onQuestionChange(followup)}
                type="button"
              >
                {followup}
              </button>
            ))}
          </div>
        </div>
      ) : null}

      {messages.length ? (
        <div className="mt-5 space-y-3" aria-live="polite">
          {messages.map((message, index) => (
            <div
              className={`rounded-lg border px-4 py-3 text-sm leading-6 ${
                message.role === "user"
                  ? "border-amber-300/25 bg-amber-300/10 text-amber-50"
                  : "border-slate-800 bg-slate-950/40 text-slate-300"
              }`}
              key={`${message.role}-${index}-${message.content.slice(0, 16)}`}
            >
              <p className="mb-1 text-xs font-semibold uppercase tracking-[0.16em] text-slate-500">
                {message.role === "user" ? "Bạn" : "AI"}
              </p>
              {message.content}
            </div>
          ))}
        </div>
      ) : null}
    </section>
  );
}

export default function Interpretation({ chart }: InterpretationProps) {
  const [result, setResult] = useState<InterpretResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [activeSectionKey, setActiveSectionKey] =
    useState<InterpretSectionKey | null>(null);
  const [topic, setTopic] = useState<AskTopic>("love");
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [askError, setAskError] = useState<string | null>(null);
  const [isAsking, setIsAsking] = useState(false);
  const [followups, setFollowups] = useState<string[]>([]);
  const requestIdRef = useRef(0);
  const askRequestIdRef = useRef(0);

  useEffect(() => {
    requestIdRef.current += 1;
    askRequestIdRef.current += 1;
    setResult(null);
    setError(null);
    setIsLoading(false);
    setActiveSectionKey(null);
    setQuestion("");
    setMessages([]);
    setAskError(null);
    setIsAsking(false);
    setFollowups([]);
  }, [chart]);

  const orderedSections = useMemo(
    () => orderSections(result?.sections ?? []),
    [result],
  );
  const sectionKeysSignature = orderedSections
    .map((section) => section.key)
    .join("|");

  useEffect(() => {
    if (!orderedSections.length) {
      setActiveSectionKey(null);
      return;
    }

    if (
      !activeSectionKey ||
      !orderedSections.some((section) => section.key === activeSectionKey)
    ) {
      setActiveSectionKey(orderedSections[0].key);
    }
  }, [activeSectionKey, orderedSections, sectionKeysSignature]);

  const activeSection = orderedSections.find(
    (section) => section.key === activeSectionKey,
  );
  const isUnavailable = isUnavailableResponse(result);
  const canInterpret = Boolean(chart) && !isLoading;
  const canAsk = Boolean(chart && result && !isUnavailable);

  async function handleInterpret() {
    if (!chart) {
      return;
    }

    const requestId = requestIdRef.current + 1;
    requestIdRef.current = requestId;
    askRequestIdRef.current += 1;
    setIsLoading(true);
    setError(null);
    setResult(null);
    setActiveSectionKey(null);
    setQuestion("");
    setMessages([]);
    setAskError(null);
    setIsAsking(false);
    setFollowups([]);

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

  async function handleAskSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const trimmedQuestion = question.trim();
    if (!chart || !trimmedQuestion) {
      return;
    }

    const userMessage: ChatMessage = {
      role: "user",
      content: trimmedQuestion,
    };
    const requestHistory = messages.slice(-8);
    const requestId = askRequestIdRef.current + 1;
    askRequestIdRef.current = requestId;

    setMessages((currentMessages) => [...currentMessages, userMessage]);
    setQuestion("");
    setAskError(null);
    setIsAsking(true);
    setFollowups([]);

    try {
      const response: AskInterpretResponse = await askInterpretation({
        chart,
        topic,
        question: trimmedQuestion,
        history: requestHistory,
      });

      if (askRequestIdRef.current === requestId) {
        setMessages((currentMessages) => [
          ...currentMessages,
          { role: "assistant", content: response.answer },
        ]);
        setFollowups(response.followups ?? []);
      }
    } catch (requestError) {
      if (askRequestIdRef.current === requestId) {
        setAskError(
          requestError instanceof Error
            ? requestError.message
            : "Chưa thể trả lời câu hỏi lúc này. Vui lòng thử lại.",
        );
      }
    } finally {
      if (askRequestIdRef.current === requestId) {
        setIsAsking(false);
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

          <SectionReader
            activeSection={activeSection}
            activeSectionKey={activeSectionKey}
            orderedSections={orderedSections}
            setActiveSection={setActiveSectionKey}
          />

          {canAsk ? (
            <AskPanel
              askError={askError}
              followups={followups}
              isAsking={isAsking}
              messages={messages}
              onClear={() => {
                askRequestIdRef.current += 1;
                setMessages([]);
                setAskError(null);
                setFollowups([]);
                setQuestion("");
                setIsAsking(false);
              }}
              onQuestionChange={setQuestion}
              onSubmit={handleAskSubmit}
              onTopicChange={setTopic}
              question={question}
              topic={topic}
            />
          ) : null}
        </div>
      ) : null}
    </article>
  );
}
