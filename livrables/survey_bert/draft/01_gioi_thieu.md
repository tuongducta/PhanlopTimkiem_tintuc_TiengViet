## 1. Giới thiệu

Phân loại chuyên mục tin tức là bài toán phân loại văn bản kinh điển [@sebastiani2002]. Với tiếng Việt, bài toán đã có bộ dữ liệu chuẩn VNTC từ năm 2007 [@hoang2007]. Trên bộ dữ liệu này, biểu diễn túi từ với trọng số TF-IDF và bộ phân loại tuyến tính [@joachims1998] vẫn là một mốc rất mạnh.

Mô hình ngôn ngữ tiền huấn luyện dạng BERT [@devlin2019] đã thay đổi cách tiếp cận phân loại văn bản. Mô hình được huấn luyện trước trên kho văn bản lớn, rồi dùng lại cho bài toán đích, hoặc như bộ trích đặc trưng, hoặc bằng cách tinh chỉnh (fine-tune) [@minaee2021; @li2022]. Với tiếng Việt, đã có nhiều lựa chọn: mô hình đa ngữ như mBERT [@devlin2019] và XLM-R [@conneau2020], và mô hình đơn ngữ như PhoBERT [@phobert2020], viBERT và vELECTRA [@bui2020], ViDeBERTa [@videberta2023] và BamiBERT [@bamibert2026].

Khi chọn mô hình cho một hệ thống thật, người làm hệ thống cần trả lời ba câu hỏi mà tài liệu hiện có chưa trả lời trực tiếp cho tin tức tiếng Việt:

- **CH1.** Trên cùng một tập dữ liệu và cùng một giao thức, mỗi biến thể hơn hay kém BERT gốc bao nhiêu? Khác biệt đó có ý nghĩa thống kê không?
- **CH2.** Những đặc điểm nào của biến thể (dữ liệu, cách tách token, mục tiêu huấn luyện, kiến trúc) giải thích được khác biệt?
- **CH3.** Có cách nào vượt mọi biến thể mà không phải huấn luyện thêm mô hình lớn không?

Các bài công bố mô hình thường báo kết quả trên những tác vụ và với cách tinh chỉnh khác nhau, nên khó đặt cạnh nhau. Bài này đặt tám mô hình vào **cùng một giao thức** trên VNTC-10 và báo khoảng tin cậy cho mọi so sánh.

**Đóng góp.**

1. Một bảng hệ thống hóa tám biến thể BERT dùng được cho tiếng Việt theo bốn trục: dữ liệu, tách token, mục tiêu huấn luyện, kiến trúc (Mục 2–3).
2. Một phép đối chiếu có kiểm định thống kê giữa tám mô hình và BERT gốc trên VNTC-10, gồm cả F1 theo từng chuyên mục và chất lượng tìm kiếm (Mục 4–5).
3. Một phân tích vì sao ghép TF-IDF với BERT vượt mọi biến thể, dựa trên mức trùng lỗi giữa các mô hình (Mục 6).
4. Ba lỗi tái lập cụ thể khi dùng các mô hình này với thư viện hiện hành, kèm cách phát hiện và khắc phục (Mục 7.3).

**Bố cục.** Mục 2 trình bày nền tảng BERT và các trục khác biệt. Mục 3 mô tả tám biến thể. Mục 4 nêu giao thức thực nghiệm. Mục 5 báo kết quả so với BERT gốc. Mục 6 trình bày các cách cải tiến. Mục 7 thảo luận, nêu bài học và hạn chế. Mục 8 kết luận.
