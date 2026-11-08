# Kế hoạch E12: tái hiện BamiBERT trên PhoNER_COVID19

Trạng thái: **đang chạy** (08/11/2026). Người dùng yêu cầu tải dữ liệu và chạy để so với bài BamiBERT.

## Mục tiêu
Kiểm tra con số F1 = 94,90 của BamiBERT trên PhoNER_COVID19 (bài BamiBERT, Bảng 2, `sources/papers/41_2026_BamiBERT.pdf`).

## Dữ liệu
- `sources/data/PhoNER_COVID19/` (clone `github.com/VinAIResearch/PhoNER_COVID19`, 08/11). Thư mục nằm ngoài git (`.gitignore`: `sources/data/`).
- Điều khoản: chỉ dùng cho nghiên cứu, giáo dục; **không phân phối lại**; trích dẫn Truong và cs., NAACL 2021.
- Mức âm tiết (`data/syllable/`): 5.027 / 2.000 / 3.000 câu, 10 loại thực thể, nhãn BIO. Khớp Bảng 1 của bài.

## Quy trình (theo Mục 3.1 của bài)
| Hạng mục | Bài báo | E12 |
|---|---|---|
| Tối ưu | AdamW, batch 32 | như bài |
| Số epoch | 30, chọn checkpoint theo F1 validation | như bài |
| Tốc độ học | lưới {1e-5, 2e-5, 5e-5} theo validation | như bài |
| Đầu vào | văn bản thô | mức âm tiết, `is_split_into_words` |
| Không nêu trong bài | — | lịch tuyến tính, không warmup, weight decay 0, cắt gradient 1,0 (mặc định Trainer); nhãn ở mảnh BPE đầu; một seed (42) |
| Độ đo | F1 | micro-F1 mức thực thể kiểu conlleval (tự cài, không cài thêm seqeval) |

Tập test không tham gia chọn: chấm mỗi epoch chỉ để khỏi lưu checkpoint, chỉ báo số ở epoch có F1 validation cao nhất của tốc độ học được chọn.

## Chạy
`.venv-bert/bin/python src/experiments/run_e12_phoner.py` (nền, khoảng 4–5 giờ trên GPU M3 Pro). Kết quả `src/experiments/results/e12_phoner.json`, log `src/experiments/e12_phoner.log`. Chạy tiếp được theo từng tốc độ học.

## Không làm
Không đụng các mô hình, kết quả và CSDL của E1–E11. Không đưa dữ liệu PhoNER vào git hay sản phẩm nộp.
