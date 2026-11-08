# Vòng 4 – Khảo sát 13 bài mới trong `sources/papers/` (23/10/2026)

> **Phạm vi:** chỉ khảo sát. Phần này **không** sửa `src/` và `livrables/survey/draft/`. Survey v3 vẫn giữ nguyên 54 tài liệu.
> **Nguồn:** 13 PDF thêm vào ngày 20/10 (các file ở gốc `sources/papers/` không có số `[n]`). Văn bản trích bằng PDFKit. Bảng in dạng ảnh (N7) không đọc được số liệu.
> **Mã tạm:** V4-01 … V4-13, để không đụng hệ số [1]–[13] và K*.
> **Tên file (25/10):** V4-01 … V4-13 nay là `sources/papers/22_…pdf` … `34_…pdf`. Bảng đối chiếu ở [papers_index.md](papers_index.md).
> **Thông tin thư mục:** lấy từ trang đầu của PDF, **chưa** xác minh qua Crossref. Nếu đưa bài nào vào survey thì phải xác minh trước (quy tắc `livrables.md`).

## 1. Bảng tổng quan

| Mã | Bài | Nơi công bố | Bài toán · Dữ liệu | Nhánh | Liên quan |
|---|---|---|---|---|---|
| V4-01 | Zhu, Wang, Zou – *A Study of Chinese Document Representation and Classification with Word2vec* | ISCID 2016 (IEEE), doi 10.1109/ISCID.2016.1075 (Crossref 25/10; PDF ghi …2016.74) | Phân loại tin tiếng Trung · Sogou, 9 lớp, 17.910 bài | D1 + A2 (Word2Vec có trọng số tf-idf) | ★★★ |
| V4-02 | Schütz, Schindler, Siegel, Nazemi – *Automatic Fake News Detection with Pre-trained Transformer Models* | ICPR 2020 Workshops, LNCS 12667, tr. 627–641, doi 10.1007/978-3-030-68787-8_45 | Tin giả nhị phân · FakeNewsNet, 21.041 bài | F1 | ★★ |
| V4-03 | Wang, Tang, Huang, Gao, Yu – *Chinese and Vietnamese bilingual news topic discovery via association graph clustering* | Front. Comput. Sci. 20(9), 2026, doi 10.1007/s11704-025-41049-1 | Phát hiện chủ đề tin song ngữ Trung–Việt · 2.000 bài, 20 chủ đề | G (đồ thị) + phân cụm | ★★★ |
| V4-04 | Khosa, Rustam, Mehmood, Choi, Ashraf – *Incorporating Word Embedding and Hybrid Model RF–Softmax Regression for Predicting News Categories* | Multimed. Tools Appl. 83, 2024, tr. 31279–31295, doi 10.1007/s11042-023-16491-7 | Phân loại tin · BBC News, 2.225 bài, 5 lớp | A2 + ensemble | ★★ |
| V4-05 | Dhir, Rani, Rastogi, Goel, Sinha – *News in Vectors: Optimizing News Analysis through Advanced Embeddings and Clustering* | InCACCT 2024 (IEEE), doi 10.1109/InCACCT61598.2024.10551154 | Phân cụm tin · BBC News, 2.225 bài | D2 (PV-DBOW), F2 (MPNet) | ★★★ |
| V4-06 | Lin, Kung, Leu – *Predictive intelligence in harmful news identification by BERT-based ensemble learning model with text sentiment analysis* | Inf. Process. Manag. 59, 2022, 102872, doi 10.1016/j.ipm.2022.102872 | Tin có hại nhị phân · 11.030 bài chính trị (từ bộ Fake and Real News) | F1 + ensemble | ★★ |
| V4-07 | Reuter, Thielmann, Weisser, Säfken, Kneib – *Probabilistic Topic Modeling With Transformer Representations* (TNTM) | IEEE TNNLS 36(8), 2025, tr. 14551+, doi 10.1109/TNNLS.2025.3538262 | Mô hình chủ đề · 20 Newsgroups, Reuters | D3 + F | ★★★ |
| V4-08 | Malykh, Khakhulin, Logacheva – *Robust Word Vectors: Context-Informed Embeddings for Noisy Texts* (RoVe) | J. Math. Sci. 273(4), 2023, tr. 614+, doi 10.1007/s10958-023-06523-w | Embedding chịu lỗi gõ · Anh, Nga, Thổ | D1 | ★★ |
| V4-09 | Luo, Zeng, Chen, Peng, Yuan, Yin – *Self-Attention and Transformers: Driving the Evolution of Large Language Models* | ICEICT 2023 (IEEE), doi 10.1109/ICEICT57916.2023.10245906 | Bài phổ biến kiến thức về Transformer, không có thực nghiệm | F (nền) | ★ |
| V4-10 | Zhai, Zhang, Fang, Yao – *Text classification of Chinese news based on multi-scale CNN and LSTM hybrid model* | Multimed. Tools Appl. 82, 2023, tr. 20975–20988, doi 10.1007/s11042-023-14450-w | Phân loại tin tiếng Trung · THUCNews, 10 lớp, 65.000 bài | C | ★★ |
| V4-11 | Niu, Dai, Zhang, Chen – *Topic2Vec: Learning Distributed Representations of Topics* | IALP 2015 (IEEE), doi 10.1109/IALP.2015.7451564 (Crossref 25/10) | Embedding chủ đề · Gigaword (LA Times), 100.000 bài | D1 + D3 | ★★★ |
| V4-12 | Zhao, Zhang, Zong – *Transformer: A General Framework from Machine Translation to Others* | Mach. Intell. Res. 20(4), 2023, tr. 514–538, doi 10.1007/s11633-022-1393-5 | Tổng quan dịch máy nơ-ron và mở rộng của Transformer | F (nền) | ★ |
| V4-13 | Tran, Dang, Pham, Nguyen – *Vietnamese Facebook Posts Classification using Fine-Tuning BERT* | NICS 2020 (IEEE), tr. 314+, doi 10.1109/NICS51282.2020.9335865 | Phân loại chủ đề bài đăng Facebook **tiếng Việt** · 5.191 bài, 12 lớp | F1 (PhoBERT) | ★★★★ |

