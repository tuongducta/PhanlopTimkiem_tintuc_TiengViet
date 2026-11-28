## 2. Nền tảng: BERT và các trục khác biệt

### 2.1 BERT

BERT là chồng các khối mã hóa Transformer hai chiều [@devlin2019]. Bản base có 12 lớp, vector ẩn 768 chiều. Mô hình được huấn luyện trước bằng hai nhiệm vụ: đoán lại token bị che (masked language modeling, MLM) và đoán hai câu có liền nhau không. Đầu vào được tách thành mảnh từ (WordPiece), giới hạn 512 token, có token đặc biệt `[CLS]` ở đầu và `[SEP]` ở cuối.

Có hai cách dùng BERT cho phân loại:

- **Trích đặc trưng:** giữ nguyên trọng số, lấy vector của `[CLS]` hoặc trung bình vector các token (mean pooling) làm vector văn bản, rồi huấn luyện một bộ phân loại nhẹ ở trên. Reimers và Gurevych chỉ ra rằng vector lấy trực tiếp từ BERT chưa phải biểu diễn câu tốt, và mean pooling thường tốt hơn `[CLS]` [@reimers2019].
- **Tinh chỉnh:** cập nhật toàn bộ trọng số cùng lớp phân loại. Cách này thường cho kết quả cao hơn nhưng tốn GPU nhiều hơn. Sun và cộng sự khảo sát các lựa chọn khi tinh chỉnh, trong đó có cách xử lý văn bản dài hơn 512 token [@sun2019].

### 2.2 Bốn trục khác biệt giữa các biến thể

Các biến thể sau BERT có thể xếp theo bốn trục. Bảng 2.1 tóm tắt.

**Bảng 2.1.** Các trục khác biệt giữa các biến thể BERT.

| Trục | Các lựa chọn | Ảnh hưởng dự kiến tới tiếng Việt |
|---|---|---|
| Dữ liệu huấn luyện trước | Đa ngữ (mBERT, XLM-R) hoặc chỉ tiếng Việt (PhoBERT, ViDeBERTa, BamiBERT) | Đa ngữ: từ vựng và dung lượng mô hình chia cho hàng trăm ngôn ngữ |
| Tách token | WordPiece, SentencePiece, BPE; trên âm tiết hoặc trên từ đã tách | Quyết định một bài báo dài bao nhiêu token, và phần nào bị cắt ở 512 |
| Mục tiêu huấn luyện | MLM (BERT, RoBERTa); phát hiện token bị thay (ELECTRA [@clark2020]); chưng cất (DistilBERT [@sanh2019]) | Ảnh hưởng tới chất lượng vector khi không tinh chỉnh |
| Kiến trúc | BERT, RoBERTa, ELECTRA, DeBERTa-v3 [@he2021]; số lớp, độ dài tối đa | Chi phí suy luận, độ dài đọc được |

### 2.3 Đặc thù tiếng Việt

Tiếng Việt viết theo âm tiết, cách nhau bằng dấu cách. Một từ có thể gồm nhiều âm tiết, ví dụ "đột ngột", "thị trường". Có hai hệ quả:

1. **Tách từ là bước tùy chọn nhưng có ảnh hưởng.** PhoBERT được huấn luyện trên văn bản đã tách từ, nên đầu vào cũng phải tách từ giống vậy, ví dụ bằng RDRSegmenter trong VnCoreNLP [@vncorenlp2018]. Các mô hình khác đọc thẳng văn bản thô.
2. **Từ vựng đa ngữ cắt vụn âm tiết.** Âm tiết có dấu thanh ít gặp trong kho đa ngữ nên bị tách thành nhiều mảnh. Bài báo dài thêm, và phần bị cắt ở 512 token nhiều hơn (Mục 3.2).
