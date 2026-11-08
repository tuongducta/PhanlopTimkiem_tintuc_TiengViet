## Danh mục từ viết tắt

| Viết tắt | Tiếng Anh | Nghĩa tiếng Việt |
|---|---|---|
| ACID | Atomicity, Consistency, Isolation, Durability | Bốn tính chất của giao dịch |
| ANN | Approximate Nearest Neighbor | Tìm láng giềng gần đúng |
| BM25 | Best Matching 25 | Hàm xếp hạng toàn văn theo mô hình xác suất |
| CDC | Change Data Capture | Bắt thay đổi dữ liệu từ nhật ký của CSDL |
| CSDL | Database | Cơ sở dữ liệu |
| CTE | Common Table Expression | Biểu thức bảng dùng chung (`WITH`) |
| DDL | Data Definition Language | Ngôn ngữ định nghĩa dữ liệu |
| DBMS | Database Management System | Hệ quản trị cơ sở dữ liệu |
| FI | Frequent Itemset | Tập phổ biến |
| HNSW | Hierarchical Navigable Small World | Đồ thị nhiều tầng cho tìm láng giềng gần đúng |
| idf | Inverse Document Frequency | Tần suất nghịch đảo tài liệu |
| JSON | JavaScript Object Notation | Định dạng dữ liệu bán cấu trúc |
| kNN | k-Nearest Neighbors | k láng giềng gần nhất |
| MAP | Mean Average Precision | Trung bình độ chính xác bình quân |
| MHNSW | MariaDB HNSW | Chỉ mục vector HNSW của MariaDB |
| nDCG | Normalized Discounted Cumulative Gain | Độ đo chất lượng xếp hạng có chiết khấu theo vị trí |
| NFC | Normalization Form C | Dạng chuẩn hóa Unicode tổ hợp sẵn |
| P@10 | Precision at 10 | Độ chính xác trong 10 kết quả đầu |
| p50, p95 | 50th, 95th percentile | Trung vị và phân vị 95 của độ trễ |
| QPS | Queries Per Second | Số truy vấn mỗi giây |
| RRF | Reciprocal Rank Fusion | Gộp danh sách theo nghịch đảo thứ hạng |
| RSS | Really Simple Syndication | Định dạng phát tin của các trang báo |
| RT | Real-time table | Bảng ghi được trực tiếp của Manticore |
| SQL | Structured Query Language | Ngôn ngữ truy vấn có cấu trúc |
| tf·idf | Term Frequency · Inverse Document Frequency | Trọng số từ theo tần suất trong bài và độ hiếm trong kho |
| VNTC | Vietnamese News Text Classification corpus | Bộ dữ liệu phân loại tin tức tiếng Việt |

## Chương 1. Mở đầu

### 1.1 Bối cảnh

Báo cáo này đi cùng bài khảo sát môn Tri thức dữ liệu về biểu diễn Trans2Vec cho tin tức tiếng Việt [1]. Trans2Vec coi mỗi bài báo là một *transaction* (tập các từ đặc trưng), khai phá các *tập phổ biến* (frequent itemsets, FI), rồi học vector cho bài bằng mô hình Paragraph Vector [2, 3].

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

## Chương 2. Các hệ cơ sở dữ liệu: MariaDB và Manticore Search

### 2.1 Kiến trúc và phân vai

Hệ thống có ba thành phần (Bảng 2.1, Hình 2.1). Nguyên tắc xuyên suốt: **mọi dữ liệu trong Manticore đều dựng lại được từ MariaDB**, nên Manticore có thể bị xóa và nạp lại bất kỳ lúc nào. Đây là mô hình "hệ thống ghi nhận và dữ liệu phái sinh" [4]: hệ ghi nhận giữ phiên bản đúng duy nhất, còn hệ phái sinh là bản sao đã biến đổi, tối ưu cho một kiểu truy vấn.

| Thành phần | Vai trò | Lý do chọn |
|---|---|---|
| MariaDB 11.8.9 | Nguồn dữ liệu gốc: bài báo, transaction, FI, mô hình, vector, dự đoán, đánh giá, nhật ký, tin RSS | ACID, khóa ngoại, CTE và window function, JSON; có kiểu `VECTOR` và chỉ mục vector [5] |
| Manticore Search 29.9.0 | Chỉ mục tìm kiếm: toàn văn BM25, vector HNSW, lọc thuộc tính | Engine chuyên dụng; dùng giao thức MySQL nên Python dùng chung một driver cho cả hai hệ [6] |
| Python 3.11 | Tách từ (pyvi [7]), khai phá FI, Doc2Vec (gensim [8]), bộ phân loại, ứng dụng Streamlit | Mô hình nằm ở tầng ứng dụng; CSDL chỉ lưu dữ liệu, vector và kết quả |

**Bảng 2.1.** Phân vai giữa các thành phần của hệ thống

Không dùng một hệ duy nhất vì InnoDB FULLTEXT kém Manticore rõ rệt với tiếng Việt (Mục 4.1). Ngược lại, Manticore không có khóa ngoại, không có giao dịch nhiều câu lệnh đầy đủ và không có truy vấn phân tích phong phú, nên không giữ được vai trò nguồn gốc.

![Hình 2.1. Kiến trúc hệ thống: luồng xử lý lô ghi vào MariaDB; Manticore được dựng lại từ MariaDB; ứng dụng đọc cả hai.](figures/fig_arch.png){width=88%}

