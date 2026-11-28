# Kế hoạch: bài nghiên cứu Trans2Vec-CAT theo khuôn bài BamiBERT

Trạng thái: **bản tiếng Việt v1 xong** (08/11/2026), chờ người dùng rà soát. Chốt 08/11: viết tiếng Việt trước rồi mới dịch sang tiếng Anh; công thức viết bằng ký hiệu toán; bỏ phần tìm kiếm, chỉ giữ phân loại; chưa chạy bootstrap; tác giả để trống; xuất .md và .docx.

## 1. Khuôn mẫu (bài BamiBERT, arXiv 2607.02259, `sources/papers/41_2026_BamiBERT.pdf`)
Bài ngắn kiểu ACL, 6 trang, 2 cột, 2 bảng:
Abstract → 1 Introduction → 2 Mô hình → 3 Experiments (3.1 Setup, 3.2 Main Results) → 4 Discussion (đoạn có tiêu đề in đậm, kết bằng *Takeaway*) → 5 Conclusion → References.

## 2. Dàn ý bài Trans2Vec-CAT
Tên dự kiến: *Trans2Vec-CAT: Concatenating Item, Itemset and Joint Embeddings for Vietnamese News Classification*.

| Mục | Nội dung | Nguồn số liệu |
|---|---|---|
| Abstract | Bài toán, cách làm (nối IT ‖ FI ‖ JOI và LR), kết quả chính, kèm khoảng cách còn lại với TF-IDF và BamiBERT | `KE_HOACH_HE_THONG_DB.md` 17.5 |
| 1 Introduction | Vì sao vẫn cần biểu diễn nhẹ, chạy được trên CPU và giải thích được; Trans2Vec [13]; khoảng trống (chưa có thử nghiệm trên tiếng Việt, hạn chế H1); 3 đóng góp dạng gạch đầu dòng | survey `05_trans2vec.md`, `synthesis_v3.md` |
| 2 Trans2Vec-CAT | 2.1 Tiền xử lý và khai phá FI (δ = 0,535%, 3.586 FI); 2.2 Ba góc nhìn IT, FI, JOI (PV-DBOW, d = 128); 2.3 Nối 3 khối đã chuẩn hóa L2 (384 chiều) và LR; 2.4 Giao thức suy luận lại vector train | `KE_HOACH_HE_THONG_DB.md` 17.1–17.2, `RESULTS.md` Mục 3.1 |
| 3.1 Setup | Bảng 1: thống kê VNTC-10 (33.759 / 50.373 bài, 10 chuyên mục). Các mô hình so sánh: Trans2Vec gốc, IT, FI, IND, JOI, STACK, TF-IDF, BamiBERT (vector cố định, fine-tune). Chọn mô hình bằng 3-fold CV. Phần cứng | `RESULTS.md` Mục 1, 9 |
| 3.2 Main Results | Bảng 2: Acc, P, R, Macro-F1, nDCG@10 của mọi mô hình | 17.5, `bamibert.json`, `error_analysis.json` |
| 4 Discussion | *Overall*; *Evaluation protocol* (gốc inductive 0,766, transductive 0,823, suy luận lại); *Category effects* (DS yếu nhất, cặp hay nhầm); *Cost* (CAT 226 s trên CPU so với BamiBERT 2.035 s trích vector và 9.515 s fine-tune trên GPU); *Takeaway* | `RESULTS.md` Mục 3, 8; `model_run` |
| 5 Conclusion | Tóm tắt, hướng tiếp theo (FI có trọng số tần suất, kết hợp với TF-IDF) | |
| Limitations | Một tập dữ liệu, một seed, train và test lệch phân phối, Trans2Vec gốc chạy lại bằng FI của hệ thống (không dùng `FIM_Trans.exe`) | `RESULTS.md` Mục 5 |
| References | Lấy từ `livrables/survey/draft/refs.tsv`, thêm `bamibert2026` | |

**Nguyên tắc trung thực:** CAT là mô hình tốt nhất trong họ Trans2Vec (+0,033 so với gốc), nhưng vẫn kém TF-IDF (0,907) và BamiBERT (0,870–0,886). Bài sẽ nêu rõ điểm này và đặt trọng tâm vào chi phí thấp, tính giải thích được và giao thức đánh giá, không viết thành "SOTA".

## 3. Thực nghiệm bổ sung (tùy chọn, chỉ đọc)
Bootstrap ghép cặp (1.000 lần) cho hiệu Macro-F1 giữa CAT và JOI, giữa CAT và Trans2Vec gốc. Dùng dự đoán đã lưu trong bảng `prediction` và chạy trên CPU khoảng 1 phút. Không huấn luyện lại, không ghi vào CSDL. Kết quả ghi vào `src/experiments/results/paper_cat_bootstrap.json`. Lý do làm: hiện chênh CAT − JOI = 0,008 chưa được kiểm định.

## 4. Sản phẩm
- `livrables/paper_cat/draft/*.md` (mỗi mục một file), `refs.tsv`, `build.py` dùng pandoc (máy không có LaTeX) → `Paper_Trans2Vec_CAT.md` và `.docx`.
- Bảng biểu tạo từ số gốc, không gõ tay.
- Kiểm tra: mọi số khớp nguồn, trích dẫn `[@key]` đều có trong `refs.tsv`, và agent `reviewer` rà soát.

## 5. Không làm
Không sửa mô hình, CSDL, survey, báo cáo CSDL hay slide. Không thêm tài liệu tham khảo chưa xác minh qua Crossref.

## 6. Cập nhật 08/11: khổ hai cột
Người dùng yêu cầu trình bày hai cột như bài BamiBERT. `draft/build.py` dựng mẫu chữ riêng từ `reference.docx` của survey (chỉ đọc): chữ 11pt, bảng 9pt, lề 2 cm. Tiêu đề và tóm tắt một cột, thân bài hai cột, Bảng 3 trải hết bề ngang. Chỗ đổi số cột đánh dấu trong bản nháp bằng `<!-- docx:section-end cols=N -->`. Tách hai công thức dài cho vừa một cột. Xuất PDF qua Word được 5 trang; đã xem ảnh từng trang.
- 08/11: bỏ TF-IDF và BERT/BamiBERT khỏi bài theo yêu cầu; Bảng 3 thêm chi phí thật của từng biến thể (model_run); Bảng 4 thay cột TF-IDF bằng chênh lệch CAT − gốc; refs còn 11.
- 08/11: bỏ Trans2Vec-STACK khỏi bài theo yêu cầu (Bảng 2 còn 5 dòng).
