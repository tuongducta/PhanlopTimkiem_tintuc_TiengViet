## 8. Ứng dụng

Ứng dụng viết bằng Streamlit (`src/system/app/`), gồm bốn trang theo bản phác đã duyệt. Khi khởi động, ứng dụng nạp vào bộ nhớ 5 mô hình Doc2Vec, 7 bộ phân loại, bảng FI và từ điển idf (khoảng 2 giây). Mọi dữ liệu còn lại được đọc từ hai CSDL theo từng yêu cầu.

**Phân loại bài báo** (Hình 8.1). Ứng dụng so sánh sáu mô hình:
- mốc Trans2Vec gốc, chạy đúng mã của tác giả;
- bốn biến thể TRANS-IT, TRANS-FI, Trans2Vec-IND, Trans2Vec-JOI;
- mô hình cải tiến Trans2Vec-CAT, nối vector ba biến thể rồi đưa vào hồi quy logistic.

Danh sách mô hình và độ đo không viết cứng trong mã. Ứng dụng đọc từ `model_run` và `eval_result`, lấy lần chạy mới nhất của mỗi loại. Vì vậy sau khi huấn luyện lại, mô hình mới tự hiện ra mà không phải sửa code. Kết quả trên 50.373 bài test (Precision, Recall, F1 lấy trung bình đều 10 chuyên mục):

| Mô hình | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| Mốc gốc | 0,852 | 0,824 | 0,824 | 0,823 |
| TRANS-IT | 0,874 | 0,850 | 0,846 | 0,847 |
| TRANS-FI | 0,854 | 0,827 | 0,826 | 0,826 |
| IND | 0,870 | 0,844 | 0,841 | 0,842 |
| JOI | 0,875 | 0,851 | 0,848 | 0,849 |
| CAT | **0,882** | **0,859** | **0,855** | **0,857** |

Phân loại một bài với cả sáu mô hình mất trung bình khoảng 10 ms. Con số 106 ms trong Hình 8.1 là thời gian cả lượt trên giao diện cho một bài 248 từ. `classify_log` chỉ lưu hash SHA-256 của văn bản đầu vào, không lưu văn bản.

![Hình 8.1. Trang Phân loại (phần kết quả): chuyên mục do mô hình cải tiến chọn, sáu mô hình so sánh trên cùng bài, phân bố xác suất top-5.](figures/fig_ui_classify.png){width=46%}

Bên dưới kết quả, trang giải thích dự đoán của Trans2Vec-JOI bằng cách tô sáng các từ thuộc FI khớp với bài và liệt kê các FI đó.

**Tìm kiếm** (Hình 8.2):
- Người dùng chọn chế độ (BM25, vector, hybrid), lọc chuyên mục và số kết quả.
- Bảng kết quả hiện hạng của mỗi bài theo BM25 và theo vector, nên thấy được RRF gộp hai nguồn thế nào.
- Khung chi tiết lấy từ MariaDB phần đầu bài, các FI của bài (qua `article_itemset`) và tệp nguồn.

![Hình 8.2. Trang Tìm kiếm ở chế độ hybrid: mỗi kết quả kèm hạng BM25 và hạng vector; khung bên phải là chi tiết bài lấy từ MariaDB.](figures/fig_ui_search.png){width=58%}

**Dữ liệu và đánh giá** (Hình 8.3): trang hoàn toàn dựa trên SQL:
- Accuracy và Macro-F1 từ `eval_result`; Precision và Recall suy từ ma trận nhầm lẫn;
- ma trận nhầm lẫn từ `v_confusion` (chọn được mô hình), kèm Precision, Recall, F1 theo từng chuyên mục;
- `v_corpus_stats`, `v_category_fi`;
- thống kê nhật ký.

Bảng tổng hợp và ma trận nhầm lẫn dùng chung một định nghĩa "lần chạy đang dùng", giống cách ứng dụng chọn mô hình để phân loại, nên mọi cột luôn thuộc cùng một lần chạy. Hai phần này được đọc lại mỗi lần tải trang (khoảng 0,1 giây cho ma trận), không giữ bộ nhớ đệm.

![Hình 8.3. Trang Dữ liệu và đánh giá: ma trận nhầm lẫn và Precision, Recall, F1 từng chuyên mục của Trans2Vec-CAT.](figures/fig_ui_data.png){width=58%}

**Tin mới nhất:**
- Trang hiển thị trạng thái ba nguồn RSS (từ `fetch_log`) và tin từ `v_latest_news`.
- Nút "Lấy tin ngay" gọi quy trình ở Mục 5.3, tối đa một lần mỗi 5 phút.
- Bộ lọc theo nguồn, trạng thái (chưa / đã phân loại), chuyên mục và từ khóa, có phân trang (`LIMIT … OFFSET`). Mọi điều kiện lọc đi qua câu lệnh có tham số. Từ khóa so khớp không phân biệt dấu nhờ collation `uca1400_ai_ci` của cột.
- Người dùng phân loại được từng tin, cả trang, hoặc mọi tin chưa có nhãn khớp bộ lọc (tối đa 200 tin mỗi lần bấm) bằng mô hình CAT. Kết quả ghi vào `feed_item.pred_category`.
- RSS chỉ có tiêu đề và mô tả ngắn, nên phân phối dữ liệu khác bài VNTC. Cần lưu ý điều này khi đọc kết quả.

**Kiểm thử:**
- `streamlit.testing.v1.AppTest` đi qua cả bốn trang (phân loại, các chế độ tìm kiếm có lọc, ma trận nhầm lẫn, phân loại tin RSS), không có lỗi.
- Playwright (trình duyệt headless) chụp màn hình và thao tác thử: lọc, phân trang, phân loại hàng loạt, và `KILL` kết nối của ứng dụng để kiểm tra kết nối tự nối lại.
- Dòng nhật ký do kiểm thử sinh ra đã được xóa, để số liệu nhật ký chỉ phản ánh lượt dùng thật.
