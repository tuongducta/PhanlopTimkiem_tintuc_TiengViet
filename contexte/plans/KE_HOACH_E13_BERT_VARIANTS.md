# Kế hoạch E13: các biến thể BERT trên VNTC-10, so với BERT gốc, và thử cải tiến

Trạng thái: **xong S0–S4** (12/11/2026), kết quả ở `RESULTS.md` Mục 11. ViDeBERTa không dùng được (Mục 8). Người dùng duyệt: chạy từng mô hình để có bảng so sánh trước, cải tiến (S3) làm sau.

Nhật ký:
- S0 xong (10/11): tách từ PhoBERT bằng pyvi trên văn bản gốc mất 210 s. Chạy thử 300 bài mỗi mô hình (`results/e13_bert_variants.json`, khóa `smoke`). **Lỗi đã sửa:** viBERT và vELECTRA không có `tokenizer_config.json` nên tokenizer mặc định chuyển chữ thường và bỏ dấu ("giá vàng" → "gia van ##g"); đã đặt `do_lower_case=False, strip_accents=False`. viBERT tách token giống hệt mBERT (dùng chung từ vựng).
- Ước tính trích vector: M0 39, M1 18, M2 35, M3 22, M4 38, M5 36, **M6 142 phút** (DeBERTa chậm trên MPS). Tổng 5,5 giờ vượt ngưỡng 5 giờ, nên chạy M0–M5 trước, M6 chạy sau (người dùng duyệt 10/11), log `e13_run_m6.log`.
- Mã: `src/experiments/run_e13_bert_variants.py`, `run_e13_segment.py`. Log: `src/experiments/e13_run.log`.

## 1. Câu hỏi
1. Trên cùng train/test VNTC-10 và cùng giao thức E10/E11, mỗi biến thể BERT hơn hay kém **BERT gốc** bao nhiêu Macro-F1? Chênh lệch có ý nghĩa thống kê không?
2. Có cấu hình nào vượt **mọi** biến thể (kể cả biến thể tốt nhất) không?

"BERT gốc" ở đây là `bert-base-multilingual-cased` (mBERT). Bản BERT tiếng Anh không có từ vựng tiếng Việt nên không phải mốc hợp lý.

## 2. Danh sách mô hình (đã kiểm tra trên Hugging Face 10/11: đều công khai, không gated)
| Mã | Mô hình | Kiến trúc | Đầu vào | max_len | Giấy phép |
|---|---|---|---|---|---|
| M0 | `google-bert/bert-base-multilingual-cased` (**BERT gốc**) | BERT | văn bản gốc | 512 | Apache-2.0 |
| M1 | `distilbert/distilbert-base-multilingual-cased` | DistilBERT, 6 lớp | văn bản gốc | 512 | Apache-2.0 |
| M2 | `FacebookAI/xlm-roberta-base` | RoBERTa đa ngữ | văn bản gốc | 512 | MIT |
| M3 | `vinai/phobert-base-v2` | RoBERTa tiếng Việt | **văn bản đã tách từ** | **256** | AGPL-3.0 |
| M4 | `FPTAI/vibert-base-cased` | BERT tiếng Việt | văn bản gốc | 512 | không ghi |
| M5 | `FPTAI/velectra-base-discriminator-cased` | ELECTRA tiếng Việt | văn bản gốc | 512 | không ghi |
| M6 | `Fsoft-AIC/videberta-base` | DeBERTa-v3 tiếng Việt | văn bản gốc | 512 | không ghi |
| M7 | BamiBERT | RoBERTa tiếng Việt | văn bản gốc | 512 | **dùng lại vector E10, không chạy lại** |

Không đưa vào: ViSoBERT (cần cài `sentencepiece`; mô hình cho mạng xã hội, lệch miền tin tức). Nếu anh/chị muốn thì hỏi cài riêng.

Tải về khoảng **4–5 GB** vào `~/.cache/huggingface` (không vào repo).

## 3. Giao thức (giữ nguyên E10/E11 để so được)
- Môi trường `.venv-bert` có sẵn (torch 2.15, transformers 5.5.0). Không cài thêm thư viện.
- Mean pooling lớp cuối, chuẩn hóa L2. Vector lưu ở `src/system/models/bert_variants/<mã>.npy` (đã nằm ngoài git, ~260 MB mỗi mô hình).
- Bộ phân loại: LR, chọn C trong {0,1; 1; 10; 100} bằng 3-fold CV trên train (`random_state=0`); test chỉ để chấm. Báo Accuracy, P, R, Macro-F1, nDCG@10 (cùng 1.000 truy vấn).
- So với M0: hiệu Macro-F1 kèm bootstrap ghép cặp 1.000 lần, CI 95%.
- Ghi thời gian trích vector thật, thiết bị MPS, batch, tỉ lệ bài bị cắt.
- PhoBERT (M3): tách từ lại trên **văn bản gốc** bằng pyvi để giữ chữ hoa và dấu câu (cột `word` đã bỏ cả hai). Mô hình này chỉ nhận 256 token nên bị bất lợi; ghi rõ khi so.

## 4. Các bước
| Bước | Việc | Ước tính |
|---|---|---|
| S0 | Chạy thử 500 bài cho từng mô hình: tải được, tokenizer chạy, đo tốc độ. Nếu tổng S1 dự kiến > 5 giờ thì dừng và hỏi | 15 phút |
| S1 | Trích vector M0–M6 cho 84.132 bài, chạy nền, chạy tiếp được sau lỗi (mô hình nào xong thì bỏ qua) | ~3–4 giờ trên GPU M3 Pro |
| S2 | Đánh giá M0–M7 theo Mục 3, bảng so với M0 | 20 phút CPU |
| S3 | Cải tiến (Mục 5) | 30–60 phút |
| S4 | Ghi `src/experiments/results/e13_bert_variants.json`, `RESULTS.md` Mục 11, cập nhật `PLAN.md` | |