**Luồng xử lý lô** gồm sáu bước (Bảng 2.2). Bước A3 đọc dữ liệu từ CSDL chứ không từ tệp trung gian, nhờ vậy mọi mô hình truy ngược được về đúng các dòng `article_item` đã dùng. Các bước A3–A5 tái hiện kết quả của bài khảo sát với sai lệch Macro-F1 không quá 0,004, do gensim huấn luyện đa luồng nên không tất định.

| Bước | Công việc | Script | Bảng ghi |
|---|---|---|---|
| A1 | Đọc VNTC (UTF-16), chuẩn hóa NFC, tách tiêu đề và thân bài | `load_articles.py` | `category`, `article` |
| A2 | Tách từ pyvi, xây từ vựng trên train, chọn top-50 item theo tf·idf | `load_articles.py` | `item`, `article_item` |
| A3 | Đọc transaction **từ MariaDB**, khai phá FI trên train (δ = 0,535%) | `train_models.py` | `model_run`, `itemset`, `itemset_item`, `article_itemset` |
| A4 | Huấn luyện Doc2Vec cho từng biến thể, suy luận vector | `train_models.py`, `train_variants.py` | `model_run`, `article_vector` |
| A5 | Huấn luyện bộ phân loại, dự đoán tập test, đánh giá | như trên | `prediction`, `eval_result` |
| A6 | Dựng lại bảng Manticore từ MariaDB | `sync_manticore.py` | Manticore `news` |

**Bảng 2.2.** Các bước xử lý lô (đánh số như trong mã nguồn)

Tin RSS của VnExpress, Tuổi Trẻ và Thanh Niên do `fetch_news.py` thu thập và ghi vào các bảng riêng, **không trộn** vào `article`, để dữ liệu ngoài không làm bẩn tập train và test.

**Luồng trực tuyến:**
- **Phân loại:** tách từ, chọn top-50 item, khớp FI (bảng FI nạp sẵn trong bộ nhớ), suy luận vector, chạy các bộ phân loại, ghi `classify_log`.
- **Tìm kiếm:** Manticore chạy `MATCH()` (BM25) và `knn()`, mỗi nhánh lấy 100 ứng viên, lọc chuyên mục được đẩy xuống Manticore; ứng dụng gộp hai danh sách bằng RRF, khử trùng theo `body_md5` của MariaDB, lấy chi tiết bài và FI từ MariaDB, rồi ghi `search_log`.

**Triển khai.** Hai dịch vụ chạy bằng Docker Compose với phiên bản ghim cố định, chỉ mở cổng trên 127.0.0.1. MariaDB đặt `innodb-buffer-pool-size=1G` để phần nóng của `article_item` nằm trong bộ nhớ, `mhnsw-max-cache-size=512M` cho đồ thị HNSW, `innodb-ft-min-token-size=1` và `innodb-ft-enable-stopword=0` vì tiếng Việt có nhiều âm tiết 1–2 ký tự và danh sách stopword mặc định là tiếng Anh. Toàn bộ dữ liệu chiếm khoảng 2,4 GB trong MariaDB và khoảng 1 GB trong Manticore.

### 2.2 MariaDB: thiết kế lược đồ

#### 2.2.1 Tổng quan lược đồ

Lược đồ gồm 16 bảng và 5 view, chia thành năm nhóm (Hình 2.2, Bảng 2.3). DDL đầy đủ nằm ở `src/system/db/schema.sql`, `views.sql` và `feed.sql`. Các bảng còn lại đều nhỏ: `itemset` 3.586 dòng, `itemset_item` 5.485 dòng, `model_run` 15 dòng, `eval_result` 42 dòng, ba bảng RSS và hai bảng nhật ký.

![Hình 2.2. Sơ đồ quan hệ của lược đồ MariaDB. Số ở góc là số dòng; mũi tên đi từ bảng con tới bảng cha theo khóa ngoại.](figures/fig_er.png){width=88%}

| Bảng | Số dòng | Dữ liệu + chỉ mục |
|---|---|---|
| `article` | 84.132 | 1.413 + 14 MB |
| `article_item` (transaction) | 4.146.151 | 215 + 87 MB |
| `article_itemset` | 3.114.776 | 90 + 77 MB |
| `article_vector` | 420.660 (5 lần chạy × 84.132) | 341 + 6 MB |
| `prediction` | 352.611 (7 bộ phân loại × 50.373) | 72 + 12 MB |
| `item` | 135.546 | 7 + 4 MB |

**Bảng 2.3.** Các bảng lớn và khối lượng dữ liệu (21/10/2026)

#### 2.2.2 Collation tiếng Việt

Collation mặc định của server, `utf8mb4_uca1400_ai_ci`, **không phân biệt dấu**. Trên bản cài thật, `'bàn' = 'bán'` trả về 1, và FULLTEXT tìm "bàn" khớp cả "bán" lẫn "bạn". Với tiếng Việt, dấu thanh phân biệt nghĩa, nên đây là lỗi chứ không phải tiện ích. Lược đồ dùng hai collation:
- **Cột văn bản:** `utf8mb4_uca1400_vietnamese_as_ci`. Collation này giữ dấu, không phân biệt hoa thường, và sắp xếp đúng bảng chữ cái tiếng Việt.
- **`item.token`, `itemset.label`:** `utf8mb4_bin`, so khớp tuyệt đối như từ vựng của gensim. Nhờ vậy hai token khác nhau trong mô hình không thể trùng nhau trong CSDL.

