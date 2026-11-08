## Chương 3. Thực nghiệm

### 3.1 Môi trường và dữ liệu

Mọi thực nghiệm chạy trên một máy macOS. MariaDB 11.8.9 và Manticore Search 29.9.0 chạy trong Docker (máy ảo 7,6 GB RAM) với cấu hình ở Mục 2.1; client là Python 3.11 trên cùng máy, nên độ trễ đo được gồm cả một lượt khứ hồi qua cổng cục bộ. Kho tìm kiếm là 33.759 bài train của VNTC-10, đã tách từ bằng pyvi; vector là Trans2Vec-JOI 128 chiều, chuẩn hóa L2. Mã nguồn ở `src/system/bench/`, số liệu gốc ở `src/system/bench/results/`.

### 3.2 Giao thức đánh giá

Các thực nghiệm dùng cùng giao thức với phần tìm kiếm của bài khảo sát, để hai phần so sánh được với nhau:
- **Truy vấn:** 1.000 bài test, mỗi chuyên mục 100 bài (seed 0), ở hai dạng: **doc** là 50 item có tf·idf cao nhất của bài, mô phỏng "tìm bài tương tự"; **kw** là 3 item cao nhất, mô phỏng truy vấn từ khóa ngắn.
- **Độ liên quan:** bài cùng chuyên mục với truy vấn. Đây là proxy; Mục 4.6.1 bàn về giới hạn của nó.
- **Độ đo chất lượng:** P@10, MAP@100, nDCG@10; với chỉ mục vector thêm recall@10 so với tìm vét cạn.
- **Độ đo hiệu năng:** độ trễ p50 và p95 đo từ client, QPS khi chạy 4 luồng, thời gian dựng và dung lượng chỉ mục.

### 3.3 Thiết lập các thực nghiệm

Bảng 3.1 tóm tắt bốn thực nghiệm. E-DB3 (khai phá FI bằng SQL) và E-DB6 (ghi kép có lỗi) đã bỏ khỏi phạm vi khi chốt kế hoạch.

| Mã | Câu hỏi | Các cấu hình so sánh | Script |
|---|---|---|---|
| E‑DB1 | Tìm toàn văn nên dùng InnoDB hay Manticore? | InnoDB FULLTEXT `NATURAL LANGUAGE MODE`; Manticore BM25 | `edb1_fulltext.py` |
| E‑DB2 | Chỉ mục vector nên dùng của MariaDB hay Manticore? | MariaDB MHNSW; Manticore HNSW; M = 6 hoặc 16; ef = 10, 20, 40, 100, 200 | `edb2_vector.py` |
| E‑DB4 | Hybrid có hơn từng thành phần không? | BM25; vector JOI; hybrid RRF (k = 60, d = 100) | `edb4_hybrid.py` |
| E‑DB5 | Nên giữ hay gộp dấu khi đánh chỉ mục? | (a) bảng gộp dấu; (b) giữ dấu; (c) giữ dấu + âm tiết; (d) trường gộp dấu | `edb5_diacritics.py` |

**Bảng 3.1.** Tóm tắt bốn thực nghiệm

**E-DB1.** Hai engine đánh chỉ mục cùng cột `body_seg`. InnoDB dùng `NATURAL LANGUAGE MODE`, đã chỉnh như Mục 2.3.2. Manticore dùng BM25 với k1 = 1,2 và b = 0,75.

**E-DB2.** 33.759 vector Trans2Vec-JOI 128 chiều, khoảng cách cosine, chép sang bảng riêng ở mỗi engine. Chân lý là top-10 vét cạn bằng numpy (nDCG@10 = 0,8158; 1,9 ms mỗi truy vấn khi tính theo lô).

**E-DB4.** Chạy trên bảng `news` của Manticore. RRF dùng k = 60, mỗi nguồn đóng góp d = 100 ứng viên; thử thêm d = 20 và k = 200 để xem độ nhạy. Truy vấn kw được tách thêm theo có hay không chứa FI độ dài ≥ 2. Độ trễ của vector gồm cả thời gian suy luận vector truy vấn.

**E-DB5.** Bốn cấu hình BM25, thêm một bộ truy vấn kw đã bỏ dấu để mô phỏng người dùng gõ không dấu:
- (a) bảng riêng `news_fold` dùng `non_cjk`: gộp dấu, `_` là dấu tách;
- (b) bảng `news`: giữ dấu và giữ từ ghép;
- (c) như (b), khớp thêm âm tiết trên `body_syl`;
- (d) trường `title_fold`, `body_fold` trong chính bảng `news`, văn bản được gộp dấu ở Python (bỏ dấu, đ → d) trước khi đánh chỉ mục, vì `charset_table` áp cho cả bảng.

Cấu hình (d) được thêm sau lần đo đầu, theo kết quả của chính thực nghiệm này. Số liệu E-DB4 được đo sau khi thêm (d); so với lần đo trước đó, nDCG@10 lệch không quá 0,005.
