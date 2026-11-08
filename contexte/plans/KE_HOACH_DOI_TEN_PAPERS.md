# KẾ HOẠCH: rà soát, đánh dấu năm và bài survey, đổi tên PDF trong `sources/papers/`

**Ngày lập:** 25/10/2026 · **Trạng thái:** ✅ duyệt và làm xong 25/10 (kết quả ở Mục 6).

**Quyết định:** Q-P1 có (kèm file ánh xạ); **Q-P2 theo nhóm cũ** (khác đề xuất: [1]–[10], [13] giữ số; 11–12 bỏ trống; K* = 14–21; V4 = 22–34), nên **cột STT ở Mục 2 không còn đúng**; dùng `papers_index.md`. Q-P3 gộp ra gốc; Q-P4 `_trung_lap/`; Q-P5 4 bài SURVEY.

**Yêu cầu:** rà soát các bài nghiên cứu, đánh dấu bài survey, thêm năm công bố. Đổi tên file theo dạng `STT_Năm_TênBài.pdf`.

**Xung đột với luật hiện có (cần anh/chị xác nhận):**
- `CLAUDE.md` quy tắc 3: `sources/` chỉ đọc. `settings.json` cũng chặn `Edit(./sources/**)`.
- Q3 trong `KE_HOACH_SURVEY_v3.md` (22/10) đã chốt: không đổi tên PDF trong `Paper_KDD_Data/`.
- `sources/` **không** nằm trong git, nên đổi tên xong không có lịch sử để khôi phục. Vì vậy phải ghi file ánh xạ tên cũ → tên mới trước khi đổi.

---

## 1. Hiện trạng

- 33 file PDF: 13 file `[n] …` ở gốc; 13 file không có số (thêm ngày 20/10, mã V4-xx); 9 file trong `Paper_KDD_Data/` (mã K + tên file).
- `30.pdf` và `31.pdf` giống hệt nhau (cùng bài Onan 2023), nên thực tế có **32 bài**.
- Năm công bố lấy từ phiếu đọc ([1]–[13], K*) và `contexte/survey-notes/vong4_review.md` (V4-xx).
  - Nhóm [n] và K*: thông tin thư mục đã có trong phiếu đọc.
  - Nhóm V4-xx: thông tin lấy từ trang đầu PDF, **chưa** xác minh qua Crossref.
- **Bài survey / tổng quan:**
  - K05 (Li 2022) và K06 (Minaee 2021) là survey đúng nghĩa.
  - V4-12 (Zhao 2023) là bài tổng quan về Transformer.
  - V4-09 (Luo 2023) là bài phổ biến kiến thức, không có thực nghiệm.

## 2. Bảng tên đề xuất (STT theo năm tăng dần; cùng năm thì theo mã cũ)

Quy ước tên: `NN_YYYY_[SURVEY_]TenNgan.pdf`. Tên chỉ dùng ký tự ASCII và gạch nối, không dấu cách, không ngoặc vuông.

