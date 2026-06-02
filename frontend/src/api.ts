import type {
  ChartRequest,
  ChartResponse,
  ErrorBody,
  InterpretResponse,
  PlaceResult,
} from "./types";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(path, {
    headers: {
      "Content-Type": "application/json",
      ...init?.headers,
    },
    ...init,
  });
  const body = (await response.json()) as T | ErrorBody;

  if (!response.ok) {
    const error = body as ErrorBody;
    throw new Error(error.error?.message ?? "Không thể kết nối đến máy chủ.");
  }

  return body as T;
}

export function geocode(q: string): Promise<PlaceResult[]> {
  return request(`/api/geocode?q=${encodeURIComponent(q)}`);
}

export function getChart(input: ChartRequest): Promise<ChartResponse> {
  return request("/api/chart", {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export function interpret(chart: ChartResponse): Promise<InterpretResponse> {
  return request("/api/interpret", {
    method: "POST",
    body: JSON.stringify(chart),
  });
}
