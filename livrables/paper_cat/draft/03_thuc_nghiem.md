## 3. Thực nghiệm

### 3.1 Thiết lập

**Dữ liệu.** Thực nghiệm sử dụng bộ dữ liệu VNTC-10 [@hoang2007] gồm 84.132 bài báo tiếng Việt thuộc 10 chuyên mục. Chúng tôi giữ nguyên cách phân chia tiêu chuẩn của bộ dữ liệu gồm 33.759 bài train và 50.373 bài test. Phân bố số lượng bài giữa các chuyên mục ở hai tập có sự chênh lệch rõ rệt (Bảng 1). Độ dài trung bình của mỗi bài báo là 488 âm tiết (trung vị đạt 351 âm tiết).

**Bảng 1.** Số bài theo chuyên mục của VNTC-10.

| Chuyên mục | Train | Test |
|---|---|---|
| Chính trị Xã hội (XH) | 5.219 | 7.567 |
| Thể thao (TT) | 5.298 | 6.667 |
| Thế giới (TG) | 2.898 | 6.716 |
| Văn hóa (VH) | 3.080 | 6.250 |
| Sức khỏe (SK) | 3.384 | 5.417 |
| Kinh doanh (KD) | 2.552 | 5.276 |
| Vi tính (VT) | 2.481 | 4.560 |
| Pháp luật (PL) | 3.868 | 3.788 |
| Khoa học (KH) | 1.820 | 2.096 |
| Đời sống (DS) | 3.159 | 2.036 |
| **Tổng** | **33.759** | **50.373** |

**Tiền xử lý và khai phá FI.** Văn bản được chuẩn hóa bảng mã Unicode NFC, chuyển về chữ thường, loại bỏ chữ số cùng dấu câu, sau đó tách từ bằng công cụ pyvi. Danh sách từ dừng (stop words) gồm 78 từ xuất hiện trong hơn 30% tổng số bài train; đồng thời các từ xuất hiện trong ít hơn 3 văn bản cũng bị loại bỏ. Mỗi bài báo giữ lại $k=50$ từ có trọng số TF-IDF cao nhất. Phương pháp elbow xác định ngưỡng hỗ trợ $\delta=0{,}535\%$, tương ứng với ngưỡng xuất hiện tối thiểu trong 181 bài báo. Quá trình khai phá thu được tổng cộng 3.586 FI, bao gồm 2.102 FI một từ, 1.069 FI hai từ và 415 FI ba từ, với thời gian thực thi chỉ mất 2,4 giây. Từ điển, trọng số IDF, từ dừng, ngưỡng $\delta$, tập FI và các mô hình embedding chỉ học trên tập train; tập test không tham gia bất kỳ bước nào trước khi chấm.

**Huấn luyện.** Ba mô hình thành phần IT, FI và JOI được huấn luyện bằng kiến trúc Doc2Vec PV-DBOW trong thư viện gensim với các tham số: số chiều $d=128$, số mẫu âm $K=5$, huấn luyện trong 20 epoch. Mỗi cấu hình được chạy với 10 seed (1–10); seed 1 là lần chạy dùng cho các phân tích chi tiết ở Mục 4. Cả vector train và vector test đều được suy luận nhất quán theo quy trình ở Mục 2.4 (20 epoch suy luận). Bộ phân loại sử dụng hồi quy logistic với tham số điều chuẩn C = 1. Sau khi ghép nối, vector biểu diễn của Trans2Vec-CAT có kích thước $3d=384$ chiều.

**Lựa chọn mô hình.** Chúng tôi so sánh Trans2Vec-CAT với bốn biến thể gốc bằng kiểm định chéo 3 phần (3-fold CV, chia phân tầng, `random_state` = 0) trên tập train; tập test không dùng để chọn mô hình. CV được làm theo hai cách:

- **CV học một lần** (cách dùng trong toàn bài): từ điển, IDF, giao dịch top-50, $\delta$, tập FI và ba mô hình PV-DBOW học **một lần trên toàn bộ tập train**; trong mỗi fold chỉ học lại bộ phân loại. Các bước này không dùng nhãn, nhưng bài thuộc phần kiểm định của fold vẫn tham gia học chúng.
- **CV học lại theo fold**: trong mỗi fold, toàn bộ đường ống (từ điển, IDF, giao dịch, $\delta$ bằng elbow, tập FI, các mô hình PV-DBOW và bộ phân loại) được học lại chỉ trên 2/3 tập train; vector của phần kiểm định được suy luận từ các mô hình đó. Cách này không rò rỉ thông tin nào từ phần kiểm định.

