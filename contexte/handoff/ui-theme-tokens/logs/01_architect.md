# Log · Bước 1/4 · architect · ui-theme-tokens

| Trường | Giá trị |
|---|---|
| Bắt đầu | 25/10/2026 16:48 |
| Kết thúc | 25/10/2026 khoảng 16:55 (agent bị ngắt do hết hạn mức phiên, lỗi 429) |
| Trạng thái | xong (26/10, sau khi nhắn tiếp agent ghi ADR) |
| Người duyệt | anh/chị, chọn "Duyệt" tại phiếu bước 1/4 (cổng 0: đủ 5 bước) |
| Transcript gốc | `01_architect.transcript.jsonl` |

## Phiếu duyệt
```
Đầu vào:     00_dau_vao.md, KE_HOACH_THEME.md, streamlit_app.py, config.toml (chỉ đọc)
Sẽ làm:      tổ chức biến màu; cách đổi bảng màu lúc chạy; cách xử lý bảng Sáng khi base=dark (≤3 phương án, chọn 1); chia B1/B2 thành lượt Codex; ADR nếu cần
Sẽ sửa file: chỉ 01_kien_truc.md (+ ADR trong contexte/decisions/)
Không làm:   sửa src/, đổi bố cục, font, số liệu
```

## Lời gọi (tóm tắt)
Ra 6 quyết định: tổ chức biến màu; cơ chế đổi bảng lúc chạy; xử lý bảng Sáng khi `base="dark"` (≤ 3 phương án); ràng buộc tương phản; chia lượt Codex; quy ước `CLAUDE.md`. Ghi ADR nếu quyết định lớn. Điều phối nhắn thêm (16:50): có bảng thứ 4 Tối cam và cần tách biến ngữ nghĩa cho cảnh báo, lỗi, tô sáng.

## Kết quả (đọc từ 01_kien_truc.md)
- **Q1:** biến 3 tầng (ngữ nghĩa `--t2v-*`, biến ghép gradient/shadow, nhóm nhãn chuyên mục). Alpha dùng biến kênh `rgb(var(--x-rgb) / a)` để B1 ra đúng giá trị `rgba` cũ.
- **Q2:** module mới `src/system/app/theme.py` (`PALETTES`, `css()`, `chart()`, `heat()`). Ô chọn `st.selectbox` ở cuối thanh bên. `st.html(css)` là phần tử đầu tiên của trang.
- **Q3:** chọn phương án A: giữ `base="dark"`, bảng Sáng ghi đè CSS. Giới hạn chấp nhận: `st.dataframe` (canvas), icon đang chạy, tooltip vẫn tối. Ở 3 bảng tối, vòng focus, progress và spinner còn theo primary cyan nếu không ghi đè.
- **Q4:** ngưỡng tương phản theo từng bảng. Nút chính Tối xanh lục và Tối cam dùng chữ tối. Không dùng `#64748B` cho chữ.
- **Q5:** B1 (`theme.py` + `streamlit_app.py`, giao diện không đổi) và B2 (3 bảng thêm + ô chọn). Không sửa `config.toml`.
- **Q6:** `CLAUDE.md` cần đổi thành "mặc định nền tối" (việc của điều phối và anh/chị).

## File thay đổi
- Mới: `contexte/handoff/ui-theme-tokens/01_kien_truc.md`, `contexte/decisions/ADR-0001-bang-mau-sang-css-ghi-de.md` (trạng thái: đề xuất, chờ duyệt ở bước spec).
- So `git status --porcelain` với mốc trước khi chạy: chỉ thêm `contexte/decisions/`; không có thay đổi nào trong `src/`.
