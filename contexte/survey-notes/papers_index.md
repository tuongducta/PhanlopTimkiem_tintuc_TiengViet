# Danh mục tài liệu nghiên cứu (`sources/papers/`)

**Cập nhật:** 25/10/2026. Kế hoạch: `contexte/plans/KE_HOACH_DOI_TEN_PAPERS.md`.

- Tên file có dạng `STT_Năm_[SURVEY_]TênNgắn.pdf`.
- STT xếp theo nhóm cũ: [1]–[10] và [13] giữ đúng số trích dẫn; số 11, 12 bỏ trống vì không có file; K* đánh từ 14 đến 21; V4-xx từ 22 đến 34.
- 35–66 (thêm 25/10): mã D-xx, với xx là số thứ tự trong danh sách tải `scripts/tai-bai-nghien-cuu.sh`. Bản gốc vẫn nằm ở `~/Downloads/BaiNghienCuu_Trans2Vec/`. Xem Mục 2.
- Mã trích dẫn ([n], K*, V4-xx) và khóa trong `refs.tsv` **không đổi**.
- `SURVEY` đánh dấu bài survey hoặc tổng quan. Bài 30 (V4-09) chỉ là tổng quan phổ biến, không có thực nghiệm.
- Năm của nhóm V4-xx đã xác minh qua Crossref ngày 25/10 (Mục 4). Bài 23 và 25 đã đổi năm theo Crossref.
- Bản trùng `Paper_KDD_Data/31.pdf` (giống hệt bài 21) chuyển vào `sources/papers/_trung_lap/31.pdf`.
- Cột "Tên cũ" dùng để hoàn tác: `mv "sources/papers/<tên mới>" "sources/papers/<tên cũ>"`.

