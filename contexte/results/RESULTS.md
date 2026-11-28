# GĐ6 — Kết quả thực nghiệm Trans2Vec trên tin tức tiếng Việt (VNTC-10)

*07/10/2026 · Toàn bộ số liệu sinh từ `src/experiments/results/` (bảng đầy đủ: `results/tables.md`)*

## 1. Thiết lập

| Hạng mục | Cấu hình |
|---|---|
| **Dữ liệu** | VNTC-10 (MIT, github.com/duyvuleo/VNTC): **33.759 train / 50.373 test**, 10 chủ đề, cách chia gốc của Hoang et al. 2007. Bài dài trung bình **488 âm tiết** (trung vị 351) |
| **Tiền xử lý (M1)** | Unicode NFC, chữ thường, bỏ số và dấu câu. Hai góc nhìn: **từ** (pyvi) và **âm tiết** (không tách từ). Từ dừng xác định theo dữ liệu: token xuất hiện trong > 30% bài train (78 từ / 149 âm tiết); bỏ token có tần suất văn bản < 3 |
| **Lọc item (M2)** | Mỗi bài giữ **k = 50** item có tf·idf cao nhất (IDF tính trên train); thực nghiệm phụ với k = 20, 100 |
| **Khai phá FI (M3)** | Itemset độ dài ≤ 3. Đếm cặp bằng XᵀX thưa, bộ ba bằng cắt tỉa kiểu Apriori. δ chọn bằng **elbow** trên tập train, cho ra **δ = 0,535%** (181 bài) |
| **Trans2Vec (M4)** | gensim 4.4 Doc2Vec PV-DBOW (dm = 0, dbow_words = 0), d = 128, negative = 5, sample = 0, 20 epoch, min_count = 1. Bốn biến thể: TRANS-IT, TRANS-FI, IND (trung bình 2 vector), JOI (item ∪ FI). Vector test sinh bằng `infer_vector` (20 epoch) |
| **Phân loại (M6)** | SVM tuyến tính C = 1 (như [13]) và hồi quy logistic C = 1; trên vector chuẩn hóa L2. E5: C chọn bằng 3-fold CV trên train. Độ đo chính: **Macro-F1** |
| **Tìm kiếm (M7)** | 1.000 truy vấn (100 bài test mỗi chủ đề), kho = 33.759 bài train, cosine. Liên quan = cùng chủ đề (nhãn thay thế). P@10, MAP@100, nDCG@10 |
| **Chống rò rỉ** | Từ vựng, IDF, từ dừng, δ, FI, embedding đều chỉ fit trên train |
| **Môi trường** | `.venv-exp` (Python 3.11, gensim 4.4.0, pyvi, scikit-learn 1.9, numpy 2.2.6, scipy 1.15.3), MacBook 11 lõi CPU, không GPU |

## 2. Kết quả chính

### 2.1 Phân loại chuyên mục

**Bảng 1.** Macro-F1 trên 50.373 bài test (từ, k = 50, d = 128)

| Phương pháp | SVM C = 1 | LR C = 1 | Ghi chú |
|---|---|---|---|
| TF-IDF toàn văn (43.777 chiều) | **0,903** | **0,907** | Baseline mạnh nhất |
| MLP-128 có giám sát [7] | 0,902 | — | Học từ nhãn |
| TF-IDF trên 50 item mỗi bài | 0,889 | — | Lọc top-k chỉ mất 1,4 điểm |
| BOW toàn văn | 0,874 | — | |
| LDA-100 | 0,827 | — | |
| FI-BIN / FI-SUP (3.586 chiều) | 0,824 / 0,788 | — | |
| TF-IDF + χ² (128 chiều) | 0,754 | — | |
| **TRANS-IT** *(train suy luận lại)* | **0,841** | **0,847** | ≡ Doc2Vec PV-DBOW |
| **TRANS-FI** *(train suy luận lại)* | 0,820 | 0,826 | |
| **Trans2Vec-JOI** *(train suy luận lại)* | **0,842** | **0,849** | LR + C tinh chỉnh: 0,852 |
| Trans2Vec-JOI *(train = model.dv)* | 0,766 ± 0,001 | 0,814 | 3 seed; xem Mục 3.1 |
| TRANS-IT / FI / IND *(model.dv)* | 0,771 / 0,757 / 0,767 | — | 3 seed, độ lệch chuẩn ≤ 0,006 |

![Macro-F1](results/fig_macro_f1.png)

### 2.2 Tìm kiếm ngữ nghĩa

**Bảng 2.** Truy vấn là bài báo (1.000 truy vấn)

| Biểu diễn | P@10 | MAP@100 | nDCG@10 |
|---|---|---|---|
| TF-IDF toàn văn | 0,731 | 0,565 | 0,740 |
| LDA-100 | 0,760 | 0,603 | 0,765 |
| TRANS-FI | 0,782 | 0,651 | 0,788 |
| TRANS-IT | 0,795 | 0,671 | 0,800 |
| **Trans2Vec-JOI** | **0,805** | **0,686** | **0,809** |
| *MLP-128 có giám sát* | *0,889* | *0,856* | *0,891* |

*MLP-128 được học từ chính nhãn chủ đề, mà nhãn chủ đề lại là tiêu chí "liên quan", nên con số của nó không so sánh công bằng được (in nghiêng). Bản Trans2Vec "train suy luận lại" (E6) cho kết quả gần như nhau: JOI 0,812, IT 0,803.*

**Bảng 3.** Truy vấn từ khóa ngắn (A6: 3 từ có tf·idf cao nhất của bài truy vấn)

| Nhóm truy vấn | Số truy vấn | TF-IDF nDCG@10 | JOI nDCG@10 |
|---|---|---|---|
| Tất cả | 1.000 | 0,634 | **0,692** |
| Có chứa FI | 56 | 0,805 | **0,852** |
| Không chứa FI | 944 | 0,624 | **0,686** |

### 2.3 Thực nghiệm loại trừ

**Bảng 4.** Vai trò của FI: JOI − TRANS-IT (Macro-F1)

| Cấu hình | FI / bài | train = `model.dv` (SVM C = 1) | **train suy luận lại (LR C = 1)** |
|---|---|---|---|
| Từ, k = 20 | 5,7 | −0,5 | — |
| Từ, k = 50 | 38 | −0,5 (3 seed) | **+0,1** |
| Từ, k = 100 | 282 | +3,7 | **−0,3** |
| Âm tiết, k = 50 | 96 | +4,2 (FI − IT: +4,1) | **+0,9** |

| Ablation | Kết quả |
|---|---|
| **A1** âm tiết so với từ | TF-IDF: 0,891 so với 0,903. TRANS-IT: 0,816 so với 0,847. JOI: 0,824 so với 0,849 (LR, suy luận lại). Không tách từ làm mất khoảng 1–3 điểm |
| **A2** k | k = 100: 30.866 FI (gấp 9 lần k = 50), khai phá 14 s, JOI huấn luyện 56 s + suy luận 220 s (k = 50: 16 s + 42 s), mà không cải thiện khi đánh giá nhất quán |
| **A3** chỉ FI đóng | 0,770 so với JOI 0,766 (model.dv). *Đính chính 22/10:* ở cấu hình này mọi FI đều đóng, nên hai tập FI giống hệt nhau; chênh lệch là dao động ngẫu nhiên (Mục 7.1) |
| **A4** d ∈ {64, 128, 256} | 0,775 / 0,767 / 0,764 (model.dv). Không tăng theo d, khớp với quan sát của [13] |
| **A5** JOI ghép thẳng với TF-IDF | 0,867 < TF-IDF 0,903. Hai khối lệch thang đo; cần chuẩn hóa hoặc gán trọng số |

### 2.4 Diễn giải: FI đặc trưng cho từng chuyên mục (M6)

FI có tích vô hướng lớn nhất với tâm vector bài báo của từng chuyên mục (JOI, từ, k = 50):

| Chuyên mục | FI tiêu biểu |
|---|---|
| Kinh doanh | {doanh_nghiệp, thị_trường}, {thương_mại, thị_trường}, {tỷ, usd} |
| Thế giới | {iraq, mỹ}, {baghdad, iraq}, {bush, tổng_thống}, {bầu_cử, tổng_thống} |
| Thể thao | {cúp, đội}, {thi_đấu, vô_địch}, {chung_kết, đội}, {bóng_đá, trận} |
| Pháp luật | {công_an, tội}, {bắt, án}, {tỉnh, điều_tra} |
| Sức khỏe | {bệnh, chữa}, {chữa, thuốc}, {bệnh, triệu_chứng} |
| Vi tính | {máy_tính, phần_mềm}, {dịch_vụ, internet}, **{e, mail}** |

