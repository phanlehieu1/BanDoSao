# Kiến trúc hệ thống — Bản Đồ Sao

Tài liệu thiết kế chi tiết. Cùng với [`API_CONTRACT.md`](API_CONTRACT.md), đây là tài liệu **bắt buộc đọc** cho mọi AI Agent trước khi code.

---

## 1. Mục tiêu

Một SPA + một API backend cho phép: nhập thông tin sinh → tính bản đồ sao chính xác → vẽ lá số hình tròn → luận giải tiếng Việt bằng AI. Quy mô cá nhân: **không database, không auth, không lưu trạng thái**.

## 2. Quyết định công nghệ & lý do

| Quyết định | Lựa chọn | Lý do |
|-----------|----------|-------|
| Engine thiên văn | **Swiss Ephemeris** (`pyswisseph`) | Chuẩn vàng ngành chiêm tinh, hỗ trợ Placidus chuẩn, độ chính xác cao |
| Backend | **FastAPI** | Async, pydantic validation sẵn, OpenAPI docs tự sinh |
| Không cần file ephemeris | cờ `FLG_MOSHIER` | Moshier nội suy sai số vài arcsec — đủ cho chiêm tinh, **zero-config** |
| Múi giờ | `timezonefinder` + `zoneinfo`/`tzdata` | Suy IANA tz từ toạ độ + xử lý **DST lịch sử** chính xác tại thời điểm sinh |
| Geocoding | **Nominatim** (OSM) | Miễn phí, không cần key/billing |
| Vẽ lá số | **`@astrodraw/astrochart`** | Thư viện SVG chuyên natal chart: cung, nhà, hành tinh, aspect |
| Frontend | **Vite + React + TS** | Nhẹ, nhanh; backend Python đã lo API nên không cần Next.js |
| Luận giải | AI qua endpoint **Anthropic-compatible** | Sinh văn bản tiếng Việt phong phú, cá nhân hoá |

## 3. Cấu trúc thư mục mục tiêu

```
BanDoSao/
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI app, CORS, đăng ký routes
│   │   ├── astrology.py       # compute_chart(): pyswisseph
│   │   ├── geocoding.py       # search_place(), resolve_timezone()
│   │   ├── interpretation.py  # build_prompt(), interpret()
│   │   ├── schemas.py         # pydantic models (request/response)
│   │   └── config.py          # đọc .env qua pydantic-settings
│   ├── tests/
│   │   └── test_astrology.py
│   ├── requirements.txt
│   ├── .env.example
│   └── ephe/                  # (tùy chọn) file .se1 nếu dùng FLG_SWIEPH
└── frontend/
    ├── src/
    │   ├── main.tsx, App.tsx
    │   ├── api.ts             # fetch wrapper gọi backend
    │   ├── types.ts           # mirror của schemas backend
    │   └── components/
    │       ├── BirthForm.tsx
    │       ├── PlaceAutocomplete.tsx
    │       ├── ChartWheel.tsx
    │       ├── PositionsTable.tsx
    │       └── Interpretation.tsx
    ├── index.html
    ├── package.json
    ├── vite.config.ts          # proxy /api → :8000
    └── tailwind.config.js
```

## 4. Trách nhiệm từng module

### `astrology.py` — trọng tâm độ chính xác
Hàm chính: `compute_chart(name, date, time, lat, lng, tz=None) -> dict` (trả đúng schema `ChartResponse` trong API_CONTRACT).

Các bước:
1. **Đổi giờ địa phương → UTC**
   ```python
   from zoneinfo import ZoneInfo
   from datetime import datetime
   local = datetime(y, m, d, hh, mm, tzinfo=ZoneInfo(tz_name))
   utc   = local.astimezone(ZoneInfo("UTC"))
   hour_dec = utc.hour + utc.minute/60 + utc.second/3600
   jd = swe.julday(utc.year, utc.month, utc.day, hour_dec)   # Julian Day (UT)
   ```
   > `tzdata` **bắt buộc** trên Windows để `zoneinfo` có dữ liệu múi giờ.
2. **10 hành tinh**: lặp `swe.SUN .. swe.PLUTO`:
   ```python
   flags = swe.FLG_MOSHIER | swe.FLG_SPEED
   xx, _ = swe.calc_ut(jd, pid, flags)
   lon, speed = xx[0], xx[3]      # speed < 0 ⇒ nghịch hành (retrograde)
   ```
3. **Nhà Placidus + góc**:
   ```python
   cusps, ascmc = swe.houses(jd, lat, lng, b'P')
   ascendant, mc = ascmc[0], ascmc[1]
   ```
   > ⚠️ Kiểm tra indexing `cusps` lúc code: pyswisseph thường trả tuple **12 phần tử** (index 0 = nhà 1). Viết test xác nhận.
