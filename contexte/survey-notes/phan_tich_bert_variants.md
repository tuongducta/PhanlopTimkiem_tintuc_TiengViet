# Phân tích các biến thể BERT cho phân loại tin tức tiếng Việt (E13)

Ngày: 13/11/2026. Thí nghiệm: E13 (10–12/11/2026).
Số liệu lấy từ: `src/experiments/results/e13_bert_variants.json`, `e13_improve.json`, `e13_analysis.json`; E10, E11 ở `bamibert.json`, `e11_fusion.json`. Bảng đầy đủ: `contexte/results/RESULTS.md` Mục 11. Kế hoạch và nhật ký: `contexte/plans/KE_HOACH_E13_BERT_VARIANTS.md`.

> Ghi chú này là phân tích nội bộ, chưa đưa vào survey. Trước khi trích vào `livrables/`, các tài liệu gốc ở Mục 2 phải được xác minh qua Crossref và thêm vào `refs.tsv`.

---

## 1. Câu hỏi

1. Trên VNTC-10, mỗi biến thể BERT hơn hay kém **BERT gốc** bao nhiêu?
2. Có cách nào vượt **mọi** biến thể không?

"BERT gốc" ở đây là **mBERT** (`bert-base-multilingual-cased`). BERT tiếng Anh không có từ vựng tiếng Việt nên không phải mốc hợp lý.

## 2. Các mô hình được so sánh

| Mã | Mô hình | Kiến trúc | Ngôn ngữ huấn luyện trước | Tách token | Đầu vào | max_len | Tham số (đo) |
|---|---|---|---|---|---|---|---|
| M0 | mBERT (Devlin và cs., 2019) | BERT | 104 ngôn ngữ (Wikipedia) | WordPiece | văn bản gốc | 512 | 177,9 triệu |
| M1 | DistilmBERT (Sanh và cs., 2019) | BERT 6 lớp, chưng cất từ mBERT | đa ngữ | WordPiece (của mBERT) | văn bản gốc | 512 | 134,7 triệu |
| M2 | XLM-R base (Conneau và cs., 2020) | RoBERTa | 100 ngôn ngữ (CC-100) | SentencePiece | văn bản gốc | 512 | 278,0 triệu |
| M3 | PhoBERT-base-v2 (Nguyen và Nguyen, 2020) | RoBERTa | tiếng Việt | BPE trên **từ đã tách** | văn bản gốc, tách từ bằng pyvi | **256** | 135,0 triệu |
| M4 | viBERT (FPT AI) | BERT, khởi tạo từ mBERT | tiếng Việt | WordPiece (cùng từ vựng mBERT) | văn bản gốc | 512 | 115,4 triệu |
| M5 | vELECTRA (FPT AI) | ELECTRA discriminator | tiếng Việt | WordPiece | văn bản gốc | 512 | 110,1 triệu |
| M6 | ViDeBERTa-base (Fsoft-AIC) | DeBERTa-v3 | tiếng Việt | SentencePiece | văn bản gốc | 512 | 183,8 triệu |
| M7 | BamiBERT (arXiv 2607.02259) | RoBERTa | tiếng Việt | BPE byte-level | văn bản gốc | 512 (mô hình hỗ trợ 2.048) | — |

Cột tham số đếm trên mô hình đã nạp (`results/e13_bert_variants.json`, khóa `smoke`). Ngoài ba cột "Tách token", "Đầu vào", "max_len" (đã kiểm tra trực tiếp), các mô tả khác lấy theo model card và cần đối chiếu với bài gốc.

### 2.1 Cùng một câu, các tokenizer tách khác nhau

Câu "Giá vàng đột ngột giảm mạnh. Đêm qua, …", lấy từ lần chạy thử:

