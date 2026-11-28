---
title: "Trans2Vec-CAT: Ghép biểu diễn item, tập phổ biến và biểu diễn kết hợp cho phân loại chuyên mục tin tức tiếng Việt"
author:
  - "[Tác giả 1], [Tác giả 2]"
  - "[Đơn vị]"
  - "[email]"
lang: vi-VN
abstract: |
  Bài báo này giới thiệu Trans2Vec-CAT, một biểu diễn văn bản nhẹ cho bài toán phân loại chuyên mục tin tức tiếng Việt. Mô hình dựa trên Trans2Vec, phương pháp học embedding cho dữ liệu giao dịch từ item và tập phổ biến (frequent itemset, FI). Trans2Vec-CAT nối ba vector đã chuẩn hóa của cùng một bài báo: vector học từ item (IT), vector học từ FI và vector học đồng thời (JOI). Sau đó, một bộ phân loại hồi quy logistic được huấn luyện trên vector 384 chiều này. Mô hình không cần huấn luyện thêm embedding và chạy hoàn toàn trên CPU. Chúng tôi cũng chỉ ra một lỗi trong giao thức đánh giá thường dùng với PV-DBOW: vector train và vector test được sinh bằng hai quy trình khác nhau. Lỗi này làm giảm 7–8 điểm Macro-F1. Trên VNTC-10 (33.759 bài train, 50.373 bài test, 10 chuyên mục), Trans2Vec-CAT đạt Macro-F1 0,857. Kết quả này cao hơn Trans2Vec gốc 0,033 và cao hơn biến thể đơn tốt nhất (JOI) 0,008. Toàn bộ quy trình mất 226 giây trên CPU, và kết quả giải thích được bằng các cụm từ phổ biến.
---
