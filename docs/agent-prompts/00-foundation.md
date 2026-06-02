# Agent 00 — Foundation (Scaffold + Contract + Stubs)

> **Phase 0 · Nhánh `feat/foundation` · Phải merge vào `main` TRƯỚC mọi nhánh khác.**

## Vai trò & mục tiêu
Bạn là Tech Lead dựng nền móng dự án. Mục tiêu: tạo **toàn bộ scaffold** backend + frontend, định nghĩa schema/type dùng chung, và **stub rỗng** cho mọi module sao cho `main` chạy được ngay (backend lên, frontend lên, gọi API ra dữ liệu giả đúng schema). Các agent sau chỉ việc thay nội dung stub bằng logic thật mà không đổi chữ ký.

## Bối cảnh (đọc trước khi code)
- `docs/ARCHITECTURE.md` — thiết kế & cấu trúc thư mục.
- `docs/API_CONTRACT.md` — **nguồn chân lý** cho mọi schema. Tạo `schemas.py` và `types.ts` khớp 100% tài liệu này.

## Nhánh git
Tạo `feat/foundation` từ `main` (repo đã `git init`).

## Phạm vi file ĐƯỢC tạo
**Backend**
- `backend/requirements.txt` — gồm: `fastapi`, `uvicorn[standard]`, `pyswisseph`, `timezonefinder`, `tzdata`, `httpx`, `anthropic`, `pydantic`, `pydantic-settings`, `python-dotenv`, `pytest`.
- `backend/.env.example` — như mục Cấu hình bên dưới.
- `backend/app/__init__.py` (rỗng), `backend/tests/__init__.py` (rỗng).
- `backend/app/config.py` — `Settings` (pydantic-settings) đọc: `anthropic_api_key`, `anthropic_base_url`, `ai_model`, `nominatim_user_agent`.
- `backend/app/schemas.py` — **tất cả** pydantic models theo API_CONTRACT: `ChartRequest`, `PlanetPosition`, `Angle`, `HouseCusp`, `Aspect`, `ChartData`, `ChartResponse`, `PlaceResult`, `InterpretSection`, `InterpretResponse`, `ErrorBody`.
- `backend/app/astrology.py` — **stub**: `def compute_chart(req: ChartRequest) -> ChartResponse:` trả dữ liệu mẫu hợp lệ (đúng 10 hành tinh, 12 nhà, vài aspect, chart_data hợp lệ).
- `backend/app/geocoding.py` — **stub**: `search_place(q) -> list[PlaceResult]`, `resolve_timezone(lat, lng) -> str` trả mẫu.
- `backend/app/interpretation.py` — **stub**: `interpret(chart: ChartResponse) -> InterpretResponse` trả 5 section + summary mẫu.
- `backend/app/main.py` — FastAPI app **đầy đủ wiring**: CORS (`http://localhost:5173`), routes `GET /api/health`, `GET /api/geocode`, `POST /api/chart`, `POST /api/interpret` gọi vào các hàm stub. (Agent 05 sẽ tinh chỉnh sau, nhưng main phải chạy được ngay từ Phase 0.)

**Frontend** (khởi tạo Vite React-TS)
- `frontend/package.json`, `vite.config.ts` (proxy `/api` → `http://localhost:8000`), `tsconfig*.json`, `index.html`, `frontend/src/main.tsx`.
- Tailwind: `tailwind.config.js`, `postcss.config.js`, `src/index.css` (directives tailwind).
- `frontend/src/types.ts` — mirror đầy đủ schema API_CONTRACT (interfaces: `ChartRequest`, `PlanetPosition`, `ChartResponse`, `PlaceResult`, `InterpretResponse`, …).
- `frontend/src/api.ts` — `geocode(q)`, `getChart(input)`, `interpret(chart)` qua `fetch('/api/...')`.
- `frontend/src/App.tsx` — layout khung tối giản (tiêu đề, chỗ trống cho form/chart/interpretation) để app render được; **chưa** cần logic đầy đủ.

## KHÔNG đụng vào
Không tự code logic thật cho astrology/geocoding/interpretation (để Agent 01–03). Stub phải ĐƠN GIẢN, chỉ trả mẫu.

## Yêu cầu kỹ thuật
- `schemas.py` và `types.ts` phải khớp tuyệt đối tên trường trong API_CONTRACT (snake_case phía backend; FE giữ nguyên tên trường JSON).
- Stub `compute_chart` trả dữ liệu **đúng hình dạng** để FE và Agent 05/06/07 phát triển được mà không cần Agent 01.
- App phải khởi động không lỗi: backend `uvicorn app.main:app --port 8000`; frontend `npm run dev`.

## Cấu hình `backend/.env.example`
```
ANTHROPIC_API_KEY=
ANTHROPIC_BASE_URL=https://api.anthropic.com
AI_MODEL=
NOMINATIM_USER_AGENT=ban-do-sao/1.0 (email@cua-ban)
```

## Tiêu chí chấp nhận (Definition of Done)
- [ ] `pip install -r backend/requirements.txt` thành công.
- [ ] `uvicorn app.main:app --port 8000` lên; `GET /api/health` → `{"status":"ok"}`.
- [ ] `POST /api/chart` (input mẫu) → JSON đúng schema (10 hành tinh, 12 nhà).
- [ ] `cd frontend && npm install && npm run dev` lên; mở `:5173` thấy layout.
- [ ] `schemas.py` ↔ `types.ts` ↔ `API_CONTRACT.md` nhất quán.

## Cách test
```powershell
cd backend; uvicorn app.main:app --port 8000   # rồi curl /api/health, /api/chart
cd frontend; npm run dev
```

## Quy trình git / PR
Commit theo nhóm logic (backend scaffold / frontend scaffold). Push `feat/foundation`, mở PR vào `main`, mô tả + dán output health/chart. **Đây là nhánh phải merge đầu tiên.**