Ba bài không thuộc miền tin tức chuyên mục: V4-02 và V4-06 (tin giả, tin có hại), V4-08 (lỗi gõ). Hai bài chỉ là kiến thức nền, không có thực nghiệm: V4-09, V4-12.

## 2. Phiếu đọc rút gọn

### V4-13 – Phân loại bài đăng Facebook tiếng Việt bằng PhoBERT (NICS 2020) ★★★★
- **Dữ liệu:** 5.191 bài đăng công khai, 12 nhãn theo chuyên mục **Tuổi Trẻ** (Xã hội, Thế giới, Thể thao, Sức khỏe…). Chia 7/1/2. Lệch lớp mạnh: Sức khỏe chiếm 1.744 bài, vì dữ liệu thu vào giai đoạn COVID-19. Hai người gán nhãn, độ đồng thuận 88,25%. Dữ liệu công khai trên GitHub.
- **Phương pháp:** bỏ URL, emoji và số; bỏ từ dừng; tách từ bằng VnCoreNLP; fine-tune PhoBERT. Bài dài hơn 512 token có ba cách cắt: giữ đầu, giữ cuối, giữ đầu và cuối (255 + 255 token).
- **Kết quả (F1, trung bình 5 seed):**

  | Mô hình | F1 |
  |---|---|
  | SVM + n-gram + POS | 77,38 |
  | CNN | 80,39 |
  | LSTM | 80,01 |
  | CNN-LSTM | 81,29 |
  | PhoBERT, giữ đầu | 83,41 |
  | PhoBERT, giữ cuối | 83,36 |
  | **PhoBERT, giữ đầu + cuối** | **84,15** |

- **Điểm mạnh:** chạy 5 seed, công khai dữ liệu, có đo độ đồng thuận gán nhãn.
- **Hạn chế:**
  - Không nói F1 là macro hay weighted, dù dữ liệu lệch lớp.
  - Bỏ từ dừng trước khi đưa vào BERT, ngược với khuyến nghị giữ ngữ cảnh.
  - Không báo độ lệch chuẩn qua 5 seed. Ba cách cắt chỉ chênh 0,8 điểm, nên chưa chắc khác biệt có ý nghĩa.
  - Ngưỡng 512 token áp vào văn bản đã bỏ từ dừng.