{e, mail}: pyvi tách sai "email" thành hai token, và FI tự ghép lại. Đây là minh họa cụ thể cho giả thuyết "FI bù lỗi tách từ". Tuy vậy, chỉ **713/5.299 (13,5%)** cặp âm tiết phổ biến trùng một từ của pyvi. Phần lớn FI âm tiết là các âm tiết thuộc những từ khác nhau nhưng hay đi cùng nhau, không phải từ ghép.

### 2.5 E7 — Tái hiện Trans2Vec trên Snippets bằng dữ liệu và mã nguồn chính thức
`src/experiments/replicate_snippets.py`, dữ liệu lấy từ `sources/repos/Trans2Vec/datasets/snippets/` (FI tại δ = 0,2%, 2.667 FI). Cấu hình theo `codes/trans2vec_joi_classify.py`: PV-DBOW d = 128, **50 epoch**, min_count = 0, `LinearSVC()` C = 1, không chuẩn hóa. Chia cố định 10.060 / 2.280 như Bảng 1 của [13]. 3 seed.

**Bảng 5.** Accuracy (%) trên Snippets

| Phương pháp | Bài báo [13] | Transductive (như mã gốc) | Inductive (như E6) |
|---|---|---|---|
| TRANS-IT | 75,23 | **75,29 ± 0,66** | 73,44 ± 0,60 |
| TRANS-FI | 77,88 | 75,23 ± 0,47 | 74,84 ± 0,64 |
| Trans2Vec-JOI | 79,05 | 75,99 ± 0,43 | 76,51 ± 0,14 |
| **JOI − IT** | **+3,82** | **+0,70** | +3,07 |

**Ý nghĩa:**
- Cách cài đặt của đề tài là **chính xác**: TRANS-IT tái hiện đúng con số của bài báo.
- **Phần đóng góp của FI không tái hiện được**, ngay trên dữ liệu và FI do chính tác giả cung cấp: JOI chỉ hơn IT 0,7 điểm so với 3,8 trong bài báo. Điều này nhất quán với kết quả trên VNTC (−0,3 đến +0,9). Nguyên nhân có thể nằm ở khác biệt phiên bản (bài báo dùng gensim 3.4), ở siêu tham số không công bố, hoặc ở độ dao động giữa các lần chạy, vì bài báo không báo độ lệch chuẩn.
- **Mã nguồn chính thức khác bài báo ở 4 điểm:**
  1. học transductive (Doc2Vec học trên cả tài liệu test, không dùng nhãn);
  2. 50 epoch, không được nêu trong bài;
  3. có tùy chọn tinh chỉnh C, trong khi bài ghi C = 1 cố định;
  4. lỗi `if/else` khiến Snippets thực tế dùng 80% (9.872 bài) làm train thay cho 10.060.
- Cảnh báo `our_dot_float` cũng xuất hiện ở đây, mỗi mô hình một lần; kết quả vẫn khớp (Mục 3.3).

## 3. Phát hiện về phương pháp đánh giá (quan trọng)

### 3.1 Lệch phân phối giữa vector train và test
Theo cách làm phổ biến (và có vẻ cũng là cách của [13]), vector train lấy từ `model.dv` (học cùng mô hình), còn vector test sinh bằng `infer_vector`. Trên VNTC, cách này:
- làm Trans2Vec **thấp hơn 7–8 điểm Macro-F1** so với khi suy luận lại vector train bằng cùng quy trình như test (JOI: 0,766 → 0,842 với SVM C = 1);
- khiến CV trên train chọn C quá lớn (10–100) mà điểm test lại *giảm* (E5);
- **tạo ra những "cải thiện nhờ FI" giả** (+3,7 với k = 100; +4,1 ở âm tiết). Chúng gần như biến mất khi đánh giá nhất quán (Bảng 4).

**Khuyến nghị:** khi dùng PV-DBOW / Trans2Vec, vector train và test phải được sinh bằng cùng một quy trình. Đây là bổ sung cụ thể cho Mục 7.3 (giao thức chuẩn) của survey.

### 3.2 Hai lỗi cấu hình tái hiện kiểu lỗi đã nghi ở bài [8]
- **Huấn luyện thiếu:** với 5 epoch trên mẫu 3.000 bài, chuẩn vector trung bình chỉ 0,063 (gần giá trị khởi tạo) và accuracy ≈ 0,16 (ngẫu nhiên 0,10). Với 20 epoch: chuẩn 1,86, accuracy 0,68. Đây chính là cơ chế "vector chưa được huấn luyện" mà survey dùng để giải thích kết quả ≈ 50% của [8].
- **Cách tính elbow:** chuẩn hóa trên thang log-log chọn δ = 2,16%, cho ra 255 FI, chỉ 20 cặp, và 82% bài test không có FI dài ≥ 2, tức Trans2Vec suy biến thành TRANS-IT. Chuẩn hóa tuyến tính (đúng cách đọc Fig. 4 của [13]) chọn δ = 0,535%, cho ra 3.586 FI. Ngoài ra, cả 4 cấu hình đều chọn cùng δ, nên elbow trên lưới hình học kém nhạy.

### 3.3 Sự cố môi trường
gensim không build được trên Python 3.14. Bản đầu trên Python 3.11 (numpy 2.4 / scipy 1.17) báo `Exception ignored in our_dot_float`.

**Đính chính (08/10):** sau khi hạ xuống numpy 2.2.6 / scipy 1.15.3, cảnh báo này **vẫn còn**: 193 lần (E1–E4), 70 lần (E5), 128 lần (E6). Bản trước đã ghi nhầm là "hết lỗi" do chỉ kiểm tra trên bản chạy thử. Kiểm tra lại cho thấy cảnh báo **vô hại**:
- nó xuất hiện đúng một lần mỗi khi khởi tạo một mô hình (3 mô hình → 3 cảnh báo, như nhau với 1 hay 8 luồng), tức phát sinh ở bước khởi tạo, không phải trong tính toán;
- vector đầu ra không có NaN, chuẩn hợp lý;
- toy test (hai cụm tách bạch) đạt accuracy 1,0;
- tái hiện TRANS-IT trên Snippets khớp bài gốc tới 0,06 điểm (Mục 2.5).

## 4. Trả lời câu hỏi nghiên cứu (cập nhật từ thực nghiệm)

| Câu hỏi | Trả lời |
|---|---|
| **RQ3 — FI có làm giàu embedding trên tin tức tiếng Việt?** | **Gần như không cho phân loại**: JOI − IT = −0,3 đến +0,9 điểm khi đánh giá nhất quán. Mức +2,7 của [13] trên Snippets không tái hiện được trên VNTC, **và cũng không tái hiện được trên chính Snippets** với dữ liệu và mã nguồn của tác giả (JOI − IT: +0,7 so với +3,8, Mục 2.5). Lợi ích của FI nằm ở **diễn giải** (FI chuyên mục đọc được, tự sửa lỗi tách từ) và ở **tìm kiếm**, nơi JOI tốt nhất trong các biểu diễn không giám sát (nDCG@10 0,809 so với IT 0,800, TF-IDF 0,740) |
| **H1 (mất tần suất)** | Được xác nhận: TF-IDF (có tần suất) 0,903 so với embedding tập hợp 0,849. Cách ghép thẳng (A5) chưa khai thác được; cần phương án khác |
| **H2 (bùng nổ FI)** | Được xác nhận định lượng: k = 50 → 3.586 FI; k = 100 → 30.866 FI, tổng thời gian huấn luyện + suy luận gấp khoảng 4,7 lần (275 s so với 58 s), không cải thiện. Top-k ≈ 50 là đủ. *Đính chính 22/10:* lọc FI đóng không có tác dụng ở cấu hình này vì mọi FI đều đóng (Mục 7.1) |
| **H5 (truy vấn)** | `infer_vector` xử lý được truy vấn 3 từ. 94% truy vấn không chứa FI nhưng JOI vẫn hơn TF-IDF, nên lợi thế chủ yếu đến từ biểu diễn dày |
| **H7 (chi phí)** | Rẻ: khai phá FI 3 s, huấn luyện JOI 16 s, suy luận 50.373 bài 42 s, toàn bộ trên CPU (k = 50) |
| **A1 (từ so với âm tiết)** | Không tách từ mất 1–3 điểm với mọi biểu diễn. FI chỉ bù được một phần nhỏ (+0,9) |

