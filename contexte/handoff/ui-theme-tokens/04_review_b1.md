# 04_review_b1 · ui-theme-tokens

**Agent:** code-reviewer (phiên điều phối chép kết quả agent trả về) · **Ngày:** 26/10/2026 · **Vòng:** B1

## Đầu vào và cách rà
- Đã đọc `02_dac_ta.md` (mục 2, 3, 4.1, B1-AC), `01_kien_truc.md` (Q1, Q2, Q5), `03_trien_khai_b1.md`, toàn bộ `src/system/app/theme.py`, `logs/03_codex_b1.diff`, `logs/b1_equiv_check.py`.
- Chạy lại `b1_equiv_check.py`: 0 biến chưa khai báo, 167 biến, CSS sau khi giải biến giống hệt (24.587 / 24.587 ký tự).
- sha256 của `config.toml` khớp mốc. Rà tay theo checklist; không gọi skill vì `git diff` lẫn thay đổi ngoài task. Không chạm SQL hay dữ liệu đầu vào.

## Phát hiện

| # | Mức | File:dòng | Phát hiện | Đề xuất sửa |
|---|---|---|---|---|
| 1 | Nghiêm trọng | `theme.py:182` (`css`), `:164` (đầu SKELETON) | `css()` sinh `:root{…}` trước `@import url('https://fonts.googleapis.com/…')`. `@import` đứng sau một quy tắc thường thì không hợp lệ, trình duyệt bỏ qua. Plus Jakarta Sans và JetBrains Mono sẽ không nạp, chữ đổi font toàn trang, ảnh B1-AC-4 lệch. `b1_equiv_check` không bắt được. Lỗi gốc ở công thức `css()` trong spec (Q2); Codex làm đúng theo spec | Tách `FONTS_IMPORT` đặt đầu: `"<style>" + FONTS_IMPORT + _root(...) + SKELETON + "</style>"`. Tester kiểm `document.fonts.check(...)` |
| 2 | Lớn | `theme.py:172-177` (`_root`) và 28 khóa `-rgb` viết tay | `_root` tự sinh `-rgb` cho mỗi hex, nhưng dict lại khai báo tay 28 khóa `-rgb` trùng tên; bản viết tay đứng sau nên thắng. Ở B2, `{**DARK_CYAN, 'a1': …}` giữ `a1-rgb` là cyan, nên mọi màu trong suốt sai mà B2-AC-1 không phát hiện | Bỏ `-rgb` viết tay; chỉ sinh `-rgb` cho danh sách "+rgb" ở mục 3. Assert mỗi biến chỉ khai báo 1 lần |
| 3 | Lớn | `theme.py:164` (nút chính và `:hover`) | Dùng `text-strong`, ghép nền từ `btn-start`, viền và bóng viết tay. Các khóa `btn-primary-bg/fg/bd/bd-hover/shadow/shadow-hover` không được dùng. B2-AC-5 sẽ trượt (chữ trắng ở Tối xanh lục và Tối cam) | Dùng `var(--t2v-btn-primary-*)` ở cả 2 trạng thái |
| 4 | Lớn | `theme.py:164` (`.t2v-banner`, `mark`, `.ib.amber`, `.vl.amber`) | Ghép theo giá trị nên dùng `warn*`. `note-*`, `mark-*`, `score-*` không được dùng. B2-AC-7 trượt | Ghép đúng vai trò theo mục 4.1 |
| 5 | Lớn | `theme.py:164` (`.stApp`, radio đang chọn, `.t2v-logo`, `.t2v-bar i`, pills/segmented Active) | Gradient viết tay thay vì `bg-glow`, `nav-active-bg`, `logo-bg`, `bar-fill`, `seg-active-bg`. Logo dùng `text-strong` thay `logo-fg`. Khóa tự đặt `glow-violet-rgb` | Dùng biến ghép; logo dùng `logo-fg` |
| 6 | Lớn | `theme.py:164` (`.t2v-arch`, `.t2v-card`, `st-key-card`, `.t2v-stat`, `.t2v-src`, `.t2v-text`) | Bóng viết `shadow-black-rgb / .8, .5, .4, .3`, không dùng `shadow-lg/md/sm/inset`. Bảng Sáng cần alpha khác hẳn | Dùng `var(--t2v-shadow-*)`; bỏ `shadow-black-rgb` |
| 7 | Lớn | `theme.py:74-89` và `.t2v-cat.*` | 6 khóa `cat-*-bg` ghi alpha `.4` trong khi giá trị gốc là `.5`. SKELETON không dùng các khóa này (mượn `warn-deep`, `ok-deep`, `a2-deep`). Ở B2 Tối cam, nhãn TG sẽ có nền nâu cam | Sửa về `.5`; 11 tông dùng `var(--t2v-cat-<tông>-*)`; bỏ 22 khóa `cat-*-rgb` |
| 8 | Nhỏ | `theme.py:97` | `'purple-500': '#FFF'`: tên vô nghĩa, hex 3 ký tự, không dùng | Xóa |
| 9 | Nhỏ | `theme.py:98,124,148` | `btn-start*` thừa; `btn-primary-bg` vừa ghi hex vừa dùng `var()` | Xóa; ghi literal theo mục 3.4 |
| 10 | Nhỏ | `theme.py:60-63` | `glow-violet-rgb`, `violet-500-rgb`, `glow-sky-rgb`, `shadow-black-rgb` không có trong spec | Xóa sau khi sửa #5, #6 |
| 11 | Nhỏ | `theme.py:150-151` | `btn-primary-bd` dùng `ink-rgb / .2`; ở bảng Sáng viền sẽ tối, khác spec | Ghi literal theo mục 3.4 |
| 12 | Nhỏ | `theme.py:164` | SKELETON là 1 dòng khoảng 24 nghìn ký tự, khó đọc và khó sửa | Viết lại bằng `"""…"""` |
| 13 | Nhỏ | `theme.py:197` | `import re` ở cuối file | Chuyển lên đầu file |
| 14 | Nhỏ | `theme.py:173-174` | Nhánh `endswith("-rgb")` thừa | Xóa hoặc làm lại theo #2 |
| 15 | Nhỏ | `theme.py:163, 193` | Comment SKELETON và docstring `heat` khó hiểu | Viết lại |
| 16 | Nhỏ | `theme.py:184` | Tham số `chart` trùng tên hàm | Đổi thành `c` |
| 17 | Nhỏ | `streamlit_app.py:16` | `import theme` đứng trước `sys.path.insert` | Chuyển xuống cạnh các import cục bộ khác, thêm `# noqa: E402` |
| 18 | Đề xuất | `theme.py:180-182` | `css(name)` gặp tên lạ thì ném `KeyError` | `PALETTES.get(name, PALETTES[DEFAULT])` |
| 19 | Đề xuất | `logs/b1_equiv_check.py` | Script không bắt được sai vai trò hay sai thứ tự `@import` | Thêm kiểm `@import` trước `:root`, kiểm biến trùng, kiểm khóa không dùng |

