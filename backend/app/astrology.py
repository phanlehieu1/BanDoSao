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

PLANET_SAMPLES = [
    ("Sun", "Mặt Trời", "☉", 54.31, 10, False),
    ("Moon", "Mặt Trăng", "☽", 180.5, 1, False),
    ("Mercury", "Sao Thủy", "☿", 40.0, 9, False),
    ("Venus", "Sao Kim", "♀", 30.2, 9, False),
    ("Mars", "Sao Hỏa", "♂", 88.0, 10, False),
    ("Jupiter", "Sao Mộc", "♃", 95.0, 10, False),
    ("Saturn", "Sao Thổ", "♄", 285.0, 4, True),
    ("Uranus", "Sao Thiên Vương", "♅", 278.0, 4, True),
    ("Neptune", "Sao Hải Vương", "♆", 283.0, 4, True),
    ("Pluto", "Sao Diêm Vương", "♇", 225.0, 2, True),
]

CUSP_SAMPLES = [
    156.2,
    185.0,
    215.0,
    246.0,
    277.0,
    308.0,
    336.2,
    5.0,
    35.0,
    66.0,
    97.0,
    128.0,
]


def _sign(lon: float) -> tuple[str, str]:
    return SIGNS[int(lon // 30)]


def compute_chart(req: ChartRequest) -> ChartResponse:
    planets = [
        PlanetPosition(
            name=name,
            name_vi=name_vi,
            symbol=symbol,
            lon=lon,
            sign=_sign(lon)[0],
            sign_vi=_sign(lon)[1],
            deg_in_sign=lon % 30,
            house=house,
            retrograde=retrograde,
        )
        for name, name_vi, symbol, lon, house, retrograde in PLANET_SAMPLES
    ]
    houses = [
        HouseCusp(
            house=index,
            cusp_lon=lon,
            sign=_sign(lon)[0],
            sign_vi=_sign(lon)[1],
        )
        for index, lon in enumerate(CUSP_SAMPLES, start=1)
    ]
    chart_planets = ChartPlanets(
        **{planet.name: [planet.lon] for planet in planets}
    )

    return ChartResponse(
        input=ChartInput(
            name=req.name,
            datetime_utc="1990-05-15T07:30:00Z",
            lat=req.lat,
            lng=req.lng,
            tz=req.tz or resolve_timezone(req.lat, req.lng),
        ),
        planets=planets,
        angles=Angles(
            ascendant=Angle(
                lon=156.2,
                sign="Virgo",
                sign_vi="Xử Nữ",
                deg_in_sign=6.2,
            ),
            mc=Angle(
                lon=70.1,
                sign="Gemini",
                sign_vi="Song Tử",
                deg_in_sign=10.1,
            ),
        ),
        houses=houses,
        aspects=[
            Aspect(
                p1="Sun",
                p2="Moon",
                type="Trine",
                type_vi="Tam hợp",
                angle=120,
                orb=6.19,
            ),
            Aspect(
                p1="Mars",
                p2="Jupiter",
                type="Conjunction",
                type_vi="Trùng tụ",
                angle=0,
                orb=7.0,
            ),
        ],
        chart_data=ChartData(planets=chart_planets, cusps=CUSP_SAMPLES),
    )
