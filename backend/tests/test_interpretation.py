import json
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app import interpretation
from app.schemas import AskInterpretRequest, ChartResponse


PLANETS = [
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


def make_chart() -> ChartResponse:
    cusps = [float(index * 30) for index in range(12)]
    return ChartResponse.model_validate(
        {
            "input": {
                "name": "Nguyen Van A",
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
            "aspects": [
                {
                    "p1": "Sun",
                    "p2": "Moon",
                    "type": "Trine",
                    "type_vi": "Tam hop",
                    "angle": 120.0,
                    "orb": 2.1,
                }
            ],
            "chart_data": {
                "planets": {name: [lon] for name, _, _, lon, _, _, _ in PLANETS},
                "cusps": cusps,
            },
        }
    )


def test_extract_chart_context_includes_life_areas_angles_and_aspects() -> None:
    context = interpretation.extract_chart_context(make_chart())

    assert context["identity"]["sun"]["sign"] == "Kim Ngu"
    assert context["identity"]["moon"]["house"] == 2
    assert context["identity"]["rising"]["sign"] == "Xu Nu"
    assert context["love"]["venus"]["sign"] == "Kim Ngu"
    assert context["love"]["mars"]["house"] == 11
    assert context["career"]["mc"]["sign"] == "Song Tu"
    assert context["career"]["tenth_house"]["house"] == 10
    assert context["aspects"] == [
        {
            "planets": "Sun-Moon",
            "type": "Tam hop",
            "orb": 2.1,
        }
    ]


def test_build_prompt_requests_detailed_sections_in_required_order() -> None:
    context = interpretation.extract_chart_context(make_chart())

    prompt = interpretation.build_prompt(context)
    positions = [
        prompt.index('"key": "overview"'),
        prompt.index('"key": "love"'),
        prompt.index('"key": "career"'),
        prompt.index('"key": "inner"'),
        prompt.index('"key": "drive"'),
        prompt.index('"key": "guidance"'),
    ]

    assert positions == sorted(positions)
    assert "overview, strengths, challenges, advice, keywords" in prompt
    assert "medical" in prompt.lower()
    assert "legal" in prompt.lower()
    assert "financial" in prompt.lower()


def test_interpret_calls_sdk_from_settings_and_normalizes_sections(monkeypatch) -> None:
    ai_payload = {
        "sections": [
            {
                "key": "drive",
                "title": "Dong luc",
                "overview": "Nguon lua hanh dong.",
                "strengths": ["Chu dong"],
                "challenges": ["De nong voi"],
                "advice": ["Cham lai truoc khi quyet dinh"],
                "keywords": ["Mars"],
            },
            {"key": "inner", "title": "Noi tam", "text": "Noi dung noi tam"},
            {"key": "love", "title": "Tinh cam", "text": "Noi dung tinh cam"},
            {"key": "overview", "title": "Tong quan", "text": "Noi dung tong quan"},
            {"key": "career", "title": "Su nghiep", "text": "Noi dung su nghiep"},
            {"key": "guidance", "title": "Goi y", "text": "Noi dung goi y"},
            {"key": "ignored", "title": "Bo qua", "text": "Khong dung"},
        ],
        "summary": "Tong ket tieng Viet.",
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
        "overview",
        "love",
        "career",
        "inner",
        "drive",
        "guidance",
    ]
    assert [section.text for section in result.sections] == [
        "Noi dung tong quan",
        "Noi dung tinh cam",
        "Noi dung su nghiep",
        "Noi dung noi tam",
        "Nguon lua hanh dong.",
        "Noi dung goi y",
    ]
    assert result.sections[4].overview == "Nguon lua hanh dong."
    assert result.sections[4].strengths == ["Chu dong"]
    assert result.sections[4].challenges == ["De nong voi"]
    assert result.sections[4].advice == ["Cham lai truoc khi quyet dinh"]
    assert result.sections[4].keywords == ["Mars"]
    assert result.summary == "Tong ket tieng Viet."
    anthropic.assert_called_once_with(
        api_key="test-key",
        base_url="https://example.test",
        default_headers={"User-Agent": "BanDoSao/1.0"},
    )
    create_kwargs = client.messages.create.call_args.kwargs
    assert create_kwargs["model"] == "test-model"
    assert create_kwargs["max_tokens"] >= 3500
    assert create_kwargs["system"] == interpretation.SYSTEM_PROMPT
    assert create_kwargs["messages"][0]["role"] == "user"


def test_parse_response_accepts_legacy_text_only_sections() -> None:
    ai_payload = {
        "sections": [
            {"key": "sun", "title": "Sun", "text": "Sun text"},
            {"key": "moon", "title": "Moon", "text": "Moon text"},
            {"key": "rising", "title": "Rising", "text": "Rising text"},
            {"key": "venus", "title": "Venus", "text": "Venus text"},
            {"key": "mars", "title": "Mars", "text": "Mars text"},
        ],
        "summary": "Legacy summary.",
    }

    result = interpretation._parse_response(json.dumps(ai_payload))

    assert [section.key for section in result.sections] == [
        "sun",
        "moon",
        "rising",
        "venus",
        "mars",
    ]
    assert [section.text for section in result.sections] == [
        "Sun text",
        "Moon text",
        "Rising text",
        "Venus text",
        "Mars text",
    ]
    assert result.summary == "Legacy summary."


def test_parse_response_rejects_partial_detailed_sections() -> None:
    ai_payload = {
        "sections": [
            {"key": "overview", "title": "Overview", "text": "Overview text"},
            {"key": "love", "title": "Love", "text": "Love text"},
        ],
        "summary": "Partial summary.",
    }

    with pytest.raises(ValueError, match="missing required sections"):
        interpretation._parse_response(json.dumps(ai_payload))


def test_interpret_accepts_openai_compatible_gateway_response(monkeypatch) -> None:
    ai_payload = {
        "sections": [
            {"key": "overview", "title": "Overview", "text": "Overview text"},
            {"key": "love", "title": "Love", "text": "Love text"},
            {"key": "career", "title": "Career", "text": "Career text"},
            {"key": "inner", "title": "Inner", "text": "Inner text"},
            {"key": "drive", "title": "Drive", "text": "Drive text"},
            {"key": "guidance", "title": "Guidance", "text": "Guidance text"},
        ],
        "summary": "Gateway summary.",
    }
    client = MagicMock()
    client.messages.create.return_value = SimpleNamespace(
        content=None,
        choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(ai_payload)))]
    )
    monkeypatch.setattr(interpretation, "Anthropic", MagicMock(return_value=client))

    result = interpretation.interpret(make_chart())

    assert [section.key for section in result.sections] == [
        "overview",
        "love",
        "career",
        "inner",
        "drive",
        "guidance",
    ]
    assert result.summary == "Gateway summary."


