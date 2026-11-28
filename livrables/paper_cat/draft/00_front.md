---
title: "Trans2Vec-CAT: Phương pháp kết hợp ba góc nhìn biểu diễn dựa trên item và tập phổ biến cho bài toán phân loại chuyên mục tin tức tiếng Việt"
author:
  - "Ta Duc Tuong, Bui Danh Huong"
  - "Trường Đại học Công nghệ TP.HCM (HUTECH)"
  - "Email: tuongduc.ta@gmail.com, bd.huong@hutech.edu.vn"
lang: vi-VN
abstract: |
  Bài báo này giới thiệu Trans2Vec-CAT, một phương pháp biểu diễn văn bản gọn nhẹ cho bài toán phân loại chuyên mục tin tức tiếng Việt. Mô hình được phát triển dựa trên Trans2Vec — kỹ thuật học vector nhúng (embedding) cho dữ liệu giao dịch từ các item và tập phổ biến (frequent itemset, FI). Cụ thể, Trans2Vec-CAT kết nối ba vector đã chuẩn hóa L2 của cùng một bài báo, bao gồm: vector học từ item (IT), vector học từ tập phổ biến (FI) và vector học kết hợp (JOI), rồi huấn luyện một bộ phân loại hồi quy logistic trên vector 384 chiều này, hoàn toàn trên CPU. Bên cạnh đó, chúng tôi chỉ ra một bất cập phổ biến trong giao thức đánh giá các mô hình họ PV-DBOW: sinh vector tập huấn luyện và tập kiểm thử bằng hai quy trình khác nhau gây lệch phân phối. Hiệu ứng này lặp lại ở cả 69 phép so sánh (ba biến thể Trans2Vec và PV-DBOW thường, ba số chiều, ba seed, hai bộ phân loại, hai tập dữ liệu), làm giảm 1–2 điểm Macro-F1 với PV-DBOW trên toàn văn và 3–9 điểm với biểu diễn dạng tập token hoặc tiêu đề ngắn. Thực nghiệm trên VNTC-10 (33.759 bài train, 50.373 bài test thuộc 10 chuyên mục) cho thấy Trans2Vec-CAT đạt Macro-F1 0,857, cao hơn Trans2Vec gốc 0,034 điểm và cao hơn biến thể đơn lẻ tốt nhất (JOI) 0,008 điểm (trung bình 10 seed, CAT thắng ở cả 10 seed). Thứ hạng các ứng viên không đổi khi kiểm định chéo học lại toàn bộ đường ống trong từng fold. Phân tích loại bỏ cho thấy FI đóng góp một phần nhỏ (+0,002, chỉ có ý nghĩa thống kê khi C = 1), còn phần lớn mức tăng đến từ việc ghép nhiều embedding: các đối chứng cùng 384 chiều, cùng bộ phân loại và cùng seed đạt độ chính xác tương đương hoặc cao hơn khi C được chọn bằng kiểm định chéo. Ưu điểm riêng của CAT là quyết định phân rã được theo từng khối và từng FI đọc được, minh họa bằng ví dụ thực tế. Toàn bộ quy trình chỉ mất 226 giây trên CPU.
---
<!-- docx:section-end cols=1 -->
