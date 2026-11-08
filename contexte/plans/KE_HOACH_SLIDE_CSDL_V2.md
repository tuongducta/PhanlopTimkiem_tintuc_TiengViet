# Kế hoạch: viết lại `CSDL_TrinhBay.pptx` và thực nghiệm so sánh engine

Trạng thái: **đã duyệt và thực hiện** (31/10/2026). Đặt tên E-DB7, E-DB8 vì `SPEC.md` đã dành E-DB6 cho ghi kép.

## Vấn đề

Dàn ý mới yêu cầu so sánh MariaDB với PostgreSQL và Manticore với Elasticsearch. Dự án chưa từng đo hai cặp này: `RESULTS_DB.md` chỉ có InnoDB so với Manticore và MHNSW so với HNSW của Manticore. Theo `AGENTS.md`, số liệu phải lấy từ kết quả thật, nên phải đo trước khi làm slide kết quả.

## Cần duyệt

| Việc | Chi tiết |
|---|---|
| Tải image | `postgres:17`, `elasticsearch:8.x` (khoảng 1,5 GB; đĩa còn 104 GB) |
| Cài thư viện | `psycopg[binary]` vào `.venv-exp`. Elasticsearch gọi HTTP bằng `requests` có sẵn |
| Ghi đè slide | Sao lưu bản cũ sang `contexte/archive/` trước, vì file chưa nằm trong git. Cần đóng file trên PowerPoint |

## Thực nghiệm

Compose riêng `src/system/bench/compare/docker-compose.yml`, không đụng hai container đang chạy và không đổi DDL của hệ thống. MariaDB vẫn là nguồn; chỉ đọc từ đó để chép dữ liệu. Dọn container và volume sau khi đo xong (giữ lại JSON kết quả).

### E-DB7: MariaDB 11.8 so với PostgreSQL 17

- **Dữ liệu:** `category`, `article`, `item`, `article_item` (4,15 triệu dòng), chép nguyên, cùng khóa chính và chỉ mục phụ.
- **Cấu hình:** bộ đệm bằng nhau (1 GB), chạy `ANALYZE` trước khi đo.
- **Truy vấn:** mỗi loại làm nóng rồi đo lặp, báo p50 và p95.

| Mã | Truy vấn | Điểm cần xem |
|---|---|---|
| Q1 | Lấy một bài theo khóa chính | Tra cứu điểm |
| Q2 | Transaction của một bài, nối `item`, `ORDER BY rnk` | Chỉ mục cụm của InnoDB so với heap |
| Q3 | Đếm số bài chứa một từ | Chỉ mục phủ |
| Q4 | Top từ theo chuyên mục (như `v_category_top_item`) | Tổng hợp và nối nhiều bảng |
| Q5 | Bài test trùng bài train theo `body_md5` | Tự nối trên cột có chỉ mục |

### E-DB8: Manticore 29.9 so với Elasticsearch 8

- **Giao thức:** như E-DB1: 1.000 truy vấn `kw` và `doc`, kho 33.759 bài train.
- **BM25:** cùng cột `body_seg`, tách theo khoảng trắng để giữ dấu và `_`, k1=1,2, b=0,75.
- **Vector:** 33.759 vector JOI 128 chiều, M=16, so với top-10 vét cạn (như E-DB2).
- **Đo:** p50, p95, QPS 4 luồng, nDCG@10, recall@10, thời gian dựng, dung lượng.
- **Công bằng giao thức:** gọi cả hai engine qua HTTP, vì Elasticsearch không có cổng MySQL. Con số Manticore vì vậy có thể khác E-DB1 (SQL).
- **Heap Elasticsearch:** 2 GB, ghi rõ trong slide vì ảnh hưởng kết quả.

**Giới hạn phải nêu khi trình bày:** đo trên một máy, Docker trên macOS (7,65 GiB RAM cho Docker), không tinh chỉnh sâu. Kết quả chỉ đúng cho dữ liệu và cấu hình này, không phải kết luận chung về engine.

Script chạy nền, in tiến độ, chạy lại được. Kết quả ở `src/system/bench/results/edb6_*.json`, `edb7_*.json` và thêm vào `RESULTS_DB.md`.

## Dàn ý slide (khoảng 12 slide, có ghi chú thuyết trình)

1. Tiêu đề
2. Mục tiêu đề tài
3. Giới thiệu MariaDB
4. Giới thiệu Manticore Search
5. MariaDB dùng vào đâu, dùng tính năng gì trong dự án
6. Manticore dùng vào đâu, dùng tính năng gì trong dự án
7. Ưu điểm của hai hệ và vì sao dùng cả hai
8. Dữ liệu của dự án
9. Thiết lập thực nghiệm
10. E-DB7: MariaDB so với PostgreSQL
11. E-DB8: Manticore so với Elasticsearch
12. Kết quả và kết luận

Số liệu slide 5–8 lấy từ DDL, CSDL thật và `RESULTS_DB.md`. Slide 10–11 chỉ lấy từ JSON mới đo. Nội dung thiết kế và E-DB1, 2, 4, 5 của bản cũ được lược bỏ khỏi slide chính theo dàn ý mới.

## Ngoài phạm vi

Không sửa báo cáo CSDL (`livrables/report_db/draft/`). Nếu cần đưa E-DB7, E-DB8 vào báo cáo thì làm việc riêng, vì báo cáo bị giới hạn 25–30 trang.