def test_interpret_returns_fallback_when_sdk_fails(monkeypatch) -> None:
    monkeypatch.setattr(
        interpretation, "Anthropic", MagicMock(side_effect=TimeoutError("timeout"))
    )

    result = interpretation.interpret(make_chart())

    assert [section.key for section in result.sections] == [
        "overview",
        "love",
        "career",
        "inner",
        "drive",
        "guidance",
    ]
    assert result.summary == interpretation.AI_UNAVAILABLE_MESSAGE


def test_interpret_returns_fallback_when_ai_json_is_invalid(monkeypatch) -> None:
    client = MagicMock()
    client.messages.create.return_value = SimpleNamespace(
        content=[SimpleNamespace(text="khong phai JSON")]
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
        "overview",
        "love",
        "career",
        "inner",
        "drive",
        "guidance",
    ]
    assert result.summary == interpretation.AI_UNAVAILABLE_MESSAGE


def test_ask_interpretation_uses_chart_question_topic_and_latest_history(
    monkeypatch,
) -> None:
    history = [{"role": "user", "content": f"user {index}"} for index in range(10)]
    request = AskInterpretRequest.model_validate(
        {
            "chart": make_chart().model_dump(),
            "topic": "career",
            "question": "Nen chon huong cong viec nao?",
            "history": history,
        }
    )
    ai_payload = {
        "answer": "Hay nhin vao MC Song Tu va kha nang ket noi.",
        "followups": ["Nen phat trien ky nang nao?", "Thoi diem nao nen doi viec?"],
    }
    client = MagicMock()
    client.messages.create.return_value = SimpleNamespace(
        content=[SimpleNamespace(text=json.dumps(ai_payload))]
    )
    monkeypatch.setattr(interpretation, "Anthropic", MagicMock(return_value=client))

    result = interpretation.ask_interpretation(request)

    assert result.topic == "career"
    assert result.answer == "Hay nhin vao MC Song Tu va kha nang ket noi."
    assert result.followups == [
        "Nen phat trien ky nang nao?",
        "Thoi diem nao nen doi viec?",
    ]
    prompt = client.messages.create.call_args.kwargs["messages"][0]["content"]
    assert '"topic": "career"' in prompt
    assert "Nen chon huong cong viec nao?" in prompt
    assert "Song Tu" in prompt
    assert "user 0" not in prompt
    assert "user 1" not in prompt
    assert "user 2" in prompt
    assert "user 9" in prompt
    assert client.messages.create.call_args.kwargs["max_tokens"] == 1800


def test_ask_interpretation_returns_fallback_when_sdk_fails(monkeypatch) -> None:
    request = AskInterpretRequest.model_validate(
        {
            "chart": make_chart().model_dump(),
            "topic": "love",
            "question": "Tinh cam cua toi the nao?",
            "history": [],
        }
    )
    monkeypatch.setattr(
        interpretation, "Anthropic", MagicMock(side_effect=TimeoutError("timeout"))
    )

    result = interpretation.ask_interpretation(request)

    assert result.topic == "love"
    assert result.answer
    assert result.followups == []
