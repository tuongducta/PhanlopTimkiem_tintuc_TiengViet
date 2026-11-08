# 03_trien_khai_b1 · ui-theme-tokens

**Agent:** developer (điều khiển Codex CLI) · **Ngày:** 26/10/2026 · **Vòng:** B1 (Codex chạy 5 lần, xem "Quá trình")

## Đầu vào
- File đã đọc: `02_dac_ta.md` (phần B1), `01_kien_truc.md` (Q1, Q2, Q5), `logs/streamlit_app.before_b1.py`.
- Phạm vi được duyệt: chỉ `src/system/app/theme.py` (mới) và `src/system/app/streamlit_app.py`.

## Quyết định / Nội dung chính
Quá trình Codex (prompt/kết quả từng lần: `codex_prompt_b1*.md`, `codex_last_b1_lan*.md`, `logs/03_codex_events_b1*.jsonl`):
1. Lần 1: Codex thoát mã 0 nhưng không ghi file (lệnh rỗng).
2. Lần 2: ghi file nhưng sai (biến `heat-*`, `shade-*` chưa khai báo; `.stApp` dùng nhầm biến; 197 khóa vô nghĩa).
3. Lần 3, 4: bỏ `shade-*`, còn 27 quy tắc lệch do ánh xạ tay nhầm kênh rgb.
4. Lần 5 (`codex_prompt_b1_fix3.md`): dựng lại bằng cách tra theo giá trị. Kết quả đạt.
Điều phối thêm hai script kiểm chỉ đọc: `logs/b1_equiv_check.py` (giải biến rồi so với CSS cũ), `logs/b1_rule_diff.py` + `logs/b1_rule_diff_report.txt`.

Kết quả: `theme.py` có `PALETTES` (1 khóa "Tối cyan", 155 khóa, `:root` 167 biến), `DEFAULT`, `SKELETON`, `css`, `chart`, `heat`. `streamlit_app.py` gọi `st.html(theme.css(theme.DEFAULT))`, heatmap dùng `theme.heat`, biểu đồ dùng `theme.chart`, hai style nội dòng dùng `var()`, comment dòng 44 đã sửa, xóa `dark()`.

## Tiêu chí nghiệm thu (AC)
| AC | Mô tả | Cách kiểm | Trạng thái |
|---|---|---|---|
| B1-AC-1 | theme.py đúng giao diện; 2 file biên dịch | py_compile + `import theme` (1 khóa, DEFAULT, css, heat) | đã làm, qua |
| B1-AC-2 | Không còn màu gõ thẳng | grep streamlit_app.py: **0 dòng**; regex trên `SKELETON`: **0** | đã làm, qua |
| B1-AC-3 | `:root` đúng giá trị Tối cyan | `b1_equiv_check.py`: CSS đã giải biến **GIỐNG HỆT** CSS cũ (24.587 ký tự), 0 biến chưa khai báo. Chưa đọc bằng Playwright | đã làm (đối chiếu tĩnh); tester đo trình duyệt |
| B1-AC-4 | Ảnh trước/sau | chưa chụp | tester |
| B1-AC-5 | Kết quả ui-contrast-fix | chưa chụp | tester |
| B1-AC-6 | 1 khối CSS theme | `css()` có đúng 1 `--t2v-bg:`; kiểm DOM chưa chạy | đã làm (tĩnh); tester kiểm DOM |
| B1-AC-7 | Đúng phạm vi | `logs/03_codex_b1.diff` (333 dòng thay đổi); `git status` chỉ thêm `theme.py`; sha256 `config.toml` vẫn `e1a61c884616…`. Diff chỉ gồm khối CSS, `st.html`, `dark()`, heatmap, 2 style nội dòng, `import theme`, comment | đạt |
| B1-AC-8 | Xóa log kiểm thử | chưa chụp ảnh nên chưa sinh dòng log; mốc search_log 9/2, classify_log 104/72 | tester |

## Đầu ra
- File đã tạo: `src/system/app/theme.py`. File đã sửa: `src/system/app/streamlit_app.py`. Không có file nào ngoài phạm vi.
- py_compile hai file: **qua**.
- grep hex/rgba trong `streamlit_app.py`: **0**; trong `SKELETON`: **0**.
- Cần khởi động lại Streamlit (đổi cấu trúc nạp CSS và import mới).

## Việc mở cho bước sau
- Tester: chụp 8 ảnh so mốc `shots/b1-before/`, đọc `:root` bằng Playwright, kiểm 1 khối `<style>`, xóa log id > mốc.
- Codex đã tạo thêm biến ngoài bảng mục 3 (tên theo vai trò, ví dụ `glow-violet-rgb`): reviewer nên rà tên khóa và các khóa trùng giá trị trước B2.
- `__pycache__` trong `src/system/app` do kiểm tra tạo ra (đã bị `.gitignore` bỏ qua).

## Cách kiểm tra
- `.venv-exp/bin/python contexte/handoff/ui-theme-tokens/logs/b1_equiv_check.py` (phải in `GIỐNG HỆT: True`).
- `.venv-exp/bin/python -m py_compile src/system/app/theme.py src/system/app/streamlit_app.py`.