| STT | Năm | Mã | Survey | Tên mới | Tên cũ | Phiếu đọc |
|---|---|---|---|---|---|---|
| 01 | 2007 | [1] |  | `01_2007_VN-TextClassification-Comparative.pdf` | `[1] VN-TextClassification-Comparative-hoang2007.pdf` | [01_comparative_hoang2007.md](01_comparative_hoang2007.md) |
| 02 | 2009 | [2] |  | `02_2009_VN-TextCategorization-Syllable.pdf` | `[2] VN-TextCategorization-Syllable-nguyen2009.pdf` | [02_syllable_nguyen2009.md](02_syllable_nguyen2009.md) |
| 03 | 2017 | [3] |  | `03_2017_VN-NewsClassification-KEBoW-NN.pdf` | `[3] VN-NewsClassification-KEBoW-NN-van2017.pdf` | [03_kebow_van2017.md](03_kebow_van2017.md) |
| 04 | 2019 | [4] |  | `04_2019_VNNews01-MultipleClassifier.pdf` | `[4] VNNews01-MultipleClassifier-duong2019.pdf` | [04_vnnews01_duong2019.md](04_vnnews01_duong2019.md) |
| 05 | 2020 | [5] |  | `05_2020_VN-KeywordsClassification-TextRank.pdf` | `[5] VN-KeywordsClassification-TextRank-huynh2020.pdf` | [05_textrank_huynh2020.md](05_textrank_huynh2020.md) |
| 06 | 2020 | [6] |  | `06_2020_RoBERTa-VN-HateSpeech.pdf` | `[6] RoBERTa-VN-HateSpeech-pham2020.pdf` | [06_roberta_hsd_pham2020.md](06_roberta_hsd_pham2020.md) |
| 07 | 2021 | [7] |  | `07_2021_NN-FeatureExtraction-VN-TC.pdf` | `[7] NN-FeatureExtraction-VN-TC-vinh2021.pdf` | [07_nn_feature_vinh2021.md](07_nn_feature_vinh2021.md) |
| 08 | 2022 | [8] |  | `08_2022_WordVector-VN-Sentiment.pdf` | `[8] WordVector-VN-Sentiment-huong2022.pdf` | [08_wordvector_huong2022.md](08_wordvector_huong2022.md) |
| 09 | 2024 | [9] |  | `09_2024_DataAugmentation-BERTology-VN-HSD.pdf` | `[9] DataAugmentation-BERTology-VN-HSD-luu2024.pdf` | [09_eda_bertology_luu2024.md](09_eda_bertology_luu2024.md) |
| 10 | 2025 | [10] |  | `10_2025_PhoBERT-TopicClassification-Shopee.pdf` | `[10] PhoBERT-TopicClassification-Shopee-nguyen2025.pdf` | [10_phobert_topic_nguyen2025.md](10_phobert_topic_nguyen2025.md) |
| 13 | 2018 | [13] |  | `13_2018_Trans2Vec.pdf` | `[13] Tran2Vec-nguyen2018.pdf` | [13_trans2vec_nguyen2018.md](13_trans2vec_nguyen2018.md) |
| 14 | 2022 | K05 | ✔ | `14_2022_SURVEY_TextClassification-Traditional-to-DL.pdf` | `Paper_KDD_Data/5.pdf` | [K05_survey_li2022.md](K05_survey_li2022.md) |
| 15 | 2021 | K06 | ✔ | `15_2021_SURVEY_DL-TextClassification-Review.pdf` | `Paper_KDD_Data/06.pdf` | [K06_survey_minaee2021.md](K06_survey_minaee2021.md) |
| 16 | 2013 | K21 |  | `16_2013_VNLP-Vietnamese-NLP-Framework.pdf` | `Paper_KDD_Data/21.pdf` | [K21_vnlp_le2013.md](K21_vnlp_le2013.md) |
| 17 | 2025 | K25 |  | `17_2025_ClosedFrequentItemsets-Theory.pdf` | `Paper_KDD_Data/25.pdf` | [K25_closedfi_zhang2025.md](K25_closedfi_zhang2025.md) |
| 18 | 2024 | K26 |  | `18_2024_FIM-DataHeterogeneity.pdf` | `Paper_KDD_Data/26.pdf` | [K26_fim_heterogeneity_trasierras2024.md](K26_fim_heterogeneity_trasierras2024.md) |
| 19 | 2024 | K27 |  | `19_2024_DL-VN-TextClassification-VNTC.pdf` | `Paper_KDD_Data/27.pdf` | [K27_dl_vntc_hien2024.md](K27_dl_vntc_hien2024.md) |
| 20 | 2024 | K29 |  | `20_2024_LLMEmbed.pdf` | `Paper_KDD_Data/29.pdf` | [K29_llmembed_liu2024.md](K29_llmembed_liu2024.md) |
| 21 | 2023 | K30 |  | `21_2023_HierGraph-TextClassification-BERT.pdf` | `Paper_KDD_Data/30.pdf` | [K30_hiergraph_onan2023.md](K30_hiergraph_onan2023.md) |
| 22 | 2016 | V4-01 |  | `22_2016_Chinese-DocRepresentation-Word2vec.pdf` | `A Study of Chinese Document Representation and Classification with Word2vec.pdf` | [vong4_review.md](vong4_review.md) |
| 23 | 2021 | V4-02 |  | `23_2021_FakeNews-PretrainedTransformer.pdf` | `Automatic Fake News Detection with Pre-trained Transformer Model.pdf` | [vong4_review.md](vong4_review.md) |
| 24 | 2026 | V4-03 |  | `24_2026_CN-VN-BilingualNewsTopic.pdf` | `Chinese and Vietnamese bilingual news topic discovery via association graph clustering.pdf` | [vong4_review.md](vong4_review.md) |
| 25 | 2023 | V4-04 |  | `25_2023_RF-Softmax-NewsCategories.pdf` | `Incorporating Word Embedding and Hybrid Model Random Forest Softmax Regression for Predicting News Categories.pdf` | [vong4_review.md](vong4_review.md) |
| 26 | 2024 | V4-05 |  | `26_2024_NewsInVectors-Embeddings-Clustering.pdf` | `News in Vectors- Optimizing News Analysis through Advanced Embeddings and Clustering.pdf` | [vong4_review.md](vong4_review.md) |
| 27 | 2022 | V4-06 |  | `27_2022_HarmfulNews-BERT-Ensemble.pdf` | `Predictive intelligence in harmful news identification by BERT-based ensemble learning model with text sentiment analysis.pdf` | [vong4_review.md](vong4_review.md) |
| 28 | 2025 | V4-07 |  | `28_2025_TNTM-TopicModeling-Transformer.pdf` | `Probabilistic Topic Modeling With Transformer Representations.pdf` | [vong4_review.md](vong4_review.md) |
| 29 | 2023 | V4-08 |  | `29_2023_RoVe-RobustWordVectors.pdf` | `ROBUST WORD VECTORS- CONTEXT-INFORMED  EMBEDDINGS FOR NOISY TEXTS.pdf` | [vong4_review.md](vong4_review.md) |
| 30 | 2023 | V4-09 | ✔ | `30_2023_SURVEY_SelfAttention-Transformers-LLM.pdf` | `Self-Attention and Transformers- Driving the Evolution of Large Language Models.pdf` | [vong4_review.md](vong4_review.md) |
| 31 | 2023 | V4-10 |  | `31_2023_ChineseNews-MultiScaleCNN-LSTM.pdf` | `Text classification of Chinese news based on multi-scale CNN and LSTM hybrid model.pdf` | [vong4_review.md](vong4_review.md) |
| 32 | 2015 | V4-11 |  | `32_2015_Topic2Vec.pdf` | `Topic2Vec- Learning Distributed Representations of Topics.pdf` | [vong4_review.md](vong4_review.md) |
| 33 | 2023 | V4-12 | ✔ | `33_2023_SURVEY_Transformer-MT-to-Others.pdf` | `Transformer- A General Framework from Machine Translation to Others.pdf` | [vong4_review.md](vong4_review.md) |
| 34 | 2020 | V4-13 |  | `34_2020_VN-FacebookPosts-FineTuneBERT.pdf` | `Vietnamese Facebook Posts Classification using  Fine-Tuning BERT.pdf` | [vong4_review.md](vong4_review.md) |
| — | 2023 | K30 (trùng) | | `_trung_lap/31.pdf` | `Paper_KDD_Data/31.pdf` | [K30_hiergraph_onan2023.md](K30_hiergraph_onan2023.md) |

