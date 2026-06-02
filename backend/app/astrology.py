from datetime import datetime
from zoneinfo import ZoneInfo

import swisseph as swe

from .geocoding import resolve_timezone
from .schemas import (
    Angle,
    Angles,
    Aspect,
    ChartData,
    ChartInput,
    ChartPlanets,
    ChartRequest,
    ChartResponse,
    HouseCusp,
    PlanetPosition,
)

SIGNS = [
    ("Aries", "Bạch Dương"),
    ("Taurus", "Kim Ngưu"),
    ("Gemini", "Song Tử"),
    ("Cancer", "Cự Giải"),
    ("Leo", "Sư Tử"),
    ("Virgo", "Xử Nữ"),
    ("Libra", "Thiên Bình"),
    ("Scorpio", "Bọ Cạp"),
    ("Sagittarius", "Nhân Mã"),
    ("Capricorn", "Ma Kết"),
    ("Aquarius", "Bảo Bình"),
    ("Pisces", "Song Ngư"),
]

PLANETS = [
    ("Sun", "Mặt Trời", "☉", swe.SUN),
    ("Moon", "Mặt Trăng", "☽", swe.MOON),
    ("Mercury", "Sao Thủy", "☿", swe.MERCURY),
    ("Venus", "Sao Kim", "♀", swe.VENUS),
    ("Mars", "Sao Hỏa", "♂", swe.MARS),
    ("Jupiter", "Sao Mộc", "♃", swe.JUPITER),
    ("Saturn", "Sao Thổ", "♄", swe.SATURN),
    ("Uranus", "Sao Thiên Vương", "♅", swe.URANUS),
    ("Neptune", "Sao Hải Vương", "♆", swe.NEPTUNE),
    ("Pluto", "Sao Diêm Vương", "♇", swe.PLUTO),
]

ASPECTS = [
    ("Conjunction", "Trùng tụ", 0.0),
    ("Sextile", "Lục hợp", 60.0),
    ("Square", "Vuông góc", 90.0),
    ("Trine", "Tam hợp", 120.0),
    ("Opposition", "Đối đỉnh", 180.0),
]

ASPECT_ORB = 8.0
CALC_FLAGS = swe.FLG_MOSEPH | swe.FLG_SPEED


def _sign(lon: float) -> tuple[str, str]:
    return SIGNS[int(lon // 30)]


def _house_for_longitude(lon: float, cusps: list[float]) -> int:
    for index, cusp in enumerate(cusps):
        next_cusp = cusps[(index + 1) % len(cusps)]
        if (lon - cusp) % 360 < (next_cusp - cusp) % 360:
            return index + 1
    raise ValueError(f"Could not assign longitude {lon} to a house")


def _match_aspect(distance: float) -> tuple[str, str, float, float] | None:
    for aspect_type, type_vi, angle in ASPECTS:
        orb = abs(distance - angle)
        if orb <= ASPECT_ORB:
            return aspect_type, type_vi, angle, orb
    return None


def _angle(lon: float) -> Angle:
    sign, sign_vi = _sign(lon)
    return Angle(
        lon=lon,
        sign=sign,
        sign_vi=sign_vi,
        deg_in_sign=lon % 30,
    )


def compute_chart(req: ChartRequest) -> ChartResponse:
    tz_name = req.tz or resolve_timezone(req.lat, req.lng)
    year, month, day = (int(value) for value in req.date.split("-"))
    hour, minute = (int(value) for value in req.time.split(":"))
    local = datetime(year, month, day, hour, minute, tzinfo=ZoneInfo(tz_name))
    utc = local.astimezone(ZoneInfo("UTC"))
    hour_decimal = utc.hour + utc.minute / 60 + utc.second / 3600
    jd = swe.julday(utc.year, utc.month, utc.day, hour_decimal)

    cusp_values, ascmc = swe.houses(jd, req.lat, req.lng, b"P")
    cusps = list(cusp_values)

    planets = []
    for name, name_vi, symbol, planet_id in PLANETS:
        values, _ = swe.calc_ut(jd, planet_id, CALC_FLAGS)
        lon = values[0]
        sign, sign_vi = _sign(lon)
        planets.append(
            PlanetPosition(
                name=name,
                name_vi=name_vi,
                symbol=symbol,
                lon=lon,
                sign=sign,
                sign_vi=sign_vi,
                deg_in_sign=lon % 30,
                house=_house_for_longitude(lon, cusps),
                retrograde=values[3] < 0,
            )
        )

    houses = []
    for house, lon in enumerate(cusps, start=1):
        sign, sign_vi = _sign(lon)
        houses.append(
            HouseCusp(
                house=house,
                cusp_lon=lon,
                sign=sign,
                sign_vi=sign_vi,
            )
        )

    aspects = []
    for index, planet_1 in enumerate(planets):
        for planet_2 in planets[index + 1 :]:
            distance = abs(planet_1.lon - planet_2.lon)
            distance = min(distance, 360 - distance)
            match = _match_aspect(distance)
            if match is None:
                continue
            aspect_type, type_vi, angle, orb = match
            aspects.append(
                Aspect(
                    p1=planet_1.name,
                    p2=planet_2.name,
                    type=aspect_type,
                    type_vi=type_vi,
                    angle=angle,
                    orb=orb,
                )
            )

    chart_planets = ChartPlanets(
        **{planet.name: [planet.lon] for planet in planets}
    )

    return ChartResponse(
        input=ChartInput(
            name=req.name,
            datetime_utc=utc.isoformat(timespec="seconds").replace("+00:00", "Z"),
            lat=req.lat,
            lng=req.lng,
            tz=tz_name,
        ),
        planets=planets,
        angles=Angles(
            ascendant=_angle(ascmc[0]),
            mc=_angle(ascmc[1]),
        ),
        houses=houses,
        aspects=aspects,
        chart_data=ChartData(planets=chart_planets, cusps=cusps),
    )