## 5. Hạn chế của thực nghiệm
- Một corpus (VNTC-10), giai đoạn 2003–2006, 10 chủ đề tương đối tách bạch. Chưa thử corpus khó ≥ 25 chuyên mục.
- Kết quả E6 (đánh giá nhất quán) mới chạy 1 seed. Các kết quả 3 seed ở E1 dùng `model.dv`.
- Tiêu chí "liên quan" trong tìm kiếm là nhãn thay thế (cùng chủ đề), chưa có đánh giá thủ công.
- Chưa có PhoBERT (không có GPU / PyTorch), Top2Vec, Sqn2Vec.
- δ được chọn giống nhau ở mọi cấu hình. Chưa quét δ một cách có hệ thống.
- Đoạn đầu E6 chạy chồng khoảng 1 phút với cuối E5 (lệnh chờ bắt nhầm dòng log), có thể ảnh hưởng nhẹ đến số đo thời gian, không ảnh hưởng độ chính xác.

## 6. Tái lập
```bash
.venv-exp/bin/python src/experiments/prepare.py          # ~1 phút
.venv-exp/bin/python src/experiments/run_experiments.py  # E1–E4, ~27 phút
.venv-exp/bin/python src/experiments/run_tuned.py        # E5, ~12 phút
.venv-exp/bin/python src/experiments/run_consistent.py   # E6, ~20 phút
.venv-exp/bin/python src/experiments/replicate_snippets.py # E7, ~5 phút (cần repo sources/repos/Trans2Vec)
.venv-exp/bin/python src/experiments/make_report.py      # bảng + hình
.venv-exp/bin/python src/experiments/run_e8_profile.py   # E8, ~7 phút
.venv-exp/bin/python src/experiments/run_e9_fi_types.py --delta 0.002 --skip-closed  # E9, ~1–2 giờ
```

## 7. GĐ10 (22/10/2026): E8 và E9

Thiết kế ở `contexte/plans/KE_HOACH_SURVEY_v3.md` Mục 10. Số liệu gốc: `src/experiments/results/e8_profile.json`, `e9_fi_types.json`.

### 7.1 E8 — Hồ sơ dữ liệu giao dịch theo K26

`src/experiments/run_e8_profile.py`, chỉ tập train. Ở mỗi δ, bỏ item có support < δ rồi tính độ đo (như K26). Độ đo theo K26 Eq. 1–12:
- Density, IT, |T|, |B| tái tạo đúng Bảng 3 của K26 (kiểm bằng phép tính trên Chess, Mushrooms, Retail).
- Similarity, ID, IS cài theo công thức in trong bài, nhưng công thức đó không cho ra số trong Bảng 3. Vì vậy ba độ đo này chỉ dùng để so giữa các corpus ở đây. "Sim %" là số item một giao dịch chia sẻ trung bình với một giao dịch khác, tính theo % độ dài giao dịch.

**Bảng 6.** Hồ sơ giao dịch trước khi lọc (δ = 0) và ở δ dùng trong thực nghiệm

| Cấu hình | δ | \|T\| | \|B\| | IT (± std) | Density | Sim % | FI (≤ 3) | FI dài ≥ 2 / bài | Bài không có FI dài ≥ 2 | FI không đóng | JOI − IT (đánh giá nhất quán) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Snippets | 0 | 10.060 | 20.302 | 13,0 ± 3,6 | 6,4×10⁻⁴ | 1,56 | — | — | — | — | |
| Snippets | 0,2% (δ của [13]) | 10.047 | 1.125 | 8,7 ± 2,9 | 7,7×10⁻³ | 2,23 | 2.740 | 5,7 | 14% | 3,4% | **+3,07** (E7 inductive) |
| VNTC từ, k = 50 | 0 | 33.759 | 43.572 | 49,0 ± 4,0 | 1,1×10⁻³ | 1,10 | — | — | — | — | |
| VNTC từ, k = 50 | 0,535% | 33.759 | 2.102 | 26,0 ± 7,5 | 1,2×10⁻² | 1,88 | 3.586 | 12,0 | 14% | 0% | **+0,1** (E6) |
| VNTC từ, k = 100 | 0,535% | 33.759 | 3.232 | 59,6 ± 16,1 | 1,8×10⁻² | 3,57 | 30.866 | 222,7 | 0% | 0,02% | **−0,3** (E6) |
| VNTC âm tiết, k = 50 | 0,535% | 33.759 | 1.991 | 39,0 ± 7,5 | 2,0×10⁻² | 3,12 | 8.984 | 56,8 | 1% | 0,01% | **+0,9** (E6) |
| VNTC từ, không lọc top-k | 0 | 33.759 | 43.777 | 138,0 ± 92,2 | 3,2×10⁻³ | 6,82 | — | — | — | — | |
| *Retail (K26, Bảng 3)* | 0 | 88.162 | 16.470 | 10,3 ± 8,2 | 6,3×10⁻⁴ | — | | | | | |

Hai mức δ của nhóm phải đọc khác nhau: 0,2% là δ do tác giả [13] chọn cho Snippets, còn 0,535% là δ do elbow của nhóm chọn cho VNTC. Ở δ = 0,2%, VNTC từ k = 50 có 22.291 FI, k = 100 có 284.384 FI, âm tiết có 84.097 FI.

**Nhận xét:**
1. **Hồ sơ dữ liệu không giải thích được vì sao FI giúp Snippets mà không giúp VNTC.**
   - Trước khi lọc, hai corpus cùng loại *thưa*: density 6,4×10⁻⁴ so với 1,1×10⁻³, cả hai cùng bậc với Retail. Sim % cũng gần nhau (1,56 so với 1,10).
   - Ở δ dùng trong thực nghiệm, tỉ lệ bài không có FI dài ≥ 2 bằng nhau (14%).
   - Khác biệt rõ nhất là **độ dài giao dịch**: 13 item so với 49. Vì vậy FI chiếm tỉ trọng token khác nhau trong JOI: khoảng 30% với Snippets (5,7 trên 13 + 5,7), khoảng 20% với VNTC k = 50.
   - Nhưng trong chính VNTC, tỉ trọng FI tăng lên khoảng 54% (âm tiết) và 72% (k = 100) mà JOI − IT vẫn chỉ +0,9 và −0,3. Lượng FI vì thế cũng không giải thích được.
   - Giả thuyết ở `synthesis_v3.md` §5.3 ("thưa so với dày") **không được ủng hộ**. Các khả năng còn lại chưa kiểm chứng: văn bản ngắn hưởng lợi vì FI làm dài thêm "câu" huấn luyện cho vector bài; độ khó của tác vụ (Snippets accuracy khoảng 75%, VNTC Macro-F1 khoảng 0,85); khác ngôn ngữ (tiếng Anh đã stem so với tiếng Việt đã tách từ).
2. **δ làm đổi hồ sơ dữ liệu rất mạnh, đúng như K26.** Với VNTC k = 50, từ δ = 0 lên 2%: |B| giảm từ 43.572 xuống 268, density tăng 28 lần, Sim % từ 1,10 lên 3,60. Một corpus "thưa" thành "dày vừa" chỉ vì đổi ngưỡng. Hệ quả: δ phải được báo cáo kèm hồ sơ dữ liệu.
3. **FI không đóng rất hiếm trong giao dịch văn bản.**
   - Tỉ lệ cao nhất là 3,4% (Snippets, δ = 0,2%). VNTC từ k = 50 chỉ 0,17% ở δ = 0,2%, và bằng 0 ở mọi δ ≥ 0,535%.
   - Các FI không đóng hầu hết là cụm cố định hoặc chữ mẫu: {dir, yahoo} → {dir, directori, yahoo}; {wiki, …} → {…, wikipedia}; {games, đội} → {games, sea, đội}; {a, milan} → {a, milan, serie}; {hoátiêu} → {ban_văn, hoátiêu} (dòng ghi chuyên mục bị tách từ sai).
   - Lý do: một tập và tập cha của nó chỉ cùng support khi các item *luôn* đi cùng nhau, mà trong văn bản tự nhiên điều này chỉ xảy ra với cụm cố định.
   - **Hệ quả cho K25:** lợi ích nén của closed FI gần như không có với văn bản đã lọc top-k và FI dài ≤ 3. Đóng góp có thể dùng được của K25 cho đề tài nằm ở CICFI (E9), không nằm ở closed FI. Ablation A3 (Mục 2.3) so hai tập FI giống hệt nhau.