## 2. Bài tải thêm ngày 25/10/2026 (35–66)

- Nguồn: `scripts/tai-bai-nghien-cuu.sh` (truy cập mở), chép vào đây, mã băm khớp từng file.
- Năm lấy từ trang đầu PDF (dòng arXiv hoặc tên tạp chí, hội nghị), chưa xác minh qua Crossref. Với arXiv, dùng năm của phiên bản v1.
- **Không đưa vào:** 2 file ZIP mã nguồn Trans2Vec, Sqn2Vec, vì đã có ở `sources/repos/`. Ba bài tải lỗi: D28 ViHateT5, D44 TextRank+Jaccard (nhiều khả năng trùng [5]), D50 Automatic Classification for Vietnamese News.

| STT | Năm | Mã | Tên file | Tên file tải về | Ghi chú |
|---|---|---|---|---|---|
| 35 | 2020 | D05 | `35_2020_Mobility-BehavioralRepresentations.pdf` | `05_Learning_Behavioral_Representations_of_Human_Mobility.pdf` | SIGSPATIAL 2020; trích dẫn Sqn2Vec |
| 36 | 2020 | D06 | `36_2020_ReferenceBased-SequenceClassification.pdf` | `06_Reference_Based_Sequence_Classification.pdf` | IEEE Access 2020; trích dẫn Sqn2Vec |
| 37 | 2006 | D13 | `37_2006_VN-FrequentSets-AssocRules-TextClassification.pdf` | `13_Research_on_Application_of_Frequent_Sets_and_Association_Rules_to_Sema.pdf` | Đỗ Phúc, Tạp chí Phát triển KH&CN 9(2), 2006; bản scan; = S12 trong supplementary.md |
| 38 | 2016 | D15 | `38_2016_Doc2Vec-EmpiricalEvaluation.pdf` | `15_An_Empirical_Evaluation_of_doc2vec_with_Practical_Insights_into_Docume.pdf` | arXiv 1607.05368 |
| 39 | 2014 | D16 | `39_2014_Doc2Vec-ParagraphVector.pdf` | `16_Distributed_Representations_of_Sentences_and_Documents_Doc2Vec.pdf` | ICML 2014 |
| 40 | 2013 | D17 | `40_2013_Word2Vec.pdf` | `17_Efficient_Estimation_of_Word_Representations_in_Vector_Space_Word2Vec.pdf` | arXiv 1301.3781 |
| 41 | 2026 | D18 | `41_2026_BamiBERT.pdf` | `18_BamiBERT_A_New_BERT_based_Language_Model_for_Vietnamese.pdf` | arXiv 2607.02259 |
| 42 | 2026 | D19 | `42_2026_VN-MTEB.pdf` | `19_VN_MTEB_Vietnamese_Massive_Text_Embedding_Benchmark.pdf` | Findings EACL 2026 (arXiv 2507.21500, 2025); đổi tên 2025 → 2026 sau khi xác minh Crossref |
| 43 | 2025 | D20 | `43_2025_VN-InformationRetrieval-Embedding.pdf` | `20_Advancing_Vietnamese_Information_Retrieval_with_Learning_Objective_and.pdf` | arXiv 2503.07470 |
| 44 | 2025 | D21 | `44_2025_VMLU-Benchmark.pdf` | `21_VMLU_Benchmarks_A_comprehensive_benchmark_toolkit_for_Vietnamese_LLMs.pdf` | ACL 2025 |
| 45 | 2024 | D22 | `45_2024_VLUE-Benchmark.pdf` | `22_VLUE_A_New_Benchmark_and_Multi_task_Knowledge_Transfer_Learning_for_Vi.pdf` | Findings NAACL 2024 |
| 46 | 2024 | D23 | `46_2024_VN-RAG-LLM.pdf` | `23_Towards_Comprehensive_Vietnamese_Retrieval_Augmented_Generation_and_La.pdf` | arXiv 2403.01616 |
| 47 | 2023 | D24 | `47_2023_ViSoBERT.pdf` | `24_ViSoBERT_A_Pre_Trained_Language_Model_for_Vietnamese_Social_Media_Text.pdf` | arXiv 2310.11166 |
| 48 | 2023 | D25 | `48_2023_ViDeBERTa.pdf` | `25_ViDeBERTa_A_powerful_pre_trained_language_model_for_Vietnamese.pdf` | arXiv 2301.10439 |
| 49 | 2022 | D26 | `49_2022_ViT5.pdf` | `26_ViT5_Pretrained_Text_to_Text_Transformer_for_Vietnamese_Language_Gener.pdf` | NAACL SRW 2022 |
| 50 | 2020 | D27 | `50_2020_PhoBERT.pdf` | `27_PhoBERT_Pre_trained_language_models_for_Vietnamese.pdf` | Findings EMNLP 2020 (arXiv 2003.00744) |
| 51 | 2026 | D29 | `51_2026_DecisionModels-Transfer-VN.pdf` | `29_How_Well_Do_Decision_Models_Transfer_to_Vietnamese_An_Empirical_Study.pdf` | arXiv 2610.31422 |
| 52 | 2026 | D30 | `52_2026_VietJobs-Dataset.pdf` | `30_VietJobs_A_Vietnamese_Job_Advertisement_Dataset.pdf` | arXiv 2603.05262 |
| 53 | 2025 | D32 | `53_2025_VN-TextSegmentation-MRC-Dataset.pdf` | `32_A_Vietnamese_Dataset_for_Text_Segmentation_and_Multiple_Choices_Readin.pdf` | arXiv 2506.15978 |
| 54 | 2025 | D33 | `54_2025_VietBinoculars.pdf` | `33_VietBinoculars_A_Zero_Shot_Approach_for_Detecting_Vietnamese_LLM_Gener.pdf` | arXiv 2509.26189 (v1 09/2025, v2 10/2026) |
| 55 | 2024 | D35 | `55_2024_VN-AIGeneratedText-Detection.pdf` | `35_Vietnamese_AI_Generated_Text_Detection.pdf` | arXiv 2405.03206 |
| 56 | 2023 | D37 | `56_2023_VN-FakeNews-Detection.pdf` | `37_Detecting_Vietnamese_fake_news.pdf` | CTU J. Innov. Sustain. Dev. 15 (ISDS), 2023 |
| 57 | 2022 | D39 | `57_2022_SMTCE-SocialMedia-TextClassification.pdf` | `39_SMTCE_A_Social_Media_Text_Classification_Evaluation_Benchmark_and_BERT.pdf` | arXiv 2209.10482 |
| 58 | 2021 | D43 | `58_2021_VN-NewsArticles-NN.pdf` | `43_Vietnamese_News_Articles_Classification_Using_Neural_Networks.pdf` | Vinh & Kha, J. Adv. Inf. Technol. 12(4), 2021; cùng tác giả [7] nhưng khác bài |
| 59 | 2020 | D47 | `59_2020_Ensemble-MultipleNN.pdf` | `47_A_Simple_and_Efficient_Ensemble_Classifier_Combining_Multiple_Neural_N.pdf` | arXiv 2009.13060 |
| 60 | 2018 | D48 | `60_2018_NN-SentenceClassification-Comparative.pdf` | `48_A_Comparative_Study_of_Neural_Network_Models_for_Sentence_Classificati.pdf` | arXiv 1810.01656 |
| 61 | 2016 | D49 | `61_2016_VN-ImplicitFeedback-UserProfile.pdf` | `49_Implicit_Feedback_Mechanism_to_Manage_User_Profile_Applied_in_Vietname.pdf` | Vol. 5, No. 4, 07/2016 |
| 62 | 2015 | D51 | `62_2015_VN-Sentiment-TermFeatureSelection.pdf` | `51_Vietnamese_Sentiment_Analysis_Based_on_Term_Feature_Selection_Approach.pdf` | KICSS 2015 |
| 63 | 2013 | D52 | `63_2013_VN-WebDocument-Classification-LDA.pdf` | `52_Classification_of_Vietnamese_Web_Document.pdf` | Tạp chí KH&CN 51(6), 2013 |
| 64 | 2026 | D53 | `64_2026_VN-NewsSynthesis-PhoBERT-LLM.pdf` | `53_Research_and_development_of_a_multi_source_Vietnamese_news_synthesis_a.pdf` | CHỈ CÓ TÓM TẮT 1 trang (kho ICTU); năm theo ngày đăng kho 05/2026, chưa xác minh |
| 65 | 2026 | D54 | `65_2026_VN-TextClassification-NLP-Techniques.pdf` | `54_Research_on_some_NLP_techniques_and_application_of_Vietnamese_text_cla.pdf` | CHỈ CÓ TÓM TẮT 1 trang (kho ICTU); năm theo ngày đăng kho 05/2026, chưa xác minh |
| 66 | 2024 | D56 | `66_2024_PhoBERT-Sentiment-PhoneReviews.pdf` | `56_Fine_tuned_PhoBERT_for_sentiment_analysis_of_Vietnamese_phone_reviews.pdf` | CTU J. Innov. Sustain. Dev. 16 (ISDS), 2024 |