Collation của **kết nối** cũng phải đặt giống như vậy (`src/system/config.py`). Hằng chuỗi trong câu SQL được so theo collation của kết nối, nên nếu để mặc định thì `WHERE token = 'bàn'` vẫn gộp dấu.

#### 2.2.3 Transaction và tập phổ biến: quan hệ nhiều–nhiều

Dữ liệu cho khai phá FI thường là tệp "mỗi dòng một transaction". Trong CSDL, lưu như vậy là một cột chứa danh sách, vi phạm dạng chuẩn 1. Lược đồ tách thành các bảng:
- **`item`:** từ vựng. `idf` để `NULL` cho từ dừng và từ quá hiếm; các từ này không vào transaction nhưng vẫn được lưu để giải thích.
- **`article_item(article_id, item_id, tf, tfidf, rnk)`:** **bảng transaction**, mỗi dòng là một cặp (bài, từ). Cột `rnk` lưu thứ hạng trong top-50, nên dựng được transaction với k nhỏ hơn bằng `WHERE rnk <= k` mà không phải tính lại.
- **`itemset`:** mỗi FI một dòng, gắn với lần khai phá đã sinh ra nó (`run_id`), có `UNIQUE(run_id, label)` và cột `wilson_lo` (cận dưới khoảng tin cậy Wilson của support).
- **`itemset_item`:** các phần tử của FI.
- **`article_itemset`:** FI nào khớp bài nào, dùng để giải thích kết quả, ví dụ "bài này chứa {bóng, đội}".

Thiết kế này cho phép dùng SQL để kiểm chứng thuật toán. Một truy vấn tìm FI có tập cha trực tiếp cùng support trả về **rỗng**, tức mọi FI đều đóng. Kết quả này khớp với kiểm tra bằng Python và dẫn tới một đính chính cho bài khảo sát: ở cấu hình này, bước lọc FI đóng không có tác dụng.

#### 2.2.4 Lịch sử mô hình: `model_run`

Mỗi lần khai phá FI, huấn luyện embedding hay huấn luyện bộ phân loại tạo một dòng `model_run`. Cột `kind` là loại lần chạy (`fim`, `trans-it`, `trans2vec-joi`, `lr`…); `parent_id` là khóa ngoại tự tham chiếu (bộ phân loại có cha là lần chạy embedding, embedding có cha là lần khai phá FI). `params` và `metrics` có kiểu `JSON` kèm `CHECK (JSON_VALID(...))`, vì mỗi loại mô hình có bộ siêu tham số khác nhau; tách thành cột sẽ ra hàng chục cột phần lớn là `NULL`. Các giá trị **cần truy vấn thường xuyên** nằm ở bảng riêng `eval_result(run_id, task, metric, config, value)`, nên ứng dụng chỉ việc `SELECT … WHERE metric = 'macro_f1'`.

Hiện có 15 lần chạy; id 14 bị trống do một lần chạy lỗi đã rollback (Mục 2.4.2). Câu hỏi "Macro-F1 0,857 đến từ mô hình nào, dùng FI nào, siêu tham số gì?" được trả lời bằng một truy vấn đệ quy trên `parent_id`.

#### 2.2.5 Vector, dự đoán và cột sinh

**`article_vector(article_id, run_id, vec VECTOR(128))`** lưu vector đã chuẩn hóa L2. Khóa chính hai cột cho phép nhiều lần chạy cùng tồn tại. Vì vậy bảng **không** có chỉ mục vector; Mục 2.3.3 giải thích lý do.

**`prediction`** có hai phần: nhãn dự đoán là cột riêng, có khóa ngoại tới `category` và chỉ mục `(run_id, pred_category_id)`, phục vụ ma trận nhầm lẫn; phân phối xác suất (`proba`) để dạng JSON vì chỉ dùng để hiển thị.

**Cột sinh `body_md5`.** VNTC có bài trùng y hệt nội dung: 3.415 nhóm, tức 4.984 bản thừa. 3.056 bài test (6,1%) có bản sao trong train, và 380 nhóm mang nhãn khác nhau. Để khử trùng, lược đồ thêm cột:

```sql
body_md5 BINARY(16) AS (UNHEX(MD5(body))) STORED,  KEY ix_body_md5 (body_md5)
```

Cột khai báo `STORED` chứ không `VIRTUAL`: hash của văn bản dài được tính một lần khi ghi, và cột đánh chỉ mục được. Kiểu `BINARY(16)` chỉ tốn một nửa chỗ so với chuỗi hex. Lệnh `ALTER TABLE` mất 18 giây. Tác dụng của cột này nằm ở Mục 2.3.4.

#### 2.2.6 Phân vùng bảng nhật ký, và vì sao không phân vùng `article_item`

Thiết kế ban đầu định phân vùng `article_item` theo `split`. Ý định này va vào một giới hạn của InnoDB: **bảng phân vùng không được có khóa ngoại, và cũng không được là đích của khóa ngoại** [9]. Nhóm giữ khóa ngoại vì ba lý do: hai khóa ngoại bảo đảm transaction chỉ chứa bài và từ có thật; `split` không nằm trong `article_item`, nên muốn phân vùng phải phi chuẩn hóa; và truy vấn trên `article_item` luôn đi theo khóa chính, nên phân vùng không loại bỏ được phân vùng nào mà còn bắt mỗi lần tra mở nhiều cây B+.

