# Kế hoạch E14: bổ sung bằng chứng cho bài Trans2Vec-CAT theo góp ý rà soát

Trạng thái: **xong** (duyệt 20/11: chạy A, B, C, gồm B3; lấy bản Revised làm gốc; bài được phép dài hơn). Chạy xong 20–21/11; đã sửa bài và build lại (10 trang). Kết quả ở `RESULTS.md` Mục 12.

## 1. Góp ý cần giải quyết
Người rà soát đánh giá bản Revised ổn về ngôn ngữ, không cần viết lại. Cần nâng chất lượng bằng chứng ở ba điểm:

| # | Góp ý | Câu hỏi reviewer có thể hỏi |
|---|---|---|
| G1 | Giao thức suy luận nhất quán: làm rõ tính tổng quát và điều kiện áp dụng | Hiệu ứng 7–8 điểm có đúng với mọi biến thể, mọi số chiều, mọi seed, mọi bộ phân loại, mọi loại văn bản không? Vì sao nó xảy ra? |
| G2 | Trans2Vec-CAT: mức cải thiện có thật sự đến từ việc ghép ba góc nhìn? | Hay chỉ do đổi bộ phân loại, quy trình huấn luyện, hoặc **chỉ vì tăng số chiều** từ 128 lên 384? |
| G3 | Khả năng giải thích: cần ví dụ thực tế FI đóng góp vào quyết định | FI "đọc được" là khẳng định; chưa có bằng chứng |

Kèm đề xuất cụ thể: bảng ablation 7 cấu hình (IT, FI, JOI, IT+FI, IT+JOI, FI+JOI, IT+FI+JOI).

## 2. Hiện trạng (đã kiểm tra 20/11)
- Bài: `livrables/paper_cat/draft/` (5 trang, 2 cột, 3.199 từ). Bảng 2 (CV), Bảng 3 (test) đã có IT, FI, JOI, IND, CAT; chưa có cặp ghép.
- Vector IT, FI, JOI (train đã suy luận lại, test) nằm trong bảng `article_vector` của MariaDB (`train_variants.py`). CSDL đang chạy. Chỉ cần **đọc**.
- Chênh CAT − JOI = 0,008 **chưa kiểm định**; chỉ có 1 seed.
- Thí nghiệm giao thức (0,766 so với 0,842) chỉ làm trên JOI + LinearSVC, 3 seed.
- Có sẵn tập thứ hai `sources/repos/UIT-ViON-Dataset/` (260.000 **tiêu đề** tin, 13 chuyên mục) — dùng được để kiểm tra giao thức trên văn bản ngắn.

### 2.1 Bản Revised (`livrables/paper_cat/Paper_Trans2Vec_CAT_Revised.docx`, sửa 20/11, trùng bản ở ~/Downloads)
- Người dùng sửa trực tiếp trên .docx: viết lại câu chữ cho trôi chảy, **giữ nguyên cấu trúc, số liệu và 11 tài liệu**. Bản nháp `draft/*.md` (08/11) vì vậy đã cũ hơn bản Revised.
- Ba chỗ bản Revised khẳng định mạnh hơn bằng chứng hiện có — chính là chỗ góp ý G1–G3 nhắm vào:
  - Mục 4: "cải thiện rõ rệt" trong khi CAT − JOI = 0,008 chưa kiểm định → cần A3.
  - Mục 4: CV chọn C lớn "gây hiện tượng quá khớp" — chưa đo trực tiếp → B1 sẽ đo.
  - Mục 4 cuối: FI "cho phép truy xuất trực tiếp để giải thích" — chưa có ví dụ → C1–C2.
- Hai lỗi nội dung mới phát sinh khi viết lại (bản 08/11 không có), cần sửa:
  - Mục 2.3: "λ … tương ứng với **nghịch đảo** của tham số C". Theo công thức trong bài (λ nhân với log-likelihood) và theo scikit-learn, λ **chính là** C, không phải 1/C.
  - Mục 4: DS và KH khó "do có **số lượng mẫu huấn luyện ít**". Sai với DS: DS có 3.159 bài train, nhiều hơn TG, VH, KD, VT, KH (Bảng 1). Bản 08/11 viết đúng: hai chuyên mục nhỏ nhất của **tập test**.