**Bảng 2.** Macro-F1 trung bình qua 3 fold CV trên tập train (C = 1, seed 1).

| Ứng viên | CV học một lần | CV học lại theo fold |
|---|---|---|
| **Trans2Vec-CAT** | **0,873** | **0,875** |
| Trans2Vec-JOI | 0,862 | 0,867 |
| TRANS-IT | 0,861 | 0,865 |
| Trans2Vec-IND | 0,858 | 0,862 |
| TRANS-FI | 0,844 | 0,848 |

Hai cách cho cùng thứ hạng, và CAT đứng đầu ở cả hai. Khi học lại theo fold, $\delta$ chọn bằng elbow vẫn là 0,535% ở cả ba fold, số FI dao động 3.642–3.697 (so với 3.586 khi học trên toàn tập train). Điểm CV học lại theo fold cao hơn 0,002–0,005 ở mọi ứng viên, nên việc học các bước không giám sát trên toàn tập train không làm CV lạc quan hơn. Các đối chứng 384 chiều ở Mục 3.3 cũng giữ nguyên thứ tự khi học lại theo fold: ở C = 1, JOI×3 (0,877) > CAT (0,875) > JOI 384 chiều (0,867); khi chọn thêm C, JOI 384 chiều (0,881), CAT (0,880) và JOI×3 (0,879) gần như ngang nhau.

**Mô hình đối chứng.** Phiên bản Trans2Vec gốc được tái lập theo đúng mã nguồn công bố của nhóm tác giả [@trans2vec]. Trong thiết lập này, Doc2Vec được huấn luyện theo cơ chế truyền dẫn (transductive) trên toàn bộ 84.132 văn bản (bao gồm cả tập test nhưng không sử dụng nhãn) trong 50 epoch, sử dụng vector không chuẩn hóa kết hợp bộ phân loại LinearSVC (C = 1). Do công cụ khai phá FI nguyên bản chỉ hỗ trợ hệ điều hành Windows, chúng tôi sử dụng chung bộ 3.586 FI đã khai phá ở trên cho toàn bộ các mô hình; đồng thời đảm bảo tính công bằng bằng cách áp dụng cùng quy trình tiền xử lý và phân chia dữ liệu. Ngoài họ Trans2Vec, chúng tôi đưa thêm một mốc tham chiếu là **PV-DBOW thường trên toàn văn**: cùng cấu hình Doc2Vec, cùng từ vựng, nhưng đầu vào là toàn bộ chuỗi từ của bài (giữ thứ tự và số lần lặp) thay vì tập item và FI.

**Độ đo đánh giá.** Độ đo chính được sử dụng là Macro-F1, tính trung bình cộng không trọng số chỉ số F1 của cả 10 chuyên mục:

$$\text{Macro-F1}=\frac{1}{C}\sum_{c=1}^{C}\frac{2\,P_c R_c}{P_c+R_c}.$$

Bên cạnh đó, chúng tôi cũng báo cáo thêm các chỉ số Accuracy, Precision (macro) và Recall (macro) để có cái nhìn toàn diện.

**Độ ổn định và kiểm định thống kê.** Bảng 3 và Bảng 4 báo trung bình ± độ lệch chuẩn qua 10 seed; phân tích giao thức ở Mục 4.1 dùng 3 seed. Hai loại dao động được kiểm định riêng. Dao động do seed: với mỗi cặp mô hình, chúng tôi đếm số seed mô hình này thắng và dùng kiểm định Wilcoxon ghép cặp theo seed (thắng 10/10 tương ứng $p=0{,}002$). Dao động do mẫu test (seed 1): bootstrap ghép cặp 1.000 lần cho khoảng tin cậy 95% của chênh Macro-F1 (ký hiệu CI), và McNemar dạng chính xác cho số bài đúng/sai. Mã nguồn, nhật ký chạy có dấu thời gian và toàn bộ kết quả trung gian được lưu lại để có thể kiểm chứng.

**Cấu hình phần cứng.** Toàn bộ thực nghiệm được triển khai trên máy tính MacBook trang bị vi xử lý Apple M3 Pro, bộ nhớ RAM 18 GB. Tất cả các mô hình đều được thực hiện hoàn toàn trên CPU và không sử dụng GPU.