| STT | Năm | Mã cũ | Tên file hiện tại | Tên mới đề xuất | Survey |
|---|---|---|---|---|---|
| 01 | 2007 | [1] | `[1] VN-TextClassification-Comparative-hoang2007.pdf` | `01_2007_VN-TextClassification-Comparative.pdf` | |
| 02 | 2009 | [2] | `[2] VN-TextCategorization-Syllable-nguyen2009.pdf` | `02_2009_VN-TextCategorization-Syllable.pdf` | |
| 03 | 2013 | K21 | `Paper_KDD_Data/21.pdf` | `03_2013_VNLP-Vietnamese-NLP-Framework.pdf` | |
| 04 | 2015 | V4-11 | `Topic2Vec- Learning Distributed Representations of Topics.pdf` | `04_2015_Topic2Vec.pdf` | |
| 05 | 2016 | V4-01 | `A Study of Chinese Document Representation and Classification with Word2vec.pdf` | `05_2016_Chinese-DocRepresentation-Word2vec.pdf` | |
| 06 | 2017 | [3] | `[3] VN-NewsClassification-KEBoW-NN-van2017.pdf` | `06_2017_VN-NewsClassification-KEBoW-NN.pdf` | |
| 07 | 2018 | [13] | `[13] Tran2Vec-nguyen2018.pdf` | `07_2018_Trans2Vec.pdf` | |
| 08 | 2019 | [4] | `[4] VNNews01-MultipleClassifier-duong2019.pdf` | `08_2019_VNNews01-MultipleClassifier.pdf` | |
| 09 | 2020 | [5] | `[5] VN-KeywordsClassification-TextRank-huynh2020.pdf` | `09_2020_VN-KeywordsClassification-TextRank.pdf` | |
| 10 | 2020 | [6] | `[6] RoBERTa-VN-HateSpeech-pham2020.pdf` | `10_2020_RoBERTa-VN-HateSpeech.pdf` | |
| 11 | 2020 | V4-02 | `Automatic Fake News Detection with Pre-trained Transformer Model.pdf` | `11_2020_FakeNews-PretrainedTransformer.pdf` | |
| 12 | 2020 | V4-13 | `Vietnamese Facebook Posts Classification using  Fine-Tuning BERT.pdf` | `12_2020_VN-FacebookPosts-FineTuneBERT.pdf` | |
| 13 | 2021 | [7] | `[7] NN-FeatureExtraction-VN-TC-vinh2021.pdf` | `13_2021_NN-FeatureExtraction-VN-TC.pdf` | |
| 14 | 2021 | K06 | `Paper_KDD_Data/06.pdf` | `14_2021_SURVEY_DL-TextClassification-Review.pdf` | ✔ |
| 15 | 2022 | [8] | `[8] WordVector-VN-Sentiment-huong2022.pdf` | `15_2022_WordVector-VN-Sentiment.pdf` | |
| 16 | 2022 | K05 | `Paper_KDD_Data/5.pdf` | `16_2022_SURVEY_TextClassification-Traditional-to-DL.pdf` | ✔ |
| 17 | 2022 | V4-06 | `Predictive intelligence in harmful news identification by BERT-based ensemble learning model with text sentiment analysis.pdf` | `17_2022_HarmfulNews-BERT-Ensemble.pdf` | |
| 18 | 2023 | K30 | `Paper_KDD_Data/30.pdf` | `18_2023_HierGraph-TextClassification-BERT.pdf` | |
| 19 | 2023 | V4-08 | `ROBUST WORD VECTORS- CONTEXT-INFORMED  EMBEDDINGS FOR NOISY TEXTS.pdf` | `19_2023_RoVe-RobustWordVectors.pdf` | |
| 20 | 2023 | V4-09 | `Self-Attention and Transformers- Driving the Evolution of Large Language Models.pdf` | `20_2023_SURVEY_SelfAttention-Transformers-LLM.pdf` | ✔ (tổng quan phổ biến) |
| 21 | 2023 | V4-10 | `Text classification of Chinese news based on multi-scale CNN and LSTM hybrid model.pdf` | `21_2023_ChineseNews-MultiScaleCNN-LSTM.pdf` | |
| 22 | 2023 | V4-12 | `Transformer- A General Framework from Machine Translation to Others.pdf` | `22_2023_SURVEY_Transformer-MT-to-Others.pdf` | ✔ |
| 23 | 2024 | [9] | `[9] DataAugmentation-BERTology-VN-HSD-luu2024.pdf` | `23_2024_DataAugmentation-BERTology-VN-HSD.pdf` | |
| 24 | 2024 | K26 | `Paper_KDD_Data/26.pdf` | `24_2024_FIM-DataHeterogeneity.pdf` | |
| 25 | 2024 | K27 | `Paper_KDD_Data/27.pdf` | `25_2024_DL-VN-TextClassification-VNTC.pdf` | |
| 26 | 2024 | K29 | `Paper_KDD_Data/29.pdf` | `26_2024_LLMEmbed.pdf` | |
| 27 | 2024 | V4-04 | `Incorporating Word Embedding and Hybrid Model Random Forest Softmax Regression for Predicting News Categories.pdf` | `27_2024_RF-Softmax-NewsCategories.pdf` | |
| 28 | 2024 | V4-05 | `News in Vectors- Optimizing News Analysis through Advanced Embeddings and Clustering.pdf` | `28_2024_NewsInVectors-Embeddings-Clustering.pdf` | |
| 29 | 2025 | [10] | `[10] PhoBERT-TopicClassification-Shopee-nguyen2025.pdf` | `29_2025_PhoBERT-TopicClassification-Shopee.pdf` | |
| 30 | 2025 | K25 | `Paper_KDD_Data/25.pdf` | `30_2025_ClosedFrequentItemsets-Theory.pdf` | |
| 31 | 2025 | V4-07 | `Probabilistic Topic Modeling With Transformer Representations.pdf` | `31_2025_TNTM-TopicModeling-Transformer.pdf` | |
| 32 | 2026 | V4-03 | `Chinese and Vietnamese bilingual news topic discovery via association graph clustering.pdf` | `32_2026_CN-VN-BilingualNewsTopic.pdf` | |
| — | 2023 | K30 (bản trùng) | `Paper_KDD_Data/31.pdf` | xử lý theo Q-P4 | |

