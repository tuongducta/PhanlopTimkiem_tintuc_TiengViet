## 4. Giao thức thực nghiệm

### 4.1 Dữ liệu

VNTC-10 [@hoang2007] gồm bài báo điện tử thuộc 10 chuyên mục: Chính trị xã hội (XH), Đời sống (DS), Khoa học (KH), Kinh doanh (KD), Pháp luật (PL), Sức khỏe (SK), Thế giới (TG), Thể thao (TT), Văn hóa (VH), Vi tính (VT). Tập train có 33.759 bài, tập test có 50.373 bài, giữ nguyên cách chia gốc. Train và test lấy từ các nguồn và thời điểm khác nhau, nên lệch phân phối: điểm kiểm định chéo trên train luôn cao hơn điểm trên test.

Mọi mô hình đọc **văn bản gốc**, giữ chữ hoa và dấu câu. Riêng PhoBERT đọc văn bản gốc đã tách từ bằng pyvi.

### 4.2 Biểu diễn và phân loại

- **Vector văn bản:** lấy trung bình vector token ở lớp cuối, bỏ qua token đệm (mean pooling [@reimers2019]), rồi chuẩn hóa L2. Không tinh chỉnh.
- **Bộ phân loại:** hồi quy logistic (LR). Tham số C chọn trong {0,1; 1; 10; 100} bằng kiểm định chéo 3 phần trên train, với Macro-F1 làm tiêu chí. Tập test chỉ dùng để chấm.
- **Tìm kiếm:** nDCG@10 trên 1.000 truy vấn (100 bài test mỗi chuyên mục làm truy vấn, tìm trong tập train, bài cùng chuyên mục là liên quan).
- **Kiểm định:** bootstrap ghép cặp 1.000 lần trên tập test cho hiệu Macro-F1, báo khoảng tin cậy 95% (CI 95%).
- **Phần cứng:** Apple M3 Pro, GPU qua Metal (MPS), số thực 32 bit, batch 16.

### 4.3 Vì sao dùng vector cố định

Dùng vector cố định là phép so công bằng nhất giữa nhiều mô hình với chi phí chấp nhận được: mỗi mô hình base mất khoảng 2.000 giây để trích vector cho 84.132 bài. Tinh chỉnh BamiBERT trên cùng máy mất 9.515 giây cho hai epoch và đạt 0,886 Macro-F1, chỉ hơn vector cố định của chính mô hình này 0,007 (0,879, Bảng 5.1). Cách này cũng cho phép dùng lại cùng vector cho cả phân loại và tìm kiếm.

Đổi lại, kết quả phản ánh chất lượng vector **khi không tinh chỉnh**. Những mô hình được thiết kế chủ yếu để tinh chỉnh, như ELECTRA và DeBERTa, có thể bị thiệt (Mục 7.4).
