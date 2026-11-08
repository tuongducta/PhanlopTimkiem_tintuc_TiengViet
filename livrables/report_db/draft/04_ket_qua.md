## Chương 4. Kết quả

### 4.1 E-DB1: InnoDB FULLTEXT so với Manticore BM25

| Engine | Truy vấn | P@10 | MAP@100 | nDCG@10 | p50 (ms) | p95 (ms) | QPS (4 luồng) |
|---|---|---|---|---|---|---|---|
| InnoDB | kw | 0,595 | 0,401 | 0,596 | 8,8 | 44,9 | 240 |
| Manticore | kw | 0,643 | 0,419 | **0,655** | **1,2** | 2,7 | **2.498** |
| InnoDB | doc | 0,600 | 0,436 | 0,597 | 213,1 | 355,8 | 14 |
| Manticore | doc | 0,733 | 0,549 | **0,739** | **11,1** | 17,7 | **244** |

**Bảng 4.1.** Kết quả E-DB1: chất lượng và hiệu năng tìm kiếm toàn văn

![Hình 4.1. E-DB1: chất lượng (trái) và độ trễ p50 thang log (phải).](figures/fig_edb1.png){width=85%}

**Nhận xét (Bảng 4.1, Hình 4.1):**
- **Manticore tốt hơn cả về chất lượng lẫn tốc độ.** nDCG@10 cao hơn 0,06 (kw) và 0,14 (doc); độ trễ thấp hơn 7–19 lần. Chi phí dựng chỉ mục của hai bên gần nhau: InnoDB 28,2 s, 135 MB; Manticore 22,2 s, 113 MB.
- **Khoảng cách chất lượng lớn nhất ở truy vấn dài.** BM25 chuẩn hóa độ dài văn bản (b) và bão hòa tần suất từ (k1). InnoDB không làm hai việc này, nên bài dài chứa nhiều từ phổ biến dễ được xếp cao.
- **Với truy vấn dài, InnoDB chỉ đạt 14 QPS**, không dùng được cho tính năng "bài tương tự". Tìm kiếm xếp hạng nên giao cho engine chuyên dụng.

### 4.2 E-DB2: Chỉ mục vector MariaDB MHNSW so với Manticore HNSW

| ef | MariaDB | Manticore |
|---|---|---|
| 10 | 0,985 · 0,53 ms | 0,929 · 0,85 ms |
| 40 | **0,997 · 0,46 ms** | 0,940 · 0,59 ms |
| 200 | 1,000 · 0,74 ms | 0,987 · 0,61 ms |

**Bảng 4.2.** Kết quả E-DB2: recall@10 và độ trễ p50 (M = 16)

![Hình 4.2. E-DB2: recall@10 theo ef. Nét liền là M = 16, nét đứt là M = 6.](figures/fig_edb2.png){width=72%}

**Nhận xét (Bảng 4.2, Hình 4.2):**
- **Ở cùng M và ef, MariaDB cho recall cao hơn rõ rệt.** Manticore cần ef = 200 mới đạt 0,987. Ở Manticore, ef = 10 và ef = 20 cho kết quả trùng nhau hoàn toàn; có thể engine áp một ngưỡng ef tối thiểu, nhưng tài liệu chưa xác nhận điều này.
- **Chi phí dựng:** MariaDB 1,7 s (M = 6) và 7,1 s (M = 16), dung lượng 52–58 MB gồm cả dữ liệu. Manticore 7,1–8,4 s, 38–41 MB.
- **Độ trễ của cả hai đều dưới 1 ms**, nhỏ hơn nhiều thời gian suy luận vector truy vấn (3–5 ms). Nút cổ chai nằm ở mô hình chứ không ở chỉ mục. Ở quy mô này, quét toàn bảng trong MariaDB cũng chỉ mất 7 ms.
- **nDCG@10 của mọi cấu hình nằm trong khoảng 0,811–0,818**, vì proxy "cùng chuyên mục" ít nhạy với việc lấy nhầm vài láng giềng. Khi so sánh chỉ mục ANN, độ đo đúng là recall so với vét cạn.

**Lựa chọn cho hệ thống: Manticore**, dù recall thấp hơn. Lý do là BM25 và vector nằm cùng một bảng, có lọc thuộc tính, và lấy top-k trong một truy vấn. Cấu hình đang dùng (M = 16, ef = 400) đạt recall ≥ 0,99. Nếu cần tìm kiếm thuần SQL, MariaDB với M = 16, ef = 40 là lựa chọn rất tốt.