4. **Bùng nổ FI (H2) đo được theo δ:** VNTC từ k = 100 ở δ = 0,2% sinh 284.384 FI, trung bình 941 FI dài ≥ 2 mỗi bài.
5. **Kiểm tra chéo:** hàm khai phá của nhóm cho 2.740 FI trên Snippets ở δ = 0,2%, gần với 2.667 FI trong dữ liệu tác giả cung cấp. Phần chênh có thể do mã gốc không giới hạn độ dài FI.

### 7.2 E9 — Loại FI: all, ổn định (CICFI), ngẫu nhiên

`src/experiments/run_e9_fi_types.py --delta 0.002 --skip-closed`. VNTC từ, k = 50; JOI so với TRANS-IT; giao thức E6 (train và test cùng `infer_vector`, LR C = 1); **3 seed**; tìm kiếm 1.000 truy vấn bài báo.
- Bỏ biến thể closed, vì ở δ = 0,2% chỉ 0,17% FI là không đóng (Mục 7.1).
- Lần chạy đầu bị dừng và sửa thiết kế: ngưỡng "cận dưới Wilson ≥ δ trong từng chuyên mục" giữ lại cả 17.349/17.349 FI. Thay bằng ba biến thể **cùng cỡ** (10.374 FI dài ≥ 2), chỉ khác tiêu chí chọn.
- CICFI toàn cục tương đương nâng δ lên 0,249% (support ≥ 84 bài); điều này được kiểm bằng `assert` trong script.
- Ba tập cùng cỡ trùng nhau một phần: ổn định chuyên mục trùng 8.054/10.374 với CICFI toàn cục, ngẫu nhiên trùng 6.209/10.374.

**Bảng 7.** Kết quả E9 (trung bình ± độ lệch chuẩn qua 3 seed; Δ so với TRANS-IT cùng seed)

