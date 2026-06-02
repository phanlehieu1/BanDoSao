# Orchestrator — Điều phối các Agent con

Mở một session Claude Code mới tại `./` và dán **Prompt khởi động** bên dưới (hoặc chỉ cần bảo *"đọc `docs/ORCHESTRATOR.md` và bắt đầu"*). Session này đóng vai **Orchestrator**: đọc bộ docs rồi điều phối các agent con xây Web App theo 4 phase trong [`EXECUTION_STRATEGY.md`](EXECUTION_STRATEGY.md).

---

## Prompt khởi động (copy-paste)

```text
Bạn là Orchestrator điều phối nhiều agent con để xây Web App "Bản Đồ Sao" trong repo này (./).

NGUỒN CHÂN LÝ — đọc kỹ trước khi làm bất cứ gì:
- docs/EXECUTION_STRATEGY.md  (bảng nhánh, dependency graph, 4 phase, quy ước git/PR)
- docs/API_CONTRACT.md        (hợp đồng API — mọi agent phải tuân thủ tuyệt đối)
- docs/ARCHITECTURE.md        (thiết kế chi tiết)
- docs/agent-prompts/*.md     (brief của từng agent con)

TÌNH TRẠNG GIT: baseline docs đang ở nhánh `docs`, nhánh `main` trống. Việc ĐẦU TIÊN:
đưa baseline lên `main` (merge/fast-forward `docs` → `main`); mọi nhánh feat/* branch ra từ `main`.

NHIỆM VỤ — thực thi đúng 4 phase trong EXECUTION_STRATEGY:
- Phase 0: dựng feat/foundation theo docs/agent-prompts/00-foundation.md. Tự kiểm DoD
  (backend lên, /api/health ok, /api/chart ra stub đúng schema; frontend lên). Merge vào main.
- Phase 1 (SONG SONG): mỗi nhánh backend-astrology / backend-geocoding /
  backend-interpretation / frontend-scaffold-form → dispatch MỘT agent con, mỗi agent
  chạy trong git WORKTREE riêng (isolation), nhận đúng nội dung file prompt tương ứng.
  Chờ xong, review, merge lần lượt vào main.
- Phase 2 (SONG SONG): tương tự cho backend-api / frontend-chart / frontend-interpretation.
- Phase 3: chạy e2e theo ARCHITECTURE §7 (chạy backend + frontend, kiểm lá số + luận giải).

LUẬT BẮT BUỘC:
- Mỗi agent con CHỈ sửa file trong mục "Chỉ được tạo/sửa" của prompt nó; không đụng file ngoài phạm vi.
- KHÔNG sang phase sau khi phase trước chưa merge xong và đạt DoD.
- Không tự merge PR theo kiểu bỏ qua review — sau mỗi phase, tóm tắt cho tôi (đã merge gì + kết quả test) rồi mới đi tiếp.
- Trước khi tới phần luận giải (backend-interpretation + Phase 2/3), HỎI tôi
  ANTHROPIC_API_KEY và AI_MODEL để điền vào backend/.env. KHÔNG commit .env.

Bắt đầu: đọc docs, rồi trình bày kế hoạch thực thi ngắn gọn cho tôi xác nhận TRƯỚC khi dispatch agent đầu tiên.
```

---

## Cách vận hành & lưu ý

- **Song song an toàn:** mỗi agent con chạy trong **git worktree riêng** (Claude Code hỗ trợ `isolation: worktree`), nên các agent trong cùng một phase sửa file đồng thời mà không giẫm chân nhau. [`API_CONTRACT.md`](API_CONTRACT.md) giữ cho backend và frontend khớp nhau dù làm độc lập.
- **Orchestrator sẽ hỏi bạn:** `ANTHROPIC_API_KEY` + `AI_MODEL` (cho `api.anthropic.com` hoặc endpoint Anthropic-compatible) trước khi build phần luận giải. Chuẩn bị sẵn.
- **Gate theo phase:** dừng sau mỗi phase để bạn duyệt — tránh chạy lố.

## Hai biến thể

- **Fan-out tự động, bài bản hơn:** thêm từ khoá **`workflow`** vào đầu prompt (vd *"Dùng workflow để điều phối…"*) → dùng harness Workflow chạy nhiều agent xác định theo pipeline. Tốn token hơn.
- **Kiểm soát tay, đơn giản:** không cần orchestrator — mở **mỗi agent một session riêng**, dán thẳng nội dung `docs/agent-prompts/NN-*.md` tương ứng, tự merge giữa các phase.
