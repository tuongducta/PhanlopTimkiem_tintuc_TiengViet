# Các biến thể BERT cho phân loại chuyên mục tin tức tiếng Việt: Khảo sát và đối chiếu thực nghiệm trên VNTC-10

*Bài khảo sát — Môn Tri thức dữ liệu, Chương trình Sau đại học, Trường Đại học Công nghệ TP.HCM (HUTECH)*

---

## Tóm tắt

Từ khi BERT ra đời, nhiều mô hình ngôn ngữ tiền huấn luyện đã được phát hành cho tiếng Việt, hoặc có tiếng Việt trong dữ liệu huấn luyện. Các mô hình này khác nhau ở bốn điểm: dữ liệu (đa ngữ hay chỉ tiếng Việt), cách tách token (mảnh từ, âm tiết hay từ đã tách), mục tiêu huấn luyện (che từ, phát hiện token bị thay, chưng cất) và kiến trúc (BERT, RoBERTa, ELECTRA, DeBERTa). Bài khảo sát này hệ thống hóa các khác biệt đó, rồi đo trực tiếp ảnh hưởng của chúng lên bài toán phân loại chuyên mục tin tức tiếng Việt.

Tám mô hình được đặt cùng một giao thức: mBERT (BERT gốc), DistilmBERT, XLM-R, PhoBERT-v2, viBERT, vELECTRA, ViDeBERTa và BamiBERT. Dữ liệu là VNTC-10 (33.759 bài train, 50.373 bài test, 10 chuyên mục). Mỗi mô hình được dùng làm bộ trích vector cố định, với bộ phân loại hồi quy logistic có tham số chọn bằng kiểm định chéo. Kết quả cho thấy bốn điểm. (i) Ba mô hình học riêng cho tiếng Việt (PhoBERT-v2, BamiBERT, viBERT) hơn mBERT từ 0,016 đến 0,021 Macro-F1, có ý nghĩa thống kê. Mô hình đa ngữ, chưng cất và kiểu ELECTRA kém mBERT. (ii) Cách tách token quan trọng: PhoBERT chỉ đọc được 256 token vẫn đứng đầu nhờ mỗi token là một từ trọn vẹn. (iii) Không mô hình BERT đơn nào vượt TF-IDF (0,907). (iv) Ghép TF-IDF với BERT đạt Macro-F1 0,914, hơn biến thể tốt nhất 0,031 và hơn TF-IDF 0,008, vì lỗi của hai nhóm mô hình ít trùng nhau. Bài cũng ghi lại ba lỗi tái lập dễ gặp khi dùng các mô hình này với thư viện `transformers` bản mới.

**Từ khóa:** BERT, PhoBERT, mô hình ngôn ngữ tiền huấn luyện, phân loại văn bản, tiếng Việt, VNTC, kết hợp mô hình.

## 1. Giới thiệu

Phân loại chuyên mục tin tức là bài toán phân loại văn bản kinh điển [1]. Với tiếng Việt, bài toán đã có bộ dữ liệu chuẩn VNTC từ năm 2007 [2]. Trên bộ dữ liệu này, biểu diễn túi từ với trọng số TF-IDF và bộ phân loại tuyến tính [3] vẫn là một mốc rất mạnh.

Mô hình ngôn ngữ tiền huấn luyện dạng BERT [4] đã thay đổi cách tiếp cận phân loại văn bản. Mô hình được huấn luyện trước trên kho văn bản lớn, rồi dùng lại cho bài toán đích, hoặc như bộ trích đặc trưng, hoặc bằng cách tinh chỉnh (fine-tune) [5, 6]. Với tiếng Việt, đã có nhiều lựa chọn: mô hình đa ngữ như mBERT [4] và XLM-R [7], và mô hình đơn ngữ như PhoBERT [8], viBERT và vELECTRA [9], ViDeBERTa [10] và BamiBERT [11].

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