| Biến thể | FI dài ≥ 2 | FI dài ≥ 2 / bài | Macro-F1 | Δ Macro-F1 | nDCG@10 | Δ nDCG@10 | Thời gian huấn luyện + suy luận |
|---|---|---|---|---|---|---|---|
| TRANS-IT (không FI) | 0 | 0 | 0,8473 ± 0,0001 | — | 0,8090 ± 0,0024 | — | 98 s |
| JOI, all FI, δ = 0,535% (cấu hình chính) | 1.484 | 12,0 | 0,8498 ± 0,0010 | +0,0025 ± 0,0011 | 0,8107 | +0,0018 | 98 s |
| **JOI, all FI, δ = 0,2%** | 17.349 | 57,0 | **0,8535 ± 0,0007** | **+0,0062 ± 0,0007** | 0,8164 | +0,0074 | 194 s |
| JOI, CICFI toàn cục (≡ δ' = 0,249%) | 10.374 | 41,6 | 0,8526 ± 0,0013 | +0,0053 ± 0,0011 | 0,8143 | +0,0054 | 147 s |
| JOI, ổn định theo chuyên mục (có giám sát) | 10.374 | 39,9 | 0,8534 ± 0,0002 | +0,0061 ± 0,0002 | 0,8175 | +0,0085 | 138 s |
| JOI, ngẫu nhiên cùng cỡ | 10.374 | 25,4 | 0,8533 ± 0,0006 | +0,0059 ± 0,0005 | 0,8179 | +0,0089 | 114 s |

Thời gian là trung bình 3 seed. Seed 1 của hai dòng đầu chạy chồng với E8, nên thời gian của chúng có thể bị đội lên.

**Nhận xét:**
1. **Hạ δ giúp, nhưng rất ít.** Từ 0,535% xuống 0,2%, số FI tăng 12 lần. Đóng góp của FI tăng từ +0,0025 lên +0,0062 Macro-F1 và từ +0,0018 lên +0,0074 nDCG@10. Mức tăng nhất quán qua 3 seed (độ lệch chuẩn ≤ 0,001) nên là thật, nhưng chỉ khoảng 0,6 điểm. Đổi lại, thời gian gấp đôi. JOI tốt nhất (0,8535) vẫn kém TF-IDF (0,907) khoảng 0,05.
2. **Tiêu chí chọn FI không quan trọng.** Ở cùng cỡ 10.374 FI, ba cách chọn cho kết quả ngang nhau trong vùng nhiễu: support toàn cục (+0,0053), ổn định theo chuyên mục dù dùng nhãn (+0,0061), và ngẫu nhiên (+0,0059). Bộ ngẫu nhiên thậm chí ít FI mỗi bài hơn (25,4 so với khoảng 40) mà vẫn ngang. Vậy **CICFI của K25 không đem lại gì thêm** so với chọn ngẫu nhiên cùng số lượng. Tín hiệu đến từ việc *có thêm* token đồng xuất hiện, không đến từ việc chọn *đúng* FI.
3. **Trả lời RQ3 (loại FI):** với tin tức tiếng Việt đã lọc top-k, closed FI không tạo khác biệt vì gần như mọi FI đã đóng (E8), và CICFI không hơn ngẫu nhiên (E9). Khuyến nghị cho hệ thống: giữ FI đầy đủ, chọn δ theo ngân sách tính toán. Không cần bước lọc FI đóng hay lọc theo khoảng tin cậy.
4. **Liên hệ E8:** ngay cả khi FI chiếm khoảng 54% token (57 FI dài ≥ 2 trên 49 item), JOI chỉ hơn IT 0,6 điểm. Như vậy mức +3 điểm trên Snippets không đến từ số lượng FI.

## 8. Bước 09 — Phân tích lỗi phân loại (23/10/2026)
`src/system/bench/error_analysis.py` đọc dự đoán đã lưu trong bảng `prediction` (50.373 bài test, cùng các lần chạy của Mục 17 kế hoạch hệ thống) rồi ghi kết quả vào `src/system/bench/results/error_analysis.json`. Script chỉ đọc CSDL, không sinh `search_log` / `classify_log`. Phân tích chi tiết tập trung vào ba mô hình: Trans2Vec-CAT (mô hình cải tiến, LR), TF-IDF (LR, baseline mạnh nhất) và Trans2Vec gốc (SVM).

### 8.1 Độ đo tổng hợp của 7 mô hình

**Bảng 8.** Accuracy, Precision, Recall, F1 trên 50.373 bài test (macro: trung bình đều 10 chuyên mục; weighted: trọng số theo số bài)

| Mô hình | Accuracy | Precision (macro) | Recall (macro) | **F1 (macro)** | Precision (weighted) | Recall (weighted) | F1 (weighted) |
|---|---|---|---|---|---|---|---|
| Trans2Vec gốc (SVM) | 0,852 | 0,824 | 0,824 | 0,823 | 0,852 | 0,852 | 0,852 |
| TRANS-IT | 0,874 | 0,850 | 0,846 | 0,847 | 0,874 | 0,874 | 0,873 |
| TRANS-FI | 0,854 | 0,827 | 0,826 | 0,826 | 0,855 | 0,854 | 0,854 |
| Trans2Vec-IND | 0,870 | 0,844 | 0,841 | 0,842 | 0,870 | 0,870 | 0,869 |
| Trans2Vec-JOI | 0,875 | 0,851 | 0,848 | 0,849 | 0,875 | 0,875 | 0,875 |
| **Trans2Vec-CAT** | **0,882** | **0,859** | **0,855** | **0,857** | **0,882** | **0,882** | **0,882** |
| TF-IDF | 0,925 | 0,912 | 0,902 | 0,907 | 0,925 | 0,925 | 0,924 |

Macro-F1 khớp các số đã báo trong báo cáo và survey. Recall weighted luôn bằng accuracy (đúng theo định nghĩa). Precision và recall macro chênh nhau dưới 0,01 ở mọi mô hình, tức không mô hình nào thiên hẳn về một phía.

### 8.2 Theo từng chuyên mục

**Bảng 9.** F1 từng chuyên mục (P / R chỉ ghi cho CAT)

| Chuyên mục | Số bài test | Trans2Vec gốc | CAT (P / R) | **CAT F1** | TF-IDF F1 |
|---|---|---|---|---|---|
| DS Đời sống | 2.036 | 0,567 | 0,644 / 0,616 | **0,630** | 0,738 |
| KH Khoa học | 2.096 | 0,690 | 0,770 / 0,716 | **0,742** | 0,838 |
| XH Chính trị Xã hội | 7.567 | 0,774 | 0,818 / 0,832 | 0,825 | 0,889 |
| KD Kinh doanh | 5.276 | 0,820 | 0,897 / 0,825 | 0,860 | 0,919 |
| PL Pháp luật | 3.788 | 0,852 | 0,847 / 0,899 | 0,872 | 0,914 |
| SK Sức khỏe | 5.417 | 0,876 | 0,906 / 0,901 | 0,903 | 0,942 |
| VH Văn hóa | 6.250 | 0,880 | 0,905 / 0,921 | 0,913 | 0,944 |
| VT Vi tính | 4.560 | 0,902 | 0,907 / 0,939 | 0,923 | 0,951 |
| TG Thế giới | 6.716 | 0,908 | 0,921 / 0,925 | 0,923 | 0,949 |
| TT Thể thao | 6.667 | 0,965 | 0,972 / 0,976 | 0,974 | 0,982 |

- Hai chuyên mục yếu nhất là **Đời sống** và **Khoa học**. Đây cũng là hai chuyên mục nhỏ nhất (khoảng 4% số bài test mỗi chuyên mục) và có nội dung "lai", dễ trùng với chuyên mục khác. Thứ tự khó dễ giống nhau ở cả ba mô hình. CAT cải thiện so với bản gốc nhiều nhất chính ở hai chuyên mục này (+6,3 và +5,2 điểm F1).
- **Thể thao** gần như không lỗi, vì từ vựng đặc thù (đội, trận, vô_địch; xem Mục 2.4).
- **Kinh doanh** có precision cao (0,897) nhưng recall thấp (0,825): bài Kinh doanh hay bị đoán sang chuyên mục khác, còn chiều ngược lại thì ít. Pháp luật thì ngược lại (P 0,847 < R 0,899): mô hình hay kéo bài của chuyên mục khác vào Pháp luật.

### 8.3 Các cặp chuyên mục hay bị nhầm

**Bảng 10.** Năm cặp nhầm nhiều nhất của CAT (tính cả hai chiều; % trên tổng 5.925 lỗi)

| Cặp | CAT | Chiều chính (tỉ lệ trên chuyên mục thật) | TF-IDF | Trans2Vec gốc |
|---|---|---|---|---|
| KD ↔ XH | 725 (12,2%) | KD → XH: 481 (9,1% bài KD) | 366 (9,6%) | 920 (12,3%) |
| PL ↔ XH | 611 (10,3%) | XH → PL: 356; PL → XH: 255 (6,7% bài PL) | 364 (9,6%) | 694 (9,3%) |
| DS ↔ VH | 406 (6,9%) | DS → VH: 261 (12,8% bài DS) | 274 (7,2%) | 497 (6,7%) |
| KH ↔ SK | 309 (5,2%) | KH → SK: 167 (8,0% bài KH) | — | — |
| DS ↔ XH | 286 (4,8%) | DS → XH: 165 (8,1% bài DS) | 246 (6,5%) | — |

- Năm cặp này chiếm **39%** số lỗi của CAT. Riêng **Chính trị Xã hội** góp mặt trong ba cặp, chiếm 27% số lỗi. Đây là chuyên mục lớn nhất và có phạm vi rộng nhất, nên đóng vai trò "chuyên mục hút".
- **Ba cặp đứng đầu giống nhau ở cả ba biểu diễn**, kể cả TF-IDF. Vậy phần lớn lỗi đến từ ranh giới mờ giữa các chuyên mục của VNTC, không phải điểm yếu riêng của Trans2Vec.
- Các cặp có nghĩa rõ ràng:
  - bất động sản / đô thị: Kinh doanh hay Xã hội;
  - án hình sự: Pháp luật hay Xã hội;
  - văn nghệ, giải trí: Đời sống hay Văn hóa;
  - y sinh: Khoa học hay Sức khỏe.

**Ví dụ lỗi tự tin cao** (CAT có xác suất lớn nhất ≥ 0,96; TF-IDF cũng đoán sai giống vậy, trừ một bài):

| Nhãn thật → CAT đoán | Tiêu đề |
|---|---|
| KD → XH | "TP HCM khuyến khích xây dựng chung cư"; bài hội thảo về sử dụng đất đô thị TP.HCM; "Sắp khởi công xây dựng khu đô thị mới Nghĩa Đô" (riêng bài này TF-IDF đoán đúng) |
| XH → PL | "TP HCM: Bắt 2 đối tượng buôn bán vé tàu Tết"; "Lương Quốc Dũng lãnh án 8 năm tù"; "TP HCM hủy 70 máy đánh bạc" |
| DS → VH | "Hàn Mặc Tử - cái chết được báo trước trong thơ"; "Người mẫu game show - đâu chỉ cười là đủ"; bài về ca khúc phòng chống AIDS ở Malawi |

Đọc lại các bài này thì nhãn do mô hình đoán cũng hợp lý không kém nhãn gốc, nhất là các bài án hình sự gắn nhãn Xã hội. Nhãn của VNTC phản ánh chuyên mục mà tòa soạn đã xếp bài, không phải một phân loại theo nội dung chặt chẽ.

### 8.4 Nhiễu nhãn và đặc điểm dữ liệu
- **Bài trùng nội dung, khác nhãn:** 553 bài test có nội dung (`body_md5`) trùng một bài khác (ở train hoặc test) mang nhãn khác. Các cặp hay gặp: KH↔SK 47, PL↔TT 46, PL↔XH 33. CAT sai ở 316 bài trong số này. Ở 253 bài, nhãn CAT đoán chính là nhãn của bản sao. Như vậy ít nhất **4,3% số lỗi của CAT là không thể tránh**, do cùng một bài được gắn hai nhãn. Bỏ nhóm này ra thì accuracy của CAT là 0,887 và của TF-IDF là 0,931.
- **Bài một dòng:** 1.550 file VNTC (522 bài test) không có dấu xuống dòng, nên toàn bộ văn bản nằm ở cột `title` và `body` rỗng. Các bài này ngắn (trung bình 97 từ, so với 376 từ ở bài thường) và khó hơn: CAT sai 16,5% (bài thường 11,7%), TF-IDF sai 15,7% (bài thường 7,5%). Dữ liệu vào mô hình (`body_seg`) vẫn có đủ văn bản, nên đây không phải lỗi nạp dữ liệu. Tuy nhiên, phép kiểm tra trùng lặp phải loại các bài này ra, vì chúng có chung MD5 của chuỗi rỗng.

**Bảng 11.** Tỉ lệ lỗi theo độ dài bài (số từ)

| Số từ | Số bài | Trans2Vec gốc | CAT | TF-IDF |
|---|---|---|---|---|
| < 150 | 7.565 | 17,1% | 14,5% | 9,7% |
| 150–300 | 18.216 | 13,6% | 10,6% | 6,3% |
| 300–600 | 16.066 | 13,8% | 10,6% | 6,7% |
| 600–1.200 | 7.757 | 16,9% | 13,6% | 9,6% |
| ≥ 1.200 | 769 | 21,5% | 17,8% | 13,0% |

Lỗi theo độ dài có **hình chữ U** ở cả ba mô hình. Bài ngắn thiếu tín hiệu. Bài rất dài thường bàn nhiều chủ đề; với Trans2Vec còn thêm yếu tố chỉ giữ 50 item mỗi bài (M2), nên phần lớn nội dung bị bỏ đi. Khoảng cách CAT − TF-IDF gần như không đổi (4–5 điểm) ở mọi nhóm độ dài, tức lọc top-k không phải nguyên nhân chính của khoảng cách này.

### 8.5 Lỗi chung, lỗi riêng và độ tin cậy

| Chỉ số | Giá trị |
|---|---|
| Lỗi CAT / lỗi TF-IDF | 5.925 / 3.799 |
| Cả hai cùng sai | 2.391 (63% lỗi TF-IDF); trong đó 1.881 bài (79%) đoán **cùng một nhãn sai** |
| Chỉ CAT sai / chỉ TF-IDF sai | 3.534 / 1.408 |
| Cả ba mô hình cùng sai | 2.014 |
| Accuracy "oracle" (đúng nếu ít nhất một trong CAT, TF-IDF đúng) | 0,953 |

| Độ tin cậy (CAT, LR) | Giá trị |
|---|---|
| Xác suất lớn nhất trung bình: bài đúng / bài sai | 0,898 / 0,633 |
| Lỗi có nhãn thật ở hạng 2 / trong top-3 | 71,9% / 89,5% |
| Chỉ tự động gán khi xác suất ≥ 0,7 | phủ 81,7% bài, accuracy 0,950 |
| Chỉ tự động gán khi xác suất ≥ 0,9 | phủ 62,1% bài, accuracy 0,983 (TF-IDF: phủ 73,9%, accuracy 0,986) |

- Phần lớn lỗi là **lỗi "sát nút"**. Nhãn thật đứng thứ hai trong 72% trường hợp, nên giao diện hiển thị top-3 chuyên mục kèm xác suất sẽ phủ được gần 90% số lỗi.
- **Xác suất của CAT hiệu chỉnh khá tốt** và dùng làm ngưỡng được. Ví dụ: gán tự động khi xác suất ≥ 0,9, phần còn lại (38%) chuyển người duyệt.
- **CAT và TF-IDF bổ sung cho nhau một phần.** CAT đúng ở 1.408 bài mà TF-IDF sai, và mức oracle 0,953 cao hơn hẳn cả hai. Cách ghép thẳng vector (A5, 0,867) chưa khai thác được điều này. Một hướng chưa thử là kết hợp ở mức xác suất (late fusion), với trọng số chọn bằng CV trên train.

### 8.6 Kết luận bước 09
1. Khoảng 40% lỗi tập trung ở 5 cặp chuyên mục có ranh giới mờ. Ba cặp đứng đầu (KD↔XH, PL↔XH, DS↔VH) giống nhau ở cả ba biểu diễn, nên phần lớn lỗi là giới hạn của dữ liệu và nhãn, không riêng của Trans2Vec.
2. Ít nhất 4,3% lỗi đến từ nhiễu nhãn do bài trùng lặp. Đây là mối đe dọa với độ tin cậy của mọi kết quả trên VNTC; survey có thể bổ sung vào danh sách mối đe dọa.
3. Trans2Vec kém TF-IDF đều ở mọi chuyên mục và mọi độ dài. Khoảng cách lớn nhất ở các chuyên mục nhỏ và "lai" (DS, KH: 9–11 điểm), nhỏ nhất ở Thể thao (0,8 điểm).
4. Về ứng dụng: nên hiển thị top-3 kèm xác suất và đặt ngưỡng tin cậy, thay vì chỉ đưa ra một nhãn.

Tái lập: `.venv-exp/bin/python src/system/bench/error_analysis.py` (khoảng 1 phút, cần MariaDB đang chạy).

## 9. E10 — BamiBERT trên VNTC-10 (02/11/2026)

Cùng tập train/test, cùng 1.000 truy vấn và cùng hàm đo với các mô hình ở trên. BamiBERT đọc văn bản gốc, max_len 512, mean pooling lớp cuối, chuẩn hóa L2, không fine-tune. Số gốc: `src/experiments/results/bamibert.json`. Kế hoạch: `contexte/plans/KE_HOACH_BAMIBERT.md`.

| Mô hình | Accuracy | Precision (macro) | Recall (macro) | F1 (macro) | nDCG@10 |
|---|---|---|---|---|---|
| BamiBERT + LR C=1 | 0,895 | 0,876 | 0,866 | 0,870 | 0,819 |
| BamiBERT + SVM C=1 | 0,907 | 0,890 | 0,876 | 0,881 | 0,819 |
| BamiBERT + LR C=10 | 0,908 | 0,891 | 0,880 | 0,884 | 0,819 |
| BamiBERT fine-tune (dừng ở epoch 2, có giám sát) | 0,913 | 0,899 | 0,881 | 0,886 | — |
| Trans2Vec-CAT (LR C=1) | 0,882 | 0,859 | 0,855 | 0,857 | 0,807 |
| Trans2Vec-JOI (LR C=1) | 0,875 | 0,851 | 0,848 | 0,849 | 0,816 |
| TF-IDF (LR C=10) | 0,925 | 0,912 | 0,902 | 0,907 | 0,740 |

Chi phí: trích vector 84.132 bài mất 2.035 giây (41,3 bài/s) trên GPU M3 Pro qua MPS, batch 16. 44,9% số bài dài hơn 512 token và bị cắt.

Nhận xét:
- Đặt cùng LR C=1, BamiBERT hơn CAT 0,014 Macro-F1 (tính trên số chưa làm tròn: 0,8700 so với 0,8565). Vẫn kém TF-IDF: ngay cả cấu hình tốt nhất (0,884) còn thấp hơn 0,907.
- C=10 và SVM chọn trực tiếp không qua CV; hai dòng này chỉ để đối chiếu cấu hình của TF-IDF, không dùng làm điểm chọn mô hình.
- Về tìm kiếm, BamiBERT (0,819) gần như ngang JOI (0,816). Chênh 0,003 chưa kiểm định thống kê nên không kết luận hơn.
- Chưa so sánh được phần tìm kiếm theo từ khóa ngắn: E10 chỉ đo truy vấn bằng cả bài.
- Fine-tune (3 epoch dự kiến, lr 2e-5, batch 8, seed 1, 10% train làm validation): lần chạy bị Claude Code dừng giữa epoch 3 vì máy thiếu bộ nhớ. Kết quả trên là checkpoint epoch 2, chọn theo validation (Macro-F1 validation: epoch 1 là 0,918, epoch 2 là 0,933). Hai epoch mất 9.515 giây; suy luận 50.373 bài test mất 1.267 giây. Chỉ có 1 seed nên chưa có độ lệch chuẩn.
- Fine-tune chỉ thêm 0,002 Macro-F1 so với vector cố định + LR C=10 (0,886 so với 0,884) và vẫn kém TF-IDF 0,020. Fine-tune hơn CAT 0,030. Validation (0,933) cao hơn test nhiều, phù hợp với việc train và test của VNTC lệch phân phối; điều này chưa được kiểm chứng riêng.


## 10. E11 — Tăng Macro-F1: chọn bộ phân loại cho BamiBERT và kết hợp với TF-IDF (04/11/2026)

Kế hoạch: `contexte/plans/KE_HOACH_E11_BAMIBERT_FUSION.md`. Mã: `src/experiments/run_e11_fusion.py`. Số gốc: `src/experiments/results/e11_fusion.json` (dự đoán test: `e11_late_pred.npy`, `e11_early_pred.npy`). Chỉ đọc vector BamiBERT 512 token của E10 và corpus; không huấn luyện lại hay sửa mô hình nào trước đó (mã băm 38 file trong `results/` và `src/system/models/` trước và sau khi chạy trùng nhau). Mọi lựa chọn bằng 3-fold CV trên train (`random_state=0`, như E5); test chỉ để chấm. Chạy 9,3 phút trên CPU.

Tái hiện: TF-IDF + LR C=1 cho 0,9065 (khớp E1). BamiBERT + LR C=1 cho 0,8695 (E10: 0,8700; khác `max_iter` 5000 so với 3000).

| Cấu hình | Chọn trên train | Macro-F1 CV | Accuracy test | Macro-F1 test |
|---|---|---|---|---|
| TF-IDF + LR | C=10 | 0,917 | 0,925 | 0,907 |
| BamiBERT + LR (bước 1) | C=100 (thử thêm 1000) | 0,912 | 0,907 | 0,881 |
| BamiBERT + LinearSVC (bước 1) | C=10 | 0,914 | 0,909 | 0,882 |
| Kết hợp sớm [TF-IDF ‖ α·BamiBERT] + LR | α=2, C=10 | 0,927 | 0,924 | 0,902 |
| **Kết hợp muộn: trung bình hình học xác suất, w_TF-IDF = 0,65** | w, cách gộp | **0,929** (ngoài fold) | **0,932** | **0,914** |

Kết hợp muộn: Precision macro 0,922, Recall macro 0,908. F1 từng chuyên mục: DS 0,748; KH 0,851; XH 0,902; PL 0,926; KD 0,930; VH 0,946; SK 0,947; VT 0,952; TG 0,955; TT 0,984.

Bootstrap ghép cặp trên test (1.000 lần), cấu hình được chọn bằng CV là kết hợp muộn:
- so với TF-IDF LR C=1 (mốc đã công bố): +0,0076 Macro-F1, khoảng tin cậy 95% [+0,0054; +0,0100], không lần nào ≤ 0;
- so với TF-IDF LR C=10: +0,0075, [+0,0056; +0,0097];
- so với BamiBERT LR C=1: +0,0445, [+0,0415; +0,0478].

Nhận xét:
- Bước 1 (chỉ chọn C) đưa BamiBERT từ 0,870 lên 0,881–0,882, chưa tới TF-IDF. C=10 chọn tay ở E10 (0,884) tình cờ tốt hơn C=100 do CV chọn; chênh nằm trong nhiễu.
- Kết hợp muộn là cấu hình đầu tiên vượt TF-IDF trên VNTC-10 (0,914 so với 0,907), và vượt cả BamiBERT fine-tune (0,886) mà không cần huấn luyện thêm trên GPU. Hai nguồn bổ sung cho nhau: TF-IDF giữ tần suất từ, BamiBERT giữ ngữ cảnh.
- Kết hợp sớm kém hơn ở test (0,902) dù CV cao: α tốt nhất nằm ở biên lưới (2), và nối 43.777 chiều thưa với 768 chiều dày làm LR khó cân hai phần. Chưa thử α lớn hơn.
- Hạn chế: một lần chia CV, một tập test; trọng số w và cách gộp được chọn trên xác suất ngoài fold, có thể lạc quan nhẹ (OOF 0,929 so với test 0,914, cùng xu hướng như mọi cấu hình). Chi phí suy luận là tổng của hai mô hình, vẫn cần GPU (hoặc CPU chậm) để trích vector BamiBERT.


## 11. E13 — Các biến thể BERT so với BERT gốc, và thử cải tiến (10–12/11/2026)

Kế hoạch: `contexte/plans/KE_HOACH_E13_BERT_VARIANTS.md`. Mã: `src/experiments/run_e13_bert_variants.py` (trích vector, chấm, đầu+đuôi), `run_e13_segment.py` (tách từ cho PhoBERT), `run_e13_improve.py` (kết hợp). Số gốc: `src/experiments/results/e13_bert_variants.json`, `e13_improve.json`. Giao thức như E10: văn bản gốc, mean pooling lớp cuối, chuẩn hóa L2, không fine-tune, fp32 trên GPU M3 Pro (MPS), batch 16. Khác E10: C của LR chọn trong {0,1; 1; 10; 100} bằng 3-fold CV trên train (`random_state=0`). "BERT gốc" là mBERT (`bert-base-multilingual-cased`); BERT tiếng Anh không có từ vựng tiếng Việt.

### 11.1 Từng biến thể so với mBERT (bootstrap ghép cặp 1.000 lần trên test)

| Mô hình | max_len | C | Accuracy | Macro-F1 | so với mBERT [CI 95%] | nDCG@10 | Trích vector (s) | Bài bị cắt |
|---|---|---|---|---|---|---|---|---|
| PhoBERT-base-v2 (pyvi trên văn bản gốc) | 256 | 10 | 0,908 | **0,882** | +0,021 [+0,018; +0,025] | 0,820 | — (máy ngủ giữa chừng) | 69,2% |
| BamiBERT (vector E10) | 512 | 100 | 0,906 | 0,879 | +0,018 [+0,015; +0,022] | 0,820 | 2.035 (E10) | 44,9% |
| viBERT (FPT) | 512 | 10 | 0,902 | 0,876 | +0,016 [+0,012; +0,019] | 0,819 | 2.083 | 48,1% |
| **mBERT (BERT gốc)** | 512 | 100 | 0,888 | 0,861 | — | 0,795 | 2.079 | 48,0% |
| vELECTRA (FPT) | 512 | 100 | 0,874 | 0,846 | −0,015 [−0,018; −0,011] | 0,615 | 1.984 | 42,7% |
| DistilmBERT | 512 | 100 | 0,870 | 0,843 | −0,018 [−0,022; −0,015] | 0,744 | 1.078 | 48,0% |
| XLM-R base | 512 | 100 | 0,868 | 0,841 | −0,020 [−0,023; −0,016] | 0,807 | 2.019 | 44,9% |
| ViDeBERTa-base | — | — | — | không dùng được | — | — | — | — |

- Ba mô hình học riêng cho tiếng Việt hơn mBERT 0,016–0,021; ba mô hình đa ngữ hoặc nén và vELECTRA kém mBERT 0,015–0,020. Mọi CI không chứa 0.
- XLM-R và vELECTRA rất nhạy với C (C=1: 0,609 và 0,740). Vector trung bình của vELECTRA kém cho tìm kiếm (nDCG@10 0,615).
- Chưa mô hình đơn nào đạt TF-IDF (0,907).
- ViDeBERTa: lần đầu nạp fp16 (checkpoint lưu fp16) nên 29 vector NaN; nạp lại fp32 thì Macro-F1 chỉ 0,370. Thử trên mẫu 1.000/1.000 bài: 0,116 (embedding `weight`), 0,095 (`weight + _weight`), trong khi mBERT trên cùng mẫu đạt 0,814. Checkpoint có hai khóa embedding và transformers 5.5.0 chỉ nạp một; không dùng được làm bộ trích đặc trưng trong môi trường này.
- Thời gian PhoBERT không dùng được vì máy ngủ trong lúc chạy; lần chạy thử đo được 65 bài/s (khoảng 22 phút cho 84.132 bài).

### 11.2 Cải tiến (mọi lựa chọn bằng CV hoặc xác suất ngoài fold trên train; test chỉ để chấm)

| Cách | Cấu hình được chọn | OOF/CV Macro-F1 | Macro-F1 test |
|---|---|---|---|
| C1 đầu + đuôi (128 + 382 token; PhoBERT 64 + 190) | PhoBERT | 0,914 | 0,884 (từ 0,882) |
|  | viBERT | 0,906 | 0,878 (từ 0,876) |
| C2 TF-IDF + một biến thể (trung bình hình học xác suất) | chọn theo OOF: BamiBERT, w_TF-IDF 0,65 | 0,929 | 0,914 |
| C3 chọn nhóm tham lam (15 bước, có lặp) | TF-IDF ×6, PhoBERT đầu+đuôi ×4, BamiBERT ×2, PhoBERT, viBERT đầu+đuôi, vELECTRA ×1 | 0,932 | **0,914** (Acc 0,933; P 0,924; R 0,908) |

C2 với từng biến thể (test): mBERT 0,913; DistilmBERT 0,912; XLM-R 0,911; PhoBERT 0,912; viBERT 0,914; vELECTRA 0,913; BamiBERT 0,914; PhoBERT đầu+đuôi 0,913; viBERT đầu+đuôi 0,914.

Bootstrap của C3 (được chọn vì OOF cao nhất):
- so với biến thể đơn tốt nhất (PhoBERT đầu+đuôi, đứng đầu cả theo CV lẫn test): +0,031 [+0,028; +0,033];
- so với mBERT: +0,053 [+0,049; +0,056];
- so với TF-IDF: +0,008 [+0,006; +0,010].

Nhận xét:
- **Có cải tiến được so với mọi biến thể**, nhưng phần lớn nhờ ghép với TF-IDF: thêm TF-IDF vào bất kỳ biến thể nào (kể cả mBERT) đều đưa Macro-F1 lên 0,911–0,914. Hai nguồn bổ sung cho nhau: TF-IDF giữ tần suất từ, BERT giữ ngữ cảnh.
- Ghép nhiều biến thể (C3) cao hơn C2 trên OOF (0,932 so với 0,929) nhưng trên test gần như bằng (0,9144 so với 0,9141). Không đáng thêm chi phí chạy 4 mô hình.
- Lấy đầu + đuôi chỉ thêm khoảng 0,002 cho mô hình đơn; chưa kiểm định riêng.
- Khoảng cách OOF/CV (0,91–0,93) và test (0,88–0,91) giống mọi mô hình trước, phù hợp với việc train và test của VNTC lệch phân phối.
- `run_e13_improve.py` (`.venv-exp`) fit lại các mô hình đơn và cho Macro-F1 lệch ≤ 0,002 so với bảng 11.1 (`.venv-bert`, cùng scikit-learn 1.9.1); chưa rõ nguyên nhân. Bảng 11.1 lấy số của bước `evaluate`.
- Hạn chế: một tập dữ liệu, một lần chia CV, vector cố định (thứ hạng khi fine-tune có thể khác), một seed.

## 12. E14 — Bằng chứng bổ sung cho bài Trans2Vec-CAT theo góp ý rà soát (20–21/11/2026)
Kế hoạch: `contexte/plans/KE_HOACH_E14_PAPER_CAT_BANG_CHUNG.md`. Mã: `src/experiments/e14_common.py`, `run_e14_ablation.py` (A), `run_e14_protocol.py` (B), `run_e14_explain.py` (C). Kết quả: `src/experiments/results/e14_*.json`. Log có giờ và thông tin môi trường (phiên bản, git HEAD, md5 tập FI `16c3323501071d5184008f0405ac0f95`): `src/experiments/logs/e14_*.log`. Chỉ đọc CSDL; mô hình mới ở `src/system/models/e14/` (ngoài git). Lần lặp 1 dùng đúng vector của bài: CAT 0,8565, khớp Bảng 3.

### 12.1 A — Ablation và đối chứng số chiều (G2), 3 lần lặp
| Cấu hình | d | Test C=1 | Test C chọn bằng CV | CAT − cấu hình (lần 1) [CI 95%] |
|---|---|---|---|---|
| IT / FI / JOI | 128 | 0,8476 / 0,8264 / 0,8494 | 0,8492 / 0,8264 / 0,8517 | +0,0097 / +0,0305 / +0,0077 |
| IT+FI / IT+JOI / FI+JOI | 256 | 0,8516 / 0,8547 / 0,8525 | 0,8517 / 0,8568 / 0,8533 | +0,0052 / +0,0031 [0,0015; 0,0049] / +0,0043 |
| **CAT** | 384 | **0,8572 ± 0,0010** | 0,8565 ± 0,0010 | — |
| JOI d=384 / IT d=384 | 384 | 0,8522 / 0,8510 | **0,8590 / 0,8593** | +0,0032 / +0,0056 |
| JOI×3 / IT×3 (3 seed) | 384 | **0,8597** / 0,8583 | 0,8587 / 0,8580 | −0,0030 [−0,0050; −0,0009] / −0,0002 |

- CAT hơn mọi tổ hợp con và hơn d=384 ở C=1, cả 3/3 lần. FI thêm +0,003 so với IT+JOI (McNemar 689/555, p=0,0002); với C chọn bằng CV thì CAT ≈ IT+JOI.
- **Không đặc thù cho ba góc nhìn:** JOI×3 ≥ CAT; d=384 chỉnh C bằng CV > CAT. Nếu chọn cả cấu hình lẫn C bằng CV, JOI d=384 thắng (CV 0,8743 so với 0,8733).

### 12.2 B — Tính tổng quát của giao thức (G1)
- Nhất quán tốt hơn ở **69/69** phép so sánh (IT, FI, JOI, PV-DBOW toàn văn × d 64/128/256 × 3 seed × LR, LinearSVC, LinearSVC thô; + UIT-ViON).
- Mức chênh (LR / LinearSVC): Trans2Vec +0,028…+0,041 / +0,062…+0,086; PV-DBOW toàn văn +0,010…+0,015 / +0,009…+0,019; UIT-ViON tiêu đề +0,091 / +0,095.
- Cơ chế: phân biệt được dv và vector suy luận lại 87–97% (Trans2Vec, tiêu đề) so với 58–65% (toàn văn); cos 0,92–0,94 so với 0,96–0,98.
- Epoch suy luận (JOI): 5/20/50 → chênh +0,013 / +0,034 / +0,078; PV-DBOW gần như không đổi.
- Không nhất quán làm CV chọn C=100 (test 0,733, so với 0,815 ở C=1). Transductive JOI (LR) 0,850 ≈ nhất quán 0,849.
- **PV-DBOW toàn văn, nhất quán: 0,8616 ± 0,0005 (d=128), cao hơn CAT.** Epoch suy luận 5 cho JOI 0,852 và PV-DBOW 0,869 (chỉ seed 1; không dùng để chọn cấu hình vì là số test).

### 12.3 C — Giải thích (G3)
- Tỉ trọng |đóng góp| theo khối: IT 0,378, FI 0,245, JOI 0,377. FI là khối quyết định ở 4.111 bài (8,2%; CAT đúng 61,9% trong nhóm này).
- Ví dụ (quy tắc đặt trước, 222 ứng viên): bài 3958 "Tiếp tục phanh phui các sinh viên 'rởm'" (XH). IT+JOI chọn PL; khối FI +3,45 kéo về XH. Các FI đóng góp nhiều nhất đều là FI một từ: {mùa}, {ưu_tiên}, {dễ_dàng}, {thi}.
- FI theo chuyên mục: rõ ở 8/10 chuyên mục (TT {giải, vô_địch} 99%, PL {vụ, án} 91%, …); yếu ở KH và TG.

### 12.4 Ảnh hưởng tới bài
Đã đưa câu chữ bản Revised vào `livrables/paper_cat/draft/`, rồi sửa hai lỗi (λ = C; DS không ít mẫu train). Thêm Bảng 4 (ablation), Bảng 5 (giao thức), Bảng 7–8 (giải thích), dòng PV-DBOW toàn văn trong Bảng 3, và tài liệu UIT-ViON (doi 10.3233/FAIA210036, đã xác minh trên Crossref). Đóng góp 1 được viết lại theo đúng kết quả: lợi ích chủ yếu đến từ việc ghép nhiều embedding; ưu điểm riêng của CAT là phân rã được theo khối và theo FI. Bài dài 10 trang (trước đây 5).

## 13. E15 — Sửa bài Trans2Vec-CAT theo góp ý của thầy (25–26/11/2026)

Kế hoạch: `contexte/plans/KE_HOACH_E15_PAPER_CAT_GOP_Y_THAY.md`. Mã: `src/experiments/run_e15_nested_cv.py` (E15-A), `run_e15_seeds.py` (E15-B). Số gốc: `results/e15_nested_cv.json`, `results/e15_seeds.json`. Log: `logs/e15_nested_cv.log` (14 phút), `logs/e15_seeds.log` (2 giờ 8 phút; seed 9 của Trans2Vec gốc mất 1.103 s do máy ngủ, các seed khác ~99 s).

**E15-A — CV học lại theo fold** (cùng `StratifiedKFold(3, shuffle, random_state=0)` với CV cũ; mỗi fold học lại từ vựng, IDF, giao dịch top-50, δ, FI, PV-DBOW seed 1 trên 2/3 train). δ = 0,535% cả 3 fold; 3.645 / 3.697 / 3.642 FI.

| Ứng viên | CV cũ C=1 | CV học lại C=1 | CV học lại, C tốt nhất |
|---|---|---|---|
| CAT | 0,8730 | 0,8751 | 0,8796 (C=10) |
| JOI | 0,8616 | 0,8666 | 0,8726 |
| IT | 0,8613 | 0,8653 | 0,8740 |
| IND | 0,8580 | 0,8624 | 0,8668 |
| FI | 0,8439 | 0,8480 | 0,8503 |
| JOI-384 | 0,8671 | 0,8672 | 0,8808 (C=100) |
| JOI×3 | 0,8740 | 0,8773 | 0,8792 |

Thứ hạng ở C=1 giống hệt nhau: JOI×3 > CAT > JOI-384 > JOI > IT > IND > FI.

**E15-B — 10 seed** (12 cấu hình của E14-A + Trans2Vec gốc; lần 1–3 lấy lại từ E14). Test Macro-F1, C=1: CAT 0,8569 ± 0,0012; JOI 0,8490 ± 0,0012; Trans2Vec gốc 0,8227 ± 0,0012. CAT − gốc +0,0342 (10/10); CAT − JOI +0,0079 (10/10); CAT − IT+JOI +0,0023 (10/10) nhưng ở C chọn bằng CV chỉ +0,0007 (7/10, Wilcoxon p = 0,13); CAT − JOI-384: +0,0048 (10/10) ở C=1, −0,0029 (0/10) ở C chọn bằng CV; CAT − JOI×3 −0,0019 (1/10). Kết luận E14 giữ nguyên.

**Sửa khác:** số 0,033 trong tóm tắt (seed 1: 0,8565 − 0,8232 = 0,0333) nay thay bằng trung bình 10 seed 0,034; thêm DOI cho 3 tài liệu và link chính thức cho 3 bài không có DOI (Crossref). Bản tiếng Anh: `livrables/paper_cat_en/` (10 trang); bản tiếng Việt 11 trang.