### 4.3 E-DB4: Hybrid BM25 và vector

| Truy vấn | Phương pháp | P@10 | MAP@100 | nDCG@10 | p50 (ms) |
|---|---|---|---|---|---|
| kw | BM25 | 0,640 | 0,423 | 0,653 | 1,8 |
| kw | Vector (JOI) | 0,688 | **0,596** | 0,690 | 5,2 |
| kw | **Hybrid RRF** | **0,698** | 0,525 | **0,704** | 6,9 |
| doc | BM25 | 0,744 | 0,558 | 0,749 | 10,0 |
| doc | Vector (JOI) | 0,809 | **0,682** | 0,816 | 8,4 |
| doc | **Hybrid RRF** | **0,812** | 0,639 | **0,819** | 18,4 |

**Bảng 4.3.** Kết quả E-DB4. Độ trễ của vector gồm cả thời gian suy luận

![Hình 4.3. E-DB4: nDCG@10; truy vấn kw được tách theo có hay không chứa FI độ dài ≥ 2.](figures/fig_edb4.png){width=85%}

**Nhận xét (Bảng 4.3, Hình 4.3):**
- **Hybrid cho P@10 và nDCG@10 cao nhất.** Lợi ích rõ ở truy vấn ngắn: +0,014 so với vector và +0,051 so với BM25. Với truy vấn dài, hybrid gần như ngang vector (+0,003).
- **MAP@100 của hybrid thấp hơn vector** (0,525 so với 0,596 với kw), vì BM25 kéo bài sai chuyên mục vào phần đuôi. Hybrid hợp cho trang top-10; nếu cần thu hồi sâu thì vector tốt hơn.
- **Độ nhạy theo tham số:** d = 20 kém d = 100 (kw 0,687 so với 0,704); k = 60 và k = 200 gần như ngang nhau.
- **Truy vấn kw có chứa FI (56/1.000) dễ hơn hẳn**, và ở nhóm này vector hơn BM25 khoảng 0,09. Kết quả khớp lập luận của bài khảo sát, nhưng n nhỏ nên mới chỉ là gợi ý.
- **Độ trễ của hybrid gần bằng tổng hai nhánh.** Khi lọc theo chuyên mục, gồm cả tách từ, p50 là 1,1 ms với BM25, 3,3 ms với vector và 7,8 ms với hybrid. Có thể giảm độ trễ bằng cách chạy song song hai nhánh.

### 4.4 E-DB5: Giữ dấu hay gộp dấu

| Cấu hình | kw có dấu | kw không dấu | Truy vấn rỗng (kw không dấu) | doc | p50 doc (ms) |
|---|---|---|---|---|---|
| (a) bảng gộp dấu | 0,621 | 0,607 | 0% | 0,665 | 45,2 |
| **(b) giữ dấu** | **0,653** | 0,394 | **9%** | **0,749** | **11,0** |
| (c) giữ dấu + âm tiết | 0,651 | 0,398 | 0% | 0,632 | 71,3 |
| (d) trường gộp dấu | 0,615 | **0,615** | 0% | 0,664 | 36,4 |

**Bảng 4.4.** Kết quả E-DB5: nDCG@10 theo cách xử lý dấu

![Hình 4.4. E-DB5: nDCG@10 theo cách xử lý dấu.](figures/fig_edb5.png){width=85%}

**Nhận xét (Bảng 4.4, Hình 4.4):**
- **Gộp dấu gây nhập nhằng nghiêm trọng.** "bàn", "bán", "bản", "ban" khi giữ dấu khớp lần lượt 3.520, 4.183, 1.946 và 3.687 bài. Với `non_cjk`, cả bốn thành một token khớp 21.316 bài (63% kho). Riêng "bạn" vẫn tách riêng: `non_cjk` không gộp "ạ", tức việc gộp dấu của cấu hình mặc định không đều.
- **Với truy vấn có dấu, giữ dấu tốt hơn và nhanh hơn.** So với (a), kw tăng 0,032 và doc tăng 0,084, doc nhanh hơn 4 lần. Khớp thêm âm tiết (c) không có lợi, và với truy vấn dài còn chậm gấp 6 lần.
- **Với truy vấn không dấu, bảng giữ dấu gần như hỏng:** nDCG 0,39, 9% truy vấn rỗng. Trường gộp dấu (d) đạt 0,615, nhỉnh hơn bảng riêng (a). Dung lượng chỉ tăng 143 MB (bảng `news` từ 390 lên 533 MB), thay vì thêm một bảng 391 MB.
- **Hệ thống chọn nhánh tự động:** truy vấn có ít nhất một chữ có dấu đi (b); truy vấn không có dấu nào đi (d). Đo đầu-cuối với 1.000 truy vấn gõ tự do không dấu, nDCG@10 tăng từ 0,399 lên 0,534. Ở chế độ hybrid, vector suy luận từ chữ không dấu kéo kết quả xuống 0,473, nên hybrid bỏ nhánh vector khi truy vấn không dấu.

