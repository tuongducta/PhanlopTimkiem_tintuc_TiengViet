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

## Vòng 4: cách làm BẮT BUỘC (xác định, không đoán)
Hiện còn 27 quy tắc lệch, danh sách đầy đủ ở `contexte/handoff/ui-theme-tokens/logs/b1_rule_diff_report.txt` (đọc nó; chạy lại `b1_rule_diff.py` cùng thư mục để cập nhật). Nguyên nhân: ánh xạ tay bị nhầm (vd. `rgba(7,9,14,.8)` bị thay bằng `a2-rgb`/`neon-rgb`, `rgba(6,182,212,.3)` thành `neon-rgb`, `.t2v-emo` còn hex, tên `cat-blue-bg-rgb` dùng nhầm).

Làm lại bước chuyển đổi bằng script TẠM ở /tmp, theo nguyên tắc tra theo giá trị, không tra tay:
1. Lấy CSS GỐC từ `contexte/handoff/ui-theme-tokens/logs/streamlit_app.before_b1.py` (khối `CSS = """…"""`).
2. Lập bảng `triple (R,G,B) -> tên khóa -rgb` và `hex -> tên khóa` từ PALETTES hiện tại (một giá trị chỉ có MỘT tên chuẩn; ưu tiên tên ở mục 3 của đặc tả; bổ sung khóa còn thiếu, đặt tên theo vai trò, không `shade-*`). Mỗi `rgba(R,G,B,a)` đổi bằng `rgb(var(--t2v-<tên của triple>-rgb) / a)` TRA THEO triple đó; mỗi hex đổi bằng `var(--t2v-<tên của hex>)`. Như vậy không thể nhầm kênh. Với hex thuộc nhãn chuyên mục (`.t2v-cat.*`, `.t2v-chip`... xem mục 3.5) dùng biến `cat-<tông>-fg|bg|bd` (bg/bd là rgba: cho phép biến mang nguyên chuỗi `rgba(...)` làm giá trị, giữ y nguyên như cũ).
3. Sinh lại `SKELETON` từ kết quả (viết vào theme.py), giữ thứ tự và định dạng; các khối ghép (`bg-glow`, `.t2v-emo`, `logo-bg`, `btn-primary-bg`... ) vẫn dùng biến ghép nhưng phải ra đúng giá trị cũ.
4. Chạy `b1_equiv_check.py` đến khi `GIỐNG HỆT: True`; `streamlit_app.py` không được đụng thêm ngoài phần đã sửa. Hai file py_compile qua; lệnh tự kiểm B1 qua. Báo cáo nguyên văn 3 dòng của `b1_equiv_check.py`.
Được dùng nhiều thời gian; không dừng khi chưa True.
