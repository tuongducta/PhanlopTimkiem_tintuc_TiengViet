# PLAN.md — Các bước làm

Chi tiết từng giai đoạn ở `contexte/plans/`.

## Survey (môn Tri thức dữ liệu)
- [x] GĐ1–GĐ7: kế hoạch, phiếu đọc, tổng hợp, viết survey, thực nghiệm E1–E7, rà soát, xuất Word (08/10). Xem `KE_HOACH_SURVEY.md`.
- [x] GĐ8 (v3): phiếu đọc K* (18/10). Xem `KE_HOACH_SURVEY_v3.md`.
- [x] GĐ9: ma trận tổng hợp v3 (22/10). Xem `contexte/survey-notes/synthesis_v3.md`; §15 liệt kê việc cần xử lý ở GĐ11.
- [x] Q2–Q5 chốt (22/10): xem Mục 10 của `KE_HOACH_SURVEY_v3.md`.
- [x] GĐ10: E8, E9 xong (22/10). Xem `RESULTS.md` Mục 7.
- [x] GĐ11: viết lại theo đường ống, ráp `he_thong_db.md`, E8/E9, 11 tài liệu mới (22/10). Bản build: 54 tài liệu, khoảng 24.000 từ.
- [x] GĐ12: rà soát (22/10), sửa 24 lỗi. Xem `contexte/survey-notes/review_log.md`.
- [x] Bước 09, phân tích lỗi (23/10): Accuracy/P/R/F1 cho 7 mô hình, F1 từng chuyên mục, cặp nhầm, nhiễu nhãn, độ tin cậy. Xem `RESULTS.md` Mục 8. Đã đưa lên giao diện (trang Dữ liệu và đánh giá: P/R/F1, ma trận nhầm lẫn có số, P/R/F1 theo chuyên mục) và slide 9 của `Trans2Vec_TrinhBay.pptx`; chưa đưa vào survey hay báo cáo.
- [x] Slide kết quả thực nghiệm (7 mô hình, Macro-F1 và nDCG@10, chi phí chạy) thêm thành slide 8 của `livrables/survey/Trans2Vec_TrinhBay_final_v2.pptx`, có ghi chú và câu hỏi dự kiến; `Trans2Vec_TrinhBay_final.pptx` giữ nguyên (01/11).
- [ ] E10, BamiBERT trên VNTC-10: B0, B1 xong (02/11), xem `RESULTS.md` Mục 9; B2 fine-tune dừng ở epoch 2 do máy thiếu bộ nhớ, đã chấm checkpoint trên test (Macro-F1 0,886). Đã thêm thành slide 10 của `livrables/survey/Nhom_04_TaDucTuong_TranAnhKiet_v2.pptx`, kèm ghi chú và câu hỏi dự kiến; file gốc giữ nguyên (02/11). Giao diện: thẻ "Đối chiếu BamiBERT (E10)" ở trang Dữ liệu và đánh giá, đọc `bamibert.json` (ngoài CSDL); đã chụp kiểm tra 4 bảng màu (02/11). Trang Phân loại: BamiBERT fine-tune là mô hình thứ 7 trong "So sánh mô hình", chạy qua tiến trình `.venv-bert` (`bamibert_worker.py`, `bamibert_client.py`, CPU); bỏ TF-IDF toàn văn khỏi trang Dữ liệu và đánh giá (02/11). Bỏ TF-IDF khỏi slide 9, 10 của `Nhom_04_..._v2.pptx` (bảng, biểu đồ, kết luận); chênh lệch tính trên số chưa làm tròn (CAT − gốc 0,033; fine-tune − CAT 0,030) (02/11). Thêm slide 11 "Trans2Vec-CAT và BamiBERT: so sánh trực tiếp" (10 tiêu chí; thời gian CAT 226 s lấy từ `model_run`), deck có 13 slide (02/11). Thêm slide 10 giải thích BamiBERT (BERT → RoBERTa → PhoBERT → BamiBERT, luồng xử lý, hai cách dùng); deck nay 14 slide, so sánh trực tiếp thành slide 12 (02/11). Xem `KE_HOACH_BAMIBERT.md`. Sơ đồ kiến trúc tab "Hệ thống" (`src/system/app/diagrams/kien_truc.json`) vẽ lại có client, worker, checkpoint và `run_bamibert.py` (03/11). Tab "Mô hình Trans2Vec" (`trans2vec_models.json`) thêm hàng BamiBERT: ô chuẩn hóa và tách token, encoder, nhánh LR và nhánh fine-tune; đồng bộ bản nguồn ở `contexte/archify/architecture-trans2vec-models-20261101-144922/` (03/11). Thêm slide 11 (cách A: BamiBERT + LR, 4 bước) và slide 12 (cách B: fine-tune, kiến trúc, cách huấn luyện, tiến trình); deck 16 slide, kết quả BamiBERT thành slide 13, so sánh trực tiếp thành slide 14 (03/11). Trang Kiến trúc hệ thống thêm tab "BamiBERT: cách A và B" (giải thích 4 bước của cách A, kiến trúc và tiến trình fine-tune, số đọc từ `bamibert.json`) (03/11). Survey: thêm mục "Đối chiếu với BamiBERT (E10)" trong 9.5 (cách A, cách B, Bảng 9.10) và sửa nhất quán 2.4, 4.6, 5.6, 6.2–6.3, 8.6, 10.1, 10.3; trích dẫn `bamibert2026` (03/11). Xem `KE_HOACH_SURVEY_BAMIBERT.md`.
- [x] E11, tăng Macro-F1 (04/11): chọn C cho BamiBERT bằng CV (0,881–0,882) và kết hợp với TF-IDF; kết hợp muộn (trung bình hình học xác suất, w_TF-IDF 0,65) đạt Macro-F1 0,914, hơn TF-IDF +0,0076 (CI95 [0,005; 0,010]). Không đụng mô hình cũ. Xem `RESULTS.md` Mục 10, `KE_HOACH_E11_BAMIBERT_FUSION.md`. Đã thêm slide 15 của `Nhom_04_..._v2.pptx` (deck 17 slide) và thẻ "Cải tiến E11" ở trang Dữ liệu và đánh giá (04/11); chưa đưa vào survey.
- [x] Hình isometric "Máy sàng δ" (04/11): `livrables/survey/figures/sang_delta/` (`build.mjs` → `sang_delta.html`, `sang_delta-light.html`), số từ `fi_curve.csv`; kiểm tra đầu nét 0/243. Chưa nhúng vào survey, slide hay Streamlit.