- **Liên hệ đề tài:**
  - Bằng chứng PhoBERT trên **phân loại theo chủ đề** tiếng Việt, ngoài miền review và ngôn từ thù ghét, nên lấp được một phần ô F1 × chủ đề của Bảng 4.1.
  - Cách cắt "giữ đầu + cuối" liên quan tới tin tức: bài VNTC trung bình dài 488 âm tiết, gần giới hạn 512 token của PhoBERT.
  - Khoảng cách SVM → PhoBERT là +6,8 F1, cùng bậc với +7 Macro-F1 của [13] (Shopee).

### V4-01 – Word2Vec có trọng số tf-idf cho tin tiếng Trung (ISCID 2016) ★★★
- **Phương pháp:**
  - AWE: trung bình vector Skip-gram của các từ trong bài.
  - TWWM: như AWE nhưng có trọng số tf-idf.
  - ITWWM: tf-idf nhân thêm hệ số e(t) đo mức phân bố không đều của từ giữa các lớp. Hệ số này dùng nhãn nên là **trọng số có giám sát**, tính trên tập huấn luyện.
- **Dữ liệu:** Sogou, 9 lớp; 14.328 bài huấn luyện (1.592 mỗi lớp), 3.582 bài kiểm tra; tách từ bằng ICTCLAS.
- **Kết quả (Macro-F):**

  | Bộ phân loại | VSM tf-idf, 2.000 từ chọn bằng IG | AWE |
  |---|---|---|
  | SVM | 76,37% | 82,94% |
  | KNN | 72,35% | 83,96% |

  TWWM hơn AWE khoảng 5 điểm; ITWWM hơn TWWM khoảng 1,2 điểm (chỉ thể hiện bằng boxplot, không có bảng).
- **Hạn chế:** một lần chia, không có độ lệch chuẩn. Baseline VSM bị giới hạn ở 2.000 từ nên có thể yếu. Công thức e(t) bị lỗi khi trích văn bản nên không kiểm lại được.
- **Liên hệ đề tài:**
  - Ngược với M1 (Bảng 8.3): ở đây embedding trung bình **thắng** VSM khoảng 6–11 điểm, còn [9] và [13] cho thấy TF-IDF thắng. Bài này ủng hộ giả thuyết rằng kết quả phụ thuộc mạnh vào baseline (T3), vì VSM bị cắt còn 2.000 từ.
  - Ý tưởng ghép tf-idf vào vector dày liên quan trực tiếp tới hạn chế **H1** của Trans2Vec (mất tần suất). Đây là một hướng đưa tần suất trở lại mà không phải nối thẳng vector TF-IDF.

### V4-05 – PV-DBOW và MPNet để phân cụm tin BBC (InCACCT 2024) ★★★
- **Phương pháp:** 8 tổ hợp = {Doc2Vec PV-DBOW, MPNet sentence-transformer} × {K-Means, K-Medoids, DBSCAN, Agglomerative}. K chọn bằng elbow.
- **Kết quả (silhouette):** Doc2Vec + K-Means tốt nhất (0,56), MPNet + DBSCAN kém nhất (0,15).
- **Hạn chế nghiêm trọng:**
  - Có sẵn 5 nhãn nhưng **không** dùng độ đo ngoài (NMI, ARI, purity), chỉ dùng silhouette.
  - Silhouette tính trong hai không gian vector khác nhau nên **không so được** giữa Doc2Vec và MPNet.
  - Gắn nhãn cụm thành 4 chủ đề trong khi dữ liệu có 5.
  - Số trong bảng và trong lời văn lệch nhau (0,54 so với 0,53); chú thích hình ghi "Word2Vec".
- **Liên hệ đề tài:** cùng bài toán RQ6 (đánh giá biểu diễn không giám sát). Bài này là ví dụ của một **mối đe dọa mới**: dùng độ đo nội tại để so các không gian biểu diễn khác nhau. Mối này cùng họ với T8 (nhãn thay thế cho "liên quan").

