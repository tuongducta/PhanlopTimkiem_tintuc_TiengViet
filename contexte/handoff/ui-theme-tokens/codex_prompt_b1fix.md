# Nhiệm vụ: ui-theme-tokens, vòng sửa B1-fix

Gốc dự án là thư mục hiện tại. Đọc trước: `contexte/handoff/ui-theme-tokens/04_review_b1.md` (phát hiện #1-#19), `02_dac_ta.md` mục 2, 3, 4.1, `01_kien_truc.md` Q1-Q2, và `src/system/app/theme.py` hiện tại.

## File được phép sửa (không sửa, không tạo file nào khác)
1. `src/system/app/theme.py`
2. `src/system/app/streamlit_app.py` CHỈ dòng `import theme`: chuyển xuống cạnh các import cục bộ sau `sys.path.insert(...)`, dạng `import theme  # noqa: E402`. Không đổi gì khác.
3. `contexte/handoff/ui-theme-tokens/logs/b1_equiv_check.py`

## Việc cần làm (sửa các phát hiện #1-#19)
1. `css(name)` = `"<style>" + FONTS_IMPORT + _root(...) + SKELETON + "</style>"`. `@import url(...Google Fonts...)` tách thành hằng `FONTS_IMPORT`, đứng ĐẦU, trước `:root` (không còn nằm trong SKELETON).
2. Bỏ 28 khóa `-rgb` viết tay trùng với khóa tự sinh. `_root` chỉ sinh `-rgb` cho các khóa trong danh sách "+rgb" ở mục 3 của 02_dac_ta.md (cột "+rgb" = có); các khóa tên kết thúc `-rgb` mang sẵn chuỗi "R G B" (ví dụ surface-rgb, track-rgb, ink-rgb, a1-deep-rgb, ok-500-rgb...) thì giữ. Mỗi tên biến CSS chỉ khai báo đúng 1 lần. Bỏ nhánh `endswith("-rgb")` thừa nếu không cần.
3. SKELETON dùng đúng khóa theo VAI TRÒ (mục 4.1): nút chính (thường và :hover) dùng `btn-primary-bg/fg/bd/bd-hover/shadow/shadow-hover`; banner `.t2v-banner` dùng `note-*`; `mark` dùng `mark-*`; `.ib.amber` và `.vl.amber` dùng `score-*`; logo dùng `logo-bg` và `logo-fg`; `.stApp` nền dùng `bg-glow`; radio đang chọn dùng `nav-active-bg`; `.t2v-bar i` dùng `bar-fill`; pills/segmented active dùng `seg-active-bg`; bóng dùng `shadow-lg/md/sm/inset` (thay mọi chỗ viết `shadow-black-rgb`); 11 nhãn `.t2v-cat.<tông>` dùng `var(--t2v-cat-<tông>-fg|bg|bd)`; sửa 6 khóa `cat-*-bg` đang ghi alpha .4 về .5 như giá trị gốc. `btn-primary-bd` và `btn-primary-bd-hover` ghi literal `rgba(255,255,255,.2)` và `rgba(255,255,255,.35)` theo mục 3.4.
4. Xóa khóa thừa: `purple-500`, `btn-start`, `btn-start-rgb`, `glow-sky-rgb`, `violet-500-rgb`, `glow-violet-rgb`, `shadow-black-rgb`, và 22 khóa `cat-*-bg-rgb` / `cat-*-bd-rgb`. Sau khi xong, danh sách khóa trong PALETTES mà SKELETON/streamlit_app.py không dùng (trừ khóa chỉ dùng trong Python như heat*, light) phải rỗng.
5. SKELETON viết bằng chuỗi `"""..."""` nhiều dòng (mỗi quy tắc/khối vài dòng cho dễ đọc, được phép xuống dòng và thụt lề, vì equiv check so sánh sau khi chuẩn hóa khoảng trắng nếu cần; xem script). `import re` đưa lên đầu file. Hàm `chart(c, name)` (đổi tên tham số cho khỏi trùng tên hàm). `css()` gặp tên lạ thì dùng `PALETTES[DEFAULT]`. Viết lại comment trên SKELETON và docstring của `heat` cho rõ (tiếng Việt, giải thích vì sao).
6. `b1_equiv_check.py`: mở rộng để kiểm (a) `@import` đứng trước `:root` trong css(); (b) mỗi tên biến `--t2v-*` khai báo đúng 1 lần; (c) danh sách khóa trong PALETTES (mà sinh ra biến) không được SKELETON hoặc streamlit_app.py dùng phải rỗng (in danh sách nếu khác rỗng); (d) giữ nguyên phép so: CSS sau khi giải `var()` GIỐNG HỆT CSS gốc lấy từ `contexte/handoff/ui-theme-tokens/logs/streamlit_app.before_b1.py` (phần sau `@import`). Kết thúc in các kết quả True/False rõ ràng. Tham khảo bản cũ `logs/b1_equiv_check.before_b1fix.py`.

## Ràng buộc
- Giá trị màu "Tối cyan" tính ra phải giữ nguyên: equiv check phải True. Không thêm bảng màu mới, không thêm ô chọn, không sửa `.streamlit/config.toml`, không đổi logic Python khác. Không dùng f-string/.format trên CSS (có dấu {}).
- Hex viết đủ 6 ký tự, in hoa. SKELETON không chứa hex, `rgba(` hay `rgb(<số>`.
- Comment/docstring tiếng Việt, giải thích vì sao. Tên biến/hàm tiếng Anh.
- Không chạy schema.sql, sync_manticore.py, benchmark; không cài thư viện; không git commit; không sửa `sources/`.

## Tự kiểm
- `.venv-exp/bin/python -m py_compile src/system/app/theme.py src/system/app/streamlit_app.py contexte/handoff/ui-theme-tokens/logs/b1_equiv_check.py`
- `.venv-exp/bin/python contexte/handoff/ui-theme-tokens/logs/b1_equiv_check.py` (tất cả phải True / rỗng như yêu cầu).
Báo cuối cùng: tóm tắt đã sửa #nào, kết quả hai lệnh trên.
