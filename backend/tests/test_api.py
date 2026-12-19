from collections.abc import Callable

import pytest
from fastapi.testclient import TestClient

from app import main
from app.schemas import (
    AskInterpretResponse,
    ChartRequest,
    ChartResponse,
    InterpretResponse,
    PlaceResult,
)


client = TestClient(main.app, raise_server_exceptions=False)


def make_chart(req: ChartRequest | None = None) -> ChartResponse:
    request = req or ChartRequest(
        name="Test",
        date="1990-05-15",
        time="14:30",
        lat=10.823,
        lng=106.6296,
        tz="Asia/Ho_Chi_Minh",
    )
    cusps = [float(index * 30) for index in range(12)]
    planets = [
        ("Sun", "Mat Troi", "S", 54.31, "Taurus", "Kim Ngu", 10),
        ("Moon", "Mat Trang", "M", 180.5, "Libra", "Thien Binh", 2),
        ("Mercury", "Sao Thuy", "Me", 40.0, "Taurus", "Kim Ngu", 9),
        ("Venus", "Sao Kim", "V", 30.2, "Taurus", "Kim Ngu", 9),
        ("Mars", "Sao Hoa", "Ma", 88.0, "Gemini", "Song Tu", 11),
        ("Jupiter", "Sao Moc", "J", 95.0, "Cancer", "Cu Giai", 11),
        ("Saturn", "Sao Tho", "Sa", 285.0, "Capricorn", "Ma Ket", 5),
        ("Uranus", "Sao Thien Vuong", "U", 278.0, "Capricorn", "Ma Ket", 5),
        ("Neptune", "Sao Hai Vuong", "N", 283.0, "Capricorn", "Ma Ket", 5),
        ("Pluto", "Sao Diem Vuong", "P", 225.0, "Scorpio", "Bo Cap", 3),
    ]

    return ChartResponse.model_validate(
        {
            "input": {
                "name": request.name,
                "datetime_utc": "1990-05-15T07:30:00Z",
                "lat": request.lat,
                "lng": request.lng,
                "tz": request.tz or "Asia/Ho_Chi_Minh",
            },
            "planets": [
                {
                    "name": name,
                    "name_vi": name_vi,
                    "symbol": symbol,
                    "lon": lon,
                    "sign": sign,
                    "sign_vi": sign_vi,
                    "deg_in_sign": lon % 30,
                    "house": house,
                    "retrograde": False,
                }
                for name, name_vi, symbol, lon, sign, sign_vi, house in planets
            ],
            "angles": {
                "ascendant": {
                    "lon": 156.2,
                    "sign": "Virgo",
                    "sign_vi": "Xu Nu",
                    "deg_in_sign": 6.2,
                },
                "mc": {
                    "lon": 70.1,
                    "sign": "Gemini",
                    "sign_vi": "Song Tu",
                    "deg_in_sign": 10.1,
                },
            },
            "houses": [
                {
                    "house": index + 1,
                    "cusp_lon": cusp,
                    "sign": "Aries",
                    "sign_vi": "Bach Duong",
                }
                for index, cusp in enumerate(cusps)
            ],
            "aspects": [],
            "chart_data": {
                "planets": {name: [lon] for name, _, _, lon, _, _, _ in planets},
                "cusps": cusps,
            },
        }
    )


def make_interpretation() -> InterpretResponse:
    return InterpretResponse.model_validate(
        {
            "sections": [
                {"key": "overview", "title": "Overview", "text": "Overview text"},
                {"key": "love", "title": "Love", "text": "Love text"},
                {"key": "career", "title": "Career", "text": "Career text"},
                {"key": "inner", "title": "Inner", "text": "Inner text"},
                {"key": "drive", "title": "Drive", "text": "Drive text"},
                {"key": "guidance", "title": "Guidance", "text": "Guidance text"},
            ],
            "summary": "Summary",
        }
    )


def sample_chart_request(*, include_tz: bool = True) -> dict[str, object]:
    payload: dict[str, object] = {
        "name": "Test",
        "date": "1990-05-15",
        "time": "14:30",
        "lat": 10.823,
        "lng": 106.6296,
    }
    if include_tz:
        payload["tz"] = "Asia/Ho_Chi_Minh"
    return payload