## Bảng B1-AC

| AC | Kết quả | Căn cứ |
|---|---|---|
| B1-AC-1 | Đạt | Có đủ `PALETTES`, `DEFAULT`, `SKELETON`, `css`, `chart`, `heat` |
| B1-AC-2 | Đạt | 0 hex, 0 `rgba(` trong `streamlit_app.py` và SKELETON |
| B1-AC-3 | Chưa đạt (phần tĩnh) / để tester | 6 `cat-*-bg` sai alpha, có khóa ngoài spec, `btn-primary-bd` khác dạng |
| B1-AC-4 | Để tester, **rủi ro cao** | #1 có thể làm lệch font toàn trang |
| B1-AC-5 | Để tester | Cùng rủi ro #1 |
| B1-AC-6 | Đạt (tĩnh) / để tester (DOM) | 1 `--t2v-bg:`; `st.html` là phần tử đầu |
| B1-AC-7 | Đạt | Diff đúng phạm vi; `config.toml` khớp mốc |
| B1-AC-8 | Để tester | Mốc `search_log` 9, `classify_log` 104 |

## Khuyến nghị trước B2
1. Xóa khóa thừa: `purple-500`, `btn-start*`, `glow-sky-rgb`, `violet-500-rgb`, `glow-violet-rgb`, `shadow-black-rgb`.
2. Xóa 22 khóa `cat-*-rgb`; sửa 6 `cat-*-bg` về `.5`; 11 tông dùng `var(--t2v-cat-*)`.
3. Xóa 28 khóa `-rgb` viết tay; `_root` chỉ sinh `-rgb` cho danh sách "+rgb".
4. SKELETON dùng đúng khóa ngữ nghĩa (`note`, `mark`, `score`, `logo`, `btn-primary`, các gradient, các bóng). Sau bước này, danh sách khóa không dùng phải rỗng (hiện có khoảng 90 khóa).
5. `btn-primary-bd` ghi literal.
6. Sửa trong một vòng **B1-fix chỉ ở `theme.py`**, trước B2.

## Kết luận
B1 giữ đúng giá trị màu và đúng phạm vi file, nhưng **chưa đạt**. Còn 1 lỗi Nghiêm trọng (`@import` đứng sau `:root` làm mất font) và 6 lỗi Lớn do ghép biến theo giá trị thay vì theo vai trò; các lỗi này sẽ chặn B2.
