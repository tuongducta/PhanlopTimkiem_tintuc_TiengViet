## 7. Thảo luận

### 7.1 Trả lời các câu hỏi nghiên cứu

**Bảng 7.1.** Tóm tắt câu trả lời.

| Câu hỏi | Trả lời |
|---|---|
| CH1: hơn hay kém BERT gốc? | PhoBERT-v2 (+0,021), BamiBERT (+0,018), viBERT (+0,016) hơn. vELECTRA (−0,015), DistilmBERT (−0,018), XLM-R (−0,020) kém. Mọi khác biệt có ý nghĩa thống kê. |
| CH2: đặc điểm nào giải thích? | Dữ liệu tiếng Việt (viBERT so với mBERT: +0,016 khi chỉ khác dữ liệu); tách token theo từ (PhoBERT dẫn đầu dù đọc 256 token); mục tiêu huấn luyện (ELECTRA cho vector cố định kém); chưng cất mất khoảng 0,018. |
| CH3: vượt mọi biến thể? | Có: ghép TF-IDF với BERT đạt 0,914, hơn biến thể tốt nhất 0,031 và TF-IDF 0,008. Phần tăng đến từ việc lỗi của hai nhóm ít trùng nhau. |

### 7.2 Đặt cạnh các hướng tiếp cận khác trên cùng dữ liệu

Bảng 7.2 đặt kết quả cạnh các mô hình đã đo trên cùng tập train và test trong đề tài.

**Bảng 7.2.** Các hướng tiếp cận trên VNTC-10.

| Mô hình | Loại | Macro-F1 |
|---|---|---|
| Trans2Vec [@trans2vec] | Biểu diễn dựa trên tập phổ biến | 0,823 |
| Trans2Vec-CAT | Ghép ba vector Trans2Vec | 0,857 |
| mBERT, vector cố định | BERT đa ngữ | 0,861 |
| PhoBERT-v2, vector cố định | BERT tiếng Việt | 0,882 |
| BamiBERT, tinh chỉnh (dừng ở epoch 2) | BERT tiếng Việt | 0,886 |
| TF-IDF + LR | Túi từ | 0,907 |
| TF-IDF + BERT | Kết hợp | **0,914** |

Trans2Vec-CAT gần ngang mBERT với chi phí thấp hơn nhiều: 226 giây trên CPU, so với khoảng 2.000 giây trên GPU để trích vector BERT. Mức cao nhất hiện tại là khoảng 0,914, và mọi cấu hình đạt mức này đều có TF-IDF.

### 7.3 Bài học về tái lập

Ba lỗi sau xảy ra **im lặng**: mô hình vẫn chạy, chỉ kết quả sai. Chúng đáng chú ý với bất kỳ ai dùng lại các mô hình này.

**Bảng 7.3.** Lỗi tái lập đã gặp.

| Lỗi | Nguyên nhân | Hệ quả nếu không phát hiện | Cách phát hiện và sửa |
|---|---|---|---|
| viBERT, vELECTRA bị bỏ dấu ("giá vàng" → `gia van ##g`) | Repo không có file cấu hình tokenizer, nên tokenizer mặc định chuyển chữ thường và bỏ dấu | Mô hình nhận văn bản không dấu, bị đánh giá thấp oan | In vài token trước khi chạy; đặt `do_lower_case=False`, `strip_accents=False` |
| ViDeBERTa: 29/84.132 vector NaN | Checkpoint lưu ở fp16, thư viện bản mới nạp theo fp16, lớp cuối tràn số | Bộ phân loại báo lỗi | Kiểm tra kiểu số sau khi nạp; ép nạp fp32 |
| ViDeBERTa nạp fp32: Macro-F1 chỉ 0,370 | Checkpoint có hai bảng embedding (`weight`, `_weight`), thư viện chỉ nạp một | Kết luận sai rằng mô hình kém | Thử trên mẫu nhỏ trước, so với một mốc đã biết: 0,116 và 0,095 với hai cách nạp, trong khi mBERT trên cùng mẫu đạt 0,814 |

Vì lỗi thứ ba chưa sửa được trong khuôn khổ bài này, ViDeBERTa được loại khỏi bảng so sánh. Kết quả này **không** phản ánh chất lượng của ViDeBERTa như công bố trong bài gốc [@videberta2023].

### 7.4 Hạn chế

- **Một tập dữ liệu, một lần chia, một seed.** Train và test của VNTC lệch phân phối: điểm CV/OOF (0,91–0,93) luôn cao hơn điểm test (0,88–0,91).
- **Chỉ dùng vector cố định.** Khi tinh chỉnh, thứ hạng có thể khác, nhất là với ELECTRA và DeBERTa vốn được thiết kế để tinh chỉnh.
- **Mức tăng của cách lấy đầu và đuôi chưa được kiểm định riêng.** Trọng số ghép chọn trên OOF có thể lạc quan nhẹ.
- **Thời gian trích vector của PhoBERT không đo được** vì máy ngủ giữa lúc chạy. Lần chạy thử cho tốc độ khoảng 65 bài/giây.
- **Giấy phép.** PhoBERT-v2 dùng AGPL-3.0. viBERT, vELECTRA và ViDeBERTa không ghi giấy phép trên Hugging Face. Kết quả chỉ dùng cho mục đích nghiên cứu.
