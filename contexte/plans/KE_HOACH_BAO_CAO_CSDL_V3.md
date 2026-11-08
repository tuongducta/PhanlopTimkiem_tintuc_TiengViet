# Kế hoạch: tái cấu trúc báo cáo CSDL (v3)

Trạng thái: **xong** (08/11/2026): 30 trang, kiểm tra bằng PDF xuất từ Word. Chốt: 30 trang tính cả file; không đưa E-DB7, E-DB8; ứng dụng, thảo luận và kết luận nằm cuối chương Kết quả.

## Yêu cầu của người dùng

- Bố cục 5 phần: Mở đầu (mục tiêu đề tài, đúng 3 mục tiêu); Các CSDL (MariaDB, Manticore Search); Thực nghiệm; Kết quả; Các bài trích dẫn liên quan.
- Một font duy nhất Times New Roman; lề theo chuẩn.
- Mục lục đầy đủ: tiêu đề, danh mục bảng, danh mục hình, danh mục từ viết tắt.
- Bảng và hình: đối tượng ở trên, chú thích ở dưới (hiện bảng đang có chú thích ở trên).
- Dài 30 trang. Trang đầu để trống (người dùng tự làm trang bìa). Đánh số trang từ chương Mở đầu.

## Hiện trạng

- `livrables/report_db/draft/` có 11 file (00–10), khoảng 9.600 từ, 30 trang (25/10).
- Build: `build.py` → pandoc → `.docx`, mượn định dạng từ `survey/draft/docx/build_docx.py` (TNR 13, A4, lề trái 3 cm, số trang ở footer cho cả tài liệu).
- Có 4 bảng ở chương 7, 2 ở chương 2, 1 ở chương 3; 9 hình (kiến trúc, ER, 4 biểu đồ E-DB, 3 ảnh giao diện).
- Chưa có E-DB7 (PostgreSQL), E-DB8 (Elasticsearch): kế hoạch slide trước đó để ngoài báo cáo.
- Mã inline (`model_run`) đang dùng font Consolas; biểu đồ matplotlib dùng font mặc định (DejaVu).

## Bố cục mới

| Phần | Nội dung (lấy từ file cũ) | Ước lượng |
|---|---|---|
| Trang 1 | Trống, không số trang | 1 |
| Phần đầu, không số trang | Mục lục; Danh mục bảng; Danh mục hình; Danh mục từ viết tắt | ~4 |
| **Chương 1. Mở đầu** (trang 1) | Bối cảnh (01); 3 mục tiêu; phạm vi; bố cục báo cáo | 2 |
| **Chương 2. Các hệ CSDL** | 2.1 Kiến trúc và phân vai (02). 2.2 MariaDB: lược đồ, collation, transaction–FI, `model_run`, vector, cột sinh, phân vùng, RSS (03); chỉ mục và tối ưu (04); nạp dữ liệu và giao dịch (05). 2.3 Manticore Search: bảng `news`, bộ ký tự tiếng Việt, ba chế độ truy vấn, đồng bộ (06) | 11 |
| **Chương 3. Thực nghiệm** | Môi trường, dữ liệu, giao thức chung, độ đo; thiết lập từng thí nghiệm E-DB1, 2, 4, 5, 7, 8 (câu hỏi, cấu hình, cách đo) | 3 |
| **Chương 4. Kết quả** | Bảng, hình và nhận xét của từng thí nghiệm (07 + E-DB7, E-DB8 mới); ứng dụng minh họa (08); thảo luận và hạn chế (09); kết luận (10) | 10 |
| **Tài liệu tham khảo** | Danh mục IEEE, chỉ gồm tài liệu được trích | 1 |

Tổng khoảng 32 trang tính cả trang trống và phần đầu, khoảng 27 trang có số. Thêm E-DB7, E-DB8 (khoảng 2 trang) nên phải rút gọn chương 2 (hiện 03–06 khoảng 4.200 từ) để giữ đúng 30 trang.

### Ba mục tiêu đề tài (đề xuất)

1. **Thiết kế MariaDB làm nguồn dữ liệu gốc:** lược đồ cho toàn bộ vòng đời dữ liệu, chỉ mục, giao dịch nạp lô và ghi trực tuyến.
2. **Dựng Manticore Search làm chỉ mục tìm kiếm phái sinh:** BM25, vector HNSW, hybrid RRF, xử lý dấu tiếng Việt, dựng lại được từ MariaDB.
3. **Đánh giá bằng thực nghiệm và ứng dụng:** so với lựa chọn thay thế ngay trong hệ (InnoDB FULLTEXT, MHNSW của MariaDB), hybrid, xử lý dấu; chạy ứng dụng trên dữ liệu thật.

## Định dạng (sửa `build.py`, không sửa mẫu của survey)

- **Font:** Times New Roman cho mọi style: thân, tiêu đề, bảng, chú thích, mục lục, mã inline và khối mã. Biểu đồ: `make_figures.py` vẽ lại với Times New Roman. Ảnh chụp giao diện giữ nguyên (là ảnh màn hình).
- **Lề:** trên 2 cm, dưới 2 cm, trái 3 cm, phải 2 cm; A4; cỡ chữ 13; giãn dòng 1,3 lần.
- **Chú thích:** hình dùng chú thích của pandoc (đã nằm dưới ảnh). Bảng: chú thích chuyển xuống dưới bảng bằng đoạn style riêng "Table Caption". Đánh số theo chương (Bảng 4.1, Hình 2.1).
- **Danh mục bảng, hình:** trường TOC của Word lọc theo style chú thích (`TOC \t "Table Caption,1"` và `"Image Caption,1"`). Danh mục từ viết tắt: bảng viết tay trong `draft/`.
- **Đánh số trang:** chia 3 section. Trang trống và phần đầu không có số. Từ Chương 1 Mở đầu bắt đầu từ 1, số ở giữa chân trang.
- **Mục lục:** cấp 1–2. Word cập nhật khi mở (và `count-pages.sh` cập nhật trước khi đếm).

## Các bước

1. Sao lưu `draft/` và `.docx` hiện tại sang `contexte/archive/report_db_v2_2026-11-08/`.
2. Viết lại `draft/` theo bố cục mới (00_front, 01_mo_dau, 02_csdl, 03_thuc_nghiem, 04_ket_qua, danh mục viết tắt). Số liệu E-DB7, E-DB8 chỉ lấy từ `src/system/bench/results/edb7_*.json`, `edb8_elastic.json` và `RESULTS_DB.md`.
3. Thêm hình E-DB7, E-DB8 vào `make_figures.py` nếu đủ chỗ; vẽ lại mọi biểu đồ bằng Times New Roman.
4. Sửa `build.py`: section, số trang, chú thích bảng, danh mục bảng/hình, font.
5. Build, đếm trang bằng `scripts/count-pages.sh`, chỉnh độ dài tới đúng 30 trang.
6. Kiểm tra: mọi tham chiếu "Bảng/Hình/Mục" khớp; trích dẫn đủ; xuất PDF và xem từng trang (trang trống, số trang bắt đầu đúng chỗ, chú thích dưới đối tượng, không có font khác TNR).
7. Cập nhật `PLAN.md`.

## Câu hỏi cần chốt

- 30 trang tính thế nào: toàn bộ file hay chỉ phần có số trang?
- Có đưa E-DB7 (PostgreSQL) và E-DB8 (Elasticsearch) vào báo cáo không?
- Ứng dụng minh họa và kết luận nằm trong chương Kết quả như đề xuất trên?
