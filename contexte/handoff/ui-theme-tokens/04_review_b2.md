# 04_review_b2 · ui-theme-tokens

**Agent:** code-reviewer (phiên điều phối chép kết quả agent trả về) · **Ngày:** 26/10/2026 · **Lượt:** B2

**Cách kiểm:**
- Chạy lại `logs/b2_check.py`: OK. `git status` không đổi.
- Đọc bundle frontend Streamlit 1.66.0 (`.venv-exp/.../streamlit/static/static/js/`) để xác minh DOM.
- Xem ảnh `shots/b2-sang/` và các log `shots/b2-*.log` do tester chụp.

**DOM của Streamlit 1.66.0:** không còn `data-baseweb`.
- Selectbox: `data-testid="stSelectbox"`. Danh sách thả xuống: `stSelectboxVirtualDropdown` (`div[role=listbox]` > `div[role=option]`), trạng thái mục ghi bằng `data-focused`, `data-hovered`, `aria-selected`.
- Progress: `stProgress` > `[role=progressbar]` > `stProgressBarTrack` > div (phần tô).
- Alert: `stAlert` > `stAlertContainer` (nền, màu) > `stAlertContent{Info|Warning}` > `stMarkdownContainer`.

| # | Mức | File:dòng | Phát hiện | Đề xuất |
|---|---|---|---|---|
| 1 | Nghiêm trọng | theme.py:504 (S1) | Bộ chọn khớp **rãnh** `stProgressBarTrack`, không khớp phần tô. Thanh tiến độ trông như đầy 100% ở cả 4 bảng, **kể cả Tối cyan** | `[data-testid="stProgressBarTrack"] > div { background: var(--t2v-a1) }` |
| 2 | Nghiêm trọng | theme.py:480-499 và khung 230-233 | Quy tắc `[data-baseweb=...]` không khớp gì ở 1.66, nên ô nhập ở bảng Sáng vẫn nền tối, trong khi chữ gõ vào đã đổi sang tối. Chữ không đọc được (`shots/b2-sang/search-zzqxw.png`) | Viết lại theo testid thật: `stTextAreaRootElement`, `stTextInputRootElement`, `stSelectbox > div > div`. Sửa luôn khung B1 ở dòng 230-233 |
| 3 | Lớn | theme.py:483-489, 505 (L3–L8, S2) | `ul/li`, `popover`, `select` của BaseWeb không còn. Danh sách thả xuống và viền focus không đổi màu | Dùng `stSelectboxVirtualDropdown` và `[role=option]` với `data-hovered`, `data-focused`, `aria-selected`. S2 dùng `stSelectbox :focus-within` |
| 4 | Lớn | theme.py:488 (L7) | Vế `:not([data-selected])` làm L7 có specificity cao hơn L8, nên nền mục đang chọn không hiện | Bỏ vế `:not`; L7 dùng `data-focused` và đặt trước L8 |
| 5 | Lớn | theme.py:481 (L1) | Quy tắc chữ markdown áp toàn cục, ăn cả vào tooltip: chữ tối trên nền tooltip tối, tương phản khoảng 2:1 | Giới hạn trong `stMain` và `stSidebar`, hoặc loại trừ `stTooltipContent` |
| 6 | Lớn | theme.py:495-498 (L13, L14) | Đặt nền lên `stAlert`, trong khi nền thật ở `stAlertContainer`. `note-fg` tô cả chữ thân. App không có icon trong alert | `stAlertContainer:has(...)`; chữ thân `stAlertContent* stMarkdownContainer { color: note-text/warn-text }` |
| 7 | Lớn | theme.py:494 (L12) | Bộ chọn khớp cả nhãn lẫn rãnh progress | `[data-testid="stProgressBarTrack"] { background: rgb(ink / .08) }` |
| 8 | Lớn | spec 4.2, LIGHT_CSS | `st.pills` và `st.segmented_control` vẫn tối ở bảng Sáng; spec thiếu hai widget này | Thêm L16 cho `stButtonGroup`, cập nhật spec |
| 9 | Lớn | 03_trien_khai_b2 | Developer không xác minh bộ chọn trên DOM như spec yêu cầu, đẩy sang tester | Lượt sửa phải đối chiếu DOM và ghi bảng "bộ chọn thực dùng" |
| 10 | Nhỏ | theme.py:111, 138 | `bg-glow` của Tối xanh lục và Sáng tham chiếu token theo nghĩa (`ok-500`, `a1-500`) | Ghi literal theo mục 3.4 |
| 11 | Nhỏ | theme.py:479 | Comment là ghi chú tạm, không giải thích vì sao | Viết lại sau khi xác minh |
| 12 | Nhỏ | theme.py:130, 405 | Ở bảng Sáng, `sep` `#64748B` làm màu chữ của `.t2v-kpi .vl small`, tương phản khoảng 4,5 (sát ngưỡng) | Tester đo; dưới 4,5 thì mở task riêng |
| 13 | Đề xuất | streamlit_app.py:46 | Biến toàn cục `name` quá chung | Đổi thành `palette_name` |
| 14 | Đề xuất | theme.py:552-553 | Dùng `assert` ở cấp module | Chuyển sang script kiểm |

**Đạt:**
- Giá trị 3 bảng khớp mục 3 từng ô; Tối cam tách đúng nghĩa các màu.
- Nút chính Tối xanh lục và Tối cam dùng chữ tối ở cả trạng thái thường, hover và focus.
- `LIGHT_CSS` chỉ áp khi `light`; tên bảng lạ rơi về mặc định.
- `streamlit_app.py` chỉ đổi đúng 3 chỗ; ô chọn đúng vị trí.

| AC | Kết quả |
|---|---|
| 1, 2, 5, 6 | Đạt |
| 7, 8 | Đạt về mã (ảnh và hành vi để tester) |
| 3 | **Chưa đạt** (#1 progress ở Tối cyan) |
| 4 | **Chưa đạt** (#2 P3 ở bảng Sáng) |
| 10, 11 | **Chưa đạt** (#2–#8) |
| 9, 12, 13 | Để tester |

**Kết luận:** chưa đạt. Giá trị bảng màu và phần tích hợp đúng, nhưng nhiều bộ chọn trong `LIGHT_CSS` và `SHARED_B2` không khớp DOM của Streamlit 1.66 (react-aria, không còn BaseWeb). Cần một lượt sửa B2, trong đó developer xác minh bộ chọn trên DOM thật.
