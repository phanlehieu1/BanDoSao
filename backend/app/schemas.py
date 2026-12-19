import re
from datetime import date
from typing import Annotated, Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import BaseModel, ConfigDict, Field, field_validator


PlanetName = Literal[
    "Sun",
    "Moon",
    "Mercury",
    "Venus",
    "Mars",
    "Jupiter",
    "Saturn",
    "Uranus",
    "Neptune",
    "Pluto",
]
SignName = Literal[
    "Aries",
    "Taurus",
    "Gemini",
    "Cancer",
    "Leo",
    "Virgo",
    "Libra",
    "Scorpio",
    "Sagittarius",
    "Capricorn",
    "Aquarius",
    "Pisces",
]
AspectType = Literal["Conjunction", "Sextile", "Square", "Trine", "Opposition"]
InterpretSectionKey = Literal[
    "overview",
    "love",
    "career",
    "inner",
    "drive",
    "guidance",
    "sun",
    "moon",
    "rising",
    "venus",
    "mars",
]
AskTopic = Literal[
    "love",
    "career",
    "family",
    "money",
    "personality",
    "timing",
    "other",
]
ChatRole = Literal["user", "assistant"]
GeoLatitude = Annotated[float, Field(ge=-90, le=90, allow_inf_nan=False)]
GeoLongitude = Annotated[float, Field(ge=-180, le=180, allow_inf_nan=False)]
ZodiacLongitude = Annotated[float, Field(ge=0, lt=360, allow_inf_nan=False)]
DATE_PATTERN = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
TIME_PATTERN = re.compile(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]")


class ApiModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ChartRequest(ApiModel):
    name: str
    date: str
    time: str
    lat: GeoLatitude
    lng: GeoLongitude
    tz: str | None = None

    @field_validator("date")
    @classmethod
    def validate_date(cls, value: str) -> str:
        if DATE_PATTERN.fullmatch(value) is None:
            raise ValueError("date must use YYYY-MM-DD format")
        try:
            date.fromisoformat(value)
        except ValueError as exc:
            raise ValueError("date must be a valid calendar date") from exc
        return value

    @field_validator("time")
    @classmethod
    def validate_time(cls, value: str) -> str:
        if TIME_PATTERN.fullmatch(value) is None:
            raise ValueError("time must use HH:MM 24-hour format")
        return value

    @field_validator("tz")
    @classmethod
    def validate_timezone(cls, value: str | None) -> str | None:
        if value is None:
            return value
        try:
            ZoneInfo(value)
        except (ValueError, ZoneInfoNotFoundError) as exc:
            raise ValueError("tz must be a loadable IANA timezone") from exc
        return value


class ChartInput(ApiModel):
    name: str
    datetime_utc: str
    lat: GeoLatitude
    lng: GeoLongitude
    tz: str


class PlanetPosition(ApiModel):
    name: PlanetName
    name_vi: str
    symbol: str
    lon: ZodiacLongitude
    sign: SignName
    sign_vi: str
    deg_in_sign: float = Field(ge=0, lt=30)
    house: int = Field(ge=1, le=12)
    retrograde: bool


class Angle(ApiModel):
    lon: ZodiacLongitude
    sign: SignName
    sign_vi: str
    deg_in_sign: float = Field(ge=0, lt=30)


class Angles(ApiModel):
    ascendant: Angle
    mc: Angle


class HouseCusp(ApiModel):
    house: int = Field(ge=1, le=12)
    cusp_lon: ZodiacLongitude
    sign: SignName
    sign_vi: str


class Aspect(ApiModel):
    p1: PlanetName
    p2: PlanetName
    type: AspectType
    type_vi: str
    angle: float
    orb: float


class ChartPlanets(ApiModel):
    Sun: list[ZodiacLongitude] = Field(min_length=1, max_length=1)
    Moon: list[ZodiacLongitude] = Field(min_length=1, max_length=1)
    Mercury: list[ZodiacLongitude] = Field(min_length=1, max_length=1)
    Venus: list[ZodiacLongitude] = Field(min_length=1, max_length=1)
    Mars: list[ZodiacLongitude] = Field(min_length=1, max_length=1)
    Jupiter: list[ZodiacLongitude] = Field(min_length=1, max_length=1)
    Saturn: list[ZodiacLongitude] = Field(min_length=1, max_length=1)
    Uranus: list[ZodiacLongitude] = Field(min_length=1, max_length=1)
    Neptune: list[ZodiacLongitude] = Field(min_length=1, max_length=1)
    Pluto: list[ZodiacLongitude] = Field(min_length=1, max_length=1)


class ChartData(ApiModel):
    planets: ChartPlanets
    cusps: list[ZodiacLongitude] = Field(min_length=12, max_length=12)


class ChartResponse(ApiModel):
    input: ChartInput
    planets: list[PlanetPosition] = Field(min_length=10, max_length=10)
    angles: Angles
    houses: list[HouseCusp] = Field(min_length=12, max_length=12)
    aspects: list[Aspect]
    chart_data: ChartData


class PlaceResult(ApiModel):
    display_name: str
    lat: GeoLatitude
    lng: GeoLongitude
    tz: str


class InterpretSection(ApiModel):
    key: InterpretSectionKey
    title: str
    text: str
    overview: str | None = None
    strengths: list[str] = Field(default_factory=list)
    challenges: list[str] = Field(default_factory=list)
    advice: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)


class InterpretResponse(ApiModel):
    sections: list[InterpretSection] = Field(min_length=5, max_length=8)
    summary: str


class ChatMessage(ApiModel):
    role: ChatRole
    content: str = Field(min_length=1, max_length=2000)


class AskInterpretRequest(ApiModel):
    chart: ChartResponse
    topic: AskTopic
    question: str = Field(min_length=1, max_length=1000)
    history: list[ChatMessage] = Field(default_factory=list, max_length=10)


class AskInterpretResponse(ApiModel):
    topic: AskTopic
    answer: str
    followups: list[str] = Field(default_factory=list, max_length=3)


class ErrorDetail(ApiModel):
    code: str
    message: str


class ErrorBody(ApiModel):
    error: ErrorDetail
