## 8. Kết luận

Bài khảo sát đã hệ thống hóa tám biến thể BERT dùng được cho tiếng Việt theo bốn trục: dữ liệu, cách tách token, mục tiêu huấn luyện và kiến trúc. Bài cũng đối chiếu các biến thể trong cùng một giao thức trên VNTC-10.

Ba kết luận chính:

1. **Mô hình học riêng cho tiếng Việt tốt hơn BERT gốc** khi dùng làm bộ trích vector cố định. PhoBERT-v2, BamiBERT và viBERT hơn mBERT 0,016–0,021 Macro-F1. Học trên tiếng Việt là cần nhưng chưa đủ: vELECTRA cũng học trên tiếng Việt mà vẫn kém mBERT.
2. **Không mô hình BERT đơn nào vượt TF-IDF** trên phân loại chuyên mục tin tức. Ngược lại, BERT tốt hơn hẳn TF-IDF ở tìm kiếm theo độ gần nghĩa (nDCG@10 0,820 so với 0,740).
3. **Ghép TF-IDF với BERT vượt mọi biến thể** (Macro-F1 0,914; +0,031 so với biến thể tốt nhất), vì hai nhóm mô hình sai ở những bài khác nhau.

**Khuyến nghị cho hệ thống tìm kiếm và phân loại tin tức tiếng Việt:**

- Cần một mô hình đơn cho cả phân loại và tìm kiếm: dùng **PhoBERT-base-v2** (lưu ý giấy phép AGPL) hoặc **BamiBERT**.
- Cần độ chính xác phân loại cao nhất với chi phí hợp lý: dùng **TF-IDF + BamiBERT** theo kết hợp muộn. Cấu hình này chỉ cần một mô hình BERT và đạt cùng mức với ghép nhiều mô hình.
- Không nên dùng XLM-R, DistilmBERT, vELECTRA dạng vector cố định cho bài toán này. Với ViDeBERTa, cần kiểm tra cách nạp checkpoint trước khi dùng.

**Hướng tiếp theo:**

- Tinh chỉnh PhoBERT-v2 và viBERT để xem khoảng cách với TF-IDF có thu hẹp không.
- Dùng độ dài 2.048 token của BamiBERT để giảm số bài bị cắt.
- Xử lý riêng chuyên mục Đời sống, nơi mọi mô hình đều yếu.
- Lặp lại giao thức trên một tập tin tức tiếng Việt mới hơn để kiểm tra kết luận có đứng vững không.
