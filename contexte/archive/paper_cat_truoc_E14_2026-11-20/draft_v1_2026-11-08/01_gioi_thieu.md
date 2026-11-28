<!-- docx:section-end cols=1 -->

## 1. Giới thiệu

Phân loại chuyên mục tin tức là một bài toán cơ bản của xử lý văn bản [@sebastiani2002; @li2022]. Các mô hình học sâu cho độ chính xác cao trên nhiều tác vụ [@minaee2021], nhưng thường cần GPU để huấn luyện và suy luận nhanh. Ngoài ra, khó giải thích vì sao chúng gán một bài vào một chuyên mục. Trong các hệ thống nhỏ, chạy trên CPU, hoặc cần giải thích cho biên tập viên, biểu diễn nhẹ vẫn có chỗ đứng.

Trans2Vec [@trans2vec] là một biểu diễn như vậy. Phương pháp coi mỗi văn bản là một giao dịch (transaction), mỗi từ là một item. Trước hết, phương pháp khai phá các tập phổ biến (FI) [@agrawal1994; @han2000]. Sau đó, item và FI được dùng như "từ" trong mô hình PV-DBOW [@le2014] để học một vector dày cho mỗi văn bản. FI là các cụm từ đọc được, nên có thể dùng để giải thích kết quả. Bài gốc đề xuất bốn biến thể: TRANS-IT, TRANS-FI, Trans2Vec-IND và Trans2Vec-JOI. Các biến thể được đánh giá trên dữ liệu tiếng Anh và dữ liệu giao dịch, chưa thử trên tiếng Việt.

Các nghiên cứu phân loại tin tức tiếng Việt trên VNTC đã thử nhiều biểu diễn, từ biểu diễn túi từ đến học sâu [@hoang2007; @duong2019; @hien2024]. Theo hiểu biết của chúng tôi, chưa có công trình nào đánh giá Trans2Vec trên tin tức tiếng Việt. Khi đánh giá, chúng tôi gặp hai vấn đề:

- **Mỗi biến thể chỉ nhìn bài báo theo một góc.** IT giữ thông tin từ đơn, FI giữ thông tin đồng xuất hiện, JOI trộn cả hai vào một vector. Bài gốc chọn một biến thể duy nhất và bỏ phần bổ sung giữa chúng.
- **Giao thức đánh giá chưa nhất quán.** Vector train thường lấy trực tiếp từ mô hình đã huấn luyện, còn vector test được suy luận lại. Hai quy trình này cho hai phân phối khác nhau, nên điểm số thấp hơn thực tế.

Đóng góp của bài báo gồm:

1. **Trans2Vec-CAT**: nối ba vector IT, FI và JOI đã chuẩn hóa, rồi để bộ phân loại tuyến tính tự học trọng số cho từng góc nhìn. Cách làm này không cần huấn luyện thêm embedding. Mô hình được chọn bằng kiểm định chéo (CV) trên tập train, cùng với bốn biến thể của bài gốc.
2. **Một giao thức đánh giá nhất quán** cho PV-DBOW: vector train được suy luận lại bằng đúng quy trình của vector test. Chỉ riêng thay đổi này đã tăng 7–8 điểm Macro-F1.
3. **Đánh giá đầy đủ trên VNTC-10**: so với Trans2Vec gốc và bốn biến thể; đo chi phí trên cùng một máy; phân tích lỗi theo chuyên mục.