## 3. Xác minh năm qua Crossref (25/10/2026)

Cách tra: API `query.bibliographic` theo tiêu đề đầy đủ; một bài được coi là khớp khi tiêu đề giống từ 90% trở lên. Bài nào có bản đăng chính thức thì lấy năm của bản đó.

| STT | Năm trong tên file | Năm Crossref | Nơi công bố, DOI | Kết luận |
|---|---|---|---|---|
| 35 | 2020 | 2020 | Proceedings of the 28th International Conference on Advances, doi 10.1145/3397536.3422255 | khớp |
| 36 | 2020 | 2020 | IEEE Access, doi 10.1109/access.2020.3042757 | khớp |
| 37 | 2006 | không có | Tạp chí Phát triển KH&CN 2006, trước khi có DOI. Năm đối chiếu theo ảnh trang đầu | giữ 2006 (theo PDF) |
| 38 | 2016 | 2016 | Proceedings of the 1st Workshop on Representation Learning f, doi 10.18653/v1/w16-1609 | khớp |
| 39 | 2014 | không có | ICML 2014 (PMLR v32), không có DOI Crossref | giữ 2014 (theo PDF) |
| 40 | 2013 | không có | Bài khớp tiêu đề trên Crossref (doi 10.3126/jiee.v3i1.34327, Bhatta 2020) là bài khác. Word2Vec gốc chỉ có trên arXiv, không có DOI Crossref | giữ 2013 (arXiv) |
| 41 | 2026 | không có | Không tìm thấy trên Crossref (bản arXiv, kho luận văn, hoặc kỷ yếu không có DOI) | giữ 2026 (theo PDF, chưa xác minh) |
| 42 | 2025 | 2026 | Đã đăng Findings EACL 2026, doi 10.18653/v1/2026.findings-eacl.86; arXiv v1 năm 2025 | đã đổi tên thành `42_2026_VN-MTEB.pdf` |
| 43 | 2025 | không có | Không tìm thấy trên Crossref (bản arXiv, kho luận văn, hoặc kỷ yếu không có DOI) | giữ 2025 (theo PDF, chưa xác minh) |
| 44 | 2025 | 2025 | Proceedings of the 63rd Annual Meeting of the Association fo, doi 10.18653/v1/2025.acl-long.563 | khớp |
| 45 | 2024 | 2024 | Findings of the Association for Computational Linguistics: N, doi 10.18653/v1/2024.findings-naacl.15 | khớp |
| 46 | 2024 | không có | Không tìm thấy trên Crossref (bản arXiv, kho luận văn, hoặc kỷ yếu không có DOI) | giữ 2024 (theo PDF, chưa xác minh) |
| 47 | 2023 | 2023 | Proceedings of the 2023 Conference on Empirical Methods in N, doi 10.18653/v1/2023.emnlp-main.315 | khớp |
| 48 | 2023 | 2023 | Findings of the Association for Computational Linguistics: E, doi 10.18653/v1/2023.findings-eacl.79 | khớp |
| 49 | 2022 | 2022 | Proceedings of the 2022 Conference of the North American Cha, doi 10.18653/v1/2022.naacl-srw.18 | khớp |
| 50 | 2020 | 2020 | Findings of the Association for Computational Linguistics: E, doi 10.18653/v1/2020.findings-emnlp.92 | khớp |
| 51 | 2026 | không có | Không tìm thấy trên Crossref (bản arXiv, kho luận văn, hoặc kỷ yếu không có DOI) | giữ 2026 (theo PDF, chưa xác minh) |
| 52 | 2026 | 2026 | Proceedings of the Language Resources and Evaluation Confere, doi 10.63317/2nkvn5bc8dou | khớp |
| 53 | 2025 | 2025 | Proceedings of the 2025 7th International Conference on Big-, doi 10.1145/3778265.3778272 | khớp |
| 54 | 2025 | không có | Không tìm thấy trên Crossref (bản arXiv, kho luận văn, hoặc kỷ yếu không có DOI) | giữ 2025 (theo PDF, chưa xác minh) |
| 55 | 2024 | không có | Không tìm thấy trên Crossref (bản arXiv, kho luận văn, hoặc kỷ yếu không có DOI) | giữ 2024 (theo PDF, chưa xác minh) |
| 56 | 2023 | 2023 | CTU Journal of Innovation and Sustainable Development, doi 10.22144/ctujoisd.2023.033 | khớp |
| 57 | 2022 | không có | Không tìm thấy trên Crossref (bản arXiv, kho luận văn, hoặc kỷ yếu không có DOI) | giữ 2022 (theo PDF, chưa xác minh) |
| 58 | 2021 | 2021 | Journal of Advances in Information Technology, doi 10.12720/jait.12.4.363-369 | khớp |
| 59 | 2020 | không có | Không tìm thấy trên Crossref (bản arXiv, kho luận văn, hoặc kỷ yếu không có DOI) | giữ 2020 (theo PDF, chưa xác minh) |
| 60 | 2018 | 2018 | NICS 2018, doi 10.1109/nics.2018.8606879 (Crossref có thêm một bài ASRU 2015 trùng tên, là bài khác) | khớp |
| 61 | 2016 | 2015 | Crossref ghi issued 2015, nhưng DOI 10.17706/ijcce.2016.5.4.276-285 và trang đầu PDF ghi Vol. 5 No. 4, 07/2016 | giữ 2016; Crossref tự mâu thuẫn |
| 62 | 2015 | không có | Không tìm thấy trên Crossref (bản arXiv, kho luận văn, hoặc kỷ yếu không có DOI) | giữ 2015 (theo PDF, chưa xác minh) |
| 63 | 2013 | 2018 | Khớp tiêu đề tiếng Việt, doi 10.15625/2525-2518/51/6/11629. Crossref ghi 2018 là năm đăng ký DOI muộn; tập 51(6) và ngày nhận bài 2013 | giữ 2013 |
| 64 | 2026 | không có | Không tìm thấy trên Crossref (bản arXiv, kho luận văn, hoặc kỷ yếu không có DOI) | giữ 2026 (theo PDF, chưa xác minh) |
| 65 | 2026 | không có | Không tìm thấy trên Crossref (bản arXiv, kho luận văn, hoặc kỷ yếu không có DOI) | giữ 2026 (theo PDF, chưa xác minh) |
| 66 | 2024 | 2024 | CTU Journal of Innovation and Sustainable Development, doi 10.22144/ctujoisd.2024.322 | khớp |

