## 5. Kết luận

Bài báo này đã đề xuất Trans2Vec-CAT, một phương pháp biểu diễn văn bản gọn nhẹ cho bài toán phân loại chuyên mục tin tức tiếng Việt. Bằng cách kết nối ba vector đặc trưng đã chuẩn hóa L2 từ các góc nhìn IT, FI và JOI để huấn luyện bộ phân loại hồi quy logistic, đồng thời áp dụng giao thức suy luận đồng nhất cho cả tập huấn luyện và tập kiểm thử, mô hình đạt Macro-F1 0,857 ± 0,001 trên VNTC-10 (10 seed), cao hơn Trans2Vec gốc 0,034 điểm và cao hơn biến thể đơn tốt nhất 0,008 điểm (thắng ở cả 10 seed), với tổng thời gian thực thi 226 giây trên CPU.

Phân tích loại bỏ cho thấy mỗi góc nhìn đều đóng góp; FI bổ sung một phần nhỏ (+0,002), chỉ có ý nghĩa thống kê khi C = 1. Tuy nhiên, các đối chứng cùng 384 chiều (một mô hình 384 chiều chọn C bằng CV, hoặc ghép ba mô hình cùng góc nhìn) đạt độ chính xác tương đương hoặc cao hơn; vì vậy ưu điểm riêng của CAT nằm ở khả năng phân rã quyết định theo khối và theo từng FI đọc được, chứ không ở độ chính xác. Giao thức suy luận nhất quán là kết quả tổng quát nhất: đúng ở cả 69 phép so sánh trên hai tập dữ liệu, với mức chênh từ 1–2 điểm (PV-DBOW toàn văn) đến 3–9 điểm Macro-F1 (biểu diễn dạng tập token và tiêu đề ngắn).

Trong các nghiên cứu tiếp theo, chúng tôi dự kiến tập trung vào hai hướng: tích hợp thông tin tần suất và thứ tự từ vào không gian biểu diễn (ví dụ thông qua các tập phổ biến có trọng số), nhằm thu hẹp khoảng cách với PV-DBOW toàn văn; và đánh giá Trans2Vec-CAT trên thêm các bộ dữ liệu tin tức tiếng Việt có văn bản đủ dài để khai phá FI.

## Hạn chế của nghiên cứu

- Trans2Vec-CAT mới được đánh giá trên một bộ dữ liệu (VNTC-10, thu thập giai đoạn 2003–2006 với 10 chuyên mục) theo một kịch bản phân chia train/test cố định. Bộ UIT-ViON chỉ dùng để kiểm tra giao thức suy luận, vì tiêu đề quá ngắn để khai phá FI.
- Độ ổn định được đánh giá qua 10 seed (phân tích giao thức ở Mục 4.1 qua 3 seed); khoảng tin cậy bootstrap và kiểm định McNemar chỉ phản ánh dao động do mẫu test, còn dao động do cách chia train/test chưa được đánh giá vì VNTC-10 có cách chia cố định.
- Phân bố chuyên mục giữa tập train và tập test có sự chênh lệch đáng kể, đồng thời dữ liệu tồn tại nhiễu nhãn do các bài báo trùng lặp nội dung nhưng khác chuyên mục.
- Mô hình đối chứng Trans2Vec gốc được chạy lại bằng tập FI do nhóm nghiên cứu khai phá thay vì sử dụng công cụ khai phá nguyên bản của tác giả.
- Phần giải thích đo đóng góp của từng FI bằng cách bỏ lần lượt từng FI; cách đo này không cộng tính và chưa được đánh giá với người dùng thật (biên tập viên).