## Hệ thống và báo cáo CSDL (môn Hệ CSDL nâng cao)
- [x] GĐ-H1–GĐ-H6: Docker, lược đồ, nạp dữ liệu, mô hình, Manticore, Streamlit, benchmark (20/10). Xem `KE_HOACH_HE_THONG_DB.md`.
- [x] Mục 17: 6 mô hình phân loại, mốc Trans2Vec gốc, mô hình cải tiến CAT (21/10).
- [x] Mục 18: giao diện theo bản phác (21/10).
- [x] GĐ-H7: báo cáo `livrables/report_db/` (30 trang) và đoạn chèn survey (21/10).
- [x] Báo cáo CSDL v3 (08/11): bố cục Mở đầu (3 mục tiêu), Các CSDL, Thực nghiệm, Kết quả, Tài liệu tham khảo; trang 1 trống cho bìa; phần đầu không số trang (Mục lục, Danh mục bảng, hình, từ viết tắt); số trang từ Chương 1; chú thích dưới bảng, hình; một phông Times New Roman; 30 trang. Build: `python3 livrables/report_db/build.py --word`. Số liệu E-DB1, 2, 4, 5 xuất Excel: `livrables/report_db/ThucNghiem_CSDL_EDB1-2-4-5.xlsx` (`make_excel.py`, đọc JSON); sửa Bảng 4.1 MAP@100 Manticore doc 0,550 → 0,549 theo JSON. Xem `KE_HOACH_BAO_CAO_CSDL_V3.md`; bản cũ ở `contexte/archive/report_db_v2_2026-11-08/`.
- [x] Mục 20: P1 (nhánh gộp dấu cho truy vấn không dấu), P2 (dùng recall@10 khi so sánh chỉ mục) (21/10).
- [x] Slide `CSDL_TrinhBay.pptx` viết lại theo dàn ý mới, 15 slide, dựng bằng `livrables/report_db/make_slides.py`; thêm E-DB7 (PostgreSQL), E-DB8 (Elasticsearch), xem `RESULTS_DB.md`, `KE_HOACH_SLIDE_CSDL_V2.md`. Bản cũ ở `contexte/archive/` (01/11). Chưa đưa vào báo cáo. Đo lại E-DB7 ngày 07/11 và dựng lại slide 11, 12, 15 (bản trước: `contexte/archive/CSDL_TrinhBay_v2_2026-11-01.pptx`).
- [x] Mục 21: giao diện tối theo template `sources/template_demo/` (22/10). Ảnh trong báo cáo cập nhật 25/10: Hình 8.1–8.3 (thêm trang Dữ liệu và đánh giá), bảng Acc/P/R/F1, bộ lọc tin RSS; báo cáo 30 trang.
- [x] Trang Phân loại: bấm một dòng trong "So sánh 6 mô hình" để đổi mục "Vì sao … chọn …" theo mô hình đó (01/11). Hình `fig_ui_classify.png` trong báo cáo chưa chụp lại theo giao diện này.
- [x] Trang thứ 5 "Kiến trúc hệ thống": nhúng sơ đồ archify `src/system/app/diagrams/kien_truc.html` (nguồn `kien_truc.json`), chủ đề sáng/tối theo bảng màu của app (02/11). Thêm tab "Mô hình Trans2Vec" nhúng `trans2vec_models.html`, chép từ `contexte/archify/architecture-trans2vec-models-20261101-144922/` (02/11).

