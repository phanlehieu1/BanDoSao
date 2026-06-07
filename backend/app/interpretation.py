import json
from typing import Any

from anthropic import Anthropic

from .config import settings
from .schemas import (
    Angle,
    AskInterpretRequest,
    AskInterpretResponse,
    ChartResponse,
    ChatMessage,
    InterpretResponse,
    InterpretSection,
    PlanetPosition,
)


SYSTEM_PROMPT = (
    "Ban la nguoi luan giai chiem tinh hoc bang tieng Viet. "
    "Hay viet noi dung am ap, de hieu, mang tinh goi mo; "
    "khong phan doan tieu cuc, cuc doan, hay dua ra chac chan tuyet doi. "
    "Khong dua loi khuyen y khoa, phap ly, dau tu tai chinh chuyen nghiep. "
    "Chi tra ve JSON hop le theo dung cau truc duoc yeu cau."
)
ASK_SYSTEM_PROMPT = (
    "Ban tra loi cau hoi tiep noi ve la so chiem tinh bang tieng Viet. "
    "Dung chart hien tai va history duoc gui trong request, khong gia dinh co bo nho. "
    "Tra loi thuc te, am ap, khong dua ket luan dinh menh hay loi khuyen y khoa, "
    "phap ly, dau tu tai chinh chuyen nghiep. Chi tra ve JSON hop le."
)
AI_UNAVAILABLE_MESSAGE = "Hien chua luan giai duoc, vui long thu lai."
ASK_UNAVAILABLE_MESSAGE = (
    "Hien chua the tra loi cau hoi nay. Ban co the thu lai sau it phut."
)
APP_USER_AGENT = "BanDoSao/1.0"
SECTION_KEYS = ("overview", "love", "career", "inner", "drive", "guidance")
LEGACY_SECTION_KEYS = ("sun", "moon", "rising", "venus", "mars")
FALLBACK_SECTIONS = [
    ("overview", "Tong quan"),
    ("love", "Tinh cam"),
    ("career", "Su nghiep"),
    ("inner", "Noi tam"),
    ("drive", "Dong luc"),
    ("guidance", "Goi y thuc hanh"),
]
FALLBACK_SECTION_TITLES = dict(FALLBACK_SECTIONS)


def extract_highlights(chart: ChartResponse) -> list[dict[str, str | int]]:
    planets = {planet.name: planet for planet in chart.planets}
    return [
        _planet_highlight("sun", "Mat Troi", planets["Sun"]),
        _planet_highlight("moon", "Mat Trang", planets["Moon"]),
        {
            "key": "rising",
            "label": "Cung Moc",
            "sign": chart.angles.ascendant.sign_vi,
        },
        _planet_highlight("venus", "Sao Kim", planets["Venus"]),
        _planet_highlight("mars", "Sao Hoa", planets["Mars"]),
    ]


def extract_chart_context(chart: ChartResponse) -> dict[str, Any]:
    planets = {planet.name: planet for planet in chart.planets}
    return {
        "identity": {
            "sun": _planet_context(planets["Sun"]),
            "moon": _planet_context(planets["Moon"]),
            "rising": _angle_context(chart.angles.ascendant),
        },
        "love": {
            "venus": _planet_context(planets["Venus"]),
            "mars": _planet_context(planets["Mars"]),
        },
        "career": {
            "mc": _angle_context(chart.angles.mc),
            "tenth_house": _house_context(chart, 10),
        },
        "drive": {
            "mars": _planet_context(planets["Mars"]),
            "sun": _planet_context(planets["Sun"]),
        },
        "inner": {
            "moon": _planet_context(planets["Moon"]),
            "fourth_house": _house_context(chart, 4),
        },
        "aspects": _important_aspects(chart),
    }


def _planet_highlight(
    key: str, label: str, planet: PlanetPosition
) -> dict[str, str | int]:
    return {
        "key": key,
        "label": label,
        "sign": planet.sign_vi,
        "house": planet.house,
    }


def _planet_context(planet: PlanetPosition) -> dict[str, str | int | float | bool]:
    return {
        "name": planet.name,
        "label": planet.name_vi,
        "sign": planet.sign_vi,
        "degree": round(planet.deg_in_sign, 2),
        "house": planet.house,
        "retrograde": planet.retrograde,
    }


def _angle_context(angle: Angle) -> dict[str, str | float]:
    return {
        "sign": angle.sign_vi,
        "degree": round(angle.deg_in_sign, 2),
    }


