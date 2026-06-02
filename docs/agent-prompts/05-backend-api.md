# Agent 05 — Backend API Wiring

> **Phase 2 · Nhánh `feat/backend-api` · Phụ thuộc: nhánh 01, 02, 03 đã merge.**

## Vai trò & mục tiêu
Bạn là Backend Developer. Mục tiêu: hoàn thiện `backend/app/main.py` — nối các module **thật** (astrology, geocoding, interpretation) vào API, xử lý lỗi nhất quán, suy `tz` khi thiếu. Thay phần wiring tạm của Agent 00.

## Bối cảnh (đọc trước khi code)
- `docs/API_CONTRACT.md` — toàn bộ endpoint + mục Lỗi (§5).
- `docs/ARCHITECTURE.md` §4 (`main.py`), §6 (xử lý lỗi).
- Các module đã có: `astrology.compute_chart`, `geocoding.search_place`/`resolve_timezone`, `interpretation.interpret`, `schemas.py`, `config.py`.

## Nhánh git
Tạo `feat/backend-api` từ `main` (sau khi 01/02/03 merge).

## Chỉ được tạo/sửa
- `backend/app/main.py`
- (tuỳ chọn) `backend/tests/test_api.py`

## KHÔNG đụng vào
`astrology.py`, `geocoding.py`, `interpretation.py`, `schemas.py`, `config.py`, frontend. Chỉ **gọi** chúng qua chữ ký đã định.

## Yêu cầu kỹ thuật
1. `FastAPI()` + `CORSMiddleware` cho `http://localhost:5173` (cho phép GET/POST).
2. Routes:
   - `GET /api/health` → `{"status":"ok"}`.
   - `GET /api/geocode?q=` → `geocoding.search_place(q)`.
   - `POST /api/chart` (body `ChartRequest`): nếu `tz` vắng → `tz = geocoding.resolve_timezone(lat, lng)`; rồi `astrology.compute_chart(req)`.
   - `POST /api/interpret` (body `ChartResponse`) → `interpretation.interpret(chart)`.
3. **Xử lý lỗi** theo API_CONTRACT §5: bắt exception → trả JSON `{"error":{"code","message"}}` với HTTP code phù hợp; riêng lỗi AI ưu tiên trả 200 + summary thân thiện (đã xử lý ở interpretation, main không cần ép 500).
4. Dùng `response_model` của FastAPI khớp schema khi phù hợp.

## Tiêu chí chấp nhận
- [ ] `uvicorn app.main:app --port 8000` lên, không lỗi import.
- [ ] `POST /api/chart` với input mẫu → dữ liệu **thật** (không còn stub), đúng schema.
- [ ] Thiếu `tz` trong request vẫn ra kết quả (tự suy tz).
- [ ] `POST /api/interpret` trả luận giải thật.
- [ ] Lỗi (vd địa danh sai) trả JSON error gọn, không stacktrace ra client.

## Cách test
```powershell
cd backend; uvicorn app.main:app --port 8000
# terminal khác:
curl -X POST localhost:8000/api/chart -H "Content-Type: application/json" -d '{"name":"Test","date":"1990-05-15","time":"14:30","lat":10.823,"lng":106.6296}'
```
So Sun/Moon/Asc với astro.com.

## Quy trình git / PR
Push `feat/backend-api`, PR vào `main`, dán output `curl` thực tế (chart + interpret).