def test_health_returns_ok() -> None:
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_geocode_calls_search_place(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_search(q: str) -> list[PlaceResult]:
        assert q == "Ho Chi Minh"
        return [
            PlaceResult(
                display_name="Ho Chi Minh City",
                lat=10.7758439,
                lng=106.7017555,
                tz="Asia/Ho_Chi_Minh",
            )
        ]

    monkeypatch.setattr(main, "search_place", fake_search)

    response = client.get("/api/geocode", params={"q": "Ho Chi Minh"})

    assert response.status_code == 200
    assert response.json() == [
        {
            "display_name": "Ho Chi Minh City",
            "lat": 10.7758439,
            "lng": 106.7017555,
            "tz": "Asia/Ho_Chi_Minh",
        }
    ]


def test_chart_resolves_missing_timezone_before_compute_chart(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[tuple[float, float]] = []

    def fake_resolve_timezone(lat: float, lng: float) -> str:
        calls.append((lat, lng))
        return "Asia/Ho_Chi_Minh"

    def fake_compute_chart(req: ChartRequest) -> ChartResponse:
        assert req.tz == "Asia/Ho_Chi_Minh"
        return make_chart(req)

    monkeypatch.setattr(main, "resolve_timezone", fake_resolve_timezone)
    monkeypatch.setattr(main, "compute_chart", fake_compute_chart)

    response = client.post("/api/chart", json=sample_chart_request(include_tz=False))

    assert response.status_code == 200
    assert calls == [(10.823, 106.6296)]
    assert response.json()["input"]["tz"] == "Asia/Ho_Chi_Minh"


def test_interpret_calls_interpretation_module(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen_chart: list[ChartResponse] = []

    def fake_interpret(chart: ChartResponse) -> InterpretResponse:
        seen_chart.append(chart)
        return make_interpretation()

    monkeypatch.setattr(main, "interpret", fake_interpret)

    response = client.post("/api/interpret", json=make_chart().model_dump())

    assert response.status_code == 200
    assert len(seen_chart) == 1
    assert response.json()["summary"] == "Summary"
    assert [section["key"] for section in response.json()["sections"]] == [
        "overview",
        "love",
        "career",
        "inner",
        "drive",
        "guidance",
    ]


def test_ask_interpretation_calls_interpretation_module(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: list[object] = []

    def fake_ask(payload: object) -> AskInterpretResponse:
        seen.append(payload)
        return AskInterpretResponse(
            topic=payload.topic,
            answer="Cau tra loi theo la so.",
            followups=["Hoi tiep ve su nghiep"],
        )

    monkeypatch.setattr(main, "ask_interpretation", fake_ask)

    response = client.post(
        "/api/interpret/ask",
        json={
            "chart": make_chart().model_dump(),
            "topic": "career",
            "question": "Cong viec nao phu hop voi toi?",
            "history": [
                {"role": "user", "content": "Toi muon hoi ve dinh huong."},
                {"role": "assistant", "content": "Hay nhin vao MC va nha 10."},
            ],
        },
    )

    assert response.status_code == 200
    assert response.json()["topic"] == "career"
    assert response.json()["answer"] == "Cau tra loi theo la so."
    assert len(seen) == 1
    assert seen[0].question == "Cong viec nao phu hop voi toi?"
    assert len(seen[0].history) == 2


@pytest.mark.parametrize(
    ("method", "path", "patch_name", "replacement", "expected_code"),
    [
        (
            "get",
            "/api/geocode?q=Paris",
            "search_place",
            lambda _q: (_ for _ in ()).throw(RuntimeError("offline")),
            "GEOCODE_FAILED",
        ),
        (
            "post",
            "/api/chart",
            "compute_chart",
            lambda _req: (_ for _ in ()).throw(RuntimeError("bad calc")),
            "CALC_FAILED",
        ),
    ],
)
def test_route_exceptions_return_contract_error_shape(
    monkeypatch: pytest.MonkeyPatch,
    method: str,
    path: str,
    patch_name: str,
    replacement: Callable[..., object],
    expected_code: str,
) -> None:
    monkeypatch.setattr(main, patch_name, replacement)
    payload = sample_chart_request() if method == "post" else None

    if method == "get":
        response = client.get(path)
    else:
        response = client.post(path, json=payload)

    assert response.status_code >= 400
    assert set(response.json()) == {"error"}
    assert response.json()["error"]["code"] == expected_code
    assert isinstance(response.json()["error"]["message"], str)


def test_invalid_input_returns_contract_error_shape() -> None:
    response = client.post(
        "/api/chart",
        json={**sample_chart_request(), "date": "1990/05/15"},
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INVALID_INPUT"
    assert isinstance(response.json()["error"]["message"], str)
