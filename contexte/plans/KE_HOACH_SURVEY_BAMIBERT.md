# Kế hoạch: đưa BamiBERT (E10), cách A và cách B vào survey v3

Trạng thái: **đã làm xong** (03/11/2026), theo đề xuất: Q1 (b), Q2 (a), Q3 đồng ý. Nhật ký ở `contexte/survey-notes/review_log.md`. Nguồn sửa: `livrables/survey/draft/` (Q5, 22/10). Không sửa `.md`/`.docx` đã build.

## Hiện trạng
- Survey chưa nhắc BamiBERT. PhoBERT xuất hiện như "trần trên chưa đo" ở 4.6, 6.2–6.3, 8.6, 9 (mở đầu), 10.1 (RQ4), 10.3.
- Câu "corpus khó và PhoBERT vẫn còn thiếu" (8.6) và "thêm … PhoBERT" (10.3) sẽ lệch một phần khi có E10.
- Số liệu E10 đã có: `src/experiments/results/bamibert.json`, `contexte/results/RESULTS.md` Mục 9.

## Đề xuất

### B1. Mục mới trong 9.5: "#### Đối chiếu với BamiBERT (E10)"
Đặt sau "Loại tập phổ biến và hồ sơ dữ liệu" (Bảng 9.9), trước "Giá trị diễn giải", để Bảng 9.10 đúng thứ tự. Gồm:
1. Một đoạn giới thiệu: BamiBERT là encoder RoBERTa-base tiếng Việt (2026, bản preprint), 129 GB, BPE byte-level, không cần tách từ [@bamibert2026].
2. **Cách A — BamiBERT + LR:** 4 bước (chuẩn hóa NFC và tách token BPE, cắt 512 → encoder giữ nguyên → trung bình + L2 → LR C = 1). Chỉ bước 4 học từ nhãn; 7.690 tham số.
3. **Cách B — fine-tune:** đầu phân loại trên `<s>`, cả encoder học tiếp; 90/10 train/kiểm định, lô 8, AdamW lr 2·10⁻⁵, chọn epoch theo kiểm định; dừng ở epoch 2 do thiếu bộ nhớ.
4. **Bảng 9.10:** CAT, JOI, BamiBERT A (C = 1, C = 10), BamiBERT B: Macro-F1, nDCG@10, thời gian, phần cứng.
5. **Nhận xét:** A hơn CAT 0,014 Macro-F1, B hơn CAT 0,030, tìm kiếm A ngang JOI (0,819 so với 0,816). TF-IDF 0,907 vẫn cao nhất. Chi phí khoảng 9 lần, GPU.
6. **Giới hạn:** 1 seed, B chưa hết 3 epoch, 44,9% bài bị cắt, bản preprint.

Dài khoảng 1–1,5 trang, văn phong như phần 9.5 hiện có.

### B2. Sửa dây chuyền cho nhất quán (ngắn, mỗi chỗ 1–2 câu)

| Mục | Sửa |
|---|---|
| 2.4 (Bảng 2.1, cột PhoBERT/BERT) | thêm ghi chú: BamiBERT không cần tách từ |
| 4.6 | 1 câu giới thiệu BamiBERT như thế hệ sau PhoBERT |
| 6.2 | thêm chi phí đo được của BamiBERT (34 phút trích vector, 2,6 giờ fine-tune, GPU MPS) |
| 8.6 | "PhoBERT vẫn còn thiếu" → "đã đối chiếu với một encoder tiền huấn luyện (BamiBERT); corpus khó vẫn thiếu" |
| 10.1 RQ4 | thêm vị trí của BamiBERT trên trục chi phí – hiệu năng |
| 10.3 mục 2 | bỏ "PhoBERT" khỏi việc cần làm hoặc đổi thành "PhoBERT và nhiều seed cho BamiBERT" |

### B3. Tài liệu tham khảo
- Khóa `bamibert2026`, dạng arXiv như `vnmteb2026`.
- Rule livrables: tài liệu mới phải xác minh qua api.crossref.org. Bài arXiv có DOI DataCite (10.48550/arXiv.2607.02259), **không có trên Crossref**. Đề xuất: tra Crossref để ghi nhận là không có, rồi xác minh tên tác giả và tiêu đề trên trang arXiv (tải mạng), ghi lại vào `contexte/survey-notes/review_log.md`.

### B4. Build và kiểm tra
`scripts/build-docs.sh`; kiểm tra mọi tham chiếu "Mục / Bảng / Hình" (Bảng 9.10 mới, không đổi số bảng cũ); số thập phân dấu phẩy; cập nhật `PLAN.md`.

## Cần anh/chị chốt
- **Q1. Phạm vi:** (a) chỉ B1 + B3; (b) B1 + B2 + B3 (đề xuất, vì nếu chỉ thêm 9.5 thì 8.6 và 10.3 sẽ mâu thuẫn với mục mới).
- **Q2. Độ dài cách A, B:** (a) đầy đủ như slide 11–12, khoảng 1,5 trang (đề xuất); (b) gọn, mỗi cách một đoạn.
- **Q3. Tài liệu tham khảo:** đồng ý xác minh bằng trang arXiv thay cho Crossref?
