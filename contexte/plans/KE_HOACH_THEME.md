# KẾ HOẠCH: gom màu giao diện thành biến và thêm bộ chọn bảng màu

**Ngày lập:** 25/10/2026 · **Trạng thái:** ✅ anh/chị đồng ý đề xuất 2 bước (25/10); chạy bằng `/pipeline ui-theme-tokens`.

## 1. Hiện trạng

- Chỉ có một template nền tối, bám bố cục của `sources/template_demo/` (đen obsidian, nhấn cyan và indigo).
- Màu nằm ở hai nơi:
  - `.streamlit/config.toml`: 6 màu cho các thành phần sẵn có của Streamlit.
  - Khối CSS trong `src/system/app/streamlit_app.py`: **167** mã hex (29 màu khác nhau) và **182** giá trị `rgba(...)`, gõ thẳng vào CSS, không có biến dùng chung.
- Biểu đồ Altair (hàm `dark()`) cũng ghi cứng màu.

## 2. Mục tiêu

| Bước | Nội dung | Tiêu chí |
|---|---|---|
| B1 | Gom màu thành khoảng 10–14 biến CSS khai báo ở `:root` (nền, mặt thẻ, viền, chữ chính, chữ phụ, nhấn 1, nhấn 2, thành công, cảnh báo, lỗi…). `rgba` dùng biến với độ trong suốt. Altair đọc cùng bộ giá trị. Có thể giữ màu riêng của 10 nhãn chuyên mục làm nhóm biến riêng | Giao diện **không đổi**: ảnh chụp 4 trang trước và sau giống nhau, sai khác chỉ ở mức điểm ảnh khử răng cưa |
| B2 | Bảng màu là các bộ giá trị biến; thêm ô chọn ở thanh bên, ghi nhớ lựa chọn trong `st.session_state`. 3 bộ (chốt 25/10): **Tối cyan** (hiện tại, mặc định), **Tối xanh lục** và **Tối cam** (theo 2 mẫu HTML anh/chị gửi, xem `contexte/handoff/ui-theme-tokens/00_dau_vao.md`), **Sáng**. Tổng cộng 4 bảng | Mỗi bảng màu đạt tương phản WCAG AA (chữ ≥ 4,5:1; nút chính ≥ 4,5:1), đo bằng `contrast.py` |

## 3. Rủi ro đã biết

- **Bảng màu sáng và widget của Streamlit:** `config.toml` đặt `base = "dark"`. Streamlit không đổi theme của widget sẵn có lúc đang chạy, nên ô chọn, popover, `st.dataframe` có thể vẫn tối khi chọn bảng "Sáng". Cần architect đánh giá cách làm: CSS ghi đè, hoặc chấp nhận giới hạn, hoặc bỏ bảng "Sáng".
- Nền sáng trái với quy ước "Giao diện Streamlit (nền tối)" trong `CLAUDE.md`. Nếu giữ bảng "Sáng" thì sửa quy ước thành "mặc định nền tối".
- `streamlit_app.py` đang có khoảng 680 dòng sửa chưa commit. Pipeline sẽ chụp bản sao file trước mỗi lượt Codex.

## 4. Cách làm

- `/pipeline ui-theme-tokens` chạy đủ 5 bước: architect (vì có rủi ro bảng "Sáng") → spec-writer → developer (Codex) → code-reviewer ∥ tester.
- Có thể tách B1 và B2 thành 2 lượt developer, để B1 được kiểm "không đổi giao diện" trước khi thêm bảng màu.
- Không đổi bố cục, không đổi số liệu, không đụng CSDL.

## 5. Kết quả (dừng 26/10 theo yêu cầu anh/chị)

- **B1 xong:** `src/system/app/theme.py`; màu gom thành 104 biến theo vai trò; Tối cyan giống hệt giao diện cũ (8/8 AC, đã kiểm ảnh và font).
- **B2 đã áp vào code nhưng chưa đạt** (9/13 AC): có 4 bảng và ô chọn "Bảng màu"; Tối cyan, Tối xanh lục, Tối cam dùng được; bảng Sáng còn lỗi (ô nhập, selectbox, pills, segmented vẫn tối, chữ ô nhập khó đọc). Thanh `st.progress` có thể trông như đầy ở cả 4 bảng (S1 bắt nhầm rãnh). Chi tiết và bộ chọn đúng cho Streamlit 1.66: `contexte/handoff/ui-theme-tokens/04_review_b2.md`, `05_kiem_thu_b2.md`.
- **Hoàn tác về B1** (nếu cần): chép `contexte/handoff/ui-theme-tokens/logs/theme.before_b2.py` → `src/system/app/theme.py` và `logs/streamlit_app.before_b2.py` → `src/system/app/streamlit_app.py`, rồi khởi động lại Streamlit.