| Mô hình | Token đầu |
|---|---|
| mBERT, DistilmBERT, viBERT | `G` `##iá` `vàng` `đột` `ng` `##ột` `giảm` `mạnh` `Đ` `##êm` … |
| XLM-R | `▁Giá` `▁vàng` `▁đột` `▁ngộ` `t` `▁giảm` `▁mạnh` `▁Đ` `êm` … |
| vELECTRA | `Giá` `vàng` `đột` `ngột` `giảm` `mạnh` `Đêm` … |
| PhoBERT-v2 | `Giá` `vàng` `đột_ngột` `giảm` `mạnh` `Đêm` … |

- **Từ vựng đa ngữ** (mBERT, XLM-R) cắt vụn nhiều âm tiết tiếng Việt: "Giá" thành `G ##iá`, "ngột" thành `ng ##ột`. Một âm tiết thành nhiều mảnh thì chuỗi dài hơn và nhiều bài bị cắt ở 512 token hơn.
- **Từ vựng tiếng Việt** (vELECTRA, PhoBERT) giữ nguyên âm tiết. PhoBERT còn giữ được từ ghép ("đột_ngột").
- viBERT tách token giống hệt mBERT vì dùng chung từ vựng. Phần hơn mBERT của viBERT vì vậy đến từ việc huấn luyện tiếp trên tiếng Việt, không phải từ cách tách token.

## 3. Giao thức

- **Dữ liệu:** VNTC-10, 33.759 bài train, 50.373 bài test, 10 chuyên mục. Train và test giữ nguyên như E1–E11.
- **Biểu diễn:** vector cố định, không fine-tune. Lấy trung bình (mean pooling) vector token ở lớp cuối, chuẩn hóa L2. Chạy fp32 trên GPU Apple M3 Pro (MPS), batch 16.
- **Phân loại:** Logistic Regression, chọn C trong {0,1; 1; 10; 100} bằng 3-fold CV trên train. Tập test chỉ dùng để chấm.
- **Tìm kiếm:** nDCG@10 trên 1.000 truy vấn, cùng tập truy vấn với E1–E11.
- **So sánh:** bootstrap ghép cặp 1.000 lần trên test, báo khoảng tin cậy 95% (CI 95%).

Vì sao dùng vector cố định: đây là phép so công bằng nhất giữa các mô hình với chi phí chấp nhận được. Mỗi mô hình mất khoảng 35 phút trích vector, so với khoảng 2,6 giờ một lần fine-tune. Lần fine-tune BamiBERT ở E10 cũng đã hết bộ nhớ.

## 4. Kết quả: từng biến thể so với mBERT

| Hạng | Mô hình | C | Accuracy | Macro-F1 | So với mBERT [CI 95%] | nDCG@10 | Tỉ lệ lỗi |
|---|---|---|---|---|---|---|---|
| 1 | PhoBERT-base-v2 | 10 | 0,908 | **0,882** | **+0,021** [+0,018; +0,025] | 0,820 | 9,3% |
| 2 | BamiBERT | 100 | 0,906 | 0,879 | +0,018 [+0,015; +0,022] | 0,820 | 9,5% |
| 3 | viBERT | 10 | 0,902 | 0,876 | +0,016 [+0,012; +0,019] | 0,819 | 9,8% |
| 4 | **mBERT (gốc)** | 100 | 0,888 | 0,861 | — | 0,795 | 11,2% |
| 5 | vELECTRA | 100 | 0,874 | 0,846 | −0,015 [−0,018; −0,011] | 0,615 | 12,6% |
| 6 | DistilmBERT | 100 | 0,870 | 0,843 | −0,018 [−0,022; −0,015] | 0,744 | 13,0% |
| 7 | XLM-R base | 100 | 0,868 | 0,841 | −0,020 [−0,023; −0,016] | 0,807 | 13,2% |
| — | ViDeBERTa-base | — | — | không dùng được | — | — | — |
| *mốc* | *TF-IDF (E1, E11)* | *10* | *0,925* | *0,907* | | *0,740* | *7,5%* |

Mọi chênh lệch so với mBERT đều có ý nghĩa thống kê: không CI nào chứa 0.

### 4.1 Nhận xét