Phân vùng được dùng ở hai bảng **nhật ký** `search_log` và `classify_log`. Hai bảng này chỉ ghi thêm, thường được truy vấn theo khoảng thời gian, và cần xóa dữ liệu cũ theo lô. Thiết lập: `RANGE COLUMNS(ts)` theo tháng, thêm phân vùng `pmax`; không có khóa ngoại; khóa chính (`id`, `ts`), vì khóa chính phải chứa cột phân vùng. Xóa một tháng nhật ký là `DROP PARTITION`, tức thao tác trên siêu dữ liệu, không phải `DELETE` từng dòng.

#### 2.2.7 Bảng RSS và view phân tích

Phần RSS gồm ba bảng: **`news_source`** giữ `etag` và `last_modified` để gửi yêu cầu HTTP có điều kiện; **`feed_item`** chứa tin, chống trùng bằng `url_hash BINARY(20)` (SHA-1 của URL) có ràng buộc `UNIQUE` và ghi bằng `INSERT IGNORE` (khóa 20 byte gọn hơn `UNIQUE` trên `url VARCHAR(512)`); **`fetch_log`** ghi mã HTTP, số tin mới, độ trễ và lỗi của mỗi lần lấy.

Bốn view thể hiện truy vấn phân tích của SQL hiện đại: `v_corpus_stats` (thống kê corpus); `v_category_top_item` và `v_category_fi` (top từ hoặc FI của mỗi chuyên mục, dùng `ROW_NUMBER() OVER (PARTITION BY c.id ORDER BY COUNT(*) DESC)` trên kết quả `GROUP BY`; ví dụ Thể thao có {bóng, đội} ở 1.393 bài); `v_confusion` (ma trận nhầm lẫn của một lần chạy bất kỳ).

### 2.3 MariaDB: chỉ mục và tối ưu truy vấn

Mọi kế hoạch thực thi trong mục này lấy từ `EXPLAIN` trên CSDL thật (MariaDB 11.8.9). Thời gian đo bằng `SHOW PROFILES`.

#### 2.3.1 Khóa chính cụm và thứ tự cột trong `article_item`

Trong InnoDB, khóa chính là **chỉ mục cụm**: các dòng được lưu theo thứ tự khóa chính trong lá cây B+, và mỗi chỉ mục phụ chứa sẵn các cột khóa chính. Vì vậy thứ tự cột trong khóa của `article_item` quyết định truy vấn nào nhanh (Bảng 2.4).

| Khóa | Truy vấn được phục vụ | Cách đọc |
|---|---|---|
| `PRIMARY KEY (article_id, item_id)` | Lấy transaction của một bài | Khoảng 50 dòng liền nhau trên một trang lá |
| `KEY ix_item_article (item_id, article_id)` | Bài nào chứa từ *t*; đếm support; khớp FI | Chỉ mục phụ có đủ hai cột nên là **chỉ mục phủ**, không phải quay về bảng |

**Bảng 2.4.** Hai chỉ mục của bảng `article_item` và truy vấn mà mỗi chỉ mục phục vụ

Nếu chỉ có một chỉ mục, một trong hai hướng truy vấn sẽ phải quét toàn bộ 4,15 triệu dòng. Cái giá của chỉ mục thứ hai là 87 MB, khoảng 40% dung lượng dữ liệu của bảng. Ví dụ, đếm support của mọi từ trên tập train (bước đầu của khai phá FI bằng SQL) có kế hoạch thực thi ở Bảng 2.5:

```sql
EXPLAIN SELECT ai.item_id, COUNT(*) FROM article a
JOIN article_item ai ON ai.article_id = a.id
WHERE a.split = 'train' GROUP BY ai.item_id;
```

| table | type | key | ref | rows | Extra |
|---|---|---|---|---|---|
| a | ref | ix_split_cat | const | 44.251 | Using where; Using index; Using temporary; Using filesort |
| ai | ref | PRIMARY | a.id | 49 | |

**Bảng 2.5.** Kế hoạch thực thi của truy vấn đếm support trên tập train

Bộ tối ưu làm hai bước: lấy id các bài train qua `ix_split_cat` (id là khóa chính nên có sẵn trong chỉ mục phụ, vì vậy kế hoạch ghi "Using index"), rồi với mỗi bài tra khoảng 49 dòng `article_item` qua khóa chính cụm. Truy vấn chạy 2,4 giây trên 1,66 triệu dòng transaction train. Con số 44.251 chỉ là ước lượng (số thật là 33.759), vì InnoDB ước lượng bằng cách lấy mẫu trang.

#### 2.3.2 Chỉ mục toàn văn InnoDB

`ALTER TABLE article ADD FULLTEXT (body_seg)` mất 28,2 giây và tạo chỉ mục 135 MB. Để dùng được với tiếng Việt phải hạ độ dài token tối thiểu xuống 1, tắt stopword tiếng Anh, và đặt collation giữ dấu, vì chỉ mục toàn văn so token theo collation của cột.

Ký tự `_` của pyvi ("giá_vàng") được InnoDB coi là một phần của từ, nên từ ghép được giữ nguyên. Tuy vậy, InnoDB xếp hạng bằng một biến thể tf·idf riêng, không chuẩn hóa độ dài như BM25 và không chỉnh được tham số. Mục 4.1 cho thấy đây là nguyên nhân chính khiến InnoDB kém Manticore.

#### 2.3.3 Chỉ mục vector MariaDB và điều kiện để được dùng