### V4-11 – Topic2Vec (IEEE 2015) ★★★
- **Phương pháp:** gán chủ đề LDA cho từng từ, rồi đưa token chủ đề vào Word2Vec (Skip-gram/CBOW): ngoài việc đoán từ, mô hình còn đoán chủ đề. Kết quả là vector chủ đề nằm cùng không gian với vector từ.
- **Đánh giá:** chỉ **định tính** (danh sách từ gần nhất, hình t-SNE) trên 100.000 bài LA Times. Không có độ đo định lượng; tác giả tự nhận điều này.
- **Liên hệ đề tài:**
  - **Cùng mô thức với Trans2Vec:** đưa một đơn vị "trên từ" (chủ đề LDA; ở Trans2Vec là FI) vào làm token trong mô hình kiểu word2vec/PV. Có thể thêm vào Bảng 5.2 (họ "mẫu/đơn vị bậc cao + embedding") như một tiền lệ ngoài nhóm Deakin.
  - Ý tưởng đặt FI cùng không gian với từ (để diễn giải chuyên mục) tương ứng với cách Trans2Vec-JOI học vector item và FI chung.

### V4-07 – TNTM: mô hình chủ đề xác suất với biểu diễn Transformer (TNNLS 2025) ★★★
- **Phương pháp:**
  - Mỗi chủ đề là một phân phối chuẩn nhiều chiều trong không gian embedding từ của BERT, sinh văn bản theo kiểu LDA.
  - Suy luận bằng VAE; khởi tạo bằng UMAP + GMM; encoder có thể dùng thêm embedding tài liệu (MiniLM).
- **Kết quả:** so với 12 mô hình chủ đề trên 20 Newsgroups và Reuters. TNTM đứng đầu về **embedding coherence** và topic diversity gần bằng 1, nhưng **kém về NPMI**. Số liệu nằm trong bảng dạng ảnh, không trích được.
- **Nhận xét phản biện:**
  - Tác giả đề xuất bỏ NPMI, thay bằng embedding coherence.
  - Embedding coherence lại được tính bằng một mô hình embedding cùng họ với mô hình mà TNTM dùng để học chủ đề, nên độ đo có thể **thiên vị phương pháp của chính tác giả**.
  - Đây là ví dụ cho mối đe dọa "chọn độ đo có lợi".
- **Liên hệ đề tài:** cập nhật cho nhánh D3 (LDA → BERTopic/Top2Vec → TNTM). Liên quan tới cách đánh giá **giá trị diễn giải** của FI (Mục 9.5): nếu muốn chấm định lượng chất lượng nhãn chuyên mục bằng FI thì có thể dùng NPMI và topic diversity.

### V4-03 – Phát hiện chủ đề tin song ngữ Trung–Việt bằng phân cụm đồ thị liên kết (FCS 2026) ★★★
- **Phương pháp:**
  - Đồ thị nút = bài báo. Cạnh có trọng số từ bốn liên kết: thời gian, địa điểm (cây hành chính song ngữ), đồng xuất hiện thực thể, độ giống nội dung (hash song ngữ).
  - Trọng số α học được: 0,25; 0,2; 0,25; 0,3.
  - Phân cụm bằng Affinity Propagation và cập nhật trọng số động. Tách từ tiếng Việt bằng JVnTextPro.
- **Dữ liệu:** 2.000 bài, 20 chủ đề (Biển Đông, Vành đai và Con đường…), lấy từ 15 trang Trung Quốc và 10 trang Việt Nam. Một nửa dùng để học trọng số, một nửa để kiểm tra.
- **Kết quả (F):**

  | Phương pháp | F |
  |---|---|
  | CV-AGC (song ngữ) | 0,754 |
  | STSA | 0,710 |
  | K-means | 0,670 |
  | PromptTopic | 0,721 |

  Lời tóm tắt ghi "+8,4% so với K-means"; đây là chênh lệch **tuyệt đối** 0,084.
