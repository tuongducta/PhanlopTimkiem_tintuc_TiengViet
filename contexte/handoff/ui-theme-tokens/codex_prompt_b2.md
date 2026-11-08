# Nhiệm vụ B2 (ui-theme-tokens): thêm 3 bảng màu, CSS ghi đè bảng Sáng, ô chọn bảng màu

Chạy từ thư mục gốc dự án. ĐỌC TRƯỚC (chỉ đọc): `contexte/handoff/ui-theme-tokens/02_dac_ta.md` (mục 2, 3.1-3.5, 4.2, 4.3, 5 và các AC B2-AC-1..13), `01_kien_truc.md` (Q3, Q4), `00_dau_vao.md`, `contexte/decisions/ADR-0001-bang-mau-sang-css-ghi-de.md`, và `src/system/app/theme.py` hiện tại.

## File được phép sửa (KHÔNG sửa file khác, KHÔNG tạo file mới)
1. `src/system/app/theme.py`
2. `src/system/app/streamlit_app.py` CHỈ 3 chỗ:
   (a) dòng ~46: trước đó thêm `name = st.session_state.get("t2v_palette", theme.DEFAULT)` rồi `st.html(theme.css(name))` thay `theme.css(theme.DEFAULT)`; vẫn là phần tử st đầu tiên.
   (b) dòng ~562 và ~570: `theme.heat(name)` và `theme.chart(..., name)` thay `theme.DEFAULT`.
   (c) thêm `st.selectbox("Bảng màu", list(theme.PALETTES), key="t2v_palette")` ở cuối thanh bên, ngay sau khối st.html "Kiến trúc hệ thống" (sau dòng ~769, trước `PAGES[page][0]()`), cùng cấp thụt lề trong `with st.sidebar`.

## Việc cần làm trong theme.py
1. `PALETTES` có đúng 4 khóa theo thứ tự: "Tối cyan", "Tối xanh lục", "Tối cam", "Sáng". Thêm khóa `'light': False` vào DARK_CYAN (giá trị Tối cyan khác giữ NGUYÊN, để css("Tối cyan") giống hệt B1). Hai bảng tối viết `{**DARK_CYAN, ...}` chỉ ghi khóa khác; bảng Sáng viết ĐỦ khóa (`'light': True`). Giá trị đúng bảng mục 3 của 02_dac_ta.md (3.1 nền/chữ, 3.2 nhấn, 3.3 nghĩa, 3.4 biến ghép, 3.5 nhãn chuyên mục + heatmap). Chú ý: `a1-500`, `neon`, `a2`... đã nằm trong RGB_KEYS; kiểm tra `bg-rgb` v.v. vẫn sinh đúng. Mọi hex 6 ký tự in hoa. Các biến ghép của bảng Sáng/Tối cam (bg-glow, nav-active-bg, logo-bg, btn-primary-*, seg-active-bg, shadow-*) theo bảng 3.4 (ô "= công thức" nghĩa là giữ giá trị của DARK_CYAN). Nhãn chuyên mục Sáng theo bảng 3.5. Heatmap theo 3.5. Giá trị ghi "chưa đo" vẫn dùng đúng như spec.
2. Tách ngữ nghĩa theo Q4: Tối cam: note-* tông sky, bad giữ #FB7185, a2 cam nhạt (không dùng rose ngoài bg-glow). Ba nhóm note/mark/score/warn/bad không dùng a1/a2 trong SKELETON (đã đúng từ B1; không phá).
3. `LIGHT_CSS` (hằng chuỗi) theo mục 4.2, bộ chọn L1..L15, chỉ nối vào css() khi `palette.get("light")` là True. `SHARED_B2` (hằng chuỗi) theo mục 4.3: S1 (phần tô st.progress: `background: var(--t2v-a1)`) và S2 (`[data-baseweb="select"] > div:focus-within { border-color: var(--t2v-a1) !important; }`), nối vào css() cho cả 4 bảng. Thứ tự: `<style>` + FONTS_IMPORT + :root + SKELETON + SHARED_B2 + (LIGHT_CSS nếu light) + `</style>`. Không dùng f-string/.format trên CSS. Không chứa hex/rgba/rgb(số) trong SKELETON, SHARED_B2, LIGHT_CSS: mọi màu qua var(--t2v-...) hoặc rgb(var(--t2v-...-rgb) / a).
   Bộ chọn gợi ý trong spec cần đối chiếu với DOM thật của Streamlit trong `.venv-exp` (đọc mã nguồn tĩnh frontend trong `.venv-exp/lib/python3.11/site-packages/streamlit/static` bằng grep khi cần data-testid như stProgress, stAlertContentInfo, stSpinner, stExpander, stSidebarCollapseButton). Bạn không có mạng/trình duyệt, nên bộ chọn nào không xác nhận được thì vẫn đưa vào theo spec và ghi rõ trong comment "chưa xác minh DOM" để tester kiểm. L5 phải dùng :has(ul[role="listbox"]) để không đụng tooltip.
   L8 mục chọn: nền `rgb(var(--t2v-a1-deep-rgb) / .6)`, chữ `var(--t2v-a1-text)`.
4. Nút chính: trạng thái `:hover` trong SKELETON phải dùng `color: var(--t2v-btn-primary-fg)` (hiện còn chữ trắng cứng). Kiểm tra mọi trạng thái của nút chính (normal, hover, focus, active) dùng biến này; đừng đổi bộ chọn khác. Tối cyan vẫn #FFFFFF nên không đổi giao diện.
5. Cuối file thêm assert/kiểm tra khi import: `assert list(PALETTES) == [...]` và tất cả bảng cùng tập khóa.
6. Comment tiếng Việt giải thích VÌ SAO. Không đổi config.toml, bố cục, font, số liệu, logic khác.

## Luật
- Không chạy schema.sql, sync_manticore.py, benchmark; không cài thư viện; không git commit; không sửa `sources/`, `.streamlit/config.toml`.
- Tự kiểm: `.venv-exp/bin/python -m py_compile src/system/app/theme.py src/system/app/streamlit_app.py` và `.venv-exp/bin/python contexte/handoff/ui-theme-tokens/logs/b1_equiv_check.py` (nếu script này báo lỗi chỉ vì khóa B2 mới thì bỏ qua và nói rõ trong báo cáo, KHÔNG sửa script).
- Cuối cùng báo cáo ngắn: các lệch khỏi spec (nếu có), bộ chọn nào chưa xác minh DOM.
