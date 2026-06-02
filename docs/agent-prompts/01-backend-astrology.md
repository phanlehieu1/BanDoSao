# Agent 01 — Backend Astrology Core

> **Phase 1 · Nhánh `feat/backend-astrology` · Phụ thuộc: `feat/foundation` đã merge.**

## Vai trò & mục tiêu
Bạn là Backend Developer chuyên thiên văn/chiêm tinh. Mục tiêu: triển khai **logic tính toán bản đồ sao thật** trong `backend/app/astrology.py` bằng `pyswisseph`, thay thế stub của Agent 00. Đây là module quan trọng nhất về độ chính xác.

## Bối cảnh (đọc trước khi code)
- `docs/API_CONTRACT.md` §3 — shape `ChartResponse`, bảng map tên hành tinh/cung/aspect, định dạng `chart_data`.
- `docs/ARCHITECTURE.md` §4 (`astrology.py`) — chi tiết thuật toán từng bước.
- `backend/app/schemas.py` — dùng đúng các pydantic model đã có (không sửa schema).

## Nhánh git
Tạo `feat/backend-astrology` từ `main` (sau khi foundation merge).

## Chỉ được tạo/sửa
- `backend/app/astrology.py`
- `backend/tests/test_astrology.py`

## KHÔNG đụng vào
`main.py`, `schemas.py`, `geocoding.py`, `interpretation.py`, hay bất kỳ file frontend nào. Giữ nguyên **chữ ký** `compute_chart(req: ChartRequest) -> ChartResponse`.

## Yêu cầu kỹ thuật
1. **Đổi giờ → UTC → Julian Day**:
   ```python
   from zoneinfo import ZoneInfo
   local = datetime(y, m, d, hh, mm, tzinfo=ZoneInfo(tz))
   utc   = local.astimezone(ZoneInfo("UTC"))
   jd    = swe.julday(utc.year, utc.month, utc.day, utc.hour + utc.minute/60 + utc.second/3600)
   ```
2. **10 hành tinh** Sun..Pluto: `swe.calc_ut(jd, pid, swe.FLG_MOSHIER | swe.FLG_SPEED)`; `lon=xx[0]`, `retrograde = xx[3] < 0`.
3. **Nhà Placidus + góc**: `cusps, ascmc = swe.houses(jd, lat, lng, b'P')`; `ascendant=ascmc[0]`, `mc=ascmc[1]`. **Viết test xác nhận indexing `cusps`** (12 phần tử, house 1..12).
4. **Suy cung/nhà**: `sign_index=int(lon//30)`, `deg_in_sign=lon%30`; gán hành tinh vào nhà bằng so khớp khoảng cusp (xử lý wrap 360°).
5. **Aspects** giữa mọi cặp hành tinh: khoảng cách góc tối thiểu; khớp 0/60/90/120/180° với orb **8°**; tính `orb` thực tế.
6. **Map tiếng Việt** + symbol theo bảng trong API_CONTRACT (Sun=☉ Mặt Trời, …).
7. Dựng `chart_data`: `planets` keys tiếng Anh → `[lon]`; `cusps` = 12 cusp longitudes.
8. Trả về `ChartResponse` đầy đủ: `input` (gồm `datetime_utc` ISO), `planets`, `angles`, `houses`, `aspects`, `chart_data`.
9. Nếu `req.tz` vắng → có thể nhận tz đã được caller suy sẵn; trong phạm vi module này giả định `tz` đã có (việc suy tz là của geocoding/main).

## Tiêu chí chấp nhận
- [ ] Input mẫu: `date=1990-05-15`, `time=14:30`, `lat=10.823`, `lng=106.6296`, `tz=Asia/Ho_Chi_Minh` → vị trí **Sun/Moon/Ascendant** khớp astro.com / astro-seek với sai số **< ~1°**.
- [ ] Đúng 10 hành tinh, 12 nhà; aspects hợp lý; `chart_data` đúng định dạng astrochart.
- [ ] `retrograde` đúng dấu tốc độ.
- [ ] `pytest` xanh.

## Cách test
```powershell
cd backend
pytest tests/test_astrology.py -v
```
Trong test: gọi `compute_chart` với input mẫu, assert cung của Sun/Moon/Asc và khoảng `deg_in_sign`. Có thể hardcode giá trị tham chiếu lấy từ astro.com.

## Quy trình git / PR
Commit nhỏ ("Tính vị trí hành tinh", "Thêm nhà Placidus", "Tính aspects"). Push, mở PR vào `main`, dán output `pytest` + bảng so sánh với nguồn tham chiếu.