- **Mâu thuẫn nội tại:**
  - Bảng 5: trên tiếng Trung, PromptTopic có F 0,780, **cao hơn** CV-AGC (0,754). Vậy mà bài vẫn kết luận CV-AGC "vượt cả ba baseline".
  - Bảng 6: trên Yelp và Twitter, CV-AGC kém xa (0,358; 0,474).
  - Bộ dữ liệu không công khai; không có độ lệch chuẩn.
- **Liên hệ đề tài:**
  - Là bài hiếm hoi dùng **tin tức tiếng Việt** trong một bài toán phân cụm/tìm kiếm.
  - Dùng đồng xuất hiện thực thể làm tín hiệu liên kết, gần với ý "FI trên thực thể có tên" của [53] (giải pháp cho H2).
  - Cũng là ví dụ cho M-mâu thuẫn: kết luận trong lời văn trái với bảng.

### V4-04 – RF + Softmax regression cho tin BBC (MTAP 2024) ★★
- **Phương pháp:** tiền xử lý gồm sửa chính tả, stemming, bỏ từ dừng; đặc trưng TF-IDF hoặc BoW; soft voting giữa RF và Softmax regression (HRFS). Chia 70/30 một lần.
- **Kết quả:** HRFS đạt accuracy 98,1%; RF và SMR riêng lẻ 97%; CNN 96%. So với "SOTA" 97,97% của một bài khác.
- **Hạn chế:**
  - **Tên bài gây hiểu nhầm:** không dùng word embedding nào, tác giả gọi cả TF-IDF và BoW là "word embedding".
  - 98,1% so với 97,97% chỉ khác khoảng **1 bài** trên 668 bài kiểm tra, và hai bên không cùng cách chia (T3, T4).
  - Một lần chia, không có seed hay độ lệch chuẩn (T6).
  - Bảng 9 ghi nhầm CNN thành "GRU".
- **Liên hệ đề tài:** thêm bằng chứng cho **hiệu ứng trần** trên corpus dễ (BBC 5 lớp, khoảng 98% với mọi phương pháp), giống [2] với tập 4 chủ đề. Không có giá trị phương pháp mới.

### V4-10 – Multi-scale CNN + LSTM cho tin tiếng Trung (MTAP 2023) ★★
- **Thiết lập:** THUCNews, 10 lớp × 6.500 bài; Word2Vec 100 chiều; tách từ bằng Jieba.
- **Kết quả:**

  | Mô hình | F1 |
  |---|---|
  | TextCNN | 89,50 |
  | CNN | 89,96 |
  | LSTM | 90,11 |
  | **Mô hình đề xuất** | **92,82** (P 92,54, R 91,90) |

- **Lỗi báo cáo:**
  - **F1 92,82 lớn hơn cả P (92,54) lẫn R (91,90).** Điều này không thể xảy ra, vì trung bình điều hòa luôn nằm giữa P và R.
  - Bài nói dùng Skip-gram nhưng đặt `sg = 0` (CBOW).
  - Liệt kê "10 lớp" nhưng chỉ kể tên 9.
  - 50.000 + 10.000 + 6.500 = 66.500, nhiều hơn tổng 65.000 bài.
  - Accuracy 93,41% báo trên tập validation, không phải tập kiểm tra.
  - Không có baseline truyền thống (TF-IDF + SVM).
- **Liên hệ đề tài:** nhánh C; lỗi số học là ví dụ mạnh cho mối đe dọa **số liệu không tự nhất quán**, một mối chưa có trong Bảng 8.4.

### V4-06 – BERT + ensemble theo cảm xúc để nhận diện tin có hại (IP&M 2022) ★★
- **Dữ liệu:** 11.030 bài chính trị năm 2017, gán nhãn "có hại" qua Amazon Mechanical Turk (2.780 người). Chia 60/20/20. Tập huấn luyện có 30% bài có hại, nhưng tập validation và test được **cân bằng 50/50**.
- **Phương pháp:** chia dữ liệu theo nhóm cảm xúc (sentimentr), huấn luyện ba mô hình BERT-large, rồi stacking.
- **Kết quả:**

  | Mô hình | F1 |
  |---|---|
  | TF-IDF + LSVM | 0,585 |
  | BERT | 0,603 |
  | **BERT + stacking cảm xúc** | **0,660**; 0,663 ở "ngưỡng tốt nhất" 0,44 |

