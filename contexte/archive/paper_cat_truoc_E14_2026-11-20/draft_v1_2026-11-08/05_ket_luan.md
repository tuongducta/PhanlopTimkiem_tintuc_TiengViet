## 5. Kết luận

Bài báo này trình bày Trans2Vec-CAT, một biểu diễn văn bản cho phân loại chuyên mục tin tức tiếng Việt. Mô hình ghép ba vector Trans2Vec đã chuẩn hóa (IT, FI, JOI), rồi học bộ phân loại logistic trên vector ghép. Chúng tôi cũng đề xuất suy luận vector train và test theo cùng một quy trình. Trên VNTC-10, Trans2Vec-CAT đạt Macro-F1 0,857, cao hơn Trans2Vec gốc 0,033. Toàn bộ quy trình chạy trên CPU trong 226 giây. Hướng tiếp theo gồm hai việc: đưa thông tin tần suất trở lại biểu diễn, ví dụ bằng FI có trọng số; và kiểm định thống kê mức chênh giữa các biến thể.

## Hạn chế

- Chỉ đánh giá trên một tập dữ liệu (VNTC-10, giai đoạn 2003–2006, 10 chuyên mục), với một lần chia train và test.
- Các biến thể Trans2Vec chạy với một seed. Chênh lệch giữa CAT và JOI (0,008) chưa được kiểm định thống kê.
- Phân phối chuyên mục của train và test khác nhau. Nhãn có nhiễu: ít nhất 553 bài test trùng nội dung với một bài khác nhưng mang nhãn khác.
- Trans2Vec gốc được chạy lại bằng bộ FI của chúng tôi, không dùng chương trình khai phá gốc của tác giả.