**Ghi chú về năm:**
- V4-02 là bài ICPR 2020 Workshops, nhưng tập LNCS 12667 in năm 2021. Bảng dùng 2020 theo năm hội nghị.
- V4-03 ghi năm 2026 theo số tạp chí *Front. Comput. Sci.* 20(9).
- Các năm của nhóm V4 chưa xác minh qua Crossref. Nếu cần, tôi tra Crossref trước khi đổi tên.

## 3. Các bước (sau khi duyệt)

1. Ghi file ánh xạ `contexte/survey-notes/papers_index.md`, gồm STT · năm · mã cũ · tên cũ · tên mới · survey · phiếu đọc. Đây là danh mục để tra cứu, đồng thời là căn cứ để hoàn tác.
2. Đổi tên bằng `mv` (không chép, không xóa). Chạy lại script đếm và đối chiếu: đủ 32 file, kích thước giữ nguyên.
3. Cập nhật đường dẫn trong các file đang trỏ tới tên cũ:
   - Các phiếu đọc K*, `13_trans2vec_nguyen2018.md`.
   - `README.md`, `candidates.md`, `supplementary.md`, `vong4_review.md`.
   - `MAP.md`, `WORKTREE.md`.
   - `KE_HOACH_SURVEY_v3.md` (chỉ ghi chú, không sửa bản v2 `KE_HOACH_SURVEY.md`).
4. **Không đổi** mã trích dẫn ([1]–[13], K*, V4-xx) và khóa `refs.tsv` (`hoang2007`…), vì survey và báo cáo đang dùng các mã này. Số thứ tự mới chỉ là số của file.
5. Thêm ngoại lệ vào `CLAUDE.md` quy tắc 3: "trừ việc đổi tên PDF trong `sources/papers/` theo `papers_index.md` (25/10)".
6. Cập nhật `PLAN.md`.

## 4. Kiểm tra

- `ls sources/papers` ra đúng 32 tên mới (thêm `31.pdf` nếu giữ lại); `shasum` trước và sau giống nhau.
- `grep` không còn đường dẫn PDF cũ trong `contexte/`, `MAP.md`, `WORKTREE.md` (trừ cột "tên cũ" của `papers_index.md` và bản v2 không được sửa).

## 5. Câu hỏi cần anh/chị chốt

| # | Câu hỏi | Đề xuất |
|---|---|---|
| Q-P1 | Cho phép đổi tên trong `sources/papers/` (ngoại lệ của quy tắc "chỉ đọc" và Q3 ngày 22/10)? | Có, kèm file ánh xạ để hoàn tác |
| Q-P2 | STT xếp theo năm tăng dần (như bảng) hay theo nhóm cũ ([1]–[13] → K* → V4)? | Theo năm: đọc tên file là thấy tiến trình nghiên cứu |
| Q-P3 | Gộp 9 file trong `Paper_KDD_Data/` ra gốc `sources/papers/` cho cùng một dãy STT? | Có; xóa thư mục rỗng sau khi gộp |
| Q-P4 | `31.pdf` (bản trùng của `30.pdf`)? | Chuyển vào `sources/papers/_trung_lap/31.pdf`, không xóa |
| Q-P5 | V4-09 (bài phổ biến kiến thức, không thực nghiệm) có gắn nhãn SURVEY không? | Có, nhưng ghi rõ "tổng quan phổ biến" trong `papers_index.md` |

## 6. Kết quả (25/10)

- Đổi tên 32 file và chuyển `31.pdf` vào `_trung_lap/`. Thư mục `Paper_KDD_Data/` đã rỗng nên đã xóa.
- Mã băm SHA-256 của 33 file giống nhau trước và sau khi đổi tên: nội dung không đổi.
- Danh mục và bảng hoàn tác: `contexte/survey-notes/papers_index.md`.
- Đường dẫn đã cập nhật trong 19 phiếu đọc, `survey-notes/README.md`, `vong4_review.md`, `MAP.md`.
- **Chưa cập nhật:** `KE_HOACH_SURVEY_v3.md` (file bị khóa ghi trên đĩa; ghi chú Q3 cần thêm tay) và `KE_HOACH_SURVEY.md` (bản v2, theo luật không sửa). Hai file này giữ tên cũ như lịch sử.
- Không sửa: `refs.tsv`, `livrables/`.