MariaDB cài đặt chỉ mục vector theo thuật toán HNSW [10], gọi là MHNSW [5]. Bảng thử nghiệm của E-DB2:

```sql
CREATE TABLE vec_m16 (id INT UNSIGNED PRIMARY KEY, v VECTOR(128) NOT NULL,
                      VECTOR INDEX (v) M=16 DISTANCE=cosine) ENGINE=InnoDB;
```

Chỉ mục chỉ được dùng khi truy vấn có **đúng** dạng `ORDER BY VEC_DISTANCE_<hàm>(cột, hằng) LIMIT k`, và hàm trùng với `DISTANCE` lúc tạo chỉ mục (Bảng 2.6).

| Truy vấn | type | key | rows | Extra |
|---|---|---|---|---|
| `ORDER BY VEC_DISTANCE_COSINE(v, @q) LIMIT 10` | index | v | 10 | |
| `ORDER BY VEC_DISTANCE_EUCLIDEAN(v, @q) LIMIT 10` | ALL | — | 32.589 | Using filesort |
| `ORDER BY VEC_DISTANCE_COSINE(v, @q)` (không `LIMIT`) | ALL | — | 32.589 | Using filesort |

**Bảng 2.6.** Kế hoạch thực thi của truy vấn vector theo dạng câu lệnh

Hai trường hợp sau rơi về quét toàn bảng. Kết quả vẫn đúng nên không có lỗi nào báo ra. Lý do: HNSW chỉ trả lời "k láng giềng gần nhất theo một hàm khoảng cách cố định"; muốn có toàn bộ thứ tự thì vẫn phải tính hết.

Bảng `article_vector` không có chỉ mục vector vì ba ràng buộc: mỗi bảng chỉ có một chỉ mục vector; chỉ mục không kết hợp được với điều kiện lọc (với `WHERE run_id = 4 … LIMIT 10`, HNSW lấy 10 láng giềng của mọi lần chạy rồi mới lọc, nên có thể còn ít hơn 10 kết quả); và `article_vector` chứa vector của 5 lần chạy. Cách xử lý: E-DB2 chép vector của một lần chạy sang bảng riêng, còn hệ thống giao tìm kiếm vector cho Manticore, nơi có lọc thuộc tính.

#### 2.3.4 Bài học: JOIN trên biểu thức

Câu hỏi "bao nhiêu bài test có bản sao trong train" lần đầu được viết như sau:

```sql
SELECT COUNT(DISTINCT a.id) FROM article a JOIN article b ON MD5(a.body) = MD5(b.body)
WHERE a.split = 'test' AND b.split = 'train';
```

Truy vấn chạy **hơn 5 phút** và phải dừng tay. Điều kiện nối là biểu thức trên cột nên không chỉ mục nào dùng được; bộ tối ưu rơi về nested loop, về nguyên tắc phải tính MD5 cho 50.373 × 33.759 cặp văn bản. Lần thứ hai, hash được tính trước vào một bảng tạm có chỉ mục, và truy vấn chạy 2,4 giây. Cuối cùng, cột sinh `body_md5` (Mục 2.2.5) đưa lời giải vào lược đồ (Bảng 2.7).

| table | type | key | ref | rows | Extra |
|---|---|---|---|---|---|
| a | ref | ix_split_cat | const | 44.251 | Using index condition; Using where |
| b | ref | ix_body_md5 | a.body_md5 | 1 | Using where |

**Bảng 2.7.** Kế hoạch thực thi của truy vấn tìm bài trùng khi dùng cột sinh `body_md5`

Mỗi bài test giờ chỉ cần một lần tra B+tree trên khóa 16 byte. Truy vấn trả 3.056 bài sau **0,64 giây**, nhanh hơn ít nhất 470 lần. Bài học: **không đặt hàm lên cột trong điều kiện nối hay điều kiện lọc**. Nếu cần lọc theo biểu thức thì hiện thực hóa nó thành cột sinh có chỉ mục.

#### 2.3.5 Loại bỏ phân vùng và thời gian của view

Với bảng nhật ký phân vùng theo tháng, điều kiện `ts >= '2026-11-01' AND ts < '2026-12-01'` cho phép bộ tối ưu chỉ mở phân vùng `p2026_11` (`EXPLAIN PARTITIONS`). Bảng 2.8 ghi thời gian chạy của các view.

| View | Khối lượng xử lý | Thời gian |
|---|---|---|
| `v_confusion` | 50.373 dòng `prediction` | 0,04 s |
| `v_category_fi` | 3,11 triệu dòng `article_itemset` | 0,66 s |
| `v_category_top_item` | 4,15 triệu dòng `article_item` | 3,8 s |

**Bảng 2.8.** Thời gian chạy của các view phân tích

`v_category_top_item` chậm nhất vì phải gom nhóm toàn bộ transaction train rồi xếp hạng trong từng chuyên mục. Ứng dụng không gọi view này; trang thống kê dùng `v_category_fi` và lưu kết quả trong bộ nhớ đệm 1 giờ. Nếu cần dùng view này trực tuyến thì nên hiện thực hóa thành bảng, cập nhật sau mỗi lần nạp.

### 2.4 MariaDB: nạp dữ liệu và giao dịch

#### 2.4.1 Nạp lô dữ liệu gốc và kết quả huấn luyện