## 4. Xác minh năm nhóm V4 (22–34) qua Crossref (25/10/2026)

Cách tra: theo DOI ghi trên trang đầu PDF (`vong4_review.md`); bài 22 và 32 tra theo tiêu đề. Tiêu đề khớp 100% ở cả 13 bài.

| STT | Năm cũ trong tên file | Năm Crossref | Nơi công bố, DOI | Kết luận |
|---|---|---|---|---|
| 22 | 2016 | 2016 | ISCID 2016, doi 10.1109/iscid.2016.1075 (DOI trong `vong4_review.md` ghi sai là …2016.74, đã sửa) | khớp |
| 23 | 2020 | 2021 | Lecture Notes in Computer Science, doi 10.1007/978-3-030-68787-8_45 | đổi tên 2020 → 2021 (hội thảo ICPR 2020 Workshops, sách LNCS 12667 in 2021) |
| 24 | 2026 | 2026 | Frontiers of Computer Science, vol. 20, doi 10.1007/s11704-025-41049-1 | khớp |
| 25 | 2024 | 2023 | Multimedia Tools and Applications, vol. 83, doi 10.1007/s11042-023-16491-7 | đổi tên 2024 → 2023 (đăng online 2023; số tạp chí vol. 83 thuộc năm 2024) |
| 26 | 2024 | 2024 | 2024 2nd International Conference on Advancement in Computation &amp;a, doi 10.1109/incacct61598.2024.10551154 | khớp |
| 27 | 2022 | 2022 | Information Processing &amp; Management, vol. 59, doi 10.1016/j.ipm.2022.102872 | khớp |
| 28 | 2025 | 2025 | IEEE Transactions on Neural Networks and Learning Systems, vol. 36, doi 10.1109/tnnls.2025.3538262 | khớp |
| 29 | 2023 | 2023 | Journal of Mathematical Sciences, vol. 273, doi 10.1007/s10958-023-06523-w | khớp |
| 30 | 2023 | 2023 | 2023 IEEE 6th International Conference on Electronic Information and C, doi 10.1109/iceict57916.2023.10245906 | khớp |
| 31 | 2023 | 2023 | Multimedia Tools and Applications, vol. 82, doi 10.1007/s11042-023-14450-w | khớp |
| 32 | 2015 | 2015 | 2015 International Conference on Asian Language Processing (IALP), doi 10.1109/ialp.2015.7451564 | khớp; nơi công bố xác định được là IALP 2015 |
| 33 | 2023 | 2023 | Machine Intelligence Research, vol. 20, doi 10.1007/s11633-022-1393-5 | khớp |
| 34 | 2020 | 2020 | 2020 7th NAFOSTED Conference on Information and Computer Science (NICS, doi 10.1109/nics51282.2020.9335865 | khớp |