### 3.2 Kết quả chính

Bảng 3 tổng hợp hiệu năng phân loại của các mô hình trên tập kiểm thử gồm 50.373 bài báo.

<!-- docx:section-end cols=2 -->

**Bảng 3.** Kết quả phân loại trên tập test VNTC-10 (thời gian tính bằng giây là tổng chi phí khai phá FI, huấn luyện embedding, suy luận 84.132 bài và huấn luyện bộ phân loại trên CPU). Các độ đo là trung bình qua 10 seed, kèm độ lệch chuẩn cho Accuracy và Macro-F1; thời gian đo ở seed 1. Dòng cuối là mốc tham chiếu ngoài họ Trans2Vec (3 seed). Số được làm tròn 3 chữ số; mọi mức chênh trong bài tính trên giá trị chưa làm tròn.

| Mô hình | Số chiều | Acc. | Prec. | Rec. | **Macro-F1** | Thời gian |
|---|---|---|---|---|---|---|
| Trans2Vec gốc (LinearSVC) | 128 | 0,851 ± 0,001 | 0,823 | 0,824 | 0,823 ± 0,001 | 120 s |
| TRANS-FI | 128 | 0,854 ± 0,001 | 0,826 | 0,826 | 0,826 ± 0,001 | 49 s |
| Trans2Vec-IND | 128 | 0,869 ± 0,001 | 0,845 | 0,842 | 0,843 ± 0,001 | 135 s |
| TRANS-IT | 128 | 0,873 ± 0,001 | 0,850 | 0,846 | 0,847 ± 0,001 | 86 s |
| Trans2Vec-JOI | 128 | 0,875 ± 0,001 | 0,851 | 0,848 | 0,849 ± 0,001 | 94 s |
| **Trans2Vec-CAT** | 384 | **0,882 ± 0,001** | **0,859** | **0,855** | **0,857 ± 0,001** | **226 s** |
| *PV-DBOW toàn văn (tham chiếu)* | 128 | 0,885 | 0,866 | 0,859 | 0,862 ± 0,001 | 263 s |

<!-- docx:section-end cols=1 -->

CAT đạt kết quả cao nhất trong họ Trans2Vec trên cả bốn độ đo. Trung bình qua 10 seed, CAT hơn Trans2Vec gốc 0,034 Macro-F1 (0,8569 so với 0,8227; thắng ở cả 10 seed, chênh từng seed 0,032–0,037) và hơn biến thể đơn tốt nhất là JOI 0,008 (0,8569 so với 0,8490; thắng 10/10, chênh từng seed 0,007–0,009). Ở seed 1, mức hơn JOI cũng có ý nghĩa xét theo mẫu test: CI 95% là [0,006; 0,010], McNemar cho 1.066 bài CAT đúng mà JOI sai so với 703 bài ngược lại ($p<10^{-17}$). Thứ hạng của năm ứng viên trên tập test trùng khớp với kết quả kiểm định chéo ở Bảng 2, nên việc chọn CAT trong năm ứng viên này không phụ thuộc vào tập kiểm thử. Ngoài ra, độ chênh lệch giữa Precision và Recall trên các mô hình đều nhỏ hơn 0,01, phản ánh sự cân bằng tốt giữa độ chính xác và độ phủ.

Mốc tham chiếu PV-DBOW trên toàn văn đạt 0,862 ± 0,001, cao hơn CAT khoảng 0,005. Mốc này dùng thông tin mà cả họ Trans2Vec bỏ đi khi biến bài báo thành tập 50 item: thứ tự và tần suất từ. Chúng tôi báo cáo mốc này để định vị đúng phạm vi của kết quả: CAT là biến thể tốt nhất **trong họ biểu diễn dựa trên tập item và FI**, chứ không phải biểu diễn tốt nhất cho VNTC-10.

Về chi phí tính toán, do kết hợp đồng thời cả ba mô hình thành phần IT, FI và JOI, tổng thời gian thực thi của CAT là 226 giây, xấp xỉ tổng thời gian của ba mô hình đơn lẻ (so với 94 giây của JOI) và chậm hơn khoảng 1,9 lần so với Trans2Vec gốc (120 giây). Bù lại, CAT vận hành theo cơ chế quy nạp (inductive), không yêu cầu dữ liệu kiểm thử phải xuất hiện trong lúc huấn luyện, nên có thể dự đoán ngay cho các bài báo mới phát sinh.

