# Agent 06 — Frontend Chart Wheel & Positions Table

> **Phase 2 · Nhánh `feat/frontend-chart` · Phụ thuộc: `feat/frontend-scaffold-form` đã merge.**

## Vai trò & mục tiêu
Bạn là Frontend Developer chuyên visualization. Mục tiêu: vẽ **lá số hình tròn** bằng `@astrodraw/astrochart` từ `chart_data`, và **bảng vị trí** hành tinh. Gắn vào khu vực placeholder mà Agent 04 đã chừa trong `App.tsx`.

## Bối cảnh (đọc trước khi code)
- `docs/API_CONTRACT.md` §3 — đặc biệt khối `chart_data` (`planets: {Sun:[lon],...}`, `cusps:[12]`) và bảng symbol/tên VI.
- `docs/ARCHITECTURE.md` §4 (Frontend / ChartWheel).
- `frontend/src/types.ts` — `ChartResponse`, `PlanetPosition`.
- Lib: [`@astrodraw/astrochart`](https://github.com/AstroDraw/AstroChart) — cần `npm install @astrodraw/astrochart`.

## Nhánh git
Tạo `feat/frontend-chart` từ `main` (sau khi nhánh 04 merge).

## Chỉ được tạo/sửa
- `frontend/src/components/ChartWheel.tsx`
- `frontend/src/components/PositionsTable.tsx`
- `frontend/package.json` (chỉ để **thêm** dependency `@astrodraw/astrochart`)
- gắn 2 component này vào chỗ placeholder trong `App.tsx` (sửa tối thiểu, không đụng logic form của Agent 04)

## KHÔNG đụng vào
`api.ts`, `types.ts`, `BirthForm.tsx`, `PlaceAutocomplete.tsx`, `Interpretation.tsx`, toàn bộ backend.

## Yêu cầu kỹ thuật
1. **`ChartWheel`** (prop: `chart: ChartResponse`):
   ```ts
   import { Chart } from '@astrodraw/astrochart';
   // trong useEffect (sau khi div #chart mounted, và mỗi khi chart đổi):
   const c = new Chart('chart', 700, 700);
   const radix = c.radix(chart.chart_data);  // { planets, cusps }
   radix.aspects();                           // vẽ đường nối góc hợp
   ```
   - Render vào `<div id="chart" />`. Dọn dẹp/redraw khi prop đổi (xóa nội dung div trước khi vẽ lại để tránh chồng SVG).
   - Đảm bảo keys trong `chart_data.planets` khớp tên astrochart (Sun, Moon, Mercury, Venus, Mars, Jupiter, Saturn, Uranus, Neptune, Pluto) — backend đã trả đúng.
2. **`PositionsTable`** (prop: `chart`): bảng các hành tinh với cột: Symbol + Tên (VI) | Cung (VI) | Độ (`deg_in_sign` làm tròn) | Nhà | Nghịch hành (✓ nếu retrograde). Thêm dòng Ascendant & MC từ `angles`. Có thể thêm bảng/nhãn aspects.
3. Giao diện tiếng Việt, gọn gàng (Tailwind). Lá số canh giữa, responsive cơ bản.

## Tiêu chí chấp nhận
- [ ] Sau khi submit form, lá số hình tròn hiển thị đủ 12 cung, 12 nhà, 10 biểu tượng hành tinh và các đường aspect ở giữa.
- [ ] Bảng vị trí khớp dữ liệu chart (cung/độ/nhà/nghịch hành) + có Asc/MC.
- [ ] Đổi dữ liệu (submit lại) → lá số vẽ lại sạch (không chồng SVG cũ).
- [ ] `npm run build` không lỗi type.

## Cách test
```powershell
cd frontend
npm install
npm run dev     # submit form, kiểm tra lá số + bảng
npm run build
```

## Quy trình git / PR
Push `feat/frontend-chart`, PR vào `main`, kèm mô tả/ảnh lá số render được + xác nhận build sạch.