## 2. Nền tảng: BERT và các trục khác biệt

### 2.1 BERT

BERT là chồng các khối mã hóa Transformer hai chiều [4]. Bản base có 12 lớp, vector ẩn 768 chiều. Mô hình được huấn luyện trước bằng hai nhiệm vụ: đoán lại token bị che (masked language modeling, MLM) và đoán hai câu có liền nhau không. Đầu vào được tách thành mảnh từ (WordPiece), giới hạn 512 token, có token đặc biệt `[CLS]` ở đầu và `[SEP]` ở cuối.

Có hai cách dùng BERT cho phân loại:

- **Trích đặc trưng:** giữ nguyên trọng số, lấy vector của `[CLS]` hoặc trung bình vector các token (mean pooling) làm vector văn bản, rồi huấn luyện một bộ phân loại nhẹ ở trên. Reimers và Gurevych chỉ ra rằng vector lấy trực tiếp từ BERT chưa phải biểu diễn câu tốt, và mean pooling thường tốt hơn `[CLS]` [12].
- **Tinh chỉnh:** cập nhật toàn bộ trọng số cùng lớp phân loại. Cách này thường cho kết quả cao hơn nhưng tốn GPU nhiều hơn. Sun và cộng sự khảo sát các lựa chọn khi tinh chỉnh, trong đó có cách xử lý văn bản dài hơn 512 token [13].

### 2.2 Bốn trục khác biệt giữa các biến thể

Các biến thể sau BERT có thể xếp theo bốn trục. Bảng 2.1 tóm tắt.

**Bảng 2.1.** Các trục khác biệt giữa các biến thể BERT.

| Trục | Các lựa chọn | Ảnh hưởng dự kiến tới tiếng Việt |
|---|---|---|
| Dữ liệu huấn luyện trước | Đa ngữ (mBERT, XLM-R) hoặc chỉ tiếng Việt (PhoBERT, ViDeBERTa, BamiBERT) | Đa ngữ: từ vựng và dung lượng mô hình chia cho hàng trăm ngôn ngữ |
| Tách token | WordPiece, SentencePiece, BPE; trên âm tiết hoặc trên từ đã tách | Quyết định một bài báo dài bao nhiêu token, và phần nào bị cắt ở 512 |
| Mục tiêu huấn luyện | MLM (BERT, RoBERTa); phát hiện token bị thay (ELECTRA [14]); chưng cất (DistilBERT [15]) | Ảnh hưởng tới chất lượng vector khi không tinh chỉnh |
| Kiến trúc | BERT, RoBERTa, ELECTRA, DeBERTa-v3 [16]; số lớp, độ dài tối đa | Chi phí suy luận, độ dài đọc được |

### 2.3 Đặc thù tiếng Việt

Tiếng Việt viết theo âm tiết, cách nhau bằng dấu cách. Một từ có thể gồm nhiều âm tiết, ví dụ "đột ngột", "thị trường". Có hai hệ quả:

1. **Tách từ là bước tùy chọn nhưng có ảnh hưởng.** PhoBERT được huấn luyện trên văn bản đã tách từ, nên đầu vào cũng phải tách từ giống vậy, ví dụ bằng RDRSegmenter trong VnCoreNLP [17]. Các mô hình khác đọc thẳng văn bản thô.
2. **Từ vựng đa ngữ cắt vụn âm tiết.** Âm tiết có dấu thanh ít gặp trong kho đa ngữ nên bị tách thành nhiều mảnh. Bài báo dài thêm, và phần bị cắt ở 512 token nhiều hơn (Mục 3.2).

## 3. Tám biến thể được khảo sát

### 3.1 Tổng quan

Bảng 3.1 liệt kê tám mô hình. Cột "Tham số" được đếm trực tiếp trên mô hình đã nạp. Các cột "Tách token", "Đầu vào" và "max_len" đã được kiểm tra khi chạy.