### 3.3 Phân tích loại bỏ và đối chứng số chiều

Phần này trả lời câu hỏi: mức tăng của CAT có thật sự đến từ việc ghép **ba góc nhìn khác nhau**, hay chỉ do vector dài hơn (384 so với 128 chiều), do ghép nhiều mô hình, hoặc do cách chỉnh bộ phân loại? Chúng tôi so sánh 12 cấu hình, đều dùng chuẩn hóa L2 từng khối và cùng một bộ phân loại hồi quy logistic:

- **Bảy tổ hợp của ba góc nhìn:** IT, FI, JOI, IT+FI, IT+JOI, FI+JOI và IT+FI+JOI (chính là CAT), kèm IND để đối chiếu với Bảng 3.
- **Cùng 384 chiều nhưng chỉ một góc nhìn:** JOI và IT huấn luyện trực tiếp với $d=384$.
- **Ghép ba mô hình của cùng một góc nhìn:** JOI×3 và IT×3, mỗi khối là một mô hình 128 chiều học với seed khác nhau. Đối chứng này có cùng số chiều và cùng cách ghép với CAT, nhưng không thêm góc nhìn mới; nó tách hiệu ứng "ghép nhiều mô hình" khỏi hiệu ứng "nhiều góc nhìn".

Mỗi cấu hình được chấm theo hai cách chọn C: C = 1 như bài, và C chọn bằng 3-fold CV trên tập train trong lưới {0,1; 1; 10; 100}. Mọi cấu hình dùng cùng bộ phân loại, cùng lưới C và cùng 10 seed: ở lần $r$ ($r=1,\dots,10$), các góc nhìn và các mô hình 384 chiều dùng seed $r$; các đối chứng ×3 dùng seed $r$, $r+3$, $r+6$. Như vậy CAT và các đối chứng được so ghép cặp theo từng seed. Kết quả ở Bảng 4.

<!-- docx:section-end cols=2 -->

**Bảng 4.** Phân tích loại bỏ trên VNTC-10 (trung bình qua 10 seed; Test kèm độ lệch chuẩn). CV: Macro-F1 3-fold trên train (học một lần) tại C = 1 và tại C tốt nhất. Hai cột cuối: chênh Macro-F1 test trung bình của CAT so với cấu hình đó, trong ngoặc là số seed CAT thắng trên 10; giá trị dương là CAT tốt hơn. Thắng 10/10 hoặc 0/10 tương ứng Wilcoxon $p=0{,}002$.

| Cấu hình | Số chiều | CV (C = 1) | CV (C tốt nhất) | Test, C = 1 | Test, C chọn bằng CV | CAT − cấu hình, C = 1 | CAT − cấu hình, C chọn bằng CV |
|-------------|-------|-------|-------|------------|------------|------------|------------|
| IT | 128 | 0,8616 | 0,8650 | 0,8474 ± 0,0008 | 0,8492 ± 0,0010 | +0,0095 (10/10) | +0,0072 (10/10) |
| FI | 128 | 0,8449 | 0,8452 | 0,8258 ± 0,0008 | 0,8260 ± 0,0007 | +0,0311 (10/10) | +0,0304 (10/10) |
| JOI | 128 | 0,8632 | 0,8667 | 0,8490 ± 0,0012 | 0,8512 ± 0,0012 | +0,0079 (10/10) | +0,0053 (10/10) |
| IT+FI | 256 | 0,8679 | 0,8688 | 0,8516 ± 0,0007 | 0,8521 ± 0,0010 | +0,0053 (10/10) | +0,0044 (10/10) |
| IT+JOI | 256 | 0,8698 | 0,8722 | 0,8546 ± 0,0010 | 0,8557 ± 0,0012 | +0,0023 (10/10) | +0,0007 (7/10) |
| FI+JOI | 256 | 0,8677 | 0,8693 | 0,8525 ± 0,0009 | 0,8537 ± 0,0012 | +0,0044 (10/10) | +0,0027 (10/10) |
| **IT+FI+JOI (CAT)** | 384 | 0,8724 | 0,8733 | 0,8569 ± 0,0012 | 0,8564 ± 0,0013 | — | — |
| IND | 128 | 0,8586 | 0,8605 | 0,8430 ± 0,0009 | 0,8440 ± 0,0013 | +0,0139 (10/10) | +0,0124 (10/10) |
| JOI, $d=384$ | 384 | 0,8661 | 0,8742 | 0,8520 ± 0,0008 | **0,8594 ± 0,0008** | +0,0048 (10/10) | −0,0029 (0/10) |
| IT, $d=384$ | 384 | 0,8645 | 0,8739 | 0,8507 ± 0,0006 | 0,8584 ± 0,0011 | +0,0062 (10/10) | −0,0020 (1/10) |
| JOI×3 (3 mô hình) | 384 | **0,8737** | **0,8743** | **0,8587 ± 0,0009** | 0,8583 ± 0,0011 | −0,0019 (1/10) | −0,0018 (0/10) |
| IT×3 (3 mô hình) | 384 | 0,8728 | 0,8731 | 0,8577 ± 0,0011 | 0,8572 ± 0,0015 | −0,0008 (3/10) | −0,0008 (4/10) |