- Kết luận ghi "kiểm định ý nghĩa thống kê" là hướng tương lai; sau E14 phần này đã làm, cần sửa câu và mục Hạn chế (gạch đầu dòng 2).

**Cách sửa bài đề xuất:** đưa câu chữ của bản Revised vào `draft/*.md` (giữ công thức và dấu đổi cột), sửa hai lỗi trên, rồi mới thêm phần mới và build lại. Như vậy vẫn giữ được quy trình "sửa draft → build", và bản Revised không bị mất câu chữ. Bản `Paper_Trans2Vec_CAT 1.docx` (20/11) không rõ vai trò, không đụng tới.

## 3. Thực nghiệm đề xuất (đều chạy CPU, không ghi vào CSDL)

### A. Ablation và đối chứng số chiều (G2) — ưu tiên 1
**A1. Bảng 7 cấu hình theo đề xuất**, cùng vector, cùng chuẩn hóa L2 từng khối, cùng LR:
IT, FI, JOI, IT+FI, IT+JOI, FI+JOI, IT+FI+JOI. Báo Macro-F1 test và CV, với **hai cách chọn C**: C = 1 (như bài) và C chọn bằng 3-fold CV. Nếu thứ tự giữ nguyên ở cả hai cách thì mức tăng không phải do chỉnh bộ phân loại.

**A2. Đối chứng "chỉ tăng số chiều"** — trả lời đúng câu hỏi trọng tâm của reviewer:
| Đối chứng | Số chiều | Ý nghĩa |
|---|---|---|
| JOI d = 384 | 384 | Cùng số chiều với CAT, một góc nhìn |
| IT d = 384 | 384 | Như trên, với góc nhìn đơn tốt thứ hai |
| JOI ‖ JOI ‖ JOI (3 seed khác nhau) | 384 | Cùng số chiều, cùng kiểu ghép, nhưng **không thêm góc nhìn mới**: tách hiệu ứng "ghép nhiều mô hình" khỏi hiệu ứng "nhiều góc nhìn" |
| IT ‖ IT ‖ IT (3 seed) | 384 | Như trên |
| IT+FI+JOI (CAT) | 384 | Mô hình đề xuất |

Nếu CAT hơn cả bốn đối chứng thì lợi ích đến từ thông tin bổ sung của các góc nhìn, không phải từ số chiều.

**A3. Độ ổn định:** lặp toàn bộ A1–A2 với 3 seed (1, 2, 3), báo trung bình ± độ lệch chuẩn. Bootstrap ghép cặp 1.000 lần cho CAT so với từng cấu hình (seed 1).

Chi phí: huấn luyện thêm IT, FI, JOI cho seed 2, 3 và các mô hình d = 384, khoảng 15 mô hình × ~1,5 phút ≈ 25–30 phút CPU.

### B. Tính tổng quát của giao thức (G1) — ưu tiên 2
**B1. Lưới trên VNTC-10:** so "vector train lấy từ mô hình" (không nhất quán) với "suy luận lại" (nhất quán) trên:
- biến thể: IT, FI, JOI, và **PV-DBOW thường trên toàn văn** (không có FI, để chứng tỏ hiệu ứng thuộc về PV-DBOW chứ không riêng Trans2Vec);
- số chiều d ∈ {64, 128, 256} (cho JOI và PV-DBOW thường);
- 3 seed; hai bộ phân loại LR và LinearSVC.

**B2. Cơ chế (vì sao xảy ra):** đo trực tiếp độ lệch giữa hai loại vector của cùng một bài train: cosine giữa vector học được và vector suy luận lại, chênh lệch chuẩn (norm), và độ chính xác của một bộ phân loại phân biệt "vector học" với "vector suy luận" (càng gần 0,5 càng cùng phân phối). Thêm đường cong theo số epoch suy luận (5, 20, 50) để chỉ ra điều kiện hiệu ứng lớn hay nhỏ.

**B3. (Tùy chọn) Văn bản ngắn — UIT-ViON:** lặp phép so B1 cho PV-DBOW thường trên tiêu đề tin (lấy mẫu 50.000 tiêu đề train, giữ nguyên test 26.000). Nếu hiệu ứng nhỏ đi hoặc đổi chiều thì đó chính là "điều kiện áp dụng". Tiêu đề quá ngắn để khai phá FI có nghĩa, nên không chạy Trans2Vec ở đây.

