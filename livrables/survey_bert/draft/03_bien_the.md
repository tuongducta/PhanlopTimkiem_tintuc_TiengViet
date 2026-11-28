## 3. Tám biến thể được khảo sát

### 3.1 Tổng quan

Bảng 3.1 liệt kê tám mô hình. Cột "Tham số" được đếm trực tiếp trên mô hình đã nạp. Các cột "Tách token", "Đầu vào" và "max_len" đã được kiểm tra khi chạy.

**Bảng 3.1.** Tám biến thể BERT được so sánh.

| Mã | Mô hình | Kiến trúc | Dữ liệu | Tách token | Đầu vào | max_len | Tham số |
|---|---|---|---|---|---|---|---|
| M0 | mBERT [@devlin2019] | BERT | 104 ngôn ngữ | WordPiece | văn bản gốc | 512 | 177,9 triệu |
| M1 | DistilmBERT [@sanh2019] | BERT 6 lớp, chưng cất từ mBERT | đa ngữ | WordPiece của mBERT | văn bản gốc | 512 | 134,7 triệu |
| M2 | XLM-R base [@conneau2020] | RoBERTa | 100 ngôn ngữ | SentencePiece | văn bản gốc | 512 | 278,0 triệu |
| M3 | PhoBERT-base-v2 [@phobert2020] | RoBERTa | tiếng Việt | BPE trên từ đã tách | đã tách từ | 256 | 135,0 triệu |
| M4 | viBERT [@bui2020] | BERT, khởi tạo từ mBERT | tiếng Việt | WordPiece của mBERT | văn bản gốc | 512 | 115,4 triệu |
| M5 | vELECTRA [@bui2020] | ELECTRA [@clark2020] | tiếng Việt | WordPiece | văn bản gốc | 512 | 110,1 triệu |
| M6 | ViDeBERTa-base [@videberta2023] | DeBERTa-v3 [@he2021] | tiếng Việt | SentencePiece | văn bản gốc | 512 | 183,8 triệu |
| M7 | BamiBERT [@bamibert2026] | RoBERTa | tiếng Việt | BPE byte-level | văn bản gốc | 512¹ | — |

Mã mô hình trên Hugging Face: `google-bert/bert-base-multilingual-cased`, `distilbert/distilbert-base-multilingual-cased`, `FacebookAI/xlm-roberta-base`, `vinai/phobert-base-v2`, `FPTAI/vibert-base-cased`, `FPTAI/velectra-base-discriminator-cased`, `Fsoft-AIC/videberta-base`, `Qualcomm-AI-Research/BamiBERT`.

¹ BamiBERT hỗ trợ 2.048 token; bài này dùng 512 để cùng điều kiện với các mô hình khác.

Phần lớn tham số của mBERT và XLM-R nằm ở bảng embedding cho từ vựng đa ngữ. Vì vậy hai mô hình này "lớn" hơn mà không sâu hơn các mô hình tiếng Việt.

### 3.2 Cùng một câu, các tokenizer tách khác nhau

Bảng 3.2 cho thấy cách các mô hình tách đầu một bài báo trong VNTC: "Giá vàng đột ngột giảm mạnh. Đêm qua, …".

**Bảng 3.2.** Token đầu tiên của cùng một câu.

| Mô hình | Token |
|---|---|
| mBERT, DistilmBERT, viBERT | `G` `##iá` `vàng` `đột` `ng` `##ột` `giảm` `mạnh` `Đ` `##êm` … |
| XLM-R | `▁Giá` `▁vàng` `▁đột` `▁ngộ` `t` `▁giảm` `▁mạnh` `▁Đ` `êm` … |
| vELECTRA | `Giá` `vàng` `đột` `ngột` `giảm` `mạnh` `Đêm` … |
| PhoBERT-v2 | `Giá` `vàng` `đột_ngột` `giảm` `mạnh` `Đêm` … |

Ba nhận xét:

- **Từ vựng đa ngữ cắt vụn âm tiết.** mBERT tách "Giá" thành `G ##iá`, "ngột" thành `ng ##ột`. XLM-R tách "ngột" thành `▁ngộ t`, một mảnh sai cả thanh điệu.
- **viBERT dùng chung từ vựng với mBERT.** Hai mô hình tách giống hệt nhau. Phần hơn mBERT của viBERT (Mục 5) vì vậy đến từ việc huấn luyện tiếp trên tiếng Việt, không phải từ tokenizer.
- **PhoBERT giữ được từ ghép** ("đột_ngột"). 256 token của PhoBERT vì thế chứa lượng nội dung tương đương nhiều hơn 256 mảnh WordPiece.

Ảnh hưởng tới độ dài là rất lớn. Trong mẫu 300 bài, trung vị số token mỗi bài là 520 với mBERT, 489 với XLM-R và 467 với vELECTRA. Với PhoBERT là 376 token (từ đã tách). Tỉ lệ bài bị cắt trên toàn bộ 84.132 bài là 48,0% (mBERT), 44,9% (XLM-R), 42,7% (vELECTRA) và 69,2% với PhoBERT do giới hạn 256 token.