**a) Mô hình học riêng cho tiếng Việt hơn mBERT, nhưng không phải mô hình tiếng Việt nào cũng hơn.**
PhoBERT, BamiBERT và viBERT hơn mBERT từ 0,016 đến 0,021. vELECTRA cũng học trên tiếng Việt nhưng lại kém mBERT 0,015. Như vậy học trên tiếng Việt là cần nhưng chưa đủ: mục tiêu huấn luyện trước cũng quyết định chất lượng vector cố định (xem điểm c).

**b) PhoBERT dẫn đầu dù chịu bất lợi về độ dài.**
PhoBERT chỉ nhận 256 token nên 69,2% số bài bị cắt, trong khi các mô hình khác cắt 43–48%. Dù vậy nó vẫn cao nhất. Lý do hợp lý là tách từ: mỗi token của PhoBERT mang một từ trọn vẹn, nên 256 token chứa lượng nội dung tương đương nhiều hơn 256 mảnh WordPiece.

**c) Mô hình kiểu ELECTRA và đa ngữ cho vector cố định kém.**
- **Nhạy với C:** với C=1, XLM-R chỉ đạt 0,609 và vELECTRA 0,740. Phải tăng C lên 100 mới gần các mô hình khác. Điều này cho thấy vector trung bình của hai mô hình nằm dồn trong một vùng hẹp, LR cần trọng số lớn mới tách được.
- **Tìm kiếm rất kém với vELECTRA** (nDCG@10 0,615, thấp nhất). Discriminator của ELECTRA được huấn luyện để phân biệt token thật hay giả, không để biểu diễn cả câu. Đây là giả thuyết, chưa kiểm chứng riêng.
- **XLM-R:** tìm kiếm khá (0,807, hơn mBERT) nhưng phân loại kém. Từ vựng 100 ngôn ngữ chia cho tiếng Việt ít, nên tiếng Việt bị cắt vụn (Mục 2.1).

**d) Chưng cất mất khoảng 0,018.**
DistilmBERT chỉ có 6 lớp, trích vector nhanh gấp đôi mBERT (1.078 s so với 2.079 s) nhưng kém 0,018 Macro-F1 và 0,051 nDCG@10.

**e) Chưa mô hình BERT đơn nào đạt TF-IDF (0,907).**
Biến thể tốt nhất còn kém TF-IDF 0,025. Fine-tune BamiBERT ở E10 (0,886) cũng chưa tới. Với tin tức, phân loại chuyên mục phụ thuộc nhiều vào từ khóa đặc trưng (tên đội bóng, thuật ngữ y khoa, tên cơ quan). TF-IDF trên toàn văn bắt được các từ khóa này, còn BERT chỉ đọc 256–512 token đầu và nén cả bài vào một vector 768 chiều.

### 4.2 Theo chuyên mục (F1)

| Chuyên mục (số bài test) | mBERT | viBERT | BamiBERT | PhoBERT | TF-IDF | Ghép C3 |
|---|---|---|---|---|---|---|
| DS Đời sống (2.036) | 0,601 | 0,638 | 0,621 | 0,638 | **0,738** | 0,733 |
| KH Khoa học (2.096) | 0,765 | 0,785 | 0,794 | 0,798 | 0,838 | **0,855** |
| XH Chính trị xã hội (7.567) | 0,828 | 0,857 | 0,859 | 0,866 | 0,889 | **0,906** |
| KD Kinh doanh (5.276) | 0,876 | 0,887 | 0,900 | 0,895 | 0,919 | **0,931** |
| PL Pháp luật (3.788) | 0,879 | 0,904 | 0,905 | 0,909 | 0,914 | **0,931** |
| SK Sức khỏe (5.417) | 0,909 | 0,919 | 0,927 | 0,928 | 0,942 | **0,949** |
| VT Vi tính (4.560) | 0,926 | 0,931 | 0,937 | 0,935 | 0,951 | **0,953** |
| TG Thế giới (6.716) | 0,927 | 0,934 | 0,936 | 0,940 | 0,948 | **0,955** |
| VH Văn hóa (6.250) | 0,920 | 0,927 | 0,930 | 0,930 | 0,944 | **0,946** |
| TT Thể thao (6.667) | 0,975 | 0,979 | 0,980 | 0,980 | 0,982 | **0,984** |