**Bảng 3.1.** Tám biến thể BERT được so sánh.

| Mã | Mô hình | Kiến trúc | Dữ liệu | Tách token | Đầu vào | max_len | Tham số |
|---|---|---|---|---|---|---|---|
| M0 | mBERT [4] | BERT | 104 ngôn ngữ | WordPiece | văn bản gốc | 512 | 177,9 triệu |
| M1 | DistilmBERT [15] | BERT 6 lớp, chưng cất từ mBERT | đa ngữ | WordPiece của mBERT | văn bản gốc | 512 | 134,7 triệu |
| M2 | XLM-R base [7] | RoBERTa | 100 ngôn ngữ | SentencePiece | văn bản gốc | 512 | 278,0 triệu |
| M3 | PhoBERT-base-v2 [8] | RoBERTa | tiếng Việt | BPE trên từ đã tách | đã tách từ | 256 | 135,0 triệu |
| M4 | viBERT [9] | BERT, khởi tạo từ mBERT | tiếng Việt | WordPiece của mBERT | văn bản gốc | 512 | 115,4 triệu |
| M5 | vELECTRA [9] | ELECTRA [14] | tiếng Việt | WordPiece | văn bản gốc | 512 | 110,1 triệu |
| M6 | ViDeBERTa-base [10] | DeBERTa-v3 [16] | tiếng Việt | SentencePiece | văn bản gốc | 512 | 183,8 triệu |
| M7 | BamiBERT [11] | RoBERTa | tiếng Việt | BPE byte-level | văn bản gốc | 512¹ | — |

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

## 4. Giao thức thực nghiệm

### 4.1 Dữ liệu

VNTC-10 [2] gồm bài báo điện tử thuộc 10 chuyên mục: Chính trị xã hội (XH), Đời sống (DS), Khoa học (KH), Kinh doanh (KD), Pháp luật (PL), Sức khỏe (SK), Thế giới (TG), Thể thao (TT), Văn hóa (VH), Vi tính (VT). Tập train có 33.759 bài, tập test có 50.373 bài, giữ nguyên cách chia gốc. Train và test lấy từ các nguồn và thời điểm khác nhau, nên lệch phân phối: điểm kiểm định chéo trên train luôn cao hơn điểm trên test.

Mọi mô hình đọc **văn bản gốc**, giữ chữ hoa và dấu câu. Riêng PhoBERT đọc văn bản gốc đã tách từ bằng pyvi.

### 4.2 Biểu diễn và phân loại

- **Vector văn bản:** lấy trung bình vector token ở lớp cuối, bỏ qua token đệm (mean pooling [12]), rồi chuẩn hóa L2. Không tinh chỉnh.
- **Bộ phân loại:** hồi quy logistic (LR). Tham số C chọn trong {0,1; 1; 10; 100} bằng kiểm định chéo 3 phần trên train, với Macro-F1 làm tiêu chí. Tập test chỉ dùng để chấm.
- **Tìm kiếm:** nDCG@10 trên 1.000 truy vấn (100 bài test mỗi chuyên mục làm truy vấn, tìm trong tập train, bài cùng chuyên mục là liên quan).
- **Kiểm định:** bootstrap ghép cặp 1.000 lần trên tập test cho hiệu Macro-F1, báo khoảng tin cậy 95% (CI 95%).
- **Phần cứng:** Apple M3 Pro, GPU qua Metal (MPS), số thực 32 bit, batch 16.

### 4.3 Vì sao dùng vector cố định

Dùng vector cố định là phép so công bằng nhất giữa nhiều mô hình với chi phí chấp nhận được: mỗi mô hình base mất khoảng 2.000 giây để trích vector cho 84.132 bài. Tinh chỉnh BamiBERT trên cùng máy mất 9.515 giây cho hai epoch và đạt 0,886 Macro-F1, chỉ hơn vector cố định của chính mô hình này 0,007 (0,879, Bảng 5.1). Cách này cũng cho phép dùng lại cùng vector cho cả phân loại và tìm kiếm.

