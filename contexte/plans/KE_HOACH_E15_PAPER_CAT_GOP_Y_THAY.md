# Kế hoạch E15 — Sửa bài Trans2Vec-CAT theo góp ý của thầy (25/11/2026)

Trạng thái: **xong** (duyệt 25/11, chạy xong 26/11). Kết quả: `contexte/results/RESULTS.md` Mục 13.

## Hiện trạng từng góp ý

| # | Góp ý | Hiện trạng đã kiểm | Việc cần làm | Chi phí |
|---|---|---|---|---|
| 1 | Làm rõ IDF, tập FI và embedding có học lại theo fold không | **Không học lại.** IDF (`item.idf`, tính trên train), top-50 TF-IDF, tập FI (δ elbow) và 3 mô hình PV-DBOW học **một lần trên toàn bộ train**. CV 3 phần (`StratifiedKFold`, `random_state=0`) chỉ học lại bộ phân loại LR trên vector đã có. Không dùng nhãn, nhưng bài ở fold kiểm định có tham gia học IDF/FI/embedding. | (a) Ghi rõ điều này vào Mục 3.1. (b) Chạy **E15-A**: CV "sạch", mỗi fold tính lại IDF, giao dịch, δ, FI và học lại IT/FI/JOI chỉ trên 2/3 train, rồi suy luận phần còn lại. So thứ hạng 5 ứng viên của Bảng 2, CAT và JOI-384 với CV cũ. | ~45–60 phút nền |
| 2 | So CAT với JOI 384 chiều, cùng bộ phân loại và seed | **Đã có** trong Bảng 4 (E14). JOI-384 và IT-384 dùng cùng LR, cùng seed r, cùng 2 cách chọn C. Kết quả: ở C = 1 CAT hơn (0,857 so với 0,852); ở C chọn bằng CV JOI-384 hơn (0,859 so với 0,857). | Nêu rõ hơn trong Mục 3.3 (một đoạn riêng, cùng bộ phân loại, cùng seed). Kết quả mở rộng theo mục 4. | Sửa chữ |
| 3 | 0,857 − 0,823 = 0,034 nhưng tóm tắt ghi 0,033 | Số chưa làm tròn: 0,8565 − 0,8232 = **0,0333**. Bảng làm tròn nên hiệu thành 0,034. | **Đã sửa:** chú thích Bảng 3 và câu ở Mục 3.2 ghi rõ giá trị chưa làm tròn. | Xong |
| 4 | Chạy thêm seed, báo trung bình | Hiện có 3 seed. | **E15-B**: tăng lên **10 seed** cho 12 cấu hình của Bảng 4 (cả hai cách chọn C); Bảng 3 báo thêm trung bình ± độ lệch chuẩn qua 10 seed cho 5 biến thể và CAT. Kiểm định CAT vs JOI-384, JOI×3 qua 10 seed (t-test ghép cặp, đếm số seed thắng). Mã tiếp tục từ E14 (cache đã có seed 1–3). | ~2–2,5 giờ nền |
| 5 | Dịch sang tiếng Anh, sửa đầu mục có dấu vết AI | Bản tiếng Việt có nhiều câu mở đầu kiểu khuôn mẫu ("Bên cạnh đó", "Cụ thể", "Nhờ vậy", "Tóm lại"...). | Tạo `livrables/paper_cat_en/` (draft tiếng Anh, `build.py`, `refs.tsv` dùng chung nội dung). Bản tiếng Việt giữ nguyên làm gốc. Viết lại tự nhiên, không dịch từng chữ; rà các mẫu câu AI (unslop). Làm **sau** E15-A/B để chỉ dịch một lần với số cuối. | Lớn, ~10 trang |
| 6 | Rà tài liệu tham khảo, thêm DOI, rà trích dẫn | Đã tra Crossref cả 12 mục. | **Đã sửa:** thêm DOI cho hoang2007 (10.1109/RIVF.2007.369167), duong2019 (10.1109/KST.2019.8687509), sebastiani2002 (10.1145/505282.505283); 6 DOI cũ khớp Crossref. Ba bài không có DOI (VLDB 1994, ICML 2014, NIPS 2013) thêm link chính thức đã kiểm (HTTP 200). Rà 12 vị trí trích dẫn: đúng nội dung (elbow chọn δ đúng là của Trans2Vec; VNTC đúng là Hoang et al. 2007). | Xong |

## Thứ tự đề xuất
1. E15-A và E15-B chạy nền (log ở `src/experiments/logs/e15_*.log`, kết quả `results/e15_*.json`).
2. Cập nhật bản tiếng Việt (Mục 3.1, 3.3, Bảng 3–4, tóm tắt, kết luận) bằng số mới.
3. Dịch sang tiếng Anh từ bản tiếng Việt đã chốt.

## Rủi ro
- Với 10 seed, kết luận "CAT hơn JOI 384 chiều ở C = 1" có thể đổi; sẽ báo đúng theo số.
- E15-A có thể cho δ khác nhau giữa các fold; sẽ ghi δ và số FI mỗi fold.