**Nạp bài báo.** `load_articles.py` nạp 84.132 bài theo lô 1.000 bài. Mỗi lô là **một giao dịch** gồm hai lệnh `executemany`: một cho `article`, một cho khoảng 49.000 dòng `article_item`. Kích thước lô là một đánh đổi: lô quá nhỏ thì mỗi `COMMIT` buộc ghi redo log xuống đĩa; lô quá lớn thì giữ nhiều undo log, và một lỗi giữa chừng làm mất nhiều việc. Toàn bộ dữ liệu nạp xong trong **99 giây**. Ba biện pháp bảo đảm đúng đắn: script từ chối chạy nếu `article` đã có dữ liệu; transaction tự tính được so khớp với thư viện thực nghiệm bằng `assert` trên 500 bài đầu; sau khi nạp, script chạy `ANALYZE TABLE` để bộ tối ưu có thống kê mới.

**Ghi kết quả huấn luyện.** Mỗi bộ phân loại được ghi theo trình tự `INSERT model_run`, huấn luyện, `INSERT eval_result`, `INSERT prediction` (50.373 dòng theo lô 20.000), `UPDATE model_run SET metrics`; ba bước cuối commit riêng. Mô hình (khoảng 130 MB) lưu thành tệp ngoài CSDL, đường dẫn ghi trong `params`, vì chỉ được đọc trọn khi ứng dụng khởi động. Cách chia giao dịch này **chưa nguyên tử ở mức lần chạy**: nếu tiến trình chết giữa hai bước ghi, CSDL sẽ có lần chạy có đánh giá nhưng thiếu dự đoán. Cách sửa hợp lý là thêm cột `status ENUM('running','done','failed')` và chỉ đọc lần chạy `done`, thay vì giữ một giao dịch mở nhiều phút.

#### 2.4.2 Lỗi và chạy tiếp: trường hợp lần chạy 14

Khi thêm mô hình Trans2Vec-CAT, script tạo `model_run` id 14 rồi ghi vector CAT 384 chiều vào `article_vector`. MariaDB từ chối (lỗi 1292, cột là `VECTOR(128)`); giao dịch bị **rollback**, dòng `model_run` 14 và phần vector đã chèn đều biến mất. Hai quan sát: **kiểu `VECTOR(n)` là một ràng buộc thật**, dữ liệu sai chiều bị chặn ngay ở CSDL; và **`AUTO_INCREMENT` không bị rollback**, nên lần chạy kế tiếp nhận id 15, vì bộ đếm tự tăng không bị khóa tới cuối giao dịch. Sau sự cố, `train_variants.py` được sửa để **chạy tiếp được**: mỗi bước kiểm tra trong `model_run` xem lần chạy loại đó đã có chưa; nếu có thì nạp lại mô hình đã lưu thay vì huấn luyện lại.

#### 2.4.3 Thu thập RSS: một báo, một giao dịch

`fetch_news.py` xử lý mỗi báo trong **một giao dịch riêng**: gửi yêu cầu HTTP có điều kiện (`If-None-Match`, `If-Modified-Since`); `INSERT IGNORE` từng tin, số dòng ảnh hưởng cho biết tin nào thật sự mới; cập nhật `etag` của nguồn; ghi `fetch_log`; `COMMIT`. Nếu một báo lỗi, giao dịch của báo đó rollback rồi ghi một dòng `fetch_log` báo lỗi; các báo khác không bị ảnh hưởng.

ETag phải được cập nhật **cùng giao dịch** với tin đã lưu. Nếu tách riêng, có thể ETag mới được lưu còn tin thì không, và lần sau máy chủ trả 304 khiến tin bị mất vĩnh viễn. Lần chạy đầu thu được 49, 50 và 60 tin từ ba báo (116–338 ms); chạy lại ngay chỉ có 1 tin mới thật, không trùng.

#### 2.4.4 Ghi trực tuyến và mức cô lập

Kết nối chính của ứng dụng đặt `autocommit=True`; nút "Lấy tin ngay" dùng kết nối riêng vì cần giao dịch tường minh như Mục 2.4.3. `autocommit` quan trọng vì mức cô lập mặc định của InnoDB là `REPEATABLE READ`: mọi `SELECT` trong một giao dịch đọc cùng một ảnh chụp. Ứng dụng web giữ kết nối suốt vòng đời tiến trình; nếu không autocommit, giao dịch đầu tiên không bao giờ kết thúc và ứng dụng **không bao giờ thấy** tin RSS hay kết quả huấn luyện mới. Kết nối `pymysql` không an toàn khi dùng từ nhiều luồng, nên các truy vấn đi qua một `threading.Lock` chung.

### 2.5 Manticore Search: chỉ mục tìm kiếm phái sinh

#### 2.5.1 Bảng real-time `news`

Manticore có bảng *plain* (dựng một lần từ nguồn) và bảng *real-time* (RT, ghi được bằng `INSERT`/`REPLACE`). Hệ thống dùng bảng RT (`src/system/db/manticore.sql`):

```sql
CREATE TABLE news (
  title       text,                -- lưu + đánh chỉ mục, để HIGHLIGHT()
  title_seg   text indexed,        -- tiêu đề đã tách từ
  body_seg    text indexed,        -- toàn văn đã tách từ (giá_vàng là một token)
  body_syl    text indexed,        -- toàn văn theo âm tiết (cấu hình c của E-DB5)
  category_id uint,
  split       string attribute,
  vec         float_vector knn_type='hnsw' knn_dims='128'
              hnsw_similarity='COSINE' hnsw_m='16' hnsw_ef_construction='200'
) charset_table='…' min_word_len='1';
```

