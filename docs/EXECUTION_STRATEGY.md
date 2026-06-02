# Chiến lược thực thi Multi-Agent

Tài liệu này mô tả cách chia dự án thành các nhánh GitHub cho nhiều AI Agent code **song song** mà không xung đột, thứ tự tích hợp, và quy ước git/PR.

---

## 1. Nguyên tắc cốt lõi

1. **Hợp đồng trước, code sau.** Nhánh `feat/foundation` định nghĩa cấu trúc thư mục, [`API_CONTRACT.md`](API_CONTRACT.md), pydantic `schemas.py`, TS `types.ts`, và **stub rỗng** cho mọi module. Merge nó vào `main` **đầu tiên**. Sau đó mọi agent code dựa trên contract → độc lập hoàn toàn.
2. **Mỗi agent khóa chặt phạm vi file.** Trong mỗi prompt có mục "Chỉ được tạo/sửa" và "KHÔNG đụng vào". Hai agent không bao giờ sửa cùng một file ⇒ không xung đột merge.
3. **Một nhánh = một PR = một agent.** Agent tạo nhánh từ `main`, commit, push, mở PR. Người dùng review & merge.
4. **Stub giữ cho `main` luôn chạy được.** `main.py` ở foundation import stub trả dữ liệu giả → backend khởi động được ngay từ Phase 0; các agent Phase 1 thay stub bằng thật.

## 2. Bản đồ nhánh

| # | Nhánh | Phạm vi file (được tạo/sửa) | Phụ thuộc | Phase | Prompt |
|---|-------|------------------------------|-----------|-------|--------|
| 0 | `feat/foundation` | toàn bộ scaffold: `backend/app/schemas.py`, `config.py`, stub `astrology.py`/`geocoding.py`/`interpretation.py`/`main.py`, `requirements.txt`, `.env.example`; `frontend/` (Vite init, `types.ts`, `api.ts`, `vite.config.ts`, tailwind, App shell) | — | **0** | [00](agent-prompts/00-foundation.md) |
| 1 | `feat/backend-astrology` | `backend/app/astrology.py`, `backend/tests/test_astrology.py` | 0 | **1** | [01](agent-prompts/01-backend-astrology.md) |
| 2 | `feat/backend-geocoding` | `backend/app/geocoding.py`, `backend/tests/test_geocoding.py` | 0 | **1** | [02](agent-prompts/02-backend-geocoding.md) |
| 3 | `feat/backend-interpretation` | `backend/app/interpretation.py` | 0 | **1** | [03](agent-prompts/03-backend-interpretation.md) |
| 4 | `feat/frontend-scaffold-form` | `frontend/src/components/BirthForm.tsx`, `PlaceAutocomplete.tsx`; hoàn thiện `App.tsx` (layout) | 0 | **1** | [04](agent-prompts/04-frontend-scaffold-form.md) |
| 5 | `feat/backend-api` | `backend/app/main.py` (thay stub bằng wiring thật) | 1,2,3 | **2** | [05](agent-prompts/05-backend-api.md) |
| 6 | `feat/frontend-chart` | `frontend/src/components/ChartWheel.tsx`, `PositionsTable.tsx` | 4 | **2** | [06](agent-prompts/06-frontend-chart.md) |
| 7 | `feat/frontend-interpretation` | `frontend/src/components/Interpretation.tsx` | 4 | **2** | [07](agent-prompts/07-frontend-interpretation.md) |

> Lưu ý: nhánh 5 (`main.py`) chỉ import các module 1–3 (đã có chữ ký hàm cố định từ foundation stub + contract). Vì 1–3 chỉ thay *nội dung* hàm, không đổi *chữ ký*, nên 5 có thể bắt đầu ngay khi 1–3 merge — merge không xung đột.

## 3. Đồ thị phụ thuộc

