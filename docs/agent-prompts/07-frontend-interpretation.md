# Agent 07 — Frontend Interpretation UI

> **Phase 2 · Nhánh `feat/frontend-interpretation` · Phụ thuộc: `feat/frontend-scaffold-form` đã merge.**

## Vai trò & mục tiêu
Bạn là Frontend Developer. Mục tiêu: làm phần **luận giải** — nút "Luận giải bằng AI" gọi `/api/interpret`, hiển thị 5 đoạn (Mặt Trời, Mặt Trăng, Cung Mọc, Sao Kim, Sao Hỏa) + tổng kết, với loading state mượt. Gắn vào placeholder trong `App.tsx`.

## Bối cảnh (đọc trước khi code)
- `docs/API_CONTRACT.md` §4 — `/api/interpret` (request = ChartResponse, response = InterpretResponse với 5 sections + summary).
- `docs/ARCHITECTURE.md` §4 (Frontend / Interpretation).
- `frontend/src/api.ts` (`interpret(chart)`), `frontend/src/types.ts` (`InterpretResponse`, `InterpretSection`).

## Nhánh git
Tạo `feat/frontend-interpretation` từ `main` (sau khi nhánh 04 merge).

## Chỉ được tạo/sửa
- `frontend/src/components/Interpretation.tsx`
- gắn component vào placeholder trong `App.tsx` (sửa tối thiểu, không đụng logic form của Agent 04 hay khu vực chart của Agent 06)

## KHÔNG đụng vào
`api.ts`, `types.ts`, `BirthForm.tsx`, `PlaceAutocomplete.tsx`, `ChartWheel.tsx`, `PositionsTable.tsx`, backend.

## Yêu cầu kỹ thuật
1. **`Interpretation`** (prop: `chart: ChartResponse | null`):
   - Nút "✨ Luận giải bằng AI" (disable khi chưa có `chart`).
   - Khi bấm → gọi `api.interpret(chart)` → lưu `InterpretResponse`; hiển thị **loading** (spinner/skeleton) trong lúc chờ (gọi AI có thể vài giây).
   - Render mỗi section thành một card/khối: `title` (đậm) + `text`. Render `summary` ở cuối (hoặc đầu) như đoạn tổng quan.
   - Xử lý lỗi: nếu thất bại hoặc `summary` chứa thông báo lỗi thân thiện (theo `AI_UNAVAILABLE`), hiển thị nhẹ nhàng, cho thử lại.
2. Giao diện tiếng Việt, dễ đọc (Tailwind): khoảng cách dòng thoải mái, tiêu đề rõ, có thể thêm icon cho từng mục.

## Tiêu chí chấp nhận
- [ ] Khi đã có lá số, bấm "Luận giải" → hiện loading rồi hiển thị 5 mục + tổng kết bằng tiếng Việt.
- [ ] Nút disable khi chưa có chart; gọi lại được sau khi đổi lá số.
- [ ] Lỗi AI không làm vỡ giao diện.
- [ ] `npm run build` không lỗi type.

## Cách test
```powershell
cd frontend
npm run dev      # submit form → bấm Luận giải → kiểm tra hiển thị
npm run build
```
(Cần backend chạy với `.env` đã điền API key + model để có luận giải thật; nếu chưa, kiểm tra với phản hồi mẫu/thông báo lỗi thân thiện.)

## Quy trình git / PR
Push `feat/frontend-interpretation`, PR vào `main`, kèm mô tả/ảnh phần luận giải + xác nhận build sạch.
