# 03_trien_khai_b2 · ui-theme-tokens

**Agent:** developer (điều khiển Codex) · **Ngày:** 26/10/2026 · **Lượt:** B2

## Đầu vào
02_dac_ta.md (B2, mục 3, 4.2, 4.3, 5), 01_kien_truc.md, ADR-0001, 00_dau_vao.md, 04_review_b1fix.md, theme.py hiện tại. Bản chụp: `logs/theme.before_b2.py`, `logs/streamlit_app.before_b2.py`.

## File Codex đã sửa (đúng 2 file nguồn; `git status --porcelain` không đổi so với `logs/status_before_b2.txt`)
- `src/system/app/theme.py`: thêm `DARK_GREEN`, `DARK_ORANGE`, `LIGHT`; `PALETTES` 4 khóa; khóa `light` (False ở 3 bảng tối, True ở Sáng); `SHARED_B2` (S1, S2); `LIGHT_CSS` (L1-L15); `css()` nối SKELETON + SHARED_B2 + (LIGHT_CSS nếu `light`); `:hover` nút chính dùng `var(--t2v-btn-primary-fg)`.
- `src/system/app/streamlit_app.py`: đúng 3 chỗ (a) `name = st.session_state.get("t2v_palette", theme.DEFAULT)` + `st.html(theme.css(name))` ở đầu, (b) `theme.heat(name)`, `theme.chart(..., name)`, (c) `st.selectbox("Bảng màu", list(theme.PALETTES), key="t2v_palette")` sau khối "Kiến trúc hệ thống".
- Diff: `logs/03_codex_b2.diff`. Codex: `codex_prompt_b2.md`, `codex_last_b2.md`, lần 2 `codex_prompt_b2_lan2.md`, `codex_last_b2_lan2.md` (sửa bg-glow Tối cam), events/stderr `_b2`, `_b2_lan2` trong `logs/`.

## AC B2 đã làm (kiểm tĩnh; AC cần trình duyệt do tester)
| AC | Trạng thái |
|---|---|
| B2-AC-1 | Làm, assert qua `logs/b2_check.py` (4 khóa đúng thứ tự, cùng tập khóa, 104 biến mỗi bảng) |
| B2-AC-2 | Làm; spot-check giá trị XL/Cam/Sáng khớp mục 3, không lệch. Chưa so toàn bộ từng ô bằng script riêng |
| B2-AC-3 | Một phần: `css("Tối cyan")` bỏ SHARED_B2 == `css` B1 từng ký tự (True). Ảnh do tester |
| B2-AC-5 | Chữ nút chính dùng `btn-primary-fg` ở cả thường và :hover (XL `#060D0B`, Cam `#0B090E`). Cần Playwright |
| B2-AC-6 | `color: var(--t2v-faint)` đúng 1 lần; `faint` XL = `#94A3B8` |
| B2-AC-7 | Tối cam: note-fg `#38BDF8`, a1 `#FB923C`, warn `#FBBF24`, bad `#FB7185`, a2 `#FFB783` khác nhau từng đôi |
| B2-AC-8 | Đã thêm ô chọn; kiểm hành vi cần tester |
| B2-AC-9..13 | Thuộc tester |

## Kết quả kiểm
- `py_compile` theme.py, streamlit_app.py: OK.
- `logs/b2_check.py`: in OK. Mọi biến `var(--t2v-*)` đều khai báo ở cả 4 bảng; mỗi bảng đúng 1 `--t2v-bg:`; SKELETON/SHARED_B2/LIGHT_CSS không chứa hex/rgba/rgb(số).
- `logs/b1_equiv_check.py` báo "giống hệt CSS gốc: False" CHỈ vì SHARED_B2 (S1, S2) thêm vào; đã thay bằng `b2_check.py` (loại SHARED_B2 thì giống hệt). Script B1 không sửa.
- Lỗi đã sửa ở lần 2: `bg-glow` Tối cam tham chiếu biến không khai báo `--t2v-a2-700-rgb`; đã đổi sang màu cố định theo spec.

## Cần khởi động lại Streamlit?
Có thể không với `streamlit_app.py`, nhưng `theme.py` là module import: nên khởi động lại (`scripts/run-app.sh`). Không sửa search.py/classify.py.

## Việc mở
- **Bộ chọn chưa xác minh DOM** (frontend đóng gói, Codex không có trình duyệt): L1-L15, S1 (`[data-testid="stProgress"] [role="progressbar"] > div`), S2, rãnh progress (L12: `[data-testid="stProgress"] > div > div`), alert L13/L14. Tester xác minh bằng Playwright `evaluate` và báo bộ chọn thật.
- L13/L14: quy tắc đặt `color` note-fg/warn lên `stAlertContent*` (chữ) và `svg`; nếu chữ thân alert ra màu icon thay vì `note-text`/`warn-text` thì cần sửa bộ chọn.
- L7: mục đang chọn có hai quy tắc; kiểm hover/đang trỏ bàn phím.
- Tester đo P1-P17 cho Tối xanh lục, Tối cam, Sáng (mọi giá trị "chưa đo"), đặc biệt: P11 nút chính hai đầu gradient (XL `#060D0B` trên `#2DD4BF`; Cam `#0B090E` trên `#FFB783`; Sáng chữ trắng trên `#0E7490`..`#4338CA`), P12 `a1-text` trên seg-active-bg, P13, P14 (11 nhãn Sáng), P15 `selection-fg`/`neon`, P16 (placeholder, listbox, alert, spinner/progress ở Sáng), P17 heatmap.
- Chạy `logs/b2_check.py` từ thư mục gốc để lặp lại kiểm tĩnh.
