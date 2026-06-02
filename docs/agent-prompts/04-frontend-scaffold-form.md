# Agent 04 — Frontend Form & Place Autocomplete

> **Phase 1 · Nhánh `feat/frontend-scaffold-form` · Phụ thuộc: `feat/foundation` đã merge.**

## Vai trò & mục tiêu
Bạn là Frontend Developer (React + TypeScript). Mục tiêu: xây **form nhập liệu** và **ô tìm nơi sinh có autocomplete** (qua Nominatim), nối vào `api.ts` đã có từ foundation. Hoàn thiện layout `App.tsx` để chứa form (chart + interpretation sẽ do Agent 06/07 gắn vào sau).

## Bối cảnh (đọc trước khi code)
- `docs/API_CONTRACT.md` §2–§3 — `/api/geocode` (PlaceResult) và `/api/chart` (ChartRequest/ChartResponse).
- `docs/ARCHITECTURE.md` §4 (Frontend).
- `frontend/src/api.ts`, `frontend/src/types.ts` — dùng các hàm/interface có sẵn (không phá vỡ).

## Nhánh git
Tạo `feat/frontend-scaffold-form` từ `main`.

## Chỉ được tạo/sửa
- `frontend/src/components/BirthForm.tsx`
- `frontend/src/components/PlaceAutocomplete.tsx`
- `frontend/src/App.tsx` (chỉ phần layout + state điều phối; để chỗ trống/placeholder cho ChartWheel & Interpretation)

## KHÔNG đụng vào
`api.ts`, `types.ts` (nếu thiếu hàm/field, **báo trong PR** thay vì tự sửa để tránh xung đột với foundation). Không tạo `ChartWheel.tsx`, `PositionsTable.tsx`, `Interpretation.tsx` (của Agent 06/07).

## Yêu cầu kỹ thuật
1. **`BirthForm`**: các field Tên (text), Ngày sinh (`<input type="date">`), Giờ sinh (`<input type="time">`, tới phút), Nơi sinh (dùng `PlaceAutocomplete`). Validate cơ bản (bắt buộc, định dạng). Khi submit → tạo `ChartRequest` ({name, date, time, lat, lng, tz}) và gọi callback `onSubmit(req)` (App lo việc gọi `getChart`).
2. **`PlaceAutocomplete`**: input gõ → **debounce** (~400ms) → gọi `api.geocode(q)` → hiện dropdown gợi ý `display_name`. Chọn 1 mục → set `lat,lng,tz` + hiển thị tên đã chọn. Quản lý loading/empty state.
3. **`App.tsx`**: layout tổng (tiêu đề tiếng Việt "Bản Đồ Sao"), chứa `BirthForm`; giữ state `chart: ChartResponse | null`; sau submit gọi `getChart` và lưu vào state; render placeholder khu vực chart + luận giải (Agent 06/07 sẽ thay). Dùng Tailwind cho giao diện gọn gàng, tiếng Việt.
4. Trải nghiệm: hiển thị trạng thái loading khi gọi `/api/chart`; báo lỗi thân thiện nếu thất bại.

## Tiêu chí chấp nhận
- [ ] `npm run dev` lên, form hiển thị đẹp, tiếng Việt.
- [ ] Gõ "Hà Nội" vào ô nơi sinh → thấy gợi ý (qua stub hoặc geocoding thật), chọn được → có lat/lng/tz.
- [ ] Submit → gọi `/api/chart` thành công (ra stub Phase 1), `chart` được lưu vào state, không lỗi console.
- [ ] Không sửa file ngoài phạm vi.

## Cách test
```powershell
cd frontend
npm run dev      # thao tác thủ công trên :5173
npm run build    # đảm bảo build TS không lỗi type
```

## Quy trình git / PR
Push `feat/frontend-scaffold-form`, PR vào `main`. Mô tả: ảnh chụp/đoạn mô tả UI, xác nhận build sạch, nêu nếu cần bổ sung gì ở `api.ts`/`types.ts`.