def _house_context(chart: ChartResponse, house_number: int) -> dict[str, str | int]:
    house = next(
        house for house in chart.houses if house.house == house_number
    )
    return {
        "house": house.house,
        "sign": house.sign_vi,
    }


def _important_aspects(chart: ChartResponse) -> list[dict[str, str | float]]:
    return [
        {
            "planets": f"{aspect.p1}-{aspect.p2}",
            "type": aspect.type_vi,
            "orb": round(aspect.orb, 2),
        }
        for aspect in sorted(chart.aspects, key=lambda item: item.orb)[:8]
    ]


def build_prompt(context: dict[str, Any]) -> str:
    context_json = json.dumps(context, ensure_ascii=False, indent=2)
    return f"""Dua tren chart context duoi day, hay viet luan giai chi tiet bang tieng Viet.

Chart context:
{context_json}

Yeu cau noi dung:
- Viet cac section theo dung thu tu: overview, love, career, inner, drive, guidance.
- Moi section co key, title, text va co the co overview, strengths, challenges, advice, keywords.
- Hay dien cac field structured khi co the: overview, strengths, challenges, advice, keywords.
- Dung Sun/Moon/Rising cho overview va inner, Venus/Mars cho love va drive, MC/nha 10 cho career.
- Khong dua loi khuyen medical, legal, financial chuyen nghiep hay phan doan dinh menh.
- Them summary ngan gon ve chu de noi bat cua la so.

Chi tra ve JSON hop le, khong Markdown, theo cau truc:
{{
  "sections": [
    {{"key": "overview", "title": "...", "text": "...", "overview": "...", "strengths": ["..."], "challenges": ["..."], "advice": ["..."], "keywords": ["..."]}},
    {{"key": "love", "title": "...", "text": "...", "overview": "...", "strengths": ["..."], "challenges": ["..."], "advice": ["..."], "keywords": ["..."]}},
    {{"key": "career", "title": "...", "text": "...", "overview": "...", "strengths": ["..."], "challenges": ["..."], "advice": ["..."], "keywords": ["..."]}},
    {{"key": "inner", "title": "...", "text": "...", "overview": "...", "strengths": ["..."], "challenges": ["..."], "advice": ["..."], "keywords": ["..."]}},
    {{"key": "drive", "title": "...", "text": "...", "overview": "...", "strengths": ["..."], "challenges": ["..."], "advice": ["..."], "keywords": ["..."]}},
    {{"key": "guidance", "title": "...", "text": "...", "overview": "...", "strengths": ["..."], "challenges": ["..."], "advice": ["..."], "keywords": ["..."]}}
  ],
  "summary": "..."
}}"""


