# 04_review_b1fix · ui-theme-tokens

**Agent:** code-reviewer (phiên điều phối chép kết quả agent trả về) · **Ngày:** 26/10/2026 · **Vòng:** B1-fix

## Cách rà
- Đã đọc `04_review_b1.md`, `03_trien_khai_b1fix.md`, `02_dac_ta.md` (mục 2, 3, 4.1, B1-AC), `01_kien_truc.md` (Q1, Q2), toàn bộ `theme.py` (447 dòng), `logs/b1_equiv_check.py`.
- Chạy `b1_equiv_check.py`: tất cả True; 132 biến. grep B1-AC-2: 0 dòng.
- `streamlit_app.py` so với bản `before_b1fix`: chỉ dời `import theme` xuống dòng 19, thêm `# noqa: E402`.

## Trạng thái #1–#19 của vòng trước
| # | Trạng thái | Căn cứ |
|---|---|---|
| 1 | Đã sửa | `css()` = `<style>` + `FONTS_IMPORT` + `:root` + SKELETON (`theme.py:429-433`) |
| 2 | Đã sửa phần chính | Không còn `-rgb` viết tay; nhưng `_root` sinh `-rgb` cho mọi hex, nên có 32 biến không dùng (N3) |
| 3–8, 10–14, 16, 17 | Đã sửa | Nút chính, note/mark/score, logo, gradient, shadow, cat-* dùng đúng khóa vai trò; xóa khóa thừa; SKELETON viết nhiều dòng; dời import |
| 9 | Sửa một phần | `btn-primary-bg` vẫn trộn hex và `var()` (N5) |
| 15 | Sửa một phần | Comment ở `:105` đặt sai chỗ (N6) |
| 18 | Sửa một phần | `chart`, `heat` vẫn ném KeyError khi gặp tên lạ (N4) |
| 19 | Sửa một phần | Phép kiểm "khóa không dùng = rỗng" thiếu danh sách khóa dành cho B2, nên đã dẫn tới xóa nhầm `warn*` (N1) |

## Phát hiện mới
| # | Mức | File:dòng | Phát hiện | Đề xuất |
|---|---|---|---|---|
| N1 | Lớn | `theme.py:37` | **Thiếu 4 khóa `warn`, `warn-text`, `warn-500-rgb`, `warn-deep-rgb`**, trong khi mục 3.3 bắt buộc có. B1-AC-3 trượt; ở B2, L14 (`st.warning`) sẽ thiếu biến | Thêm lại với giá trị `#FBBF24`, `#FCD34D`, `245 158 11`, `69 26 3`; thêm `RESERVED_B2` vào `b1_equiv_check.py` |
| N2 | Nhỏ | `theme.py:4-102` | Chưa có hằng `DARK_CYAN` để B2 viết `{**DARK_CYAN, …}` | Tách hằng |
| N3 | Nhỏ | `theme.py:424` | Sinh 54 biến `-rgb` (32 không dùng); regex chỉ nhận hex in hoa | Khai báo `RGB_KEYS`; `raise ValueError` khi giá trị không hợp lệ |
| N4 | Nhỏ | `theme.py:437, 445` | `chart` và `heat` không có giá trị dự phòng khi gặp tên lạ | Viết helper `_palette(name)` dùng chung |
| N5 | Nhỏ | `theme.py:85, 90` | `bg-glow` và `btn-primary-bg` trộn literal với `var()` | Ghi literal theo mục 3.4, hoặc ghi chú rằng bảng mới bắt buộc ghi đè 2 khóa này |
| N6 | Nhỏ | `theme.py:105-106` | Comment đặt sai chỗ | Chuyển vào docstring của `_root` |
| N7 | Đề xuất | `theme.py:416-447` | PEP 8: cần 2 dòng trống giữa các hàm; dòng 439 dài khoảng 230 ký tự | Định dạng lại |

Không có hồi quy CSS hay Python.

## B1-AC
| AC | Kết quả |
|---|---|
| 1, 2 | Đạt |
| 3 | **Chưa đạt** (thiếu `warn*`, N1) |
| 4, 5, 8 | Để tester |
| 6, 7 | Đạt (tĩnh) / để tester |

## Kết luận
Chưa sang B2 được, nhưng chỉ còn một chặn nhỏ là N1. Sửa N1 (và nên sửa luôn N2–N6) rồi chạy lại `b1_equiv_check.py`; không cần thêm một vòng review đầy đủ.
