# Agent 03 — Backend AI Interpretation

> **Phase 1 · Nhánh `feat/backend-interpretation` · Phụ thuộc: `feat/foundation` đã merge.**

## Vai trò & mục tiêu
Bạn là Backend Developer kiêm Prompt Engineer + chiêm tinh học. Mục tiêu: triển khai `backend/app/interpretation.py` thật — trích các điểm chính từ bản đồ sao và sinh **luận giải tiếng Việt** bằng AI qua endpoint Anthropic-compatible. Thay thế stub Agent 00.

## Bối cảnh (đọc trước khi code)
- `docs/API_CONTRACT.md` §4 — shape `InterpretResponse` (5 sections key ∈ {sun,moon,rising,venus,mars} + summary).
- `docs/ARCHITECTURE.md` §4 (`interpretation.py`) — đặc biệt **lưu ý base_url**.
- `backend/app/config.py` — `anthropic_api_key`, `anthropic_base_url`, `ai_model`.
- `backend/app/schemas.py` — dùng `ChartResponse`, `InterpretResponse`, `InterpretSection`.

## Nhánh git
Tạo `feat/backend-interpretation` từ `main`.

## Chỉ được tạo/sửa
- `backend/app/interpretation.py`
- (tuỳ chọn) `backend/tests/test_interpretation.py`

## KHÔNG đụng vào
`main.py`, `schemas.py`, `astrology.py`, `geocoding.py`, frontend. Giữ chữ ký `interpret(chart: ChartResponse) -> InterpretResponse`.

## Yêu cầu kỹ thuật
1. **Trích điểm chính** từ `chart`: Sun (cung), Moon (cung), Rising = `angles.ascendant` (cung), Venus (cung), Mars (cung) — kèm nhà nếu có.
2. **`build_prompt(highlights)`**: tạo prompt **tiếng Việt** yêu cầu mô hình viết luận giải cho đúng 5 mục theo thứ tự (Mặt Trời, Mặt Trăng, Cung Mọc, Sao Kim, Sao Hỏa) + 1 đoạn `summary`. Giọng văn ấm áp, dễ hiểu, mang tính gợi mở — **không** phán đoán tiêu cực/cực đoan. Yêu cầu model trả **JSON** đúng cấu trúc `{sections:[{key,title,text}], summary}` để parse ổn định (hoặc dùng cách trích xuất rõ ràng).
3. **Gọi AI** qua anthropic SDK:
   ```python
   from anthropic import Anthropic
   client = Anthropic(api_key=settings.anthropic_api_key, base_url=settings.anthropic_base_url)
   msg = client.messages.create(
       model=settings.ai_model, max_tokens=2000,
       system=SYSTEM_PROMPT, messages=[{"role":"user","content": prompt}])
   text = msg.content[0].text
   ```
   > ⚠️ **base_url**: SDK tự nối `/v1/messages`. Endpoint chuẩn là `https://api.anthropic.com/v1` (hoặc endpoint Anthropic-compatible tương đương), nên `.env` đặt `ANTHROPIC_BASE_URL=https://api.anthropic.com` (KHÔNG kèm `/v1`). **Kiểm chứng khi chạy thật**; nếu endpoint cần khác thì điều chỉnh và ghi chú trong PR.
4. **Parse** kết quả về `InterpretResponse` đúng 5 sections + summary; chuẩn hoá `key`/thứ tự.
5. **Xử lý lỗi**: timeout/endpoint lỗi → trả `InterpretResponse` với `summary` chứa thông báo thân thiện ("Hiện chưa luận giải được, vui lòng thử lại"), **không** ném 500 (theo API_CONTRACT mục lỗi `AI_UNAVAILABLE`).

## Tiêu chí chấp nhận
- [ ] Với một `ChartResponse` mẫu, `interpret()` trả đúng 5 sections (key sun/moon/rising/venus/mars, đúng thứ tự) + summary tiếng Việt.
- [ ] base_url + model lấy từ env; không hardcode key.
- [ ] Lỗi endpoint không làm crash (trả thông báo thân thiện).

## Cách test
- Test parse/format có thể **mock** client AI (không gọi mạng thật) → assert cấu trúc `InterpretResponse`.
- Test tích hợp thật (cần API key + model trong `.env`): gọi `interpret` với chart mẫu, in kết quả. Đánh dấu skip nếu thiếu key.

## Quy trình git / PR
Push `feat/backend-interpretation`, PR vào `main`. Ghi rõ trong PR: cấu hình base_url đã kiểm chứng ra sao, prompt design, cách xử lý lỗi.
