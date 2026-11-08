# Kế hoạch: chạy so sánh BamiBERT trên VNTC-10 (E10)

Trạng thái: B0, B1 xong (02/11), kết quả ở `RESULTS.md` Mục 9. B2 xong một phần (02/11): bị dừng giữa epoch 3 do máy thiếu bộ nhớ; đã chấm checkpoint epoch 2 trên test, xem `RESULTS.md` Mục 9. Batch 16 hết bộ nhớ GPU; batch 8 đo được 8,0 bài/s, ước tính 3,2 giờ huấn luyện.

## 1. Mục tiêu
Trả lời bằng số đo thật: trên đúng tập train/test của VNTC-10, BamiBERT so với Trans2Vec-CAT, JOI và TF-IDF thế nào về phân loại, tìm kiếm và thời gian chạy trên cùng một máy.

## 2. Điều kiện đã kiểm tra (01/11)
| Mục | Kết quả |
|---|---|
| Mô hình | `Qualcomm-AI-Research/BamiBERT`, công khai, không gated, RoBERTa 12 lớp, 768 chiều, tối đa 2048 token, file trọng số 412 MB |
| Giấy phép | BSD-3-Clause-Clear và Qualcomm Responsible AI License. Model card ghi mục đích nghiên cứu và giáo dục. **Chưa đọc được toàn văn giấy phép Qualcomm** (trang cần JavaScript) |
| Trích dẫn | Model card yêu cầu trích dẫn arXiv 2607.02259 khi công bố kết quả |
| Phần cứng | Apple M3 Pro, GPU 14 nhân, RAM 18 GB, còn trống 137 GB. Không có CUDA, chỉ dùng được MPS hoặc CPU |
| Thư viện | `.venv-exp` chưa có `torch`, `transformers` |
| Giới hạn phiên bản | Model card yêu cầu `transformers<=5.5.0` |

## 3. Quyết định
| Vấn đề | Chọn | Lý do |
|---|---|---|
| Môi trường | Tạo `.venv-bert` riêng (Python 3.11) | Không làm ảnh hưởng `gensim` và các kết quả đang tái lập được trong `.venv-exp` |
| Đầu vào | Văn bản gốc trong `sources/data/vntc/raw/`, ghép theo `split`, `label`, `file` của `corpus.tsv.gz` | BamiBERT thiết kế cho văn bản thô. Cột `syl` đã bỏ viết hoa và dấu câu, dùng sẽ bất lợi cho mô hình |
| Thứ tự, nhãn | Lấy từ `t2v.load_corpus`, truy vấn sinh như `run_experiments.py` (100 bài mỗi chuyên mục, seed 0) | Giữ đúng giao thức cũ |
| Đánh giá | `t2v.classify` (LR, SVM) và `t2v.retrieval` | Cùng hàm đo với các mô hình đã có |
| Lưu vector | `src/system/models/bamibert/`, khoảng 259 MB (84.132 × 768 × 4 byte) | Thư mục này đã nằm ngoài git |

## 4. Các bước
**B0. Chạy thử nhỏ (bắt buộc trước các bước sau)**
- Tạo `.venv-bert`, cài `torch`, `transformers<=5.5.0`, `scikit-learn`, `numpy`, thêm `.venv-bert/` vào `.gitignore`.
- Kiểm tra mọi dòng của corpus đều tìm được file gốc.
- Mã hóa 500 bài, max_len 512, trên MPS. Đo tốc độ và bộ nhớ, ước tính thời gian toàn bộ.
- Báo lại ước tính. Nếu B1 dự kiến quá 3 giờ thì dừng và hỏi.

**B1. Dùng BamiBERT làm bộ trích đặc trưng (không fine-tune)**
- Mean pooling lớp cuối, chuẩn hóa L2, cùng max_len 512.
- Phân loại: LR và SVM với C=1. Độ đo: Accuracy, Precision, Recall, Macro-F1.
- Tìm kiếm: P@10, MAP@100, nDCG@10.
- Đây là phép so công bằng nhất với CAT và JOI: cùng dạng "vector không giám sát + bộ phân loại tuyến tính".

**B2. Fine-tune (chỉ chạy nếu B0 cho thấy khả thi)**
- 3 epoch, learning rate 2e-5. Tách 10% train theo tầng làm validation để chọn epoch; tập test chỉ dùng một lần.
- Chạy 1 seed. Nếu đủ thời gian thì thêm 2 seed để báo độ lệch chuẩn.
- Báo cáo thành dòng riêng, ghi rõ "có giám sát". Không dùng kết quả này so tìm kiếm với JOI, vì vector đã học từ nhãn.

**B3. Ghi kết quả**
- Mã nguồn: `src/experiments/run_bamibert.py` (in tiến độ, chạy tiếp được sau lỗi, chạy nền).
- Kết quả: `src/experiments/results/bamibert.json`, thêm mục E10 vào `contexte/results/RESULTS.md`, cập nhật `PLAN.md`.

## 5. Tiêu chí hoàn thành
1. Train 33.759 bài, test 50.373 bài; không thiếu file nào.
2. Tập truy vấn trùng với giao thức cũ (1.000 truy vấn nếu đủ 100 bài mỗi chuyên mục).
3. Mọi số trong `RESULTS.md` khớp `bamibert.json`.
4. Bảng so sánh ghi thời gian thật trên máy này, kèm thiết bị (MPS hay CPU), batch size và max_len.

## 6. Ngoài phạm vi
Chưa đưa vào CSDL, Streamlit, slide, survey hay báo cáo. PhoBERT không chạy trong đợt này. Sau khi có số, anh/chị quyết định có đưa vào đâu.

## 7. Rủi ro
| Rủi ro | Cách xử lý |
|---|---|
| MPS chậm hoặc thiếu bộ nhớ | Giảm batch; nếu vẫn lỗi thì dừng và báo, không tự đổi max_len mà không ghi lại |
| Cắt ở 512 token làm mất nội dung bài dài | Ghi rõ trong kết quả và thống kê tỉ lệ bài bị cắt |
| Máy nóng, thời gian dao động khi đang dùng việc khác | Ghi số đo kèm điều kiện; thời gian chỉ mang tính tham khảo |
| Giấy phép Qualcomm có điều khoản chưa đọc | Anh/chị đọc tại https://www.qualcomm.com/site/responsible-ai-license trước khi nộp hoặc công bố |