- **Lỗi và rủi ro:**
  - **Bảng 8 chép y nguyên ba dòng đầu của Bảng 6**, nên kết quả Thực nghiệm 2 không dùng được.
  - **Bảng 10:** "Disinformation" có P 0,318, R 0,735 nhưng F1 0,774. Không thể đúng, vì F1 phải xấp xỉ 0,444.
  - "Ngưỡng tốt nhất" có vẻ được chọn trên tập kiểm tra (rò rỉ).
  - Phát hiện tin giả đạt F1 0,99, tác giả tự nhận là do từ khóa đặc trưng của nguồn tin (artifact của dữ liệu).
- **Liên hệ đề tài:** ngoài miền tin chuyên mục. Giá trị chính là ví dụ cho các mối đe dọa T2/T5 (chọn ngưỡng trên tập kiểm tra) và **lỗi số học** (như V4-10).

### V4-02 – Transformer phát hiện tin giả (ICPR-W 2020) ★★
- **Thiết lập:** FakeNewsNet, 21.041 bài, tỉ lệ thật : giả khoảng 3:1. BERT, RoBERTa, ALBERT, DistilBERT, XLNet; dùng nội dung bài, tiêu đề, hoặc cả hai.
- **Kết quả:** accuracy tốt nhất khoảng 0,87; chỉ dùng tiêu đề đạt 0,85. Các bước tiền xử lý gần như không ảnh hưởng.
- **Hạn chế:**
  - Báo accuracy trên dữ liệu lệch lớp: mức đoán lớp đa số đã khoảng 0,72.
  - Baseline LR, SVM gần như chỉ đoán một lớp (F1 0,002–0,04), tức baseline **không được cấu hình đúng** (T3).
  - Mỗi cấu hình chỉ chạy một lần.
- **Liên hệ đề tài:** ví dụ thêm cho T3. Kết quả "tiêu đề gần bằng toàn văn" cũng liên quan tới hướng phát triển 10.3(1): thử trên tiêu đề tin.

### V4-08 – RoVe: vector từ chịu lỗi gõ (J. Math. Sci. 2023) ★★
- **Phương pháp:** biểu diễn từ bằng ký tự đầu (B), túi ký tự giữa (M) và ký tự cuối (E), rồi mã hóa theo ngữ cảnh (biSRU). Mô hình có từ vựng mở và chịu được việc đảo chữ.
- **Kết quả:** khi thêm 10–20% nhiễu, RoVe giảm ít hơn word2vec và FastText (ví dụ paraphrase tiếng Nga: 0,741 so với 0,546 ở mức nhiễu 10%). Bộ sửa chính tả không giúp ổn định.
- **Hạn chế:**
  - RoVe và baseline không học trên cùng corpus (tác giả thừa nhận).
  - Mỗi cấu hình một lần chạy.
  - Bộ phân loại rất đơn giản (cosine, NB).
- **Liên hệ đề tài:**
  - Gõ không dấu là một dạng "nhiễu" của tiếng Việt.
  - Trans2Vec có **từ vựng đóng**, nên truy vấn gõ sai hoặc không dấu bị mất item (H5; Mục 9.5: nhánh vector bị bỏ khi truy vấn không dấu). Mô hình từ vựng mở kiểu RoVe hoặc FastText là hướng xử lý có cơ sở tài liệu.

### V4-09, V4-12 – Bài nền về Transformer ★
- **V4-09:** bài phổ biến kiến thức (tác giả tự nhận "popular science"), không có thực nghiệm. **Không nên trích** trong survey.
- **V4-12:** tổng quan dịch máy nơ-ron dựa trên Transformer (Machine Intelligence Research 2023). Mục 6.1 có điểm qua mô hình tiền huấn luyện. Chỉ dùng được làm trích dẫn nền cho Transformer, nhưng [10]–[12] và hai bài tổng quan [22, 23] đã đủ cho vai trò này.

## 3. Tổng hợp theo câu hỏi nghiên cứu