```
                         feat/foundation  (Phase 0 — merge vào main TRƯỚC)
                                │
        ┌───────────────┬───────┴───────┬──────────────────┐
        ▼               ▼               ▼                  ▼          (Phase 1 — song song)
 backend-astrology  backend-geocoding  backend-interp   frontend-scaffold-form
        │               │               │                  │
        └───────┬───────┴───────────────┘                  ├──────────────┐
                ▼                                            ▼              ▼   (Phase 2 — song song)
           backend-api                                 frontend-chart  frontend-interpretation
                └──────────────────────┬───────────────────┴──────────────┘
                                       ▼
                              tích hợp + e2e (Phase 3)
```

## 4. Thứ tự thực thi

- **Phase 0:** chạy 1 agent (foundation). Review + merge `main`.
- **Phase 1:** chạy 4 agent **đồng thời** (astrology, geocoding, interpretation, frontend-scaffold-form). Merge khi mỗi PR xanh.
- **Phase 2:** chạy 3 agent **đồng thời** (backend-api, frontend-chart, frontend-interpretation).
- **Phase 3:** tích hợp — chạy cả 2 service, kiểm thử e2e theo `ARCHITECTURE.md` §7.

## 5. Khuyến nghị môi trường: git worktree

Để nhiều agent code đồng thời trên các nhánh khác nhau mà không tranh chấp working tree, dùng **git worktree** — mỗi nhánh một thư mục riêng:

```powershell
# từ ./ (sau khi foundation đã merge vào main)
git worktree add ..\BanDoSao-astrology      feat/backend-astrology
git worktree add ..\BanDoSao-geocoding      feat/backend-geocoding
git worktree add ..\BanDoSao-interpretation feat/backend-interpretation
git worktree add ..\BanDoSao-fe-form        feat/frontend-scaffold-form
```
Mỗi AI Agent làm việc trong thư mục worktree tương ứng. Khi xong: commit + push + PR, rồi `git worktree remove`.

> Nếu chỉ chạy tuần tự (1 agent/lần) thì không cần worktree — chỉ cần `git checkout -b <nhánh>` từ `main`.

## 6. Quy ước Git / PR

- **Đặt tên nhánh:** đúng như cột "Nhánh" ở bảng (vd `feat/backend-astrology`).
- **Commit:** nhỏ, thông điệp rõ ràng tiếng Việt hoặc tiếng Anh, thì hiện tại ("Thêm tính aspects", "Add Placidus house calc").
- **Trước khi mở PR:** chạy test/lint trong phạm vi của mình; đảm bảo không sửa file ngoài phạm vi.
- **PR:** base = `main`; mô tả gồm: việc đã làm, file đụng tới, kết quả test (dán output), điểm cần reviewer chú ý.
- **Không tự merge** — để người dùng review.
- **Không commit `.env`** (đã có trong `.gitignore`); chỉ commit `.env.example`.

## 7. Definition of Done theo phase

- **Phase 0:** `main` chạy được — `uvicorn app.main:app` lên, `GET /api/health` = ok, `/api/chart` trả dữ liệu **stub** đúng schema; `npm run dev` lên, form hiển thị (gọi API ra stub).
- **Phase 1:** mỗi module thật pass test/đặc tả của nó; `main` vẫn chạy.
- **Phase 2:** `main.py` trả dữ liệu **thật**; FE vẽ lá số + gọi luận giải thật.
- **Phase 3:** luồng e2e hoạt động đầu-cuối với dữ liệu sinh thật.

## 8. Giao việc cho AI Agent — cách dùng prompt

Mỗi file trong [`agent-prompts/`](agent-prompts/) là một brief **tự chứa**. Khi giao cho một agent (Claude Code session mới, Cursor, v.v.):
1. Cho agent quyền đọc repo (đặc biệt `docs/ARCHITECTURE.md` + `docs/API_CONTRACT.md`).
2. Dán nội dung file prompt tương ứng làm nhiệm vụ.
3. Agent tự tạo nhánh, code trong phạm vi, mở PR.