- **Thứ tự khó dễ giống nhau ở mọi mô hình:** DS và KH khó nhất, TT dễ nhất. Kết quả này khớp với phân tích lỗi ở Bước 09: DS là chuyên mục "tạp", nội dung chồng lấn với SK, VH, XH.
- **Mô hình tiếng Việt thu hẹp khoảng cách nhiều nhất ở các chuyên mục khó:** XH tăng +0,038 (PhoBERT so với mBERT), KH +0,033, DS +0,037. Ở TT gần như không đổi (+0,005).
- **Riêng DS, mọi BERT đều kém TF-IDF khoảng 0,1.** Ghép mô hình (C3) cũng không hơn TF-IDF ở DS (0,733 so với 0,738). Đây là chuyên mục duy nhất mà việc ghép không giúp được.

## 5. Cải tiến: vượt mọi biến thể

Mọi lựa chọn (biến thể nào, trọng số ghép, số bước ghép) đều làm bằng CV hoặc xác suất ngoài fold (OOF) trên train.

| Cách | Ý tưởng | Kết quả test (Macro-F1) |
|---|---|---|
| **C1** Đầu + đuôi | Bài dài hơn 512 token thì lấy 128 token đầu và 382 token cuối thay vì chỉ lấy phần đầu (Sun và cs., 2019) | PhoBERT 0,882 → **0,884**; viBERT 0,876 → 0,878 |
| **C2** TF-IDF + một BERT | Trung bình hình học xác suất của hai mô hình, trọng số chọn theo OOF | 0,911–0,914 với mọi biến thể; theo OOF chọn BamiBERT: **0,914** |
| **C3** Ghép nhiều mô hình | Mỗi bước thêm mô hình làm OOF tăng nhiều nhất, 15 bước, cho phép lặp (Caruana và cs., 2004) | **0,914** (Acc 0,933; P 0,924; R 0,908) |

Trọng số C3 chọn được: TF-IDF ×6, PhoBERT đầu+đuôi ×4, BamiBERT ×2, PhoBERT ×1, viBERT đầu+đuôi ×1, vELECTRA ×1.

**So sánh của C3** (bootstrap 1.000 lần):

| So với | Chênh Macro-F1 | CI 95% |
|---|---|---|
| Biến thể đơn tốt nhất (PhoBERT đầu+đuôi) | **+0,031** | [+0,028; +0,033] |
| mBERT (BERT gốc) | +0,053 | [+0,049; +0,056] |
| TF-IDF | +0,008 | [+0,006; +0,010] |

### 5.1 Vì sao ghép với TF-IDF hiệu quả: hai nhóm mô hình sai ở những bài khác nhau

Mức trùng lỗi đo bằng Jaccard trên tập bài bị phân loại sai, tức tỉ lệ bài mà cả hai cùng sai trên số bài mà ít nhất một mô hình sai:

| Cặp | Jaccard lỗi | Accuracy nếu chọn đúng giữa hai mô hình (trần) |
|---|---|---|
| BERT với BERT (PhoBERT, BamiBERT, viBERT, mBERT) | 0,446–0,529 | 0,934–0,937 |
| BERT với TF-IDF | **0,331–0,372** | **0,953–0,956** |

- Hai mô hình BERT sai trùng nhau khoảng một nửa số bài. Ghép chúng với nhau nên lợi ít.
- BERT và TF-IDF chỉ sai trùng khoảng một phần ba. Hai nguồn bổ sung cho nhau: TF-IDF giữ tần suất từ trên **toàn bài**, BERT giữ **ngữ cảnh** ở phần đầu bài.
- Cả 7 BERT cùng sai 1.515 bài (3,0% tập test). Tính thêm TF-IDF thì còn 1.082 bài (2,1%) mà mọi mô hình đều sai. Đây là phần khó, nhiều khả năng do nhãn nhiễu hoặc bài thuộc nhiều chuyên mục (xem Bước 09).

