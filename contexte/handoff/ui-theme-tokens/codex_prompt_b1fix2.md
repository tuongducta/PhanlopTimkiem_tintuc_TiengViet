# Nhiệm vụ: sửa nhỏ src/system/app/theme.py (vòng B1-fix2)

## File được phép sửa (chỉ 2 file)
- src/system/app/theme.py
- contexte/handoff/ui-theme-tokens/logs/b1_equiv_check.py
Không sửa file khác, không tạo file mới. Không sửa streamlit_app.py, config.toml, sources/.

## Luật
Comment tiếng Việt giải thích vì sao. Không chạy schema.sql, sync_manticore.py, benchmark; không cài thư viện; không git commit.
RÀNG BUỘC CỨNG: giá trị màu của bảng "Tối cyan" tính ra phải GIỮ NGUYÊN; CSS sinh ra giống hệt trước (trừ phần thêm 4 khóa warn* và bớt các biến -rgb không dùng).

## Việc cần làm
- N1: thêm lại vào bảng Tối cyan: 'warn': '#FBBF24', 'warn-text': '#FCD34D', 'warn-500-rgb': '245 158 11', 'warn-deep-rgb': '69 26 3' (đặt cạnh nhóm ok/bad). Trong b1_equiv_check.py thêm RESERVED_B2 = {"warn","warn-text","warn-500-rgb","warn-deep-rgb"} và loại các khóa đó khỏi phép kiểm "khóa không dùng" (unused_palette_keys).
- N2: tách hằng cấp module DARK_CYAN = {...} (nội dung bảng hiện tại); PALETTES = {"Tối cyan": DARK_CYAN}. DEFAULT = "Tối cyan" giữ.
- N3: khai báo RGB_KEYS = {"bg","surface-2","a1","a1-500","neon","a2","a2-600","a2-text","ok"} (đây là mọi khóa có var(--t2v-<k>-rgb) trong SKELETON/streamlit_app.py mà không phải khóa đã kết thúc bằng -rgb; kiểm lại bằng grep, thêm nếu thiếu). _root chỉ sinh biến -rgb cho khóa thuộc RGB_KEYS. Nếu khóa thuộc RGB_KEYS có giá trị không khớp hex 6 ký tự (re.fullmatch r"#[0-9A-Fa-f]{6}") thì raise ValueError nêu tên khóa; chấp nhận chữ thường (int(...,16) tự chuẩn hóa). Biến --t2v-<k> vẫn xuất nguyên giá trị.
- N4: helper _palette(name) trả PALETTES.get(name, PALETTES[DEFAULT]); dùng trong css, chart, heat.
- N5: viết literal cho 'bg-glow' đúng cột Tối cyan mục 3.4 spec: radial-gradient(at 0% 0%, rgba(99,102,241,.12) 0, transparent 50%), radial-gradient(at 100% 0%, rgba(0,242,254,.08) 0, transparent 40%), radial-gradient(at 50% 100%, rgba(139,92,246,.06) 0, transparent 60%); và 'btn-primary-bg' dùng literal hex thuần theo mục 3.4 (nếu spec mục 3.4 ghi cột Tối cyan; xem contexte/handoff/ui-theme-tokens/02_dac_ta.md dòng ~139-146). Giá trị tính ra phải không đổi: nếu literal thay cho var() làm thay đổi chuỗi sau resolve (equiv check chuẩn hóa nên vẫn pass) thì ok; nếu không giữ được thì giữ nguyên và thêm comment "bảng mới bắt buộc ghi đè".
- N6: chuyển comment "Các kênh RGB riêng cho phép giữ alpha CSS..." (đang ở trên SKELETON) vào docstring của _root; để trên SKELETON chỉ comment về khung CSS.
- N7: PEP 8: 2 dòng trống giữa các hàm/hằng cấp module, ngắt các dòng Python quá dài (chart, FONTS_IMPORT bằng nối chuỗi nhiều dòng giữ nội dung y hệt), đặt FONTS_IMPORT cạnh DEFAULT (trước SKELETON). Không đụng nội dung SKELETON.

## Tự kiểm (chạy từ thư mục gốc)
.venv-exp/bin/python -m py_compile src/system/app/theme.py
.venv-exp/bin/python contexte/handoff/ui-theme-tokens/logs/b1_equiv_check.py   (mọi kiểm phải True, danh sách khóa không dùng rỗng)