def interpret(chart: ChartResponse) -> InterpretResponse:
    try:
        context = extract_chart_context(chart)
    except (KeyError, StopIteration, ValueError):
        return _fallback_response()

    prompt = build_prompt(context)

    try:
        message = _client().messages.create(
            model=settings.ai_model,
            max_tokens=4000,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
        return _parse_response(_message_text(message))
    except Exception:
        return _fallback_response()


def ask_interpretation(request: AskInterpretRequest) -> AskInterpretResponse:
    try:
        context = extract_chart_context(request.chart)
        prompt = build_ask_prompt(
            context=context,
            topic=request.topic,
            question=request.question,
            history=request.history[-8:],
        )
        message = _client().messages.create(
            model=settings.ai_model,
            max_tokens=1800,
            system=ASK_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
        return _parse_ask_response(_message_text(message), request.topic)
    except Exception:
        return AskInterpretResponse(
            topic=request.topic,
            answer=ASK_UNAVAILABLE_MESSAGE,
            followups=[],
        )


def build_ask_prompt(
    *,
    context: dict[str, Any],
    topic: str,
    question: str,
    history: list[ChatMessage],
) -> str:
    payload = {
        "chart_context": context,
        "topic": topic,
        "question": question,
        "history": [message.model_dump() for message in history],
    }
    payload_json = json.dumps(payload, ensure_ascii=False, indent=2)
    return f"""Hay tra loi cau hoi tiep noi dua tren payload nay:
{payload_json}

Quy tac:
- Chi dung chart_context va history trong request nay.
- Tra loi truc tiep cau hoi, am ap va thuc hanh.
- Neu cau hoi can medical, legal, financial advice chuyen nghiep, hay tu choi nhe va goi y gap chuyen gia.
- Khong khang dinh chac chan ve su kien tuong lai.

Chi tra ve JSON hop le:
{{
  "answer": "...",
  "followups": ["...", "..."]
}}"""


def _client() -> Anthropic:
    return Anthropic(
        api_key=settings.anthropic_api_key,
        base_url=settings.anthropic_base_url,
        default_headers={"User-Agent": APP_USER_AGENT},
    )


def _message_text(message: object) -> str:
    content = _field(message, "content")
    if isinstance(content, str) and content.strip():
        return content
    if isinstance(content, list):
        for block in content:
            text = _field(block, "text")
            if isinstance(text, str) and text.strip():
                return text

    choices = _field(message, "choices")
    if isinstance(choices, list):
        for choice in choices:
            choice_message = _field(choice, "message")
            text = _field(choice_message, "content")
            if isinstance(text, str) and text.strip():
                return text

    raise ValueError("AI response does not contain text content")


def _field(value: object, key: str) -> object:
    if isinstance(value, dict):
        return value.get(key)
    return getattr(value, key, None)


def _parse_response(text: str) -> InterpretResponse:
    payload = json.loads(_extract_json_object(text))
    sections = payload.get("sections")
    if not isinstance(sections, list):
        raise ValueError("AI response sections must be a list")

    detailed_sections: dict[str, InterpretSection] = {}
    legacy_sections: dict[str, InterpretSection] = {}
    for section in sections:
        if not isinstance(section, dict):
            continue
        key_value = section.get("key")
        if not isinstance(key_value, str):
            continue
        raw_key = key_value.strip().lower()
        if raw_key in SECTION_KEYS:
            target_sections = detailed_sections
        elif raw_key in LEGACY_SECTION_KEYS:
            target_sections = legacy_sections
        else:
            continue
        if raw_key in target_sections:
            continue

        overview = _optional_text(section.get("overview"))
        text_value = _optional_text(section.get("text")) or overview
        if not text_value:
            continue

        target_sections[raw_key] = InterpretSection(
            key=raw_key,
            title=_required_text(section.get("title")),
            text=text_value,
            overview=overview,
            strengths=_string_list(section.get("strengths")),
            challenges=_string_list(section.get("challenges")),
            advice=_string_list(section.get("advice")),
            keywords=_string_list(section.get("keywords")),
        )

    if detailed_sections:
        missing_keys = [key for key in SECTION_KEYS if key not in detailed_sections]
        if missing_keys:
            raise ValueError(
                "AI response missing required sections: " + ", ".join(missing_keys)
            )
        ordered_sections = [detailed_sections[key] for key in SECTION_KEYS]
    elif legacy_sections:
        missing_keys = [
            key for key in LEGACY_SECTION_KEYS if key not in legacy_sections
        ]
        if missing_keys:
            raise ValueError(
                "AI response missing required sections: " + ", ".join(missing_keys)
            )
        ordered_sections = [legacy_sections[key] for key in LEGACY_SECTION_KEYS]
    else:
        raise ValueError("AI response does not contain usable sections")

    return InterpretResponse(
        sections=ordered_sections,
        summary=_required_text(payload.get("summary")),
    )


def _parse_ask_response(text: str, topic: str) -> AskInterpretResponse:
    payload = json.loads(_extract_json_object(text))
    followups = _string_list(payload.get("followups"))[:3]
    return AskInterpretResponse(
        topic=topic,
        answer=_required_text(payload.get("answer")),
        followups=followups,
    )


def _extract_json_object(text: str) -> str:
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end < start:
        raise ValueError("AI response does not contain a JSON object")
    return text[start : end + 1]


def _required_text(value: object) -> str:
    text = _optional_text(value)
    if text is None:
        raise ValueError("AI response text fields must be non-empty strings")
    return text


def _optional_text(value: object) -> str | None:
    if not isinstance(value, str) or not value.strip():
        return None
    return value.strip()


def _string_list(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    return [item.strip() for item in value if isinstance(item, str) and item.strip()]


def _fallback_response() -> InterpretResponse:
    return InterpretResponse(
        sections=[_placeholder_section(key) for key in SECTION_KEYS],
        summary=AI_UNAVAILABLE_MESSAGE,
    )


def _placeholder_section(key: str) -> InterpretSection:
    text = "Noi dung muc nay hien chua the hien thi."
    return InterpretSection(
        key=key,
        title=FALLBACK_SECTION_TITLES[key],
        text=text,
        overview=text,
        strengths=[],
        challenges=[],
        advice=[],
        keywords=[],
    )