## Tổ chức dự án
- [x] Dọn file thừa và tái cấu trúc theo mẫu Harness tầng 2 (21/10). Xem `KE_HOACH_TAI_CAU_TRUC.md`.
- [x] Tầng 3, git cục bộ: `WORKTREE.md`, `scripts/init-git.sh`, `docs/sync-guide.md`, commit đầu tiên (21/10).
- [x] Đổi tên PDF trong `sources/papers/` theo `STT_Năm_[SURVEY_]TênNgắn.pdf`, đánh dấu 4 bài survey (25/10). Thêm 32 bài tải truy cập mở (35–66, mã D-xx). Xem `KE_HOACH_DOI_TEN_PAPERS.md`, `contexte/survey-notes/papers_index.md`.
- [ ] Bảng màu giao diện (`ui-theme-tokens`): B1 xong (gom biến, 26/10); B2 đã áp nhưng dừng khi chưa đạt (bảng Sáng lỗi, progress S1). Xem `KE_HOACH_THEME.md` Mục 5.
- [ ] Pipeline nhiều agent có cổng duyệt (kiến trúc → đặc tả → lập trình bằng Codex → review + kiểm thử). Đợt 1 xong (22/10): khung đã dựng, chạy thử `/pipeline ui-contrast-fix` đạt 13/13 AC sau 2 vòng sửa (Mục 10). Đợt 2 (hook log, thông báo, worktree, agent-memory) chưa làm. Xem `KE_HOACH_AGENT_PIPELINE.md` Mục 9.
- [ ] (Tùy chọn) Đưa lên GitHub private: chỉ làm khi anh/chị yêu cầu.