Đổi lại, kết quả phản ánh chất lượng vector **khi không tinh chỉnh**. Những mô hình được thiết kế chủ yếu để tinh chỉnh, như ELECTRA và DeBERTa, có thể bị thiệt (Mục 7.4).

## 5. Kết quả: các biến thể so với BERT gốc

### 5.1 Kết quả tổng thể

Bảng 5.1 xếp các mô hình theo Macro-F1 trên test. Cột "So với mBERT" là hiệu Macro-F1 kèm CI 95%.

**Bảng 5.1.** Kết quả phân loại và tìm kiếm trên VNTC-10.

| Hạng | Mô hình | C | Accuracy | Macro-F1 | So với mBERT [CI 95%] | nDCG@10 |
|---|---|---|---|---|---|---|
| 1 | PhoBERT-base-v2 | 10 | 0,908 | **0,882** | **+0,021** [+0,018; +0,025] | 0,820 |
| 2 | BamiBERT | 100 | 0,906 | 0,879 | +0,018 [+0,015; +0,022] | 0,820 |
| 3 | viBERT | 10 | 0,902 | 0,876 | +0,016 [+0,012; +0,019] | 0,819 |
| 4 | **mBERT (gốc)** | 100 | 0,888 | 0,861 | — | 0,795 |
| 5 | vELECTRA | 100 | 0,874 | 0,846 | −0,015 [−0,018; −0,011] | 0,615 |
| 6 | DistilmBERT | 100 | 0,870 | 0,843 | −0,018 [−0,022; −0,015] | 0,744 |
| 7 | XLM-R base | 100 | 0,868 | 0,841 | −0,020 [−0,023; −0,016] | 0,807 |
| — | ViDeBERTa-base | — | — | không dùng được | — | — |
| *mốc* | *TF-IDF + LR* | *10* | *0,925* | *0,907* | | *0,740* |

ViDeBERTa không cho kết quả dùng được trong môi trường của bài này. Mục 7.3 giải thích nguyên nhân.

**Trả lời CH1.** Mọi khác biệt so với mBERT đều có ý nghĩa thống kê: không CI nào chứa 0. Ba mô hình hơn mBERT đều học riêng cho tiếng Việt. Ba mô hình kém mBERT gồm một mô hình đa ngữ (XLM-R), một mô hình chưng cất (DistilmBERT) và một mô hình kiểu ELECTRA (vELECTRA).

### 5.2 Đọc kết quả theo bốn trục

**Dữ liệu tiếng Việt giúp, nhưng chưa đủ.** PhoBERT, BamiBERT và viBERT hơn mBERT 0,016–0,021. vELECTRA cũng học trên tiếng Việt nhưng kém mBERT 0,015. So viBERT với mBERT là phép so sạch nhất, vì hai mô hình có cùng kiến trúc và cùng tokenizer, chỉ khác dữ liệu huấn luyện tiếp: viBERT hơn 0,016.

**Tách token theo từ bù được giới hạn độ dài.** PhoBERT bị cắt ở 69,2% số bài, nhiều hơn hẳn các mô hình khác (43–48%), nhưng vẫn đứng đầu. Mỗi token của PhoBERT là một từ trọn vẹn (Bảng 3.2), nên 256 token phủ được phần đầu bài tương đương các mô hình khác.

**Mục tiêu huấn luyện ảnh hưởng mạnh tới vector cố định.** Hai mô hình rất nhạy với C: với C=1, XLM-R chỉ đạt 0,609 và vELECTRA 0,740. Phải tăng C lên 100 mới gần các mô hình khác. Điều này cho thấy vector trung bình của hai mô hình dồn trong một vùng hẹp, cần trọng số lớn mới tách được các lớp. vELECTRA còn cho nDCG@10 thấp nhất (0,615). Discriminator của ELECTRA được huấn luyện để phân biệt token thật hay bị thay [14], không để biểu diễn cả văn bản. Đây là giả thuyết hợp lý, chưa kiểm chứng riêng.

