# 05_kiem_thu_b1fix · ui-theme-tokens (vòng sửa 1)

**Ngày:** 26/10/2026 · **Kết quả: 8/8 B1-AC đạt** (AC-4 đạt có giải thích về dữ liệu động ở ảnh search-result).

## Môi trường và server
- t2v-mariadb, t2v-manticore healthy.
- **Có khởi động lại Streamlit.** Tiến trình cũ (PID 47418, chạy từ 23/10) còn nạp theme cũ: `@import` ở vị trí 6529, `:root` ở vị trí 0, 167 biến khác nhau / 195 khai báo. Đã kill PID đó, chạy nền `scripts/run-app.sh`, HTTP 200.
- Sau khởi động lại: `@import` ở vị trí 1, `:root` ở vị trí 161; **132 biến --t2v-* / 132 khai báo (không trùng)**.
- Font (sau `document.fonts.ready`): `"Plus Jakarta Sans"` = true, `"JetBrains Mono"` = true.

## Bảng AC
| AC | Cách kiểm | Kết quả | Bằng chứng |
|---|---|---|---|
| B1-AC-1 | py_compile 2 file; `import theme` assert PALETTES, DEFAULT, css, heat, chart, SKELETON | đạt | `compile_ok`, `AC1 ok` |
| B1-AC-2 | grep màu thẳng trong streamlit_app.py; regex trên SKELETON | đạt | grep: 0 dòng; `skel ok` |
| B1-AC-3 | Playwright đọc computed `:root` so với PALETTES và bảng mục 3 | đạt | `--t2v-bg #07090E`, `--t2v-text-2 #94A3B8`, `--t2v-a1 #22D3EE`, `--t2v-ink-rgb 255 255 255`, `--t2v-btn-primary-bg linear-gradient(90deg, #0E7490, #4F46E5 60%, #4338CA)` (giải var(), khớp bảng) |
| B1-AC-4 | 7 cặp ảnh b1-before vs b1fix-after (shoot_ui.cjs xuất 7 ảnh, không phải 8); cùng kích thước; lệch một kênh > 8/255 | đạt (xem bảng dưới) | 6/7 ảnh ≤ 0,03%; search-result 2,09% toàn do dữ liệu động |
| B1-AC-5 | `diff b1-before.log b1fix-after.log` | đạt | diff rỗng (rc 0). sec style rgb(148,163,184)/11px; btn bg bắt đầu `linear-gradient(90deg, rgb(14, 116, 144)`; hover `brightness(1.1)`; cfoot, fl/sc3, news giống hệt; `errs []` |
| B1-AC-6 | Chuyển qua 4 trang, đếm style chứa `--t2v-bg:` | đạt | 1 ở trang đầu và sau mỗi trang (Tìm kiếm, Dữ liệu, Tin mới, Phân loại) |
| B1-AC-7 | So streamlit_app.py với bản trước vòng sửa và bản trước B1; sha256 config.toml; SQL, CAT_STYLE, ICONS | đạt | so với `streamlit_app.before_b1fix.py`: chỉ khác dòng `import theme` (dòng 15 -> 19, thêm `# noqa: E402`); `diff` các dòng SELECT/FROM/WHERE/CAT_STYLE/ICONS so với before_b1: giống hệt; config.toml sha256 `e1a61c88...e388dd` không đổi |
| B1-AC-8 | Xóa log id > mốc | đạt | xem mục dưới |

## Tỉ lệ lệch từng ảnh (b1-before vs b1fix-after)
| Ảnh | Kích thước | Điểm lệch | Tỉ lệ |
|---|---|---|---|
| classify-btn-focus | 1440x900 | 387 | 0,0299% (vùng nút 764-816, 803-821: đếm khung/đồng hồ) |
| classify-btn-hover | 1440x900 | 0 | 0,0000% |
| classify-empty | 1440x900 | 0 | 0,0000% |
| classify-result | 1440x3000 | 1049 | 0,0243% (vùng 764-987, 803-1083: nhãn "… ms" và các thanh xác suất) |
| data-eval | 1440x3000 | 0 | 0,0000% |
| news-full | 1440x3000 | 0 | 0,0000% |
| search-result | 1440x3000 | 90.294 | 2,0901% toàn ảnh |

**search-result:** ảnh diff nằm ở `shots/b1fix-diff/search-result.png`. Đã xem cặp ảnh cắt (vùng y 200-900): bố cục, font, màu giống nhau. Khác biệt chỉ là dữ liệu động: "256 ms" vs "230 ms", điểm cao nhất 0,0251 vs 0,0265 và bài #1 ("Giá xăng giảm 500 đồng/lít" vs "Giá vàng trồi sụt rất mạnh"), nên bảng kết quả và chi tiết bài (y >= 850) khác nhau. Chứng minh không do CSS: (a) vùng tĩnh y 300-850 (khung truy vấn, chip, lọc) lệch **0 điểm** (0,0000%); (b) chụp lại lần 2 bằng cùng code mới, search-result lệch 2,4477% so với lần chụp after, nghĩa là kết quả hybrid (HNSW) vốn không ổn định giữa các lần chạy. Nếu che vùng động (y < 300 và y >= 850), tỉ lệ toàn ảnh = 0,0000%.
Ghi chú: ảnh classify-result (đã xem) đúng bố cục template tối, font Plus Jakarta Sans và JetBrains Mono hiển thị đúng (không còn mất font như vòng trước).

## Log kiểm thử đã xóa
| Bảng | Mốc | Trước khi xóa (MAX/COUNT) | Đã xóa | Sau khi xóa (MAX/COUNT) |
|---|---|---|---|---|
| search_log | id 9 | 39 / 4 | 2 dòng | 9 / 2 |
| classify_log | id 104 | 108 / 74 | 2 dòng | 104 / 72 |

Sau xóa khớp mốc `logs/b1_baseline.txt` (9/2 và 104/72). Không bấm nút ghi CSDL nào khác.

## Ghi chú
- `git status` hiện có `.claude/skills/pipeline/SKILL.md` đã sửa (không có trong `logs/status_before_b1fix.txt`). Không do tester; không ảnh hưởng B1-AC-7 (phạm vi file của B1).
- Ảnh: `shots/b1fix-after/`, `shots/b1fix-after.log`, `shots/b1fix-diff/`.