<!-- docx:section-end cols=1 -->

Bảng 4 cho bốn nhận xét.

**(1) Mỗi góc nhìn đều thêm thông tin.** Mỗi tổ hợp hai góc nhìn đều tốt hơn từng góc nhìn thành phần của nó; ở C = 1, CAT tốt hơn cả ba tổ hợp hai góc nhìn ở cả 10 seed. Riêng phần đóng góp của FI (CAT so với IT+JOI) nhỏ: +0,0023 Macro-F1 ở C = 1 (thắng 10/10; ở seed 1, McNemar 689 bài so với 555 bài, $p=0{,}0002$). Như vậy, FI dù yếu nhất khi đứng riêng (0,826) vẫn mang tín hiệu mà IT và JOI chưa có.

**(2) Thứ tự giữa các tổ hợp gần như không phụ thuộc cách chọn C.** Ở cả hai cách chọn C, thứ tự là JOI > IT > FI với góc nhìn đơn, và mỗi tổ hợp đều không kém các góc nhìn thành phần của nó. Ngoại lệ duy nhất: khi C chọn bằng CV, CAT chỉ hơn IT+JOI 0,0007 (thắng 7/10 seed, Wilcoxon $p=0{,}13$), tức không phân biệt được; phần đóng góp của FI chỉ thấy rõ ở C = 1.

**(3) So với JOI 384 chiều: kết luận phụ thuộc cách chọn C.** Với cùng bộ phân loại, cùng seed và C = 1, CAT hơn JOI 384 chiều 0,0048 ở cả 10 seed. Nhưng mô hình một góc nhìn 384 chiều cần điều chuẩn yếu hơn: khi C được chọn bằng CV (cả 10 seed đều chọn C = 10), JOI 384 chiều đạt 0,8594, **cao hơn** CAT (0,8564) ở cả 10 seed; IT 384 chiều cũng cao hơn CAT ở 9/10 seed. Nếu chọn cả cấu hình lẫn C bằng CV trên tập train, JOI×3 và JOI 384 chiều có điểm CV cao nhất (0,8743 và 0,8742, so với 0,8733 của CAT).

**(4) Ghép ba mô hình cùng một góc nhìn cũng đạt mức của CAT.** JOI×3 hơn CAT 0,0019 (CAT chỉ thắng 1/10 seed ở C = 1 và 0/10 ở C chọn bằng CV); IT×3 ngang CAT (CAT thắng 3/10 và 4/10, $p\ge0{,}13$). Như vậy, lợi ích của phép ghép chủ yếu đến từ việc **ghép nhiều embedding học độc lập** (có thể do trung bình hóa được phần nhiễu ngẫu nhiên của từng lần huấn luyện PV-DBOW), chứ không đặc thù cho ba góc nhìn IT, FI, JOI.

Tóm lại, câu trả lời cho câu hỏi đầu mục là **một phần**. CAT tốt hơn mọi biến thể gốc và mọi tổ hợp con một cách ổn định qua 10 seed, và FI đóng góp một phần nhỏ, chỉ có ý nghĩa thống kê ở C = 1. Tuy nhiên, khi so với các đối chứng cùng 384 chiều được chỉnh C đúng cách hoặc ghép nhiều seed, CAT không còn ưu thế về độ chính xác. Điểm khác biệt còn lại của CAT là mỗi khối gắn với một loại đơn vị đọc được (từ, FI), nhờ đó có thể phân rã quyết định theo khối (Mục 4.3). Với JOI×3 hoặc một mô hình 384 chiều, các khối không mang nghĩa riêng nên không có cách phân rã này.
