# Nhiệm vụ Codex · ui-theme-tokens · lượt B1

Gốc dự án: thư mục hiện tại. Đọc trước: `AGENTS.md`, `.claude/rules/coding-style.md`, và các phần sau:
- `contexte/handoff/ui-theme-tokens/02_dac_ta.md`: mục 1–4.1 (hành vi, giao diện theme.py, bảng giá trị mục 3, đổi khung CSS) và phần "B1" trong "Tiêu chí nghiệm thu". CHỈ làm B1.
- `contexte/handoff/ui-theme-tokens/01_kien_truc.md`: Q1 (biến kênh `rgb(var(--x-rgb) / a)`), Q2.
- `src/system/app/streamlit_app.py` (bản hiện tại; bản chụp trước: `contexte/handoff/ui-theme-tokens/logs/streamlit_app.before_b1.py`).

## Mục tiêu
Gom toàn bộ màu của giao diện về `src/system/app/theme.py` (mới), chỉ với bảng "Tối cyan", sao cho giao diện hiển thị GIỐNG HỆT hiện tại (từng điểm ảnh).

## File được phép sửa/tạo (DUY NHẤT)
1. `src/system/app/theme.py` (tạo mới)
2. `src/system/app/streamlit_app.py`

Không sửa file khác, không tạo file mới nào khác (kể cả file kiểm thử trong repo; nếu cần thử thì chạy `python -c` tại chỗ). Không sửa `.streamlit/config.toml`, `search.py`, `classify.py`, `CAT_STYLE`, `ICONS`, truy vấn SQL, `sources/`.

## Việc cần làm (B1-AC-1..8, phần Codex làm được)
1. `theme.py`:
   - `PALETTES` chỉ có đúng 1 khóa `"Tối cyan"`, `DEFAULT = "Tối cyan"`.
   - Giá trị lấy đúng từ mục 3 của đặc tả (cột Tối cyan) và đúng các giá trị đang gõ trong CSS hiện tại. Hex viết đủ 6 ký tự, chữ in hoa. Quy tắc sinh `:root` theo mục 2 (khóa "+rgb" sinh thêm `-rgb`; khóa `-rgb` mang chuỗi "R G B"; biến ghép và biến nhãn chuyên mục `--t2v-cat-<tông>-fg|bg|bd` mang nguyên giá trị CSS; khóa `heat*` chỉ dùng trong Python).
   - `SKELETON`: khung CSS chuyển NGUYÊN từ streamlit_app.py (từ sau `<style>` đến trước `</style>`): giữ đúng bộ chọn, THỨ TỰ quy tắc và mọi giá trị không phải màu (kể cả `@import` font). Mọi mã hex và `rgba(...)` thay bằng `var(--t2v-…)` hoặc `rgb(var(--t2v-…-rgb) / a)` sao cho giá trị tính ra bằng cũ. SKELETON không được chứa `#RRGGBB`, `rgba(`, `rgb(<số>`.
   - Thêm các biến mới theo đặc tả khi cần (`logo-fg`, `ok-deep-rgb`, `btn-primary-bd-hover`, `shadow-inset`...) với giá trị = giá trị đang dùng, để B2 sau này đổi được. Nút chính dùng `--t2v-btn-primary-fg` cho cả trạng thái thường và `:hover`.
   - `css(name) -> str`: trả `"<style>" + ":root{…}" + SKELETON + "</style>"`. KHÔNG dùng f-string hay `.format` trên CSS vì CSS chứa `{}`; ghép bằng nối chuỗi/join.
   - `chart(chart, name)` thay `dark()` (cùng cấu hình Altair, màu lấy từ palette: nhãn/tiêu đề trục và chú giải = `text-2`, domain/tick/lưới = `grid`). `heat(name) -> dict` trả `{"range": [3 màu], "stroke", "text_hi", "text_lo"}` đúng giá trị heatmap hiện tại trong streamlit_app.py.
2. `streamlit_app.py`:
   - `import theme` (đường dẫn như các import cùng thư mục hiện có).
   - Xóa khối `CSS = """…"""` cũ; tại đúng vị trí đó gọi `st.html(theme.css(theme.DEFAULT))`. Sửa comment ngay trên khối (dòng ~44) thành câu trỏ tới `theme.py`, không ghi mã màu.
   - Xóa hàm `dark()`, thay chỗ gọi bằng `theme.chart(..., theme.DEFAULT)`. Heatmap lấy `range`, `stroke`, `text_hi`, `text_lo` từ `theme.heat(theme.DEFAULT)`.
   - 2 style nội dòng: `color:#94A3B8` thành `color:var(--t2v-text-2)`; `border-color:rgba(255,255,255,.1)` thành `border-color:rgb(var(--t2v-ink-rgb) / .1)`.
   - Không đổi gì khác (bố cục, font, số liệu, logic).
3. Kết quả: `grep -nE '#[0-9A-Fa-f]{3,8}\b|rgba\(|rgb\([0-9]' src/system/app/streamlit_app.py` ra 0 dòng (trừ trường hợp không thể tránh, như `CAT_STYLE`/`ICONS` không chứa hex; nếu còn dòng nào thì nêu rõ ở báo cáo cuối). `SKELETON` qua kiểm tra regex tương tự.

## Luật
- Comment tiếng Việt, giải thích VÌ SAO (ví dụ vì sao dùng biến kênh `-rgb`, vì sao không dùng f-string).
- Tên biến/hàm tiếng Anh. Đường dẫn tính từ `Path(__file__)`.
- Không chạy `schema.sql`, `sync_manticore.py`, benchmark. Không cài thư viện. Không git commit/add. Không chạy Streamlit.
- Không đụng CSDL.

## Tự kiểm
```
.venv-exp/bin/python -m py_compile src/system/app/theme.py src/system/app/streamlit_app.py
cd src/system/app && ../../../.venv-exp/bin/python -c "import theme,re; assert list(theme.PALETTES)==['Tối cyan'] and theme.DEFAULT=='Tối cyan'; theme.css('Tối cyan'); theme.heat('Tối cyan'); assert not re.search(r'#[0-9A-Fa-f]{3,8}\b|rgba\(|rgb\(\d', theme.SKELETON)"
```
(chạy `python -c` xong thì xóa `__pycache__` nếu nó nằm ngoài .gitignore.) Cuối cùng báo cáo ngắn: AC đã làm, số biến, chỗ chưa chắc.

## Bổ sung (lượt chạy lại)
Lần chạy trước bạn dừng mà chưa ghi file nào (lệnh rỗng). Lần này PHẢI ghi file thật. Gợi ý làm từng bước nhỏ, mỗi bước một lệnh:
1. Viết một script Python TẠM ở `/tmp/b1_convert.py` (ngoài repo) để: đọc khối CSS hiện tại trong streamlit_app.py, liệt kê mọi hex và rgba(...) duy nhất kèm số lần xuất hiện, và ánh xạ từng giá trị sang biến `var(--t2v-…)` hoặc `rgb(var(--t2v-…-rgb) / a)`; với màu không có trong bảng mục 3, tự đặt thêm một khóa có tên nghĩa (ví dụ `shade-1`) trong PALETTES với đúng giá trị cũ. Script sinh `src/system/app/theme.py` (PALETTES + SKELETON + hàm) và sửa streamlit_app.py. Nếu `/tmp` không ghi được, dùng `apply_patch` trực tiếp trên hai file được phép.
2. Chạy lệnh tự kiểm và sửa đến khi qua.
Nếu bị chặn quyền ghi, nêu rõ lệnh và lỗi trong báo cáo cuối thay vì dừng im lặng.
