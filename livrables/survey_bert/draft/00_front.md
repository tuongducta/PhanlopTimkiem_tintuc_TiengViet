# Các biến thể BERT cho phân loại chuyên mục tin tức tiếng Việt: Khảo sát và đối chiếu thực nghiệm trên VNTC-10

*Bài khảo sát — Môn Tri thức dữ liệu, Chương trình Sau đại học, Trường Đại học Công nghệ TP.HCM (HUTECH)*

---

## Tóm tắt

Từ khi BERT ra đời, nhiều mô hình ngôn ngữ tiền huấn luyện đã được phát hành cho tiếng Việt, hoặc có tiếng Việt trong dữ liệu huấn luyện. Các mô hình này khác nhau ở bốn điểm: dữ liệu (đa ngữ hay chỉ tiếng Việt), cách tách token (mảnh từ, âm tiết hay từ đã tách), mục tiêu huấn luyện (che từ, phát hiện token bị thay, chưng cất) và kiến trúc (BERT, RoBERTa, ELECTRA, DeBERTa). Bài khảo sát này hệ thống hóa các khác biệt đó, rồi đo trực tiếp ảnh hưởng của chúng lên bài toán phân loại chuyên mục tin tức tiếng Việt.

Tám mô hình được đặt cùng một giao thức: mBERT (BERT gốc), DistilmBERT, XLM-R, PhoBERT-v2, viBERT, vELECTRA, ViDeBERTa và BamiBERT. Dữ liệu là VNTC-10 (33.759 bài train, 50.373 bài test, 10 chuyên mục). Mỗi mô hình được dùng làm bộ trích vector cố định, với bộ phân loại hồi quy logistic có tham số chọn bằng kiểm định chéo. Kết quả cho thấy bốn điểm. (i) Ba mô hình học riêng cho tiếng Việt (PhoBERT-v2, BamiBERT, viBERT) hơn mBERT từ 0,016 đến 0,021 Macro-F1, có ý nghĩa thống kê. Mô hình đa ngữ, chưng cất và kiểu ELECTRA kém mBERT. (ii) Cách tách token quan trọng: PhoBERT chỉ đọc được 256 token vẫn đứng đầu nhờ mỗi token là một từ trọn vẹn. (iii) Không mô hình BERT đơn nào vượt TF-IDF (0,907). (iv) Ghép TF-IDF với BERT đạt Macro-F1 0,914, hơn biến thể tốt nhất 0,031 và hơn TF-IDF 0,008, vì lỗi của hai nhóm mô hình ít trùng nhau. Bài cũng ghi lại ba lỗi tái lập dễ gặp khi dùng các mô hình này với thư viện `transformers` bản mới.

**Từ khóa:** BERT, PhoBERT, mô hình ngôn ngữ tiền huấn luyện, phân loại văn bản, tiếng Việt, VNTC, kết hợp mô hình.
