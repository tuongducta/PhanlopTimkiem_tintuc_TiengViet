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

**Mục tiêu huấn luyện ảnh hưởng mạnh tới vector cố định.** Hai mô hình rất nhạy với C: với C=1, XLM-R chỉ đạt 0,609 và vELECTRA 0,740. Phải tăng C lên 100 mới gần các mô hình khác. Điều này cho thấy vector trung bình của hai mô hình dồn trong một vùng hẹp, cần trọng số lớn mới tách được các lớp. vELECTRA còn cho nDCG@10 thấp nhất (0,615). Discriminator của ELECTRA được huấn luyện để phân biệt token thật hay bị thay [@clark2020], không để biểu diễn cả văn bản. Đây là giả thuyết hợp lý, chưa kiểm chứng riêng.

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
