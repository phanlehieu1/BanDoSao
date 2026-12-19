# Bản Đồ Sao — Web App Natal Chart (Tiếng Việt)

Web App tính toán, vẽ và **luận giải bản đồ sao cá nhân (Natal Chart)** bằng tiếng Việt.

- **Tính toán** vị trí 10 hành tinh, 12 nhà (hệ **Placidus**), Ascendant/MC và các **góc hợp (aspects)** bằng **Swiss Ephemeris**.
- **Vẽ** lá số hình tròn (cung, nhà, biểu tượng hành tinh, đường nối góc hợp) bằng [`@astrodraw/astrochart`](https://github.com/AstroDraw/AstroChart).
- **Luận giải** các điểm chính (Mặt Trời, Mặt Trăng, Cung Mọc, Sao Kim, Sao Hỏa) bằng AI qua endpoint Anthropic-compatible.

> Dự án cá nhân/học tập — không cần database hay đăng nhập.

---

## Tech Stack

| Lớp | Công nghệ |
|-----|-----------|
| Backend | Python · FastAPI · `pyswisseph` · `timezonefinder` + `zoneinfo`/`tzdata` · `httpx` · `anthropic` SDK |
| Frontend | TypeScript · Vite · React · `@astrodraw/astrochart` · Tailwind CSS |
| Dịch vụ ngoài | OpenStreetMap **Nominatim** (geocoding) · Endpoint AI Anthropic-compatible (`https://api.anthropic.com`) |

## Kiến trúc (tổng quan)

```
┌─────────── Frontend (Vite + React, :5173) ───────────┐
│  BirthForm → PlaceAutocomplete                        │
│      │ POST /api/chart                                 │
│      ▼                                                 │
│  ChartWheel (astrochart) + PositionsTable             │
│      │ POST /api/interpret                             │
│      ▼                                                 │
│  Interpretation (text tiếng Việt)                      │
└───────────────────────│────────────────────────────────┘
                         │  (Vite proxy /api → :8000)
┌────────────────────────▼ Backend (FastAPI, :8000) ─────┐
│  geocoding.py   → Nominatim + timezonefinder            │
│  astrology.py   → pyswisseph (hành tinh, nhà, aspects)  │
│  interpretation.py → build prompt VI + gọi AI endpoint  │
└─────────────────────────────────────────────────────────┘
```

Chi tiết: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) · Hợp đồng API: [`docs/API_CONTRACT.md`](docs/API_CONTRACT.md).

## Quy trình phát triển Multi-Agent

Dự án được chia thành **8 nhánh GitHub** cho các AI Agent code song song theo 4 phase. Mỗi agent có một **prompt riêng** trong [`docs/agent-prompts/`](docs/agent-prompts/). Xem chiến lược đầy đủ tại [`docs/EXECUTION_STRATEGY.md`](docs/EXECUTION_STRATEGY.md).

Để một session điều phối toàn bộ các agent con: xem [`docs/ORCHESTRATOR.md`](docs/ORCHESTRATOR.md) (có prompt khởi động sẵn).

| Phase | Nhánh |
|-------|-------|
| 0 | `feat/foundation` |
| 1 | `feat/backend-astrology` · `feat/backend-geocoding` · `feat/backend-interpretation` · `feat/frontend-scaffold-form` |
| 2 | `feat/backend-api` · `feat/frontend-chart` · `feat/frontend-interpretation` |
| 3 | tích hợp + kiểm thử e2e |

## Cấu trúc thư mục (mục tiêu sau khi hoàn thành)

```
BanDoSao/
├── README.md
├── docs/                       # tài liệu điều phối + prompt agent (đã có)
├── backend/
│   ├── app/{main,astrology,geocoding,interpretation,schemas,config}.py
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    ├── src/{App.tsx, api.ts, types.ts, components/*}
    ├── package.json, vite.config.ts, tailwind.config.js
    └── index.html
```

## Chạy thử (sau khi code xong)

**Backend**
```powershell
cd backend
python -m venv .venv ; .venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env   # rồi điền API key + tên model
uvicorn app.main:app --reload --port 8000
```

**Frontend**
```powershell
cd frontend
npm install
npm run dev   # http://localhost:5173
```

## Cấu hình cần điền (`backend/.env`)

```
ANTHROPIC_API_KEY=<key của bạn>
ANTHROPIC_BASE_URL=https://api.anthropic.com
AI_MODEL=<tên model endpoint hỗ trợ>
NOMINATIM_USER_AGENT=ban-do-sao/1.0 (email@cua-ban)
```

> Mặc định sử dụng `https://api.anthropic.com`; bạn có thể cấu hình bất kỳ base URL Anthropic-compatible nào qua biến `ANTHROPIC_BASE_URL` (không kèm `/v1`).

## Giấy phép

Phát hành theo [MIT License](LICENSE).