**Chưng cất mất khoảng 0,018 Macro-F1 và 0,051 nDCG@10.** Đổi lại, DistilmBERT trích vector nhanh gấp đôi (1.078 giây so với 2.079 giây của mBERT).

**Đa ngữ quy mô lớn không thay được đơn ngữ.** XLM-R lớn nhất (278 triệu tham số) nhưng phân loại kém nhất. Tuy vậy, XLM-R tìm kiếm khá tốt (nDCG@10 0,807, hơn mBERT). Như vậy thứ hạng về phân loại và về tìm kiếm không trùng nhau.

### 5.3 Kết quả theo chuyên mục

**Bảng 5.2.** F1 theo chuyên mục (số bài test trong ngoặc).

| Chuyên mục | mBERT | viBERT | BamiBERT | PhoBERT | TF-IDF |
|---|---|---|---|---|---|
| DS (2.036) | 0,601 | 0,638 | 0,621 | 0,638 | **0,738** |
| KH (2.096) | 0,765 | 0,785 | 0,794 | 0,798 | **0,838** |
| XH (7.567) | 0,828 | 0,857 | 0,859 | 0,866 | **0,889** |
| KD (5.276) | 0,876 | 0,887 | 0,900 | 0,895 | **0,919** |
| PL (3.788) | 0,879 | 0,904 | 0,905 | 0,909 | **0,914** |
| SK (5.417) | 0,909 | 0,919 | 0,927 | 0,928 | **0,942** |
| VT (4.560) | 0,926 | 0,931 | 0,937 | 0,935 | **0,951** |
| TG (6.716) | 0,927 | 0,934 | 0,936 | 0,940 | **0,948** |
| VH (6.250) | 0,920 | 0,927 | 0,930 | 0,930 | **0,944** |
| TT (6.667) | 0,975 | 0,979 | 0,980 | 0,980 | **0,982** |

- **Thứ tự khó dễ giống nhau ở mọi mô hình:** DS và KH khó nhất, TT dễ nhất. DS là chuyên mục "tạp", nội dung chồng lấn với SK, VH và XH.
- **Mô hình tiếng Việt hơn mBERT nhiều nhất ở chuyên mục khó:** so PhoBERT với mBERT, XH tăng 0,038, DS 0,037, KH 0,033, trong khi TT chỉ tăng 0,005.
- **TF-IDF hơn mọi BERT ở cả 10 chuyên mục.** Khoảng cách lớn nhất ở DS, khoảng 0,1.

### 5.4 Vì sao BERT dạng vector cố định chưa vượt TF-IDF

Biến thể tốt nhất còn kém TF-IDF 0,025 Macro-F1. Có hai lý do:

1. **Chuyên mục tin tức được quyết định nhiều bởi từ khóa** (tên đội bóng, thuật ngữ y khoa, tên cơ quan). TF-IDF giữ tần suất của mọi từ trên toàn bài. BERT nén cả bài vào một vector 768 chiều qua phép lấy trung bình.
2. **BERT chỉ đọc phần đầu bài.** Gần một nửa số bài bị cắt ở 512 token; với PhoBERT là hơn hai phần ba.

Ngược lại, BERT hơn TF-IDF rõ rệt ở tìm kiếm: nDCG@10 0,820 so với 0,740. Vector ngữ cảnh đo độ gần nghĩa tốt hơn vector túi từ.

## 6. Cải tiến: vượt mọi biến thể

Mục này trả lời CH3. Ba cách được thử, không cách nào huấn luyện thêm mô hình lớn. Mọi lựa chọn (biến thể nào, trọng số, số bước) đều dựa trên kiểm định chéo hoặc xác suất ngoài fold (OOF) trên train. Tập test chỉ dùng để chấm.

