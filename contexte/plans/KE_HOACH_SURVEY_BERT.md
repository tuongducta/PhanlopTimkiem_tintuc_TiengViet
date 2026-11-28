# Kế hoạch: survey riêng về các biến thể BERT

Trạng thái: **bản tiếng Việt v1 xong** (13/11/2026), chờ người dùng rà soát.

- Yêu cầu: tách phần phân tích E13 (`contexte/survey-notes/phan_tich_bert_variants.md`) thành một survey riêng cho BERT.
- Vị trí: `livrables/survey_bert/`. Nguồn ở `draft/` (00–08, `refs.tsv`, `build.py`), build ra `Survey_BERT_VN_News.md` và `.docx` (pandoc, mẫu chữ của survey chính, chỉ đọc).
- Dàn ý: Tóm tắt; 1 Giới thiệu (CH1–CH3); 2 Nền tảng BERT, bốn trục khác biệt, đặc thù tiếng Việt; 3 Tám biến thể, so sánh tokenizer; 4 Giao thức; 5 Kết quả so với mBERT, theo chuyên mục; 6 Cải tiến C1–C3, trùng lỗi; 7 Thảo luận, bài học tái lập, hạn chế; 8 Kết luận.
- Số liệu: `src/experiments/results/e13_bert_variants.json`, `e13_improve.json`, `e13_analysis.json`; Bảng 7.2 thêm số từ `bamibert.json` và `KE_HOACH_HE_THONG_DB.md` 17.5.
- Tài liệu tham khảo: 11 bài sao từ `livrables/survey/draft/refs.tsv` (đã xác minh) và 4 bài mới xác minh qua Crossref ngày 13/11: `conneau2020`, `videberta2023`, `sun2019`, `caruana2004`.
- 14/11 (người dùng duyệt): thêm 4 tài liệu không có trên Crossref, xác minh qua export.arxiv.org và aclanthology.org: `sanh2019` (arXiv:1910.01108), `clark2020` (ICLR 2020, arXiv:2003.10555), `he2021` (arXiv:2111.09543; dẫn bản arXiv vì arXiv không ghi nơi đăng), `bui2020` (PACLIC 2020, tr. 13–20). Bỏ chú thích "chưa xác minh" ở Bảng 3.1; refs còn 19 tài liệu, đều được trích.
- Kiểm tra: build không thiếu khóa, 15/15 tài liệu được trích dẫn; mọi "Bảng x.y" đều có bảng tương ứng; số đối chiếu với JSON.
- Không sửa survey chính, báo cáo CSDL, slide hay giao diện.
