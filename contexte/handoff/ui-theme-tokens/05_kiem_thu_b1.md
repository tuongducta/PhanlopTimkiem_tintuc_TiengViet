# 05_kiem_thu_b1 · ui-theme-tokens (lượt B1)

**Kết luận: 6/8 B1-AC đạt. Không đạt: B1-AC-4, B1-AC-5.**

Code mới đã nạp: `--t2v-bg` = `#07090E` ở `:root`, 1 khối style.

| AC | Cách kiểm | Kết quả | Bằng chứng |
|---|---|---|---|
| B1-AC-1 | py_compile + import theme | Đạt | COMPILE_OK; PALETTES chỉ có "Tối cyan", DEFAULT đúng; css/heat/chart/SKELETON có |
| B1-AC-2 | grep màu thẳng + regex SKELETON | Đạt | grep streamlit_app.py: 0 dòng; SKELETON không có màu thẳng |
| B1-AC-3 | Playwright đọc getComputedStyle :root | Đạt | bg `#07090E`, text-2 `#94A3B8`, a1 `#22D3EE`, ink-rgb `255 255 255`, btn-primary-bg `linear-gradient(90deg, #0E7490, #4F46E5 60%, #4338CA)`. Lưu ý: 28 khóa `--t2v-*-rgb` khai báo trùng 2 lần trong :root (vô hại, nên dọn) |
| B1-AC-4 | 7 cặp ảnh before/after, ngưỡng 8/255, ≤0,1% | **Không đạt** | Bảng dưới: lệch 7,7–14,0%. Nguyên nhân bên dưới |
| B1-AC-5 | diff b1-before.log và b1-after.log | **Không đạt** | Chỉ 2 dòng khác: `fl/sc3` cao 14 -> 13 (`.t2v-table .fl`, `.t2v-sc3 small`). Các dòng sec style, btn bg (bắt đầu `linear-gradient(90deg, rgb(14, 116, 144)`), hover filter, cfoot, news, `errs []` giống hệt. Hệ quả của lỗi font |
| B1-AC-6 | đếm style chứa `--t2v-bg:` qua 4 trang | Đạt | counts [1,1,1,1,1] |
| B1-AC-7 | diff với streamlit_app.before_b1.py; sha config.toml | Đạt | Chỉ đổi `import theme`, comment, `st.html(theme.css(...))`, xóa `dark()`, 2 style nội dòng, heatmap. sha256 config.toml = e1a61c88... không đổi. (Báo cáo `logs/b1_rule_diff_report.txt` còn cũ, ghi 27 lệch như ô input dùng a2; theme.py hiện tại đã sửa thành `--t2v-bg-rgb`. Chưa chạy lại script đó) |
| B1-AC-8 | xóa log | Đạt | Xem dưới |

## Nguyên nhân gốc của B1-AC-4 và B1-AC-5
`theme.css()` trả `"<style>" + _root(...) + SKELETON`. `SKELETON` bắt đầu bằng `@import url(fonts.googleapis.com ... Plus Jakarta Sans, JetBrains Mono)`. Trong CSS, `@import` phải đứng trước mọi quy tắc khác, nên bị bỏ qua khi nằm sau `:root{...}` (kiểm: `css().find('@import')`=6536, `find(':root')`=7; trong trình duyệt importPos 6529, rootPos 0). Kết quả: font web không nạp, chữ rơi về sans-serif/monospace hệ thống. Ảnh after (`classify-empty`, `search-result`) thấy rõ chữ đổi kiểu, hẹp hơn, tiêu đề nhỏ hơn, mono đậm; bố cục dịch lên ~2–3 px (khối trang Phân loại thấp hơn ~3 px) nên toàn bộ điểm ảnh lệch. Màu, nền, nút, viền nhìn giống nhau.
Đề xuất sửa (cho developer): đặt dòng `@import` lên đầu chuỗi trả về của `css()` (trước `:root`) hoặc tách khỏi SKELETON. Sau đó chạy lại B1.

## Tỉ lệ lệch từng ảnh (kênh lệch > 8/255, chưa trừ vùng che)
Ảnh diff đỏ ở `shots/b1-diff/`. Vùng che chỉ chiếm diện tích rất nhỏ nên không đưa tỉ lệ về ≤0,1%.

| Ảnh | Kích thước (đủ, bằng nhau) | Điểm lệch | Tỉ lệ |
|---|---|---|---|
| classify-empty | 1440x900 | 99.690 | 7,69% |
| classify-btn-hover | 1440x900 | 145.808 | 11,25% |
| classify-btn-focus | 1440x900 | 159.726 | 12,32% |
| classify-result | 1440x3000 | 459.077 | 10,63% |
| search-result | 1440x3000 | 439.423 | 10,17% |
| data-eval | 1440x3000 | 601.093 | 13,91% |
| news-full | 1440x3000 | 604.094 | 13,98% |

(`news-null-summary-card` không có ở cả hai bên.) Đã xem classify-empty before/after/diff và search-result after.

## Log đã xóa (B1-AC-8)
- Mốc trước: search_log MAX 9 / 2 dòng; classify_log MAX 104 / 72 dòng.
- Đã xóa: search_log 1 dòng (id 37), classify_log 1 dòng (id > 104).
- Sau: search_log MAX 9 / 2 dòng; classify_log MAX 104 / 72 dòng (bằng mốc).
- Không sửa code, không khởi động lại server.