### 6.1 Ba cách

- **C1. Lấy đầu và đuôi bài.** Với bài dài hơn giới hạn, giữ 128 token đầu và 382 token cuối thay vì chỉ lấy phần đầu (với PhoBERT là 64 và 190). Cách này theo gợi ý của Sun và cộng sự [13]. Áp dụng cho hai biến thể có điểm CV cao nhất là PhoBERT và viBERT.
- **C2. TF-IDF + một biến thể.** Lấy trung bình hình học xác suất của hai mô hình LR, trọng số w của TF-IDF chọn trong {0; 0,05; …; 1} theo Macro-F1 trên xác suất OOF. Biến thể để ghép cũng được chọn theo OOF.
- **C3. Ghép nhiều mô hình.** Dùng chọn tổ hợp tham lam [18]: bắt đầu từ rỗng, mỗi bước thêm (cho phép lặp) mô hình làm Macro-F1 OOF tăng nhiều nhất, tối đa 15 bước. Số lần một mô hình được chọn là trọng số của nó.

### 6.2 Kết quả

**Bảng 6.1.** Kết quả các cách cải tiến.

| Cách | Cấu hình được chọn | Macro-F1 OOF/CV | Macro-F1 test |
|---|---|---|---|
| C1 | PhoBERT đầu+đuôi | 0,914 | 0,884 (từ 0,882) |
| C1 | viBERT đầu+đuôi | 0,906 | 0,878 (từ 0,876) |
| C2 | TF-IDF + BamiBERT, w = 0,65 | 0,929 | 0,914 |
| C3 | TF-IDF ×6, PhoBERT đầu+đuôi ×4, BamiBERT ×2, PhoBERT ×1, viBERT đầu+đuôi ×1, vELECTRA ×1 | 0,932 | **0,914** |

C2 với từng biến thể trên test: mBERT 0,913; DistilmBERT 0,912; XLM-R 0,911; PhoBERT 0,912; viBERT 0,914; vELECTRA 0,913; BamiBERT 0,914.

**Bảng 6.2.** So sánh cấu hình C3 (bootstrap 1.000 lần).

| So với | Hiệu Macro-F1 | CI 95% |
|---|---|---|
| Biến thể đơn tốt nhất (PhoBERT đầu+đuôi) | **+0,031** | [+0,028; +0,033] |
| mBERT (BERT gốc) | +0,053 | [+0,049; +0,056] |
| TF-IDF | +0,008 | [+0,006; +0,010] |

C3 đạt Accuracy 0,933, Precision macro 0,924, Recall macro 0,908.

### 6.3 Vì sao ghép với TF-IDF hiệu quả

Bảng 6.3 đo mức trùng lỗi giữa các cặp mô hình. Jaccard lỗi là số bài cả hai cùng sai chia cho số bài có ít nhất một mô hình sai. Cột "trần" là Accuracy nếu luôn chọn được mô hình đúng trong hai mô hình.

**Bảng 6.3.** Mức trùng lỗi giữa các cặp mô hình.

| Cặp | Jaccard lỗi | Accuracy trần |
|---|---|---|
| BERT với BERT (giữa PhoBERT, BamiBERT, viBERT, mBERT) | 0,446–0,529 | 0,934–0,937 |
| BERT với TF-IDF | **0,331–0,372** | **0,953–0,956** |

- Hai mô hình BERT sai trùng nhau khoảng một nửa số bài, nên ghép với nhau lợi ít.
- BERT và TF-IDF chỉ sai trùng khoảng một phần ba. Hai nguồn bổ sung cho nhau: TF-IDF giữ tần suất từ trên toàn bài, BERT giữ ngữ cảnh ở phần đầu bài.
- Cả bảy BERT cùng sai 1.515 bài (3,0% tập test). Tính thêm TF-IDF thì còn 1.082 bài (2,1%) mà mọi mô hình đều sai. Phần này nhiều khả năng do nhãn nhiễu hoặc bài thuộc nhiều chuyên mục.

