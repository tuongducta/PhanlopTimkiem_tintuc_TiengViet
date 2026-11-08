# Log · vòng sửa 1 (B1-fix) · tester_b1fix · ui-theme-tokens

| Trường | Giá trị |
|---|---|
| Bắt đầu | 26/10/2026 10:00 (song song) |
| Kết thúc | 26/10/2026 |
| Trạng thái | xong |
| Người duyệt | anh/chị, chọn "Duyệt, cho phép khởi động lại" |
| Transcript gốc | `05_tester_b1fix.transcript.jsonl` |

## Phiếu duyệt
- code-reviewer: xác nhận đã sửa #1–#19; theme.py sẵn sàng cho B2; không sửa file.
- tester: tải lại app (được phép khởi động lại nếu module cũ còn trong bộ nhớ), kiểm document.fonts.check, chụp shots/b1fix-after, so với b1-before (≤ 0,1%), so console; dọn log (mốc search 9, classify 104).

## Kết quả (tóm tắt)
- 8/8 B1-AC đạt. Đã khởi động lại server: tiến trình cũ PID 47418 (chạy từ 23/10) còn giữ theme cũ. Sau khi chạy lại `scripts/run-app.sh`, `@import` đứng trước `:root`, có 132 biến, cả 2 font đều nạp (`fonts.check` true).
- Ảnh lệch: btn-focus 0,0299%, result 0,0243%, 4 ảnh 0%; search-result 2,09% do dữ liệu động (ms, kết quả hybrid tự dao động; chụp lại lần 2 vẫn lệch 2,45%). Che vùng động thì 0%.
- Console log before/after giống hệt. Log CSDL đã xóa về đúng mốc.

## Điều phối kiểm lại
- CSDL: search_log (9, 2), classify_log (104, 72). Streamlit đang nghe cổng 8501 (tiến trình mới).
- Lưu ý: tester đánh giá AC-3 đạt theo giá trị đo bằng Playwright; reviewer phát hiện thiếu 4 khóa `warn*` (N1) ở phần tĩnh, nên sửa trong vòng sửa 2.
