# 03_trien_khai_b1fix2 · ui-theme-tokens (vòng B1-fix2)

**File Codex đã sửa:** `src/system/app/theme.py`, `logs/b1_equiv_check.py` (đúng phạm vi). `git status --porcelain` không đổi so với trước khi chạy.

## Đã làm (theo codex_last_b1fix2.md và diff `logs/03_codex_b1fix2.diff`)
- N1: thêm lại `warn`, `warn-text`, `warn-500-rgb`, `warn-deep-rgb`; checker có `RESERVED_B2`.
- N2: hằng `DARK_CYAN`, `PALETTES = {"Tối cyan": DARK_CYAN}`.
- N3: `RGB_KEYS` (9 khóa); `_root` chỉ sinh `-rgb` cho khóa này; `ValueError` nếu không phải hex 6 ký tự. Số biến 132 xuống 104.
- N4: helper `_palette(name)` dùng ở `css`, `chart`, `heat`.
- N5: `bg-glow` và `btn-primary-bg` ghi literal theo mục 3.4.
- N6, N7: comment vào docstring `_root`; PEP 8.

## Kết quả
- py_compile: đạt.
- `.venv-exp/bin/python contexte/handoff/ui-theme-tokens/logs/b1_equiv_check.py`:
```
@import đứng trước :root: True
Mỗi biến CSS khai báo đúng một lần: True
Mọi biến dùng đều khai báo: True
Khóa palette không được SKELETON/streamlit_app.py dùng: []
CSS sau khi giải var() giống hệt CSS gốc: True
Số biến: 104 | CSS chuẩn hóa: 24429 / 24429
```

## Việc mở
- `btn-primary-bg` dùng literal hex nên `a2-700` không còn được SKELETON dùng; Codex đã cho checker bỏ qua khóa này (giữ khóa theo mục 3). Reviewer nên xác nhận.
- Chưa khởi động lại Streamlit (theme.py được import bởi streamlit_app.py; nên restart khi kiểm thử).