### 6.4 Nhận xét

1. **Có vượt được mọi biến thể** (+0,031, có ý nghĩa thống kê). Nhưng phần lớn mức tăng đến từ TF-IDF: ghép TF-IDF với chính mBERT đã đạt 0,913, cao hơn mọi BERT đơn.
2. **Chọn biến thể nào để ghép không quan trọng lắm:** bảy cấu hình C2 chỉ chênh nhau 0,004 (0,911–0,914).
3. **Ghép nhiều mô hình không đáng chi phí:** C3 cao hơn C2 trên OOF (0,932 so với 0,929) nhưng trên test gần như bằng (0,9144 so với 0,9141), trong khi phải chạy bốn mô hình BERT thay vì một.
4. **Lấy đầu và đuôi tăng ít** (khoảng 0,002, chưa kiểm định riêng) nhưng gần như không tốn thêm chi phí, nên dùng khi gần một nửa số bài dài hơn giới hạn.
5. **Ghép không giúp ở chuyên mục DS:** F1 của C3 ở DS là 0,733, không hơn TF-IDF (0,738). Đây là chuyên mục duy nhất như vậy.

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
| Trans2Vec [19] | Biểu diễn dựa trên tập phổ biến | 0,823 |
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

Vì lỗi thứ ba chưa sửa được trong khuôn khổ bài này, ViDeBERTa được loại khỏi bảng so sánh. Kết quả này **không** phản ánh chất lượng của ViDeBERTa như công bố trong bài gốc [10].

### 7.4 Hạn chế

- **Một tập dữ liệu, một lần chia, một seed.** Train và test của VNTC lệch phân phối: điểm CV/OOF (0,91–0,93) luôn cao hơn điểm test (0,88–0,91).
- **Chỉ dùng vector cố định.** Khi tinh chỉnh, thứ hạng có thể khác, nhất là với ELECTRA và DeBERTa vốn được thiết kế để tinh chỉnh.
- **Mức tăng của cách lấy đầu và đuôi chưa được kiểm định riêng.** Trọng số ghép chọn trên OOF có thể lạc quan nhẹ.
- **Thời gian trích vector của PhoBERT không đo được** vì máy ngủ giữa lúc chạy. Lần chạy thử cho tốc độ khoảng 65 bài/giây.
- **Giấy phép.** PhoBERT-v2 dùng AGPL-3.0. viBERT, vELECTRA và ViDeBERTa không ghi giấy phép trên Hugging Face. Kết quả chỉ dùng cho mục đích nghiên cứu.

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

## Tài liệu tham khảo

[1] F. Sebastiani, "Machine learning in automated text categorization," *ACM Computing Surveys*, vol. 34, no. 1, pp. 1–47, 2002.

[2] V. C. D. Hoang, D. Dinh, N. L. Nguyen, and H. Q. Ngo, "A comparative study on Vietnamese text classification methods," in *Proc. IEEE Int. Conf. Research, Innovation and Vision for the Future (RIVF)*, 2007, pp. 267–273.

[3] T. Joachims, "Text categorization with support vector machines: Learning with many relevant features," in *Proc. 10th European Conf. Machine Learning (ECML)*, LNCS vol. 1398, 1998, pp. 137–142.

[4] J. Devlin, M.-W. Chang, K. Lee, and K. Toutanova, "BERT: Pre-training of deep bidirectional transformers for language understanding," in *Proc. NAACL-HLT*, 2019, pp. 4171–4186.

[5] S. Minaee, N. Kalchbrenner, E. Cambria, N. Nikzad, M. Chenaghlu, and J. Gao, "Deep learning–based text classification: A comprehensive review," *ACM Computing Surveys*, vol. 54, no. 3, Art. no. 62, pp. 1–40, 2021, doi: 10.1145/3439726.

