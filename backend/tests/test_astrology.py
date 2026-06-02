import pytest

from app import astrology
from app.schemas import ChartRequest


PLANET_NAMES = [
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

PLANET_METADATA = {
    "Sun": ("Mặt Trời", "☉"),
    "Moon": ("Mặt Trăng", "☽"),
    "Mercury": ("Sao Thủy", "☿"),
    "Venus": ("Sao Kim", "♀"),
    "Mars": ("Sao Hỏa", "♂"),
    "Jupiter": ("Sao Mộc", "♃"),
    "Saturn": ("Sao Thổ", "♄"),
    "Uranus": ("Sao Thiên Vương", "♅"),
    "Neptune": ("Sao Hải Vương", "♆"),
    "Pluto": ("Sao Diêm Vương", "♇"),
}

REFERENCE_LONGITUDES = {
    "Sun": 54.2153210,
    "Moon": 294.8493949,
    "Mercury": 38.0363422,
    "Venus": 12.6044753,
    "Mars": 348.1945886,
    "Jupiter": 99.5062404,
    "Saturn": 295.2525853,
    "Uranus": 279.1885123,
    "Neptune": 284.3556590,
    "Pluto": 226.1726417,
}

REFERENCE_CUSPS = [
    181.9132915,
    212.4969486,
    242.5878406,
    271.7441745,
    301.0047958,
    331.2927432,
    1.9132915,
    32.4969486,
    62.5878406,
    91.7441745,
    121.0047958,
    151.2927432,
]

EXPECTED_ASPECTS = [
    ("Sun", "Moon", "Trine"),
    ("Sun", "Mars", "Sextile"),
    ("Sun", "Saturn", "Trine"),
    ("Moon", "Mars", "Sextile"),
    ("Moon", "Saturn", "Conjunction"),
    ("Mercury", "Jupiter", "Sextile"),
    ("Mercury", "Uranus", "Trine"),
    ("Mercury", "Neptune", "Trine"),
    ("Venus", "Jupiter", "Square"),
    ("Venus", "Uranus", "Square"),
    ("Venus", "Neptune", "Square"),
    ("Mars", "Saturn", "Sextile"),
    ("Mars", "Neptune", "Sextile"),
    ("Mars", "Pluto", "Trine"),
    ("Jupiter", "Uranus", "Opposition"),
    ("Jupiter", "Neptune", "Opposition"),
    ("Jupiter", "Pluto", "Trine"),
    ("Uranus", "Neptune", "Conjunction"),
    ("Uranus", "Pluto", "Sextile"),
    ("Neptune", "Pluto", "Sextile"),
]


@pytest.fixture
def sample_request() -> ChartRequest:
    return ChartRequest(
        name="Nguyễn Văn A",
        date="1990-05-15",
        time="14:30",
        lat=10.823,
        lng=106.6296,
        tz="Asia/Ho_Chi_Minh",
    )


@pytest.fixture
def sample_chart(sample_request: ChartRequest):
    return astrology.compute_chart(sample_request)


def test_compute_chart_converts_local_time_to_utc(sample_chart) -> None:
    assert sample_chart.input.datetime_utc == "1990-05-15T07:30:00Z"
    assert sample_chart.input.tz == "Asia/Ho_Chi_Minh"


def test_compute_chart_uses_historical_dst_conversion() -> None:
    chart = astrology.compute_chart(
        ChartRequest(
            name="DST check",
            date="1990-07-01",
            time="12:00",
            lat=10.823,
            lng=106.6296,
            tz="America/New_York",
        )
    )

    assert chart.input.datetime_utc == "1990-07-01T16:00:00Z"


def test_compute_chart_resolves_missing_timezone(sample_request: ChartRequest) -> None:
    chart = astrology.compute_chart(sample_request.model_copy(update={"tz": None}))

    assert chart.input.tz == "Asia/Ho_Chi_Minh"
    assert chart.input.datetime_utc == "1990-05-15T07:30:00Z"


def test_compute_chart_returns_real_planets_in_contract_order(sample_chart) -> None:
    assert [planet.name for planet in sample_chart.planets] == PLANET_NAMES

    for planet in sample_chart.planets:
        assert (planet.name_vi, planet.symbol) == PLANET_METADATA[planet.name]
        assert planet.lon == pytest.approx(
            REFERENCE_LONGITUDES[planet.name], abs=0.0001
        )
        assert planet.deg_in_sign == pytest.approx(planet.lon % 30)


def test_compute_chart_returns_reference_sun_moon_and_angles(sample_chart) -> None:
    planets = {planet.name: planet for planet in sample_chart.planets}

    assert planets["Sun"].lon == pytest.approx(54.2153210, abs=0.0001)
    assert planets["Moon"].lon == pytest.approx(294.8493949, abs=0.0001)
    assert sample_chart.angles.ascendant.lon == pytest.approx(181.9132915, abs=0.0001)
    assert sample_chart.angles.mc.lon == pytest.approx(91.7441745, abs=0.0001)


def test_compute_chart_returns_placidus_cusps_with_house_one_at_index_zero(
    sample_chart,
) -> None:
    assert [house.house for house in sample_chart.houses] == list(range(1, 13))
    assert [house.cusp_lon for house in sample_chart.houses] == pytest.approx(
        REFERENCE_CUSPS, abs=0.0001
    )
    assert sample_chart.houses[0].cusp_lon == pytest.approx(
        sample_chart.angles.ascendant.lon
    )
    assert sample_chart.houses[9].cusp_lon == pytest.approx(sample_chart.angles.mc.lon)


def test_house_for_longitude_handles_wraparound_and_cusp_boundaries() -> None:
    cusps = [350.0, 20.0, 50.0, 80.0, 110.0, 140.0, 170.0, 200.0, 230.0, 260.0, 290.0, 320.0]

    assert astrology._house_for_longitude(355.0, cusps) == 1
    assert astrology._house_for_longitude(5.0, cusps) == 1
    assert astrology._house_for_longitude(20.0, cusps) == 2
    assert astrology._house_for_longitude(349.999, cusps) == 12


def test_compute_chart_assigns_planets_across_zero_degree_house_wrap(sample_chart) -> None:
    houses = {planet.name: planet.house for planet in sample_chart.planets}

    assert houses["Mars"] == 6
    assert houses["Venus"] == 7


def test_compute_chart_marks_retrograde_from_longitudinal_speed(sample_chart) -> None:
    retrograde = {
        planet.name for planet in sample_chart.planets if planet.retrograde
    }

    assert retrograde == {"Mercury", "Saturn", "Uranus", "Neptune", "Pluto"}


def test_match_aspect_accepts_exact_eight_degree_orb_only() -> None:
    assert astrology._match_aspect(52.0) == ("Sextile", "Lục hợp", 60.0, 8.0)
    assert astrology._match_aspect(51.999) is None
    assert astrology._match_aspect(188.0) == ("Opposition", "Đối đỉnh", 180.0, 8.0)
    assert astrology._match_aspect(188.001) is None


def test_compute_chart_returns_aspects_for_each_matching_planet_pair(sample_chart) -> None:
    assert [
        (aspect.p1, aspect.p2, aspect.type) for aspect in sample_chart.aspects
    ] == EXPECTED_ASPECTS
    assert all(0 <= aspect.orb <= 8 for aspect in sample_chart.aspects)


def test_compute_chart_builds_astrochart_data(sample_chart) -> None:
    assert sample_chart.chart_data.planets.model_dump() == {
        planet.name: [planet.lon] for planet in sample_chart.planets
    }
    assert sample_chart.chart_data.cusps == [
        house.cusp_lon for house in sample_chart.houses
    ]