### 4.5 Ứng dụng minh họa

Ứng dụng viết bằng Streamlit (`src/system/app/`), gồm bốn trang. Khi khởi động, ứng dụng nạp vào bộ nhớ 5 mô hình Doc2Vec, 7 bộ phân loại, bảng FI và từ điển idf (khoảng 2 giây). Mọi dữ liệu còn lại được đọc từ hai CSDL theo từng yêu cầu.

**Phân loại bài báo** (Hình 4.5). Ứng dụng so sánh mốc Trans2Vec gốc (chạy đúng mã của tác giả), bốn biến thể TRANS-IT, TRANS-FI, Trans2Vec-IND, Trans2Vec-JOI, và mô hình cải tiến Trans2Vec-CAT (nối vector ba biến thể rồi đưa vào hồi quy logistic). Danh sách mô hình và độ đo không viết cứng trong mã: ứng dụng đọc từ `model_run` và `eval_result`, lấy lần chạy mới nhất của mỗi loại, nên sau khi huấn luyện lại, mô hình mới tự hiện ra mà không phải sửa code. Bảng 4.5 là kết quả trên 50.373 bài test.

| Mô hình | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| Mốc gốc | 0,852 | 0,824 | 0,824 | 0,823 |
| TRANS-IT | 0,874 | 0,850 | 0,846 | 0,847 |
| TRANS-FI | 0,854 | 0,827 | 0,826 | 0,826 |
| IND | 0,870 | 0,844 | 0,841 | 0,842 |
| JOI | 0,875 | 0,851 | 0,848 | 0,849 |
| CAT | **0,882** | **0,859** | **0,855** | **0,857** |

**Bảng 4.5.** Kết quả phân loại trên 50.373 bài test (Precision, Recall, F1 lấy trung bình đều 10 chuyên mục)

Phân loại một bài với cả sáu mô hình mất trung bình khoảng 10 ms; con số 106 ms trong Hình 4.5 là thời gian cả lượt trên giao diện cho một bài 248 từ. `classify_log` chỉ lưu hash SHA-256 của văn bản đầu vào, không lưu văn bản. Bên dưới kết quả, trang giải thích dự đoán của Trans2Vec-JOI bằng cách tô sáng các từ thuộc FI khớp với bài.

![Hình 4.5. Trang Phân loại (phần kết quả): chuyên mục do mô hình cải tiến chọn, sáu mô hình so sánh trên cùng bài, phân bố xác suất top-5.](figures/fig_ui_classify.png){width=46%}

**Tìm kiếm** (Hình 4.6). Người dùng chọn chế độ (BM25, vector, hybrid), lọc chuyên mục và số kết quả. Bảng kết quả hiện hạng của mỗi bài theo BM25 và theo vector, nên thấy được RRF gộp hai nguồn thế nào. Khung chi tiết lấy từ MariaDB phần đầu bài, các FI của bài (qua `article_itemset`) và tệp nguồn.

![Hình 4.6. Trang Tìm kiếm ở chế độ hybrid: mỗi kết quả kèm hạng BM25 và hạng vector; khung bên phải là chi tiết bài lấy từ MariaDB.](figures/fig_ui_search.png){width=58%}

**Dữ liệu và đánh giá** (Hình 4.7). Trang hoàn toàn dựa trên SQL: Accuracy và Macro-F1 từ `eval_result`; Precision và Recall suy từ ma trận nhầm lẫn; ma trận nhầm lẫn từ `v_confusion` (chọn được mô hình), kèm Precision, Recall, F1 theo từng chuyên mục; `v_corpus_stats`, `v_category_fi`; thống kê nhật ký. Bảng tổng hợp và ma trận nhầm lẫn dùng chung một định nghĩa "lần chạy đang dùng", nên mọi cột luôn thuộc cùng một lần chạy.