### 5.2 Nhận xét về cải tiến

1. **Có vượt được mọi biến thể** (+0,031, có ý nghĩa thống kê). Nhưng phần lớn mức tăng đến từ TF-IDF: ghép TF-IDF với chính mBERT đã đạt 0,913, cao hơn mọi BERT đơn.
2. **Chọn biến thể nào để ghép không quan trọng lắm:** C2 với 9 cấu hình chỉ chênh nhau 0,004 (0,911–0,914).
3. **Ghép nhiều mô hình không đáng:** C3 cao hơn C2 trên OOF (0,932 so với 0,929) nhưng trên test gần như bằng (0,9144 so với 0,9141), trong khi phải chạy 4 mô hình BERT thay vì 1.
4. **Đầu + đuôi tăng ít** (khoảng 0,002, chưa kiểm định riêng) nhưng gần như không tốn thêm chi phí. Nên dùng mặc định khi có gần một nửa số bài dài hơn 512 token.

## 6. Đặt cạnh các kết quả trước

| Mô hình | Macro-F1 | Nguồn |
|---|---|---|
| Trans2Vec gốc (transductive) | 0,823 | `KE_HOACH_HE_THONG_DB.md` 17.5 |
| Trans2Vec-CAT | 0,857 | E10 |
| mBERT, vector cố định | 0,861 | E13 |
| PhoBERT-v2, vector cố định | 0,882 | E13 |
| BamiBERT fine-tune (dừng ở epoch 2) | 0,886 | E10 |
| TF-IDF | 0,907 | E1, E11 |
| TF-IDF + BamiBERT (kết hợp muộn) | 0,914 | E11, E13 (C2) |
| TF-IDF + nhiều BERT (C3) | 0,914 | E13 |

- **Trans2Vec-CAT** (0,857) gần ngang mBERT (0,861) với chi phí thấp hơn nhiều: 226 s trên CPU, so với khoảng 2.000 s trên GPU để trích vector BERT. Nhưng CAT vẫn kém 0,025 so với PhoBERT.
- **Mức trần hiện tại khoảng 0,914**, và mọi cấu hình chạm mức này đều có TF-IDF.

## 7. Sự cố kỹ thuật và bài học

| Sự cố | Nguyên nhân | Xử lý | Bài học |
|---|---|---|---|
| viBERT, vELECTRA bị bỏ dấu ("giá vàng" → `gia van ##g`) | Repo không có `tokenizer_config.json`, nên `BertTokenizer` mặc định chuyển chữ thường và bỏ dấu | Đặt `do_lower_case=False, strip_accents=False` | Luôn in thử vài token trước khi chạy thật |
| ViDeBERTa: 29 vector NaN | Checkpoint lưu fp16, transformers 5 nạp fp16, lớp cuối tràn số (cả trên CPU) | Ép `dtype=torch.float32` | Kiểm tra `dtype` sau khi nạp mô hình |
| ViDeBERTa fp32: Macro-F1 0,370 | Checkpoint có hai khóa embedding (`weight`, `_weight`, kiểu lưu GDES của DeBERTa-v3), transformers chỉ nạp một. Thử cả `weight + _weight` cũng chỉ đạt 0,095 trên mẫu, trong khi mBERT đạt 0,814 | Loại khỏi bảng (khóa `M6_invalid` trong JSON) | Chạy thử trên mẫu nhỏ và so với mốc trước khi trích toàn bộ |
| Thời gian PhoBERT 52.723 s | Máy ngủ giữa lúc chạy | Chạy các bước sau bằng `caffeinate -i` | Việc chạy lâu trên laptop phải chặn chế độ ngủ |
| Lệnh chờ tự chạy tiếp kẹt mãi | `pgrep -f` khớp với chính dòng lệnh chờ | Dừng và chạy thẳng chuỗi lệnh | Xếp hàng bằng `&&` trong một lệnh, không dùng lệnh chờ riêng |