| RQ | Bằng chứng mới | Tác động tới kết luận survey v3 |
|---|---|---|
| RQ1 (tiền xử lý) | V4-13: tách từ VnCoreNLP + bỏ từ dừng trước PhoBERT. V4-08: từ vựng mở chịu nhiễu | Không đổi kết luận. Bổ sung một hướng xử lý truy vấn không dấu/gõ sai |
| RQ2 (so sánh biểu diễn) | V4-13: PhoBERT hơn SVM +6,8 F1 trên chủ đề tiếng Việt. V4-01: Word2Vec có trọng số tf-idf thắng VSM | Củng cố "tri thức ngoài cho mức tăng lớn nhất". V4-01 thêm một bên cho M1 |
| RQ3 (FI và embedding) | V4-11 (Topic2Vec): đơn vị bậc cao làm token trong word2vec | Mở rộng Bảng 5.2: mô thức "đơn vị bậc cao làm token" có tiền lệ ngoài nhóm Deakin |
| RQ4 (bộ phân loại, chi phí) | V4-04, V4-06: ensemble cho mức tăng nhỏ, chưa kiểm định | Khớp với CAT (+0,008): ghép nhiều mô hình chỉ có lợi nhỏ |
| RQ5 (dữ liệu, giao thức) | V4-04, V4-10: hiệu ứng trần trên BBC/THUCNews. V4-02, V4-06, V4-10: baseline hỏng, lỗi số học, chọn ngưỡng trên test | Củng cố T3, T5, T6. Đề xuất **T9 – số liệu không tự nhất quán** |
| RQ6 (tìm kiếm, đánh giá không giám sát) | V4-05: silhouette so giữa hai không gian. V4-07: chọn độ đo có lợi. V4-03: tin tức Trung–Việt | Đề xuất **T10 – độ đo nội tại/độ đo tự chọn**, cùng họ với T8 |

## 4. Hai mối đe dọa mới đề xuất (chưa đưa vào survey)

| # | Mối đe dọa | Ví dụ | Cách kiểm |
|---|---|---|---|
| T9 | Số liệu báo cáo không tự nhất quán | V4-10: F1 lớn hơn cả P và R. V4-06: F1 0,774 khi P = 0,318; Bảng 8 chép từ Bảng 6. V4-03: kết luận trái bảng | Kiểm tra F1 nằm giữa P và R; cộng lại kích thước các tập; đối chiếu lời văn với bảng |
| T10 | Độ đo nội tại hoặc độ đo do tác giả chọn | V4-05: silhouette giữa các không gian khác nhau. V4-07: embedding coherence tính bằng mô hình cùng họ | Khi có nhãn thì báo kèm NMI/ARI; báo cả độ đo truyền thống (NPMI) bên cạnh độ đo mới |

## 5. Khuyến nghị (nếu sau này cập nhật survey)

| Mức | Bài | Đưa vào đâu |
|---|---|---|
| Nên thêm | V4-13 | Bảng 4.1 (F1 × chủ đề tiếng Việt), Bảng 7.1 (tập dữ liệu), Bảng 8.1 nhóm G5 |
| Nên thêm | V4-11 | Mục 5.4 / Bảng 5.2 (mô thức "đơn vị bậc cao + embedding") |
| Nên thêm | V4-03 | Mục 7.1 (dữ liệu tin tiếng Việt), Mục 8.3 (mâu thuẫn trong bài) |
| Có thể thêm | V4-01, V4-07, V4-05 | M1 (V4-01); nhánh D3 và đánh giá diễn giải (V4-07); T10 (V4-05) |
| Chỉ làm ví dụ cho mối đe dọa | V4-02, V4-04, V4-06, V4-10 | Bảng 8.4 (T3, T6, T9) |
| Không dùng | V4-08 (trừ khi viết thêm về truy vấn gõ sai), V4-09, V4-12 | — |

Trước khi đưa bài nào vào survey phải: (1) xác minh thông tin thư mục qua Crossref; (2) sửa `draft/` và `refs.tsv`; (3) build lại và kiểm tra tham chiếu. Những việc này chưa làm vì phạm vi đợt này chỉ là khảo sát.
