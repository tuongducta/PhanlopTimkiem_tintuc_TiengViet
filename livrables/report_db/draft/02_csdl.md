## Chương 2. Các hệ cơ sở dữ liệu: MariaDB và Manticore Search

### 2.1 Kiến trúc và phân vai

Hệ thống có ba thành phần (Bảng 2.1, Hình 2.1). Nguyên tắc xuyên suốt: **mọi dữ liệu trong Manticore đều dựng lại được từ MariaDB**, nên Manticore có thể bị xóa và nạp lại bất kỳ lúc nào. Đây là mô hình "hệ thống ghi nhận và dữ liệu phái sinh" [@kleppmann2017]: hệ ghi nhận giữ phiên bản đúng duy nhất, còn hệ phái sinh là bản sao đã biến đổi, tối ưu cho một kiểu truy vấn.

| Thành phần | Vai trò | Lý do chọn |
|---|---|---|
| MariaDB 11.8.9 | Nguồn dữ liệu gốc: bài báo, transaction, FI, mô hình, vector, dự đoán, đánh giá, nhật ký, tin RSS | ACID, khóa ngoại, CTE và window function, JSON; có kiểu `VECTOR` và chỉ mục vector [@mariadbvector] |
| Manticore Search 29.9.0 | Chỉ mục tìm kiếm: toàn văn BM25, vector HNSW, lọc thuộc tính | Engine chuyên dụng; dùng giao thức MySQL nên Python dùng chung một driver cho cả hai hệ [@manticoreknn] |
| Python 3.11 | Tách từ (pyvi [@pyvi]), khai phá FI, Doc2Vec (gensim [@gensim]), bộ phân loại, ứng dụng Streamlit | Mô hình nằm ở tầng ứng dụng; CSDL chỉ lưu dữ liệu, vector và kết quả |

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

Thiết kế ban đầu định phân vùng `article_item` theo `split`. Ý định này va vào một giới hạn của InnoDB: **bảng phân vùng không được có khóa ngoại, và cũng không được là đích của khóa ngoại** [@mariadbpartition]. Nhóm giữ khóa ngoại vì ba lý do: hai khóa ngoại bảo đảm transaction chỉ chứa bài và từ có thật; `split` không nằm trong `article_item`, nên muốn phân vùng phải phi chuẩn hóa; và truy vấn trên `article_item` luôn đi theo khóa chính, nên phân vùng không loại bỏ được phân vùng nào mà còn bắt mỗi lần tra mở nhiều cây B+.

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

MariaDB cài đặt chỉ mục vector theo thuật toán HNSW [@malkov2020], gọi là MHNSW [@mariadbvector]. Bảng thử nghiệm của E-DB2:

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

Hệ thống dùng một `charset_table` tự định nghĩa [@manticoretoken]: giữ nguyên các chữ có dấu (Latin-1, Latin Extended-A, khối U+1EA0–U+1EF9), chỉ hạ chữ hoa về chữ thường; giữ `_` là ký tự của từ; kèm `min_word_len='1'`. Hệ quả là truy vấn "vàng" **không** khớp bài chỉ chứa "giá_vàng". Trường `body_syl` được thêm để thử khắc phục, nhưng không có lợi (Mục 4.4). Ngoài ra, bảng có thêm hai trường `title_fold` và `body_fold` chứa văn bản đã gộp dấu ở Python, dành cho truy vấn gõ không dấu.

#### 2.5.3 Ba chế độ truy vấn

**BM25.** Ranker mặc định của Manticore (`proximity_bm25`) không chuẩn hóa độ dài như BM25 chuẩn [@robertson2009], nên hệ thống chỉ định tường minh:

```sql
SELECT id, WEIGHT() FROM news
WHERE MATCH('@(title_seg,body_seg) (giá_vàng | tăng | mạnh)') AND split = 'train' LIMIT 100
OPTION ranker=expr('10000*bm25a(1.2,0.75)'), idf='plain,tfidf_unnormalized', max_matches=1000;
```

Truy vấn dài (dán cả bài) được rút còn top-50 item theo tf·idf. Nếu để nguyên, số term OR quá lớn và truy vấn chậm.

**Vector.** Ứng dụng suy luận vector truy vấn bằng Doc2Vec (3–5 ms), rồi chạy `SELECT id, knn_dist() FROM news WHERE knn(vec, 400, (…), {ef=400}) AND category_id = 8 LIMIT 100`. Khi có bộ lọc, ứng dụng xin gấp 4 lần số ứng viên để bù phần bị lọc. MariaDB không làm được điều này (Mục 2.3.3).

**Hybrid.** Hai danh sách top-100 được gộp bằng Reciprocal Rank Fusion [@cormack2009]: điểm(d) bằng tổng các 1/(k + hạng(d)) trên mọi danh sách, với k = 60. RRF chỉ dùng thứ hạng, nên không phải chuẩn hóa điểm BM25 (hàng nghìn) với cosine (0–1). Sau đó ứng dụng **khử trùng** bằng `body_md5` lấy từ MariaDB (Mục 2.2.5). Nếu không khử trùng, top-10 có thể chứa hai, ba bản giống hệt nhau.

#### 2.5.4 Đồng bộ từ MariaDB

`sync_manticore.py` dựng lại bảng theo bốn bước: `DROP` rồi `CREATE TABLE` từ tệp DDL; đọc `article JOIN article_vector` bằng con trỏ, 500 dòng mỗi lần; `REPLACE INTO news … VALUES (…), (…)` theo lô; `FLUSH RAMCHUNK`. Hai bước giữa xử lý 84.132 tài liệu trong **99 giây**, gồm cả tách từ tiêu đề bằng pyvi và gộp dấu. Bảng chiếm khoảng 533 MB.

Cuối script, số tài liệu ở Manticore được so với MariaDB; nếu lệch, script thoát với mã lỗi, nên đồng bộ không thể lặng lẽ thành công một nửa. Dùng `REPLACE` thay `INSERT` giúp chạy lại an toàn. Cùng script, với `--table news_fold --charset non_cjk`, dựng bảng gộp dấu cho E-DB5. Đây là cách **dựng lại toàn bộ**: đơn giản và luôn nhất quán sau khi chạy xong, nhưng không phản ánh ngay các thay đổi lẻ. Mục 4.6.2 thảo luận phương án tăng dần.
