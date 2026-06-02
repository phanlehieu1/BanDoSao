import json
from types import SimpleNamespace
from unittest.mock import MagicMock

from app import interpretation
from app.schemas import ChartResponse


PLANETS = [
    ("Sun", "Mặt Trời", "☉", 54.31, "Taurus", "Kim Ngưu", 10),
    ("Moon", "Mặt Trăng", "☽", 180.5, "Libra", "Thiên Bình", 2),
    ("Mercury", "Sao Thủy", "☿", 40.0, "Taurus", "Kim Ngưu", 9),
    ("Venus", "Sao Kim", "♀", 30.2, "Taurus", "Kim Ngưu", 9),
    ("Mars", "Sao Hỏa", "♂", 88.0, "Gemini", "Song Tử", 11),
    ("Jupiter", "Sao Mộc", "♃", 95.0, "Cancer", "Cự Giải", 11),
    ("Saturn", "Sao Thổ", "♄", 285.0, "Capricorn", "Ma Kết", 5),
    ("Uranus", "Sao Thiên Vương", "♅", 278.0, "Capricorn", "Ma Kết", 5),
    ("Neptune", "Sao Hải Vương", "♆", 283.0, "Capricorn", "Ma Kết", 5),
    ("Pluto", "Sao Diêm Vương", "♇", 225.0, "Scorpio", "Bọ Cạp", 3),
]


def make_chart() -> ChartResponse:
    cusps = [float(index * 30) for index in range(12)]
    return ChartResponse.model_validate(
        {
            "input": {
                "name": "Nguyễn Văn A",
                "datetime_utc": "1990-05-15T07:30:00Z",
                "lat": 10.823,
                "lng": 106.6296,
                "tz": "Asia/Ho_Chi_Minh",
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
                for name, name_vi, symbol, lon, sign, sign_vi, house in PLANETS
            ],
            "angles": {
                "ascendant": {
                    "lon": 156.2,
                    "sign": "Virgo",
                    "sign_vi": "Xử Nữ",
                    "deg_in_sign": 6.2,
                },
                "mc": {
                    "lon": 70.1,
                    "sign": "Gemini",
                    "sign_vi": "Song Tử",
                    "deg_in_sign": 10.1,
                },
            },
            "houses": [
                {
                    "house": index + 1,
                    "cusp_lon": cusp,
                    "sign": "Aries",
                    "sign_vi": "Bạch Dương",
                }
                for index, cusp in enumerate(cusps)
            ],
            "aspects": [],
            "chart_data": {
                "planets": {name: [lon] for name, _, _, lon, _, _, _ in PLANETS},
                "cusps": cusps,
            },
        }
    )


def test_build_prompt_contains_five_highlights_in_required_order() -> None:
    highlights = interpretation.extract_highlights(make_chart())

    assert highlights == [
        {"key": "sun", "label": "Mặt Trời", "sign": "Kim Ngưu", "house": 10},
        {"key": "moon", "label": "Mặt Trăng", "sign": "Thiên Bình", "house": 2},
        {"key": "rising", "label": "Cung Mọc", "sign": "Xử Nữ"},
        {"key": "venus", "label": "Sao Kim", "sign": "Kim Ngưu", "house": 9},
        {"key": "mars", "label": "Sao Hỏa", "sign": "Song Tử", "house": 11},
    ]

    prompt = interpretation.build_prompt(highlights)
    positions = [
        prompt.index('"key": "sun"'),
        prompt.index('"key": "moon"'),
        prompt.index('"key": "rising"'),
        prompt.index('"key": "venus"'),
        prompt.index('"key": "mars"'),
    ]

    assert positions == sorted(positions)
    assert "ấm áp, dễ hiểu" in prompt
    assert "không phán đoán tiêu cực hoặc cực đoan" in prompt.lower()
    assert "Chỉ trả về JSON hợp lệ" in prompt


