# Agent 02 — Backend Geocoding & Timezone

> **Phase 1 · Nhánh `feat/backend-geocoding` · Phụ thuộc: `feat/foundation` đã merge.**

## Vai trò & mục tiêu
Bạn là Backend Developer. Mục tiêu: triển khai `backend/app/geocoding.py` thật — chuyển địa danh → toạ độ qua **Nominatim (OpenStreetMap)** và suy **múi giờ IANA** từ toạ độ qua `timezonefinder`. Thay thế stub của Agent 00.

## Bối cảnh (đọc trước khi code)
- `docs/API_CONTRACT.md` §2 — shape `PlaceResult` (`display_name`, `lat`, `lng`, `tz`).
- `docs/ARCHITECTURE.md` §4 (`geocoding.py`).
- `backend/app/config.py` — lấy `nominatim_user_agent` từ settings.
- `backend/app/schemas.py` — dùng `PlaceResult` có sẵn.

## Nhánh git
Tạo `feat/backend-geocoding` từ `main`.

## Chỉ được tạo/sửa
- `backend/app/geocoding.py`
- `backend/tests/test_geocoding.py`

## KHÔNG đụng vào
`main.py`, `schemas.py`, `astrology.py`, `interpretation.py`, frontend. Giữ nguyên chữ ký:
`search_place(q: str) -> list[PlaceResult]` và `resolve_timezone(lat: float, lng: float) -> str`.

## Yêu cầu kỹ thuật
1. **`search_place(q)`**: gọi
   `GET https://nominatim.openstreetmap.org/search?q=<q>&format=json&limit=5`
   bằng `httpx`, **bắt buộc** header `User-Agent` = `settings.nominatim_user_agent` (chính sách Nominatim). Parse `display_name`, `lat`, `lon` (→ `lng`, ép float). Trả tối đa 5 `PlaceResult`, mỗi cái kèm `tz` = `resolve_timezone(lat, lng)`.
2. **`resolve_timezone(lat, lng)`**: `TimezoneFinder().timezone_at(lng=lng, lat=lat)`. Nếu `None` → fallback hợp lý (vd ước theo kinh độ) hoặc raise lỗi rõ ràng (`TIMEZONE_NOT_FOUND`).
3. Khởi tạo `TimezoneFinder()` **một lần** ở module-level (tốn bộ nhớ, tránh tạo mỗi request).
4. Tôn trọng rate-limit Nominatim (~1 req/s); timeout hợp lý (vd 10s); xử lý lỗi mạng → trả `[]` hoặc raise gọn.

## Tiêu chí chấp nhận
- [ ] `search_place("Ho Chi Minh City")` trả ≥1 kết quả với `lat≈10.77`, `lng≈106.70`, `tz="Asia/Ho_Chi_Minh"`.
- [ ] `resolve_timezone(48.8566, 2.3522)` → `"Europe/Paris"`.
- [ ] Header `User-Agent` được gửi (test có thể mock httpx và assert header).
- [ ] `TimezoneFinder` khởi tạo 1 lần.

## Cách test
```powershell
cd backend
pytest tests/test_geocoding.py -v
```
`resolve_timezone` test offline được (timezonefinder dùng dữ liệu cục bộ). `search_place` nên **mock** `httpx` để test không phụ thuộc mạng + assert header User-Agent; có thể thêm 1 test tích hợp (đánh dấu skip nếu offline).

## Quy trình git / PR
Push `feat/backend-geocoding`, PR vào `main`, dán output test + lưu ý về rate-limit/User-Agent.