Chi phí: B1 khoảng 20 mô hình ≈ 40 phút CPU; B3 thêm khoảng 15 phút.

### C. Ví dụ giải thích (G3) — ưu tiên 3
**C1. Phân rã quyết định theo khối:** với LR tuyến tính, điểm của chuyên mục c tách đúng thành tổng ba phần $w_c^{IT}\cdot z^{IT} + w_c^{FI}\cdot z^{FI} + w_c^{JOI}\cdot z^{JOI} + b_c$. Báo tỉ lệ bài test mà khối FI làm **đổi** quyết định (bỏ khối FI thì sai, có FI thì đúng) và ngược lại.

**C2. Ví dụ cụ thể:** chọn bài test mà IT+JOI sai nhưng CAT đúng (chọn theo tiêu chí công bố trước, ví dụ bài có khối FI đóng góp lớn nhất, không chọn tay). Với bài đó, đo đóng góp của **từng FI** bằng cách bỏ lần lượt từng FI khỏi bài, suy luận lại vector FI và JOI (cố định seed, lấy trung bình 5 lần) và xem điểm của chuyên mục đúng giảm bao nhiêu. Trình bày bảng: bài (tiêu đề), nhãn, xác suất, đóng góp ba khối, 5 FI đóng góp nhiều nhất.

**C3. FI đặc trưng theo chuyên mục:** xếp hạng FI theo $u_p \cdot w_c^{FI}$ để có danh sách FI mà mô hình "dùng" cho mỗi chuyên mục (khác với FI chỉ phổ biến trong chuyên mục).

Chi phí: vài phút CPU.

## 4. Sửa bài (sau khi có số, không viết lại toàn bài)
| Chỗ sửa | Nội dung |
|---|---|
| Mục 3 | Thêm **Bảng 5 ablation** (7 cấu hình + 4 đối chứng số chiều, trung bình ± độ lệch chuẩn, CI so với CAT) |
| Mục 4, đoạn giao thức | Thay đoạn hiện có bằng **Bảng 6** (giao thức theo biến thể/d/bộ phân loại) + một đoạn cơ chế và điều kiện áp dụng |
| Mục 4, đoạn giải thích | Thay câu khẳng định bằng **ví dụ C2** (bảng nhỏ) và kết quả C1 |
| Tóm tắt, Giới thiệu, Kết luận | Sửa câu tương ứng nếu số mới khác (ví dụ "chưa kiểm định" → kèm CI) |

Bài sẽ dài thêm khoảng 1–1,5 trang (từ 5 lên 6–6,5 trang), tương đương khuôn bài BamiBERT.

**Nguyên tắc trung thực:** nếu đối chứng cho thấy CAT **không** hơn JOI 384 chiều hoặc JOI ×3 seed, bài phải nói thẳng: lợi ích đến từ số chiều hoặc từ ghép mô hình, không từ góc nhìn. Không chọn lại cấu hình theo test.

## 5. Sản phẩm
- Mã: `src/experiments/run_e14_ablation.py`, `run_e14_protocol.py`, `run_e14_explain.py` (in tiến độ, chạy tiếp được sau lỗi, chạy nền).
- Kết quả: `src/experiments/results/e14_*.json`; `RESULTS.md` Mục 12.
- Bài: sửa `livrables/paper_cat/draft/03_thuc_nghiem.md`, `04_thao_luan.md` (và câu liên quan ở 00, 01, 05), build lại, xuất PDF qua Word, xem ảnh từng trang.

## 6. Không làm
Không ghi vào CSDL, không sửa mô hình trong `src/system/models/`, không sửa survey, báo cáo CSDL, slide, giao diện.

## 7. Cần anh/chị quyết
1. Chạy cả A, B, C? (đề xuất: có; tổng ≈ 1,5 giờ CPU, chạy nền)
2. B3 (UIT-ViON, văn bản ngắn): làm hay bỏ? (đề xuất: làm — rẻ, và là bằng chứng trực tiếp về "điều kiện áp dụng")
3. Bài được phép dài lên 6–6,5 trang?
4. Lấy bản Revised làm gốc bằng cách đưa câu chữ vào `draft/*.md` rồi build lại? (đề xuất: có, xem Mục 2.1)