Ba lựa chọn thiết kế:
- **`text indexed`** chỉ đánh chỉ mục, không lưu nội dung. Toàn văn đã có ở MariaDB, nên ứng dụng lấy id từ Manticore rồi tra chi tiết từ MariaDB. Mỗi hệ làm đúng việc của nó.
- **Thuộc tính `category_id`, `split`** dùng để lọc ngay trong engine, cùng lúc với xếp hạng.
- **Cột vector** chứa vector Trans2Vec-JOI, biến thể cho nDCG@10 tìm kiếm cao nhất (0,816).

Kiểm tra trên bản 29.9 phát hiện vài chỗ cú pháp khác tài liệu cũ: `stored_fields` không dùng được trong `CREATE TABLE` của bảng RT; ef viết dạng `knn(vec, k, (…), {ef=200})`; và trong `knn(vec, k, …)`, `k` **không giới hạn số dòng trả về**, nên mọi truy vấn phải kèm `LIMIT k`.

#### 2.5.2 Tách từ và bộ ký tự tiếng Việt

Manticore không có bộ tách từ cho tiếng Việt. Vì vậy hệ thống **đánh chỉ mục văn bản đã tách bằng pyvi**, dùng cùng bộ tách với mô hình, và tách truy vấn theo đúng cách đó. Bộ ký tự mặc định `non_cjk` có hai vấn đề: **gộp dấu** ("bàn", "bán", "bản", "ban" thành một token) và **coi `_` là dấu tách** ("giá_vàng" thành "gia" và "vang").

Hệ thống dùng một `charset_table` tự định nghĩa [11]: giữ nguyên các chữ có dấu (Latin-1, Latin Extended-A, khối U+1EA0–U+1EF9), chỉ hạ chữ hoa về chữ thường; giữ `_` là ký tự của từ; kèm `min_word_len='1'`. Hệ quả là truy vấn "vàng" **không** khớp bài chỉ chứa "giá_vàng". Trường `body_syl` được thêm để thử khắc phục, nhưng không có lợi (Mục 4.4). Ngoài ra, bảng có thêm hai trường `title_fold` và `body_fold` chứa văn bản đã gộp dấu ở Python, dành cho truy vấn gõ không dấu.

#### 2.5.3 Ba chế độ truy vấn

**BM25.** Ranker mặc định của Manticore (`proximity_bm25`) không chuẩn hóa độ dài như BM25 chuẩn [12], nên hệ thống chỉ định tường minh:

```sql
SELECT id, WEIGHT() FROM news
WHERE MATCH('@(title_seg,body_seg) (giá_vàng | tăng | mạnh)') AND split = 'train' LIMIT 100
OPTION ranker=expr('10000*bm25a(1.2,0.75)'), idf='plain,tfidf_unnormalized', max_matches=1000;
```

Truy vấn dài (dán cả bài) được rút còn top-50 item theo tf·idf. Nếu để nguyên, số term OR quá lớn và truy vấn chậm.

**Vector.** Ứng dụng suy luận vector truy vấn bằng Doc2Vec (3–5 ms), rồi chạy `SELECT id, knn_dist() FROM news WHERE knn(vec, 400, (…), {ef=400}) AND category_id = 8 LIMIT 100`. Khi có bộ lọc, ứng dụng xin gấp 4 lần số ứng viên để bù phần bị lọc. MariaDB không làm được điều này (Mục 2.3.3).

**Hybrid.** Hai danh sách top-100 được gộp bằng Reciprocal Rank Fusion [13]: điểm(d) bằng tổng các 1/(k + hạng(d)) trên mọi danh sách, với k = 60. RRF chỉ dùng thứ hạng, nên không phải chuẩn hóa điểm BM25 (hàng nghìn) với cosine (0–1). Sau đó ứng dụng **khử trùng** bằng `body_md5` lấy từ MariaDB (Mục 2.2.5). Nếu không khử trùng, top-10 có thể chứa hai, ba bản giống hệt nhau.

#### 2.5.4 Đồng bộ từ MariaDB

`sync_manticore.py` dựng lại bảng theo bốn bước: `DROP` rồi `CREATE TABLE` từ tệp DDL; đọc `article JOIN article_vector` bằng con trỏ, 500 dòng mỗi lần; `REPLACE INTO news … VALUES (…), (…)` theo lô; `FLUSH RAMCHUNK`. Hai bước giữa xử lý 84.132 tài liệu trong **99 giây**, gồm cả tách từ tiêu đề bằng pyvi và gộp dấu. Bảng chiếm khoảng 533 MB.

Cuối script, số tài liệu ở Manticore được so với MariaDB; nếu lệch, script thoát với mã lỗi, nên đồng bộ không thể lặng lẽ thành công một nửa. Dùng `REPLACE` thay `INSERT` giúp chạy lại an toàn. Cùng script, với `--table news_fold --charset non_cjk`, dựng bảng gộp dấu cho E-DB5. Đây là cách **dựng lại toàn bộ**: đơn giản và luôn nhất quán sau khi chạy xong, nhưng không phản ánh ngay các thay đổi lẻ. Mục 4.6.2 thảo luận phương án tăng dần.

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