## 8. Hạn chế

- Một tập dữ liệu, một lần chia CV, một seed. Train và test của VNTC lệch phân phối: điểm CV/OOF (0,91–0,93) luôn cao hơn điểm test (0,88–0,91).
- Chỉ dùng vector cố định. Khi fine-tune, thứ hạng có thể khác, nhất là với ELECTRA và DeBERTa vốn được thiết kế để fine-tune.
- Mức tăng của C1 (đầu + đuôi) chưa được kiểm định riêng.
- Trọng số ghép chọn trên OOF có thể lạc quan nhẹ.
- Khi fit lại trong `.venv-exp`, Macro-F1 của các mô hình đơn lệch ≤ 0,002 so với bảng Mục 4 (`.venv-bert`, cùng scikit-learn 1.9.1). Nguyên nhân chưa rõ. Bảng Mục 4 lấy số của bước chấm (`evaluate`).
- Giấy phép: PhoBERT-v2 dùng AGPL-3.0. viBERT, vELECTRA, ViDeBERTa không ghi giấy phép trên Hugging Face. Chỉ dùng cho nghiên cứu trong bài tập.

## 9. Kết luận và khuyến nghị

1. **Về câu hỏi 1:** mô hình học riêng cho tiếng Việt (PhoBERT-v2, BamiBERT, viBERT) hơn BERT gốc từ 0,016 đến 0,021 Macro-F1. Mô hình đa ngữ (XLM-R), chưng cất (DistilmBERT) và kiểu ELECTRA (vELECTRA) kém BERT gốc khi dùng vector cố định.
2. **Về câu hỏi 2:** có. Ghép TF-IDF với BERT đạt **0,914**, hơn biến thể tốt nhất **+0,031** và hơn TF-IDF +0,008, đều có ý nghĩa thống kê. Phần tăng chủ yếu đến từ việc lỗi của TF-IDF và BERT ít trùng nhau.
3. **Khuyến nghị cho hệ thống:**
   - Cần một mô hình đơn: dùng **PhoBERT-base-v2** (lưu ý giấy phép AGPL) hoặc **BamiBERT**.
   - Cần độ chính xác cao nhất với chi phí hợp lý: dùng **TF-IDF + BamiBERT** (kết hợp muộn, w_TF-IDF 0,65). Cấu hình này đã có từ E11 và chỉ cần một mô hình BERT.
   - Không nên dùng XLM-R, DistilmBERT, vELECTRA dạng vector cố định, và ViDeBERTa (checkpoint lỗi).
4. **Hướng tiếp theo:**
   - Fine-tune PhoBERT-v2 và viBERT để xem khoảng cách với TF-IDF có thu hẹp không.
   - Xử lý riêng chuyên mục DS.
   - Kiểm định riêng mức tăng của cách lấy đầu + đuôi.

## Tài liệu dẫn (cần xác minh qua Crossref trước khi đưa vào survey)

- Devlin, J. và cs. (2019). BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding. NAACL.
- Sanh, V. và cs. (2019). DistilBERT, a distilled version of BERT. arXiv:1910.01108.
- Conneau, A. và cs. (2020). Unsupervised Cross-lingual Representation Learning at Scale. ACL.
- Nguyen, D. Q. và Nguyen, A. T. (2020). PhoBERT: Pre-trained language models for Vietnamese. Findings of EMNLP.
- Clark, K. và cs. (2020). ELECTRA: Pre-training Text Encoders as Discriminators Rather Than Generators. ICLR.
- He, P. và cs. (2023). DeBERTaV3. ICLR.
- Sun, C. và cs. (2019). How to Fine-Tune BERT for Text Classification? CCL.
- Caruana, R. và cs. (2004). Ensemble Selection from Libraries of Models. ICML.
- BamiBERT, arXiv:2607.02259 (khóa `bamibert2026` trong `livrables/survey/draft/refs.tsv`).