![Hình 4.7. Trang Dữ liệu và đánh giá: ma trận nhầm lẫn và Precision, Recall, F1 từng chuyên mục của Trans2Vec-CAT.](figures/fig_ui_data.png){width=58%}

**Tin mới nhất.** Trang hiển thị trạng thái ba nguồn RSS (từ `fetch_log`) và tin từ `v_latest_news`. Nút "Lấy tin ngay" gọi quy trình ở Mục 2.4.3, tối đa một lần mỗi 5 phút. Bộ lọc theo nguồn, trạng thái, chuyên mục và từ khóa có phân trang (`LIMIT … OFFSET`); mọi điều kiện lọc đi qua câu lệnh có tham số. Người dùng phân loại được từng tin hoặc hàng loạt (tối đa 200 tin mỗi lần bấm) bằng mô hình CAT; kết quả ghi vào `feed_item.pred_category`. RSS chỉ có tiêu đề và mô tả ngắn, nên phân phối dữ liệu khác bài VNTC.

**Kiểm thử.** `streamlit.testing.v1.AppTest` đi qua cả bốn trang không có lỗi; Playwright thao tác thử lọc, phân trang, phân loại hàng loạt, và `KILL` kết nối để kiểm tra kết nối tự nối lại. Dòng nhật ký do kiểm thử sinh ra đã được xóa.

### 4.6 Thảo luận và hạn chế

#### 4.6.1 Proxy độ liên quan

Các thực nghiệm coi một bài là "liên quan" nếu cùng chuyên mục với truy vấn. Proxy này cho phép đánh giá tự động, nhưng có ba hệ quả:
- **Đánh giá sai truy vấn ngắn.** Với "giá vàng tăng", mọi bài Kinh doanh đều tính là đúng, kể cả bài không nói gì về vàng; ngược lại, một bài Thế giới về giá vàng quốc tế bị tính là sai.
- **Kém nhạy với chỉ mục ANN.** Recall đổi từ 0,86 đến 1,0 mà nDCG chỉ dao động 0,007 (E-DB2).
- **Ưu ái biểu diễn theo chủ đề.** Vector Trans2Vec gom bài theo chủ đề nên hưởng lợi hơn BM25; một phần khoảng cách ở E-DB4 có thể đến từ proxy.

Cần một tập truy vấn có nhãn liên quan do người gán, dù chỉ khoảng 50 truy vấn. Báo cáo chưa làm được việc này.

#### 4.6.2 Nhất quán giữa hai hệ

Hiện Manticore được **dựng lại toàn bộ** sau mỗi lần nạp hoặc huấn luyện. Sau khoảng 100 giây, Manticore phản ánh chính xác MariaDB, và bước kiểm tra số lượng bảo đảm không thiếu tài liệu. Kho VNTC là tĩnh nên cách này đủ dùng. Khi dữ liệu thay đổi liên tục, ví dụ đưa tin RSS vào kho tìm kiếm, cần đồng bộ tăng dần. Cách "ghi kép" (ứng dụng ghi MariaDB rồi ghi Manticore) có lỗ hổng kinh điển [@kleppmann2017]: tiến trình chết giữa hai lần ghi làm hai hệ lệch nhau mà không ai biết, và hai luồng ghi song song có thể đến hai hệ theo thứ tự khác nhau.

Phương án phù hợp là **mẫu outbox**: trong **cùng giao dịch** ghi `feed_item`, ứng dụng ghi thêm một dòng vào bảng `sync_outbox(id, entity, entity_id, op)`; một tiến trình nền đọc outbox theo thứ tự `id`, áp lên Manticore bằng `REPLACE` hoặc `DELETE` (đều idempotent) rồi đánh dấu đã xử lý (cột `feed_item.indexed_at` đã có sẵn). Kết quả là **nhất quán cuối cùng**: Manticore có thể chậm vài giây nhưng không mất thay đổi nào. Phương án khác là đọc binlog của MariaDB (CDC).

#### 4.6.3 Những gì chưa làm và các giới hạn khác

Bảng 4.6 liệt kê các hạng mục chưa làm.