Hiện Manticore được **dựng lại toàn bộ** sau mỗi lần nạp hoặc huấn luyện. Sau khoảng 100 giây, Manticore phản ánh chính xác MariaDB, và bước kiểm tra số lượng bảo đảm không thiếu tài liệu. Kho VNTC là tĩnh nên cách này đủ dùng. Khi dữ liệu thay đổi liên tục, ví dụ đưa tin RSS vào kho tìm kiếm, cần đồng bộ tăng dần. Cách "ghi kép" (ứng dụng ghi MariaDB rồi ghi Manticore) có lỗ hổng kinh điển [4]: tiến trình chết giữa hai lần ghi làm hai hệ lệch nhau mà không ai biết, và hai luồng ghi song song có thể đến hai hệ theo thứ tự khác nhau.

Phương án phù hợp là **mẫu outbox**: trong **cùng giao dịch** ghi `feed_item`, ứng dụng ghi thêm một dòng vào bảng `sync_outbox(id, entity, entity_id, op)`; một tiến trình nền đọc outbox theo thứ tự `id`, áp lên Manticore bằng `REPLACE` hoặc `DELETE` (đều idempotent) rồi đánh dấu đã xử lý (cột `feed_item.indexed_at` đã có sẵn). Kết quả là **nhất quán cuối cùng**: Manticore có thể chậm vài giây nhưng không mất thay đổi nào. Phương án khác là đọc binlog của MariaDB (CDC).

#### 4.6.3 Những gì chưa làm và các giới hạn khác

Bảng 4.6 liệt kê các hạng mục chưa làm.

| Hạng mục | Hướng làm |
|---|---|
| E-DB3: khai phá FI trong DBMS | Đếm support bằng self-join trên `article_item` theo hướng SETM [14] hoặc các phương án tích hợp của Sarawagi và cộng sự [15]; so với Python |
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

## Tài liệu tham khảo

[1] Nhóm thực hiện, "Biểu diễn văn bản dựa trên mẫu phổ biến cho hệ thống tìm kiếm và phân loại chuyên mục tin tức tiếng Việt: Khảo sát và đề xuất hướng tiếp cận Trans2Vec," bài khảo sát môn Tri thức dữ liệu, Trường Đại học Công nghệ TP.HCM (HUTECH), 2026.

[2] D. Nguyen, T. D. Nguyen, W. Luo, and S. Venkatesh, "Trans2Vec: Learning transaction embedding via items and frequent itemsets," in *Advances in Knowledge Discovery and Data Mining (PAKDD 2018)*, LNAI vol. 10939, Springer, 2018, pp. 361–372, doi: 10.1007/978-3-319-93040-4_29.

[3] Q. Le and T. Mikolov, "Distributed representations of sentences and documents," in *Proc. 31st Int. Conf. Machine Learning (ICML)*, 2014, pp. 1188–1196.

[4] M. Kleppmann, *Designing Data-Intensive Applications: The Big Ideas Behind Reliable, Scalable, and Maintainable Systems*. Sebastopol, CA, USA: O'Reilly Media, 2017.

[5] MariaDB Foundation, "Vectors," *MariaDB Server Documentation*. [Online]. Available: https://mariadb.com/docs/server/reference/sql-structure/vectors (truy cập 21/10/2026).

[6] Manticore Software, "KNN vector search," *Manticore Search Manual*. [Online]. Available: https://manual.manticoresearch.com/Searching/KNN (truy cập 21/10/2026).

[7] V.-T. Tran, "Pyvi: Python Vietnamese core NLP toolkit," 2017. [Online]. Available: https://github.com/trungtv/pyvi (truy cập 21/10/2026).

[8] R. Řehůřek and P. Sojka, "Software framework for topic modelling with large corpora," in *Proc. LREC 2010 Workshop on New Challenges for NLP Frameworks*, Valletta, Malta, 2010, pp. 45–50.

[9] MariaDB Foundation, "Partitioning overview," *MariaDB Server Documentation*. [Online]. Available: https://mariadb.com/docs/server/server-usage/partitioning-tables/partitioning-overview (truy cập 21/10/2026).

[10] Y. A. Malkov and D. A. Yashunin, "Efficient and robust approximate nearest neighbor search using hierarchical navigable small world graphs," *IEEE Trans. Pattern Anal. Mach. Intell.*, vol. 42, no. 4, pp. 824–836, 2020, doi: 10.1109/TPAMI.2018.2889473.

[11] Manticore Software, "Low-level tokenization," *Manticore Search Manual*. [Online]. Available: https://manual.manticoresearch.com/Creating_a_table/NLP_and_tokenization/Low-level_tokenization (truy cập 21/10/2026).

[12] S. Robertson and H. Zaragoza, "The probabilistic relevance framework: BM25 and beyond," *Foundations and Trends in Information Retrieval*, vol. 3, no. 4, pp. 333–389, 2009, doi: 10.1561/1500000019.

[13] G. V. Cormack, C. L. A. Clarke, and S. Büttcher, "Reciprocal rank fusion outperforms Condorcet and individual rank learning methods," in *Proc. 32nd Int. ACM SIGIR Conf. Research and Development in Information Retrieval*, 2009, pp. 758–759, doi: 10.1145/1571941.1572114.

[14] M. Houtsma and A. Swami, "Set-oriented mining for association rules in relational databases," in *Proc. 11th Int. Conf. Data Engineering (ICDE)*, 1995, pp. 25–33, doi: 10.1109/ICDE.1995.380413.

[15] S. Sarawagi, S. Thomas, and R. Agrawal, "Integrating association rule mining with relational database systems: Alternatives and implications," *ACM SIGMOD Record*, vol. 27, no. 2, pp. 343–354, 1998, doi: 10.1145/276305.276335.
