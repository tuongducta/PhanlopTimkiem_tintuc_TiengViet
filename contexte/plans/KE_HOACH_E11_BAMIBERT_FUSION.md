# Kế hoạch E11: tăng Macro-F1 cho BamiBERT (bước 1 và 3)

Trạng thái: **đã chạy xong** (04/11/2026), kết quả ở `RESULTS.md` Mục 10. Đã duyệt: "thử thực hiện bước 1 và 3 trước, tuy nhiên không được đụng vào các mô hình trước đó".

## Ràng buộc
- Chỉ **đọc**: `src/system/models/bamibert/vectors_512.npy`, `sources/data/vntc/processed/corpus.tsv.gz`.
- Không sửa `bamibert.json`, `classification.csv/.jsonl`, `log.txt`, `models/`, MariaDB. Không gọi `run_experiments.py` (module này ghi thêm vào `fi_curve.csv` và `log.txt` khi nạp).
- Ghi mới: `src/experiments/run_e11_fusion.py`, `src/experiments/results/e11_fusion.json`, `src/experiments/e11_fusion.log`.
- Tập test chỉ dùng để chấm một lần cho mỗi cấu hình đã chọn trên train; mọi lựa chọn (C, trọng số, cách ghép) làm bằng 3-fold CV trên train (`StratifiedKFold(3, shuffle=True, random_state=0)`, như E5).

## Các bước
0. **Kiểm tra tái hiện:** TF-IDF toàn văn + LR C = 1 phải ra 0,9065 (E1); BamiBERT + LR C = 1 phải ra 0,8700 (E10).
1. **Bước 1, chọn bộ phân loại cho vector BamiBERT:** LR và LinearSVC, C ∈ {0,01; 0,1; 1; 10; 100} (lưới của E5), chọn theo Macro-F1 CV. Nếu C tốt nhất nằm ở biên lưới thì mở rộng một nấc.
2. **Bước 3a, kết hợp muộn:** xác suất ngoài fold (out-of-fold) của LR trên TF-IDF (C chọn bằng CV) và của LR trên BamiBERT (C từ bước 1). p = w·p_TFIDF + (1 − w)·p_Bami, w ∈ {0; 0,05; …; 1}, thử cả trung bình cộng lẫn trung bình hình học; chọn theo Macro-F1 ngoài fold.
3. **Bước 3b, kết hợp sớm:** nối [TF-IDF chuẩn hóa L2 ‖ α·BamiBERT chuẩn hóa L2], LR; α ∈ {0,5; 1; 2}, C ∈ {1; 10; 100}, chọn bằng CV.
4. **Chấm trên test** các cấu hình đã chọn; bootstrap ghép cặp (1.000 lần) cho hiệu Macro-F1 so với TF-IDF và so với BamiBERT LR C = 1.

## Tiêu chí
Mục tiêu là Macro-F1 test > 0,907 (TF-IDF) và > 0,886 (BamiBERT fine-tune). Báo cả khi không đạt.