4. **Suy cung & nhà**: `sign_index = int(lon // 30)`; `deg_in_sign = lon % 30`; xác định hành tinh nằm nhà nào bằng so khớp khoảng giữa các cusp (xử lý wrap-around 360°).
5. **Aspects**: với mỗi cặp hành tinh, tính khoảng cách góc tối thiểu; khớp loại + orb:
   | Aspect | Góc | type_vi |
   |--------|-----|---------|
   | Conjunction | 0° | Trùng tụ |
   | Sextile | 60° | Lục hợp |
   | Square | 90° | Vuông góc |
   | Trine | 120° | Tam hợp |
   | Opposition | 180° | Đối đỉnh |

   Orb mặc định **8°** (nếu `|khoảng cách - góc chuẩn| <= orb` thì tính là aspect).
6. **Map tiếng Việt** tên hành tinh, tên cung, symbol Unicode (xem bảng trong API_CONTRACT).
7. **`chart_data`** đúng định dạng astrochart: `{ planets: { Sun:[lon], ... }, cusps: [12 số] }`.

### `geocoding.py`
- `search_place(q) -> list[PlaceResult]`: gọi
  `GET https://nominatim.openstreetmap.org/search?q=<q>&format=json&limit=5`
  với header `User-Agent` (lấy từ config — **bắt buộc** theo usage policy). Trả `display_name, lat, lng`.
- `resolve_timezone(lat, lng) -> str`: `TimezoneFinder().timezone_at(lng=lng, lat=lat)`.
- Tôn trọng rate-limit Nominatim ~1 req/s.

### `interpretation.py`
- `interpret(chart: ChartResponse) -> InterpretResponse`.
- Trích các điểm chính: Sun (cung), Moon (cung), Rising = Ascendant (cung), Venus (cung), Mars (cung) + nhà.
- `build_prompt()` tạo prompt **tiếng Việt** yêu cầu mô hình viết luận giải theo 5 mục + 1 đoạn tổng kết, giọng văn ấm áp, dễ hiểu, không phán đoán cực đoan.
- Gọi qua anthropic SDK:
  ```python
  from anthropic import Anthropic
  client = Anthropic(api_key=settings.api_key, base_url=settings.base_url)
  msg = client.messages.create(
      model=settings.model, max_tokens=2000,
      system=SYSTEM_PROMPT, messages=[{"role": "user", "content": prompt}])
  text = msg.content[0].text
  ```
  > ⚠️ **base_url**: SDK Anthropic tự nối `/v1/messages`. Endpoint là `…/v1`, nên đặt
  > `ANTHROPIC_BASE_URL=https://api.anthropic.com` (KHÔNG kèm `/v1`). Kiểm chứng khi chạy thật;
  > nếu endpoint yêu cầu khác thì chỉnh `base_url` cho khớp.
- Xử lý lỗi: timeout/endpoint lỗi → trả `InterpretResponse` với thông báo thân thiện thay vì 500.

### `main.py`
- Khởi tạo `FastAPI()`, gắn `CORSMiddleware` (origin `http://localhost:5173`).
- Routes: `GET /api/geocode`, `POST /api/chart`, `POST /api/interpret`, `GET /api/health`.
- Bắt exception → trả lỗi JSON gọn.

### `config.py`
- `pydantic-settings` đọc `.env`: `anthropic_api_key`, `anthropic_base_url`, `ai_model`, `nominatim_user_agent`.

### Frontend
- `api.ts`: 3 hàm `geocode(q)`, `getChart(input)`, `interpret(chart)` — gọi qua `/api` (Vite proxy).
- `types.ts`: mirror các interface trong API_CONTRACT.
- `BirthForm` quản lý state form; `PlaceAutocomplete` debounce gọi `/api/geocode`.
- `ChartWheel` khởi tạo `new Chart(elId, w, h)` rồi `chart.radix(chart_data).aspects()`.
- `PositionsTable` render bảng hành tinh; `Interpretation` gọi `/api/interpret` và hiển thị sections.

## 5. Luồng dữ liệu end-to-end

1. Người dùng nhập Tên / Ngày / Giờ / Nơi sinh. `PlaceAutocomplete` → `/api/geocode` → chọn → có `lat,lng,tz`.
2. Submit → `POST /api/chart` → `astrology.compute_chart` → JSON.
3. FE vẽ `ChartWheel` + `PositionsTable`.
4. Bấm "Luận giải" → `POST /api/interpret` (body = chart JSON) → `interpretation.interpret` → các đoạn text VI.

## 6. Xử lý lỗi & edge cases

- Thiếu giờ sinh chính xác → vẫn tính nhưng cảnh báo Asc/nhà có thể sai (ngoài phạm vi MVP, chỉ cần note).
- Địa danh không tìm thấy → FE hiển thị "không tìm thấy", cho nhập lại.
- `timezone_at` trả `None` (giữa biển) → fallback theo kinh độ hoặc báo lỗi.
- AI endpoint lỗi → thông báo thân thiện, không crash.

## 7. Kiểm thử

- **Unit** `test_astrology.py`: input cố định → so Sun/Moon/Asc với nguồn tham chiếu (astro.com / astro-seek), sai số < ~1°.
- **E2E** thủ công: chạy cả 2 service, nhập liệu thật, xác nhận lá số + luận giải.
