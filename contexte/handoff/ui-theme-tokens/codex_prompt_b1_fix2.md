# Sửa lỗi B1 (vòng 2) · ui-theme-tokens

Đọc `contexte/handoff/ui-theme-tokens/codex_prompt_b1.md` (mục tiêu, luật, phạm vi file: CHỈ `src/system/app/theme.py` và `src/system/app/streamlit_app.py`). Bản `theme.py` hiện có chạy được nhưng SAI. Chạy kiểm tra của điều phối:

    .venv-exp/bin/python contexte/handoff/ui-theme-tokens/logs/b1_equiv_check.py

(file kiểm này chỉ đọc, KHÔNG sửa nó). Kết quả hiện tại: 4 biến dùng mà chưa khai báo (`--t2v-heat-text-hi`, `--t2v-heat-text-lo`, `--t2v-shade-hex-1`, `--t2v-shade-rgb-1`) và CSS giải biến KHÁC CSS cũ. Ví dụ `.stApp{background-color:var(--t2v-heat-text-hi)}` là nhầm: phải là `var(--t2v-bg)` (`#07090E`); `.t2v-bar{background:var(--t2v-heat-text-hi)}` cũng nhầm (xem giá trị gốc trong CSS cũ). Khóa `heat*` chỉ dùng trong Python, KHÔNG được xuất hiện trong SKELETON.

## Yêu cầu sửa
1. Làm `b1_equiv_check.py` in: `biến dùng mà chưa khai báo: []` và `GIỐNG HỆT: True`.
2. Thay bộ khóa tự đặt `shade-hex-N` / `shade-rgb-N` (111 khóa, nhiều khóa trùng giá trị, tên vô nghĩa) bằng khóa NGỮ NGHĨA. Trước hết dùng đúng tên ở mục 3 của `02_dac_ta.md` (`bg`, `bg-rgb`, `surface-rgb`, `surface-2(-rgb)`, `track-rgb`, `ink-rgb`, `grid`, `text-*`, `a1*`, `a2*`, `neon(-rgb)`, `ok*`, `warn*`, `bad*`, `note-*`, `mark-*`, `score-*`, các biến ghép `bg-glow`, `nav-active-bg`, `logo-bg`, `emo-bg`, `bar-fill`, `btn-primary-*`, `seg-active-bg`, `shadow-*`, nhãn `cat-<tông>-fg|bg|bd`). Quy tắc: cùng một giá trị màu và cùng một vai trò thì dùng chung MỘT biến; không tạo khóa trùng giá trị chỉ vì xuất hiện ở nhiều dòng. Với màu thật sự không có trong mục 3 (vd. `139 92 246` trong glow, hoặc màu dùng một lần), được đặt khóa có nghĩa theo vai trò (vd. `violet-500-rgb`, `glow-violet-rgb`), KHÔNG dùng tên `shade-*`. Mục tiêu: tổng số biến hợp lý (gần bảng mục 3, thêm nhãn chuyên mục), không phải ~200 khóa vô nghĩa.
3. Biến ghép (`bg-glow`, `nav-active-bg`, `logo-bg`, `emo-bg`, `bar-fill`, `btn-primary-bg`, `seg-active-bg`, `shadow-*`) theo công thức mục 3.4, viết bằng chuỗi nối, không f-string.
4. `:root` sinh theo mục 2. Khóa `heat*` và `light` không sinh ra `:root`.
5. Giữ nguyên phần đã đúng: `streamlit_app.py` (import, `st.html(theme.css(theme.DEFAULT))`, heatmap, `theme.chart`, 2 style nội dòng). Xóa dòng comment trùng lặp ở dòng ~45–46 (chỉ giữ một câu).
6. Sau khi sửa, chạy lại: `b1_equiv_check.py`, py_compile hai file, và các lệnh tự kiểm trong prompt B1. Báo cáo cuối nêu: số khóa PALETTES, số biến `:root`, và kết quả `b1_equiv_check.py` (chép nguyên 3 dòng).
Nếu `b1_equiv_check.py` chưa ra `GIỐNG HỆT: True` thì tiếp tục sửa, không dừng.

## Vòng 3 (tiếp tục)
Vòng trước đã bỏ `shade-*` và hết biến chưa khai báo, nhưng còn lệch. Ví dụ còn lệch: `[data-baseweb="textarea"],[data-baseweb="input"],[data-baseweb="select"]>div{background:rgb(7 9 14 / .8)}` trong CSS cũ (là `bg-rgb` alpha .8) đang bị thay nhầm bằng `99 102 241` (a2-rgb). Bạn KHÔNG được dừng khi check còn `GIỐNG HỆT: False`. Cách làm đề nghị: viết script tạm ở /tmp so từng quy tắc (tách theo `}`) giữa CSS cũ (đã chuẩn hóa) và CSS mới đã giải biến, in TẤT CẢ quy tắc lệch cùng lúc, sửa SKELETON/PALETTES cho đến hết lệch (mỗi lần lệch là do ánh xạ nhầm biến `-rgb` cho cùng bộ ba kênh khác nhau). Chỉ dừng khi `b1_equiv_check.py` in `GIỐNG HỆT: True`.