[6] Q. Li, H. Peng, J. Li, C. Xia, R. Yang, L. Sun, P. S. Yu, and L. He, "A survey on text classification: From traditional to deep learning," *ACM Trans. Intelligent Systems and Technology*, vol. 13, no. 2, Art. no. 31, pp. 1–41, 2022, doi: 10.1145/3495162.

[7] A. Conneau *et al.*, "Unsupervised cross-lingual representation learning at scale," in *Proc. 58th Annu. Meeting of the Association for Computational Linguistics (ACL)*, 2020, pp. 8440–8451, doi: 10.18653/v1/2020.acl-main.747.

[8] D. Q. Nguyen and A. T. Nguyen, "PhoBERT: Pre-trained language models for Vietnamese," in *Findings of the Association for Computational Linguistics: EMNLP 2020*, 2020, pp. 1037–1042.

[9] V. T. Bui, O. T. Tran, and P. Le-Hong, "Improving sequence tagging for Vietnamese text using Transformer-based neural models," in *Proc. 34th Pacific Asia Conf. Language, Information and Computation (PACLIC)*, Hanoi, Vietnam, 2020, pp. 13–20.

[10] C. D. Tran, N. H. Pham, A. T. Nguyen, T. S. Hy, and T. Vu, "ViDeBERTa: A powerful pre-trained language model for Vietnamese," in *Findings of the Association for Computational Linguistics: EACL 2023*, 2023, pp. 1071–1078, doi: 10.18653/v1/2023.findings-eacl.79.

[11] D. Q. Nguyen, T. Pham, C. Tran, and L. T. Nguyen, "BamiBERT: A new BERT-based language model for Vietnamese," arXiv:2607.02259, 2026.

[12] N. Reimers and I. Gurevych, "Sentence-BERT: Sentence embeddings using Siamese BERT-networks," in *Proc. EMNLP-IJCNLP*, 2019, pp. 3982–3992, doi: 10.18653/v1/D19-1410.

[13] C. Sun, X. Qiu, Y. Xu, and X. Huang, "How to fine-tune BERT for text classification?," in *Chinese Computational Linguistics (CCL 2019)*, Lecture Notes in Computer Science, Springer, 2019, pp. 194–206, doi: 10.1007/978-3-030-32381-3_16.

[14] K. Clark, M.-T. Luong, Q. V. Le, and C. D. Manning, "ELECTRA: Pre-training text encoders as discriminators rather than generators," in *Proc. Int. Conf. Learning Representations (ICLR)*, 2020, arXiv:2003.10555.

[15] V. Sanh, L. Debut, J. Chaumond, and T. Wolf, "DistilBERT, a distilled version of BERT: Smaller, faster, cheaper and lighter," arXiv:1910.01108, 2019.

[16] P. He, J. Gao, and W. Chen, "DeBERTaV3: Improving DeBERTa using ELECTRA-style pre-training with gradient-disentangled embedding sharing," arXiv:2111.09543, 2021.

[17] T. Vu, D. Q. Nguyen, D. Q. Nguyen, M. Dras, and M. Johnson, "VnCoreNLP: A Vietnamese natural language processing toolkit," in *Proc. NAACL-HLT 2018: Demonstrations*, 2018, pp. 56–60.

[18] R. Caruana, A. Niculescu-Mizil, G. Crew, and A. Ksikes, "Ensemble selection from libraries of models," in *Proc. 21st Int. Conf. Machine Learning (ICML)*, 2004, p. 18, doi: 10.1145/1015330.1015432.

[19] D. Nguyen, T. D. Nguyen, W. Luo, and S. Venkatesh, "Trans2Vec: Learning transaction embedding via items and frequent itemsets," in *Advances in Knowledge Discovery and Data Mining (PAKDD 2018)*, LNAI vol. 10939, Springer, 2018, pp. 361–372, doi: 10.1007/978-3-319-93040-4_29.
