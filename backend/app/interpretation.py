import json

from anthropic import Anthropic

from .config import settings
from .schemas import ChartResponse, InterpretResponse, InterpretSection, PlanetPosition


SYSTEM_PROMPT = (
    "Bạn là người luận giải chiêm tinh học bằng tiếng Việt. "
    "Hãy viết nội dung ấm áp, dễ hiểu, mang tính gợi mở; "
    "không phán đoán tiêu cực hoặc cực đoan. "
    "Chỉ trả về JSON hợp lệ theo đúng cấu trúc được yêu cầu."
)
AI_UNAVAILABLE_MESSAGE = "Hiện chưa luận giải được, vui lòng thử lại."
APP_USER_AGENT = "BanDoSao/1.0"
SECTION_KEYS = ("sun", "moon", "rising", "venus", "mars")
FALLBACK_HIGHLIGHTS = [
    {"key": "sun", "label": "Mặt Trời", "sign": "..."},
    {"key": "moon", "label": "Mặt Trăng", "sign": "..."},
    {"key": "rising", "label": "Cung Mọc", "sign": "..."},
    {"key": "venus", "label": "Sao Kim", "sign": "..."},
    {"key": "mars", "label": "Sao Hỏa", "sign": "..."},
]


def extract_highlights(chart: ChartResponse) -> list[dict[str, str | int]]:
    planets = {planet.name: planet for planet in chart.planets}

    return [
        _planet_highlight("sun", "Mặt Trời", planets["Sun"]),
        _planet_highlight("moon", "Mặt Trăng", planets["Moon"]),
        {
            "key": "rising",
            "label": "Cung Mọc",
            "sign": chart.angles.ascendant.sign_vi,
        },
        _planet_highlight("venus", "Sao Kim", planets["Venus"]),
        _planet_highlight("mars", "Sao Hỏa", planets["Mars"]),
    ]


def _planet_highlight(
    key: str, label: str, planet: PlanetPosition
) -> dict[str, str | int]:
    return {
        "key": key,
        "label": label,
        "sign": planet.sign_vi,
        "house": planet.house,
    }


def build_prompt(highlights: list[dict[str, str | int]]) -> str:
    highlights_json = json.dumps(highlights, ensure_ascii=False, indent=2)
    return f"""Dựa trên các điểm chính của bản đồ sao dưới đây, hãy viết luận giải bằng tiếng Việt.

Các điểm chính, theo đúng thứ tự cần trình bày:
{highlights_json}

Yêu cầu nội dung:
- Viết đúng 5 mục theo thứ tự: Mặt Trời, Mặt Trăng, Cung Mọc, Sao Kim, Sao Hỏa.
- Mỗi mục giải thích ngắn gọn, ấm áp, dễ hiểu và mang tính gợi mở.
- Không phán đoán tiêu cực hoặc cực đoan.
- Thêm một đoạn summary tổng kết tổng thể về tính cách.

Chỉ trả về JSON hợp lệ, không dùng Markdown hay thêm lời dẫn, theo cấu trúc:
{{
  "sections": [
    {{"key": "sun", "title": "...", "text": "..."}},
    {{"key": "moon", "title": "...", "text": "..."}},
    {{"key": "rising", "title": "...", "text": "..."}},
    {{"key": "venus", "title": "...", "text": "..."}},
    {{"key": "mars", "title": "...", "text": "..."}}
  ],
  "summary": "..."
}}"""


def interpret(chart: ChartResponse) -> InterpretResponse:
    try:
        highlights = extract_highlights(chart)
    except (KeyError, ValueError):
        return _fallback_response()

    prompt = build_prompt(highlights)

    try:
        client = Anthropic(
            api_key=settings.anthropic_api_key,
            base_url=settings.anthropic_base_url,
            default_headers={"User-Agent": APP_USER_AGENT},
        )
        message = client.messages.create(
            model=settings.ai_model,
            max_tokens=2000,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
        return _parse_response(_message_text(message))
    except Exception:
        return _fallback_response(highlights)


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

    normalized_sections: dict[str, InterpretSection] = {}
    for section in sections:
        if not isinstance(section, dict):
            continue
        key = section.get("key")
        if not isinstance(key, str):
            continue
        key = key.strip().lower()
        if key not in SECTION_KEYS or key in normalized_sections:
            continue
        normalized_sections[key] = InterpretSection(
            key=key,
            title=_required_text(section.get("title")),
            text=_required_text(section.get("text")),
        )

    return InterpretResponse(
        sections=[normalized_sections[key] for key in SECTION_KEYS],
        summary=_required_text(payload.get("summary")),
    )


def _extract_json_object(text: str) -> str:
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end < start:
        raise ValueError("AI response does not contain a JSON object")
    return text[start : end + 1]


def _required_text(value: object) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("AI response text fields must be non-empty strings")
    return value.strip()


def _fallback_response(
    highlights: list[dict[str, str | int]] | None = None,
) -> InterpretResponse:
    fallback_highlights = highlights or FALLBACK_HIGHLIGHTS
    return InterpretResponse(
        sections=[
            InterpretSection(
                key=highlight["key"],
                title=f"{highlight['label']} ở {highlight['sign']}",
                text="Nội dung mục này hiện chưa thể hiển thị.",
            )
            for highlight in fallback_highlights
        ],
        summary=AI_UNAVAILABLE_MESSAGE,
    )