Không fine-tune trong đợt này: mỗi mô hình mất ~2,6 giờ và lần fine-tune BamiBERT trước đã hết bộ nhớ. Nếu cần, làm sau cho 1–2 mô hình tốt nhất và hỏi riêng.

## 5. Hướng cải tiến (S3), mọi lựa chọn bằng CV trên train
| Mã | Cách | Vì sao có thể giúp |
|---|---|---|
| C1 | **Cắt đầu + đuôi** (128 token đầu + 382 token cuối) cho 2 biến thể tốt nhất | 44,9% bài dài hơn 512 token; Sun và cs. (2019) báo cách này tốt hơn chỉ lấy đầu bài |
| C2 | **Kết hợp muộn TF-IDF + biến thể tốt nhất** (trung bình hình học xác suất, trọng số theo OOF), như E11 | E11 đã cho 0,914 với BamiBERT, hơn mọi mô hình đơn |
| C3 | **Kết hợp nhiều biến thể**: TF-IDF + 2–3 biến thể bổ sung nhau nhất (chọn theo OOF) | Các mô hình học từ dữ liệu khác nhau thì lỗi ít trùng nhau |

Kết luận "cải tiến được" chỉ khi CI 95% của hiệu so với biến thể tốt nhất nằm hẳn trên 0.

## 6. Không làm
Không sửa mô hình, CSDL, Streamlit, survey, báo cáo, slide hay bài `paper_cat`. Không chạm kết quả E10, E11. Đưa vào đâu do anh/chị quyết định sau khi có số.

## 7. Rủi ro
| Rủi ro | Cách xử lý |
|---|---|
| MPS thiếu bộ nhớ | Giảm batch 16 → 8; không đổi max_len mà không ghi lại |
| Vector cố định bất lợi cho mô hình không học biểu diễn câu (ELECTRA, DeBERTa) | Ghi rõ: thứ hạng ở đây có thể khác thứ hạng khi fine-tune |
| Giấy phép AGPL (PhoBERT-v2), viBERT/vELECTRA/ViDeBERTa không ghi giấy phép | Chỉ dùng cho nghiên cứu trong bài tập; anh/chị cân nhắc trước khi công bố |
| E12 (PhoNER) đang ghi "đang chạy" nhưng không còn tiến trình (log dừng ở epoch 7, lr 1e-5) | Không đụng E12; hai việc dùng chung GPU nên chạy lần lượt |

## 8. Kết quả tạm M0–M5, M7 (11/11, số gốc `results/e13_bert_variants.json`, khóa `evaluate`, `vs_M0`)
LR, C chọn bằng 3-fold CV; so với M0 bằng bootstrap ghép cặp 1.000 lần.

| Mã | Mô hình | C | Macro-F1 test | so với M0 [CI 95%] | nDCG@10 | Trích vector |
|---|---|---|---|---|---|---|
| M3 | PhoBERT-base-v2 (256) | 10 | 0,882 | +0,021 [+0,018; +0,025] | 0,820 | không đo được (máy ngủ giữa chừng) |
| M7 | BamiBERT (vector E10) | 100 | 0,879 | +0,018 [+0,015; +0,022] | 0,820 | 2.035 s (E10) |
| M4 | viBERT | 10 | 0,876 | +0,016 [+0,012; +0,019] | 0,819 | 2.083 s |
| M0 | **mBERT (BERT gốc)** | 100 | 0,861 | — | 0,795 | 2.079 s |
| M5 | vELECTRA | 100 | 0,846 | −0,015 [−0,018; −0,011] | 0,615 | 1.984 s |
| M1 | DistilmBERT | 100 | 0,843 | −0,018 [−0,022; −0,015] | 0,744 | 1.078 s |
| M2 | XLM-R base | 100 | 0,841 | −0,020 [−0,023; −0,016] | 0,807 | 2.019 s |

- Lệnh chờ xếp hàng bị lỗi (`pgrep -f` khớp chính nó) nên M6 và S3 chưa chạy theo lịch; đã dừng và chạy thẳng (11/11) bọc `caffeinate -i`.
- BamiBERT C=100 cho 0,879 (E11 bước 1: 0,881, lưới khác); C=1 cho 0,870, khớp E10.
- 11–12/11: lần trích M6 đầu tiên (7.718 s) có 29/84.132 vector NaN. Nguyên nhân: checkpoint ViDeBERTa lưu fp16 nên transformers 5 nạp fp16, lớp cuối tràn số (cả trên CPU). Các mô hình khác nạp fp32 (đã kiểm tra), kết quả M0–M5, M7 không bị ảnh hưởng. Đã ép `dtype=torch.float32`, kiểm tra 29 bài đó hết NaN, chuyển bản cũ sang `M6fp16_*` và khóa `extract_M6_fp16_invalid`, trích lại toàn bộ M6. `evaluate` nay dừng nếu vector có NaN.
- 12/11: M6 fp32 cho Macro-F1 0,370. Thử mẫu 1.000/1.000: `weight` 0,116, `weight + _weight` 0,095, mBERT 0,814 → loại M6, ghi khóa `M6_invalid` trong JSON. Không đào sâu thêm.
- 12/11: S3 xong (8 phút CPU). C1 chạy cho PhoBERT và viBERT (2 biến thể CV cao nhất). C3 chọn theo OOF: Macro-F1 test 0,914, hơn biến thể tốt nhất +0,031 [+0,028; +0,033], hơn TF-IDF +0,008 [+0,006; +0,010]. Chi tiết: `RESULTS.md` Mục 11.
