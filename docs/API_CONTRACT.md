# Hợp đồng API — NGUỒN CHÂN LÝ

> Mọi AI Agent (backend và frontend) phải tuân thủ **chính xác** tài liệu này. Đây là interface chung giúp các nhánh code song song không phụ thuộc lẫn nhau. Backend trả đúng các shape dưới đây; frontend mirror vào `frontend/src/types.ts`.

Base path: tất cả endpoint dưới prefix `/api`. Content-Type: `application/json`.

---

## 1. `GET /api/health`
Trả `{ "status": "ok" }`. Dùng để kiểm tra service sống.

---

## 2. `GET /api/geocode?q=<text>`

Tìm địa danh → toạ độ + múi giờ (qua Nominatim + timezonefinder).

**Response** `200`:
```json
[
  {
    "display_name": "Thành phố Hồ Chí Minh, Việt Nam",
    "lat": 10.7758439,
    "lng": 106.7017555,
    "tz": "Asia/Ho_Chi_Minh"
  }
]
```
Mảng tối đa 5 phần tử. Rỗng `[]` nếu không tìm thấy.

---

## 3. `POST /api/chart`

Tính bản đồ sao.

**Request**:
```json
{
  "name": "Nguyễn Văn A",
  "date": "1990-05-15",
  "time": "14:30",
  "lat": 10.823,
  "lng": 106.6296,
  "tz": "Asia/Ho_Chi_Minh"
}
```
| Trường | Kiểu | Bắt buộc | Ghi chú |
|--------|------|----------|---------|
| `name` | string | ✓ | hiển thị, không ảnh hưởng tính toán |
| `date` | string `YYYY-MM-DD` | ✓ | ngày sinh (theo giờ địa phương) |
| `time` | string `HH:MM` (24h) | ✓ | giờ sinh chính xác (giờ địa phương) |
| `lat` | number | ✓ | vĩ độ |
| `lng` | number | ✓ | kinh độ |
| `tz` | string IANA | ✗ | nếu vắng, backend tự suy từ lat/lng |

**Response** `200` (`ChartResponse`):
```json
{
  "input": {
    "name": "Nguyễn Văn A",
    "datetime_utc": "1990-05-15T07:30:00Z",
    "lat": 10.823,
    "lng": 106.6296,
    "tz": "Asia/Ho_Chi_Minh"
  },
  "planets": [
    {
      "name": "Sun", "name_vi": "Mặt Trời", "symbol": "☉",
      "lon": 54.31, "sign": "Taurus", "sign_vi": "Kim Ngưu",
      "deg_in_sign": 24.31, "house": 10, "retrograde": false
    }
  ],
  "angles": {
    "ascendant": { "lon": 156.2, "sign": "Virgo", "sign_vi": "Xử Nữ", "deg_in_sign": 6.2 },
    "mc":        { "lon": 70.1,  "sign": "Gemini","sign_vi": "Song Tử","deg_in_sign": 10.1 }
  },
  "houses": [
    { "house": 1, "cusp_lon": 156.2, "sign": "Virgo", "sign_vi": "Xử Nữ" }
  ],
  "aspects": [
    { "p1": "Sun", "p2": "Moon", "type": "Trine", "type_vi": "Tam hợp", "angle": 120, "orb": 2.1 }
  ],
  "chart_data": {
    "planets": { "Sun": [54.31], "Moon": [180.5], "Mercury": [40.0], "Venus": [30.2],
                 "Mars": [88.0], "Jupiter": [95.0], "Saturn": [285.0], "Uranus": [278.0],
                 "Neptune": [283.0], "Pluto": [225.0] },
    "cusps": [156.2, 185.0, 215.0, 246.0, 277.0, 308.0, 336.2, 5.0, 35.0, 66.0, 97.0, 128.0]
  }
}
```

### Quy ước dữ liệu
- `planets[]` gồm **đúng 10** hành tinh, theo thứ tự: Sun, Moon, Mercury, Venus, Mars, Jupiter, Saturn, Uranus, Neptune, Pluto.
- `houses[]` gồm **đúng 12** phần tử (house 1..12).
- `lon`, `cusp_lon` là kinh độ hoàng đạo tuyệt đối `[0, 360)`. `deg_in_sign = lon % 30`.
- `chart_data` là khối **đưa thẳng** vào `@astrodraw/astrochart` — keys hành tinh tiếng Anh, mỗi value là mảng `[longitude]`; `cusps` đúng 12 số.

### Bảng map tên (backend phải dùng đúng)

**Hành tinh** (name → name_vi → symbol):
| name | name_vi | symbol |
|------|---------|--------|
| Sun | Mặt Trời | ☉ |
| Moon | Mặt Trăng | ☽ |
| Mercury | Sao Thủy | ☿ |
| Venus | Sao Kim | ♀ |
| Mars | Sao Hỏa | ♂ |
| Jupiter | Sao Mộc | ♃ |
| Saturn | Sao Thổ | ♄ |
| Uranus | Sao Thiên Vương | ♅ |
| Neptune | Sao Hải Vương | ♆ |
| Pluto | Sao Diêm Vương | ♇ |

**Cung hoàng đạo** (index 0..11, theo lon // 30):
| sign | sign_vi |
|------|---------|
| Aries | Bạch Dương |
| Taurus | Kim Ngưu |
| Gemini | Song Tử |
| Cancer | Cự Giải |
| Leo | Sư Tử |
| Virgo | Xử Nữ |
| Libra | Thiên Bình |
| Scorpio | Bọ Cạp |
| Sagittarius | Nhân Mã |
| Capricorn | Ma Kết |
| Aquarius | Bảo Bình |
| Pisces | Song Ngư |

**Aspect** (type → type_vi → angle):
Conjunction→Trùng tụ→0 · Sextile→Lục hợp→60 · Square→Vuông góc→90 · Trine→Tam hợp→120 · Opposition→Đối đỉnh→180.

---

## 4. `POST /api/interpret`

Sinh luận giải tiếng Việt từ kết quả chart.

**Request**: body = nguyên `ChartResponse` của `/api/chart` (backend chỉ cần đọc `planets` + `angles`).

**Response** `200` (`InterpretResponse`):
```json
{
  "sections": [
    { "key": "sun",    "title": "Mặt Trời ở Kim Ngưu",  "text": "…" },
    { "key": "moon",   "title": "Mặt Trăng ở …",        "text": "…" },
    { "key": "rising", "title": "Cung Mọc ở …",          "text": "…" },
    { "key": "venus",  "title": "Sao Kim ở …",           "text": "…" },
    { "key": "mars",   "title": "Sao Hỏa ở …",           "text": "…" }
  ],
  "summary": "Đoạn tổng kết tổng thể về tính cách…"
}
```
- `key` ∈ {`sun`, `moon`, `rising`, `venus`, `mars`}, đúng 5 sections, đúng thứ tự.
- `text` là đoạn văn tiếng Việt.

---

## 5. Lỗi (chung)

Mọi lỗi trả JSON:
```json
{ "error": { "code": "GEOCODE_FAILED", "message": "Mô tả thân thiện bằng tiếng Việt" } }
```
Mã gợi ý: `GEOCODE_FAILED`, `TIMEZONE_NOT_FOUND`, `CALC_FAILED`, `AI_UNAVAILABLE`, `INVALID_INPUT`.
Riêng `AI_UNAVAILABLE`: ưu tiên trả `200` với `summary` chứa thông báo thân thiện để FE vẫn render được (tránh vỡ luồng).
