export type PlanetName =
  | "Sun"
  | "Moon"
  | "Mercury"
  | "Venus"
  | "Mars"
  | "Jupiter"
  | "Saturn"
  | "Uranus"
  | "Neptune"
  | "Pluto";

export type SignName =
  | "Aries"
  | "Taurus"
  | "Gemini"
  | "Cancer"
  | "Leo"
  | "Virgo"
  | "Libra"
  | "Scorpio"
  | "Sagittarius"
  | "Capricorn"
  | "Aquarius"
  | "Pisces";

export type AspectType =
  | "Conjunction"
  | "Sextile"
  | "Square"
  | "Trine"
  | "Opposition";

export type InterpretSectionKey =
  | "overview"
  | "love"
  | "career"
  | "inner"
  | "drive"
  | "guidance"
  | "sun"
  | "moon"
  | "rising"
  | "venus"
  | "mars";

export type AskTopic =
  | "love"
  | "career"
  | "family"
  | "money"
  | "personality"
  | "timing"
  | "other";

export interface ChartRequest {
  name: string;
  date: string;
  time: string;
  lat: number;
  lng: number;
  tz?: string;
}

export interface ChartInput {
  name: string;
  datetime_utc: string;
  lat: number;
  lng: number;
  tz: string;
}

export interface PlanetPosition {
  name: PlanetName;
  name_vi: string;
  symbol: string;
  lon: number;
  sign: SignName;
  sign_vi: string;
  deg_in_sign: number;
  house: number;
  retrograde: boolean;
}

export interface Angle {
  lon: number;
  sign: SignName;
  sign_vi: string;
  deg_in_sign: number;
}

export interface Angles {
  ascendant: Angle;
  mc: Angle;
}

export interface HouseCusp {
  house: number;
  cusp_lon: number;
  sign: SignName;
  sign_vi: string;
}

export interface Aspect {
  p1: PlanetName;
  p2: PlanetName;
  type: AspectType;
  type_vi: string;
  angle: number;
  orb: number;
}

export interface ChartPlanets {
  Sun: [number];
  Moon: [number];
  Mercury: [number];
  Venus: [number];
  Mars: [number];
  Jupiter: [number];
  Saturn: [number];
  Uranus: [number];
  Neptune: [number];
  Pluto: [number];
}

export interface ChartData {
  planets: ChartPlanets;
  cusps: [
    number,
    number,
    number,
    number,
    number,
    number,
    number,
    number,
    number,
    number,
    number,
    number,
  ];
}

export interface ChartResponse {
  input: ChartInput;
  planets: PlanetPosition[];
  angles: Angles;
  houses: HouseCusp[];
  aspects: Aspect[];
  chart_data: ChartData;
}

export interface PlaceResult {
  display_name: string;
  lat: number;
  lng: number;
  tz: string;
}

export interface InterpretSection {
  key: InterpretSectionKey;
  title: string;
  text: string;
  overview?: string | null;
  strengths?: string[];
  challenges?: string[];
  advice?: string[];
  keywords?: string[];
}

export interface InterpretResponse {
  sections: InterpretSection[];
  summary: string;
}

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

export interface AskInterpretRequest {
  chart: ChartResponse;
  topic: AskTopic;
  question: string;
  history: ChatMessage[];
}

export interface AskInterpretResponse {
  topic: AskTopic;
  answer: string;
  followups: string[];
}

export interface ErrorDetail {
  code: string;
  message: string;
}

export interface ErrorBody {
  error: ErrorDetail;
}
