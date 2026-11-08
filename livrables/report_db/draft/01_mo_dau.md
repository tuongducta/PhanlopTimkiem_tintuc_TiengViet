## Chương 1. Mở đầu

### 1.1 Bối cảnh

Báo cáo này đi cùng bài khảo sát môn Tri thức dữ liệu về biểu diễn Trans2Vec cho tin tức tiếng Việt [@survey]. Trans2Vec coi mỗi bài báo là một *transaction* (tập các từ đặc trưng), khai phá các *tập phổ biến* (frequent itemsets, FI), rồi học vector cho bài bằng mô hình Paragraph Vector [@trans2vec; @le2014].

Thực nghiệm của bài khảo sát chạy trên tệp và bộ nhớ của Python: đủ cho nghiên cứu, nhưng không lưu và so sánh được các lần huấn luyện, không tìm kiếm trực tuyến, không ghi lại truy vấn, và không nhận tin mới.

Phần CSDL của đề tài trả lời câu hỏi: **lưu trữ và truy vấn dữ liệu của một hệ thống phân loại và tìm kiếm tin tức tiếng Việt thế nào cho đúng và đủ nhanh**. Hệ thống phải xử lý cùng lúc dữ liệu quan hệ có ràng buộc toàn vẹn, dữ liệu bán cấu trúc (siêu tham số, phân phối xác suất), vector dày 128 chiều, và văn bản cần tìm kiếm toàn văn bằng một ngôn ngữ có dấu thanh và từ ghép nhiều âm tiết.

### 1.2 Mục tiêu đề tài

Đề tài có ba mục tiêu:

1. **Thiết kế MariaDB làm nguồn dữ liệu gốc.** Lược đồ quan hệ phủ toàn bộ vòng đời dữ liệu, từ văn bản gốc tới nhật ký và tin RSS, kèm chỉ mục được kiểm chứng bằng `EXPLAIN` và cách nạp dữ liệu bảo đảm tính đúng của giao dịch.
2. **Dựng Manticore Search làm chỉ mục tìm kiếm phái sinh.** Bảng tìm kiếm hỗ trợ BM25, vector HNSW và hybrid, xử lý đúng dấu thanh và từ ghép tiếng Việt, và dựng lại được hoàn toàn từ MariaDB.
3. **Đánh giá bằng thực nghiệm và ứng dụng.** Bốn thực nghiệm trả lời bốn câu hỏi thiết kế: nên dùng InnoDB FULLTEXT hay Manticore để tìm toàn văn; nên dùng chỉ mục vector của MariaDB hay của Manticore; hybrid có hơn từng thành phần không; nên giữ hay gộp dấu khi đánh chỉ mục. Ứng dụng minh họa chạy trên dữ liệu thật.

### 1.3 Phạm vi

Các mô hình học máy thuộc phạm vi bài khảo sát. Mọi số liệu đo trên một máy macOS. MariaDB và Manticore chạy trong Docker (máy ảo 7,6 GB RAM); client là Python 3.11. Báo cáo không xét replication, phân tán và phân quyền nhiều người dùng.

Mã nguồn nằm trong `src/system/` (lược đồ ở `db/`, nạp dữ liệu ở `pipeline/`, ứng dụng ở `app/`, thực nghiệm ở `bench/`). Chương 2 trình bày hai hệ CSDL, Chương 3 mô tả thiết lập thực nghiệm, Chương 4 trình bày kết quả, ứng dụng, thảo luận và kết luận.