| Hạng mục | Hướng làm |
|---|---|
| E-DB3: khai phá FI trong DBMS | Đếm support bằng self-join trên `article_item` theo hướng SETM [@houtsma1995] hoặc các phương án tích hợp của Sarawagi và cộng sự [@sarawagi1998]; so với Python |
| E-DB6: ghi kép có lỗi | Kiểm chứng mẫu outbox ở Mục 4.6.2 |
| Nguyên tử ở mức lần chạy | Cột `status` cho `model_run` (Mục 2.4.1) |

**Bảng 4.6.** Các hạng mục chưa làm và hướng làm

**Các giới hạn khác:**
- **Môi trường và quy mô:** một máy, Docker trên macOS, 84 nghìn tài liệu nằm gọn trong bộ nhớ. Các so sánh tương đối vẫn có giá trị vì cùng điều kiện, nhưng kết luận "quét toàn bảng cũng đủ nhanh" không còn đúng khi kho lên hàng triệu bài.
- **Bài trùng của VNTC:** ảnh hưởng tới Macro-F1 không đáng kể (JOI 0,8498 so với 0,8488 khi bỏ các bài trùng), nhưng kết quả tìm kiếm bắt buộc phải khử trùng khi hiển thị.
- **Bảo mật:** mật khẩu chỉ dành cho máy cá nhân, cổng chỉ mở trên 127.0.0.1, và ứng dụng dùng một tài khoản có quyền ghi mọi bảng. Khi triển khai thật, nên tách tài khoản chỉ đọc cho trang tra cứu và tài khoản chỉ được `INSERT` vào bảng nhật ký.

### 4.7 Kết luận

Báo cáo đã trình bày phần cơ sở dữ liệu của một hệ thống phân loại và tìm kiếm tin tức tiếng Việt, từ thiết kế lược đồ tới vận hành thực tế trên 84.132 bài báo. Đối chiếu với ba mục tiêu ở Mục 1.2:

**Mục tiêu 1, MariaDB làm nguồn dữ liệu gốc.** Lược đồ 16 bảng mô hình hóa đủ vòng đời dữ liệu học máy: transaction và tập phổ biến dạng quan hệ nhiều–nhiều; lịch sử lần chạy có quan hệ cha–con và siêu tham số dạng JSON; vector với kiểu `VECTOR(128)` có kiểm tra số chiều; dự đoán kèm phân phối xác suất; nhật ký phân vùng theo tháng. Các quyết định quan trọng đều xuất phát từ kiểm tra trên bản cài thật: chọn collation giữ dấu sau khi thấy `'bàn' = 'bán'` dưới collation mặc định; bỏ phân vùng `article_item` vì xung đột với khóa ngoại; không đặt chỉ mục vector lên bảng nhiều lần chạy vì chỉ mục không lọc được; thêm cột sinh `body_md5` sau khi một phép JOIN trên biểu thức chạy hơn 5 phút.

**Mục tiêu 2, Manticore làm chỉ mục phái sinh.** Bảng `news` phục vụ cả BM25, vector HNSW và hybrid trong một engine, giữ dấu và từ ghép tiếng Việt, có trường gộp dấu cho truy vấn không dấu, và dựng lại được toàn bộ từ MariaDB trong khoảng 100 giây.

**Mục tiêu 3, đánh giá.** Bốn kết luận chính:
1. Với tìm kiếm toàn văn tiếng Việt, engine chuyên dụng vượt chỉ mục toàn văn của InnoDB cả về chất lượng lẫn tốc độ.
2. Chỉ mục vector của MariaDB 11.8 cạnh tranh tốt, thậm chí cho recall cao hơn Manticore ở cùng tham số. Ở quy mô này, thời gian suy luận của mô hình mới là nút cổ chai, không phải chỉ mục.
3. Hybrid RRF cho top-10 tốt nhất, nhất là với truy vấn ngắn, nhưng đánh đổi chất lượng ở phần đuôi danh sách.
4. Giữ dấu là cấu hình đúng cho tiếng Việt có dấu. Với người dùng gõ không dấu, hệ thống tự chuyển sang trường gộp dấu, nâng nDCG@10 từ 0,394 lên 0,615.

**Hướng tiếp theo:** đồng bộ tăng dần bằng mẫu outbox để đưa tin RSS vào kho tìm kiếm; bổ sung tập truy vấn có nhãn liên quan do người gán; hoàn thành thực nghiệm khai phá tập phổ biến ngay trong DBMS (E-DB3).