def test_interpret_calls_sdk_from_settings_and_normalizes_sections(monkeypatch) -> None:
    ai_payload = {
        "sections": [
            {"key": "mars", "title": "Hỏa", "text": "Nội dung Hỏa"},
            {"key": "MOON", "title": "Trăng", "text": "Nội dung Trăng"},
            {"key": "venus", "title": "Kim", "text": "Nội dung Kim"},
            {"key": "sun", "title": "Trời", "text": "Nội dung Trời"},
            {"key": "rising", "title": "Mọc", "text": "Nội dung Mọc"},
            {"key": "ignored", "title": "Bỏ qua", "text": "Không dùng"},
        ],
        "summary": "Tổng kết tiếng Việt.",
    }
    client = MagicMock()
    client.messages.create.return_value = SimpleNamespace(
        content=[SimpleNamespace(text=f"```json\n{json.dumps(ai_payload)}\n```")]
    )
    anthropic = MagicMock(return_value=client)
    monkeypatch.setattr(interpretation, "Anthropic", anthropic)
    monkeypatch.setattr(interpretation.settings, "anthropic_api_key", "test-key")
    monkeypatch.setattr(
        interpretation.settings, "anthropic_base_url", "https://example.test"
    )
    monkeypatch.setattr(interpretation.settings, "ai_model", "test-model")

    result = interpretation.interpret(make_chart())

    assert [section.key for section in result.sections] == [
        "sun",
        "moon",
        "rising",
        "venus",
        "mars",
    ]
    assert [section.text for section in result.sections] == [
        "Nội dung Trời",
        "Nội dung Trăng",
        "Nội dung Mọc",
        "Nội dung Kim",
        "Nội dung Hỏa",
    ]
    assert result.summary == "Tổng kết tiếng Việt."
    anthropic.assert_called_once_with(
        api_key="test-key",
        base_url="https://example.test",
        default_headers={"User-Agent": "BanDoSao/1.0"},
    )
    create_kwargs = client.messages.create.call_args.kwargs
    assert create_kwargs["model"] == "test-model"
    assert create_kwargs["max_tokens"] == 2000
    assert create_kwargs["system"] == interpretation.SYSTEM_PROMPT
    assert create_kwargs["messages"][0]["role"] == "user"


def test_interpret_accepts_openai_compatible_gateway_response(monkeypatch) -> None:
    ai_payload = {
        "sections": [
            {"key": "sun", "title": "Sun", "text": "Sun text"},
            {"key": "moon", "title": "Moon", "text": "Moon text"},
            {"key": "rising", "title": "Rising", "text": "Rising text"},
            {"key": "venus", "title": "Venus", "text": "Venus text"},
            {"key": "mars", "title": "Mars", "text": "Mars text"},
        ],
        "summary": "Gateway summary.",
    }
    client = MagicMock()
    client.messages.create.return_value = SimpleNamespace(
        content=None,
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(content=json.dumps(ai_payload))
            )
        ],
    )
    monkeypatch.setattr(interpretation, "Anthropic", MagicMock(return_value=client))

    result = interpretation.interpret(make_chart())

    assert [section.key for section in result.sections] == [
        "sun",
        "moon",
        "rising",
        "venus",
        "mars",
    ]
    assert result.summary == "Gateway summary."


def test_interpret_returns_fallback_when_sdk_fails(monkeypatch) -> None:
    monkeypatch.setattr(
        interpretation, "Anthropic", MagicMock(side_effect=TimeoutError("timeout"))
    )

    result = interpretation.interpret(make_chart())

    assert [section.key for section in result.sections] == [
        "sun",
        "moon",
        "rising",
        "venus",
        "mars",
    ]
    assert result.summary == interpretation.AI_UNAVAILABLE_MESSAGE


def test_interpret_returns_fallback_when_ai_json_is_invalid(monkeypatch) -> None:
    client = MagicMock()
    client.messages.create.return_value = SimpleNamespace(
        content=[SimpleNamespace(text="không phải JSON")]
    )
    monkeypatch.setattr(interpretation, "Anthropic", MagicMock(return_value=client))

    result = interpretation.interpret(make_chart())

    assert result.summary == interpretation.AI_UNAVAILABLE_MESSAGE


def test_interpret_returns_fallback_when_required_planet_is_missing(
    monkeypatch,
) -> None:
    chart_data = make_chart().model_dump()
    planets = [planet for planet in chart_data["planets"] if planet["name"] != "Sun"]
    chart_data["planets"] = planets + [planets[-1].copy()]
    chart = ChartResponse.model_validate(chart_data)
    monkeypatch.setattr(interpretation, "Anthropic", MagicMock())

    result = interpretation.interpret(chart)

    assert [section.key for section in result.sections] == [
        "sun",
        "moon",
        "rising",
        "venus",
        "mars",
    ]
    assert result.summary == interpretation.AI_UNAVAILABLE_MESSAGE
