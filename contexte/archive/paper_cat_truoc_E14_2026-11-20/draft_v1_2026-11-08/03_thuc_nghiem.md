## 3. Thực nghiệm

### 3.1 Thiết lập

**Dữ liệu.** VNTC-10 [@hoang2007] gồm 84.132 bài báo thuộc 10 chuyên mục. Chúng tôi giữ nguyên cách chia gốc: 33.759 bài train và 50.373 bài test. Phân phối chuyên mục ở hai tập khác nhau rõ rệt (Bảng 1). Bài dài trung bình 488 âm tiết, trung vị 351.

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

**Tiền xử lý và khai phá FI.** Văn bản được chuẩn hóa Unicode NFC, chuyển chữ thường, bỏ số và dấu câu, rồi tách từ bằng pyvi. Từ dừng là các từ xuất hiện trong hơn 30% số bài train (78 từ). Từ có tần suất văn bản dưới 3 cũng bị loại. Mỗi bài giữ $k=50$ từ có tf·idf cao nhất. Phương pháp elbow chọn $\delta=0{,}535\%$, tương ứng 181 bài. Kết quả là 3.586 FI, gồm 2.102 FI một từ, 1.069 FI hai từ và 415 FI ba từ. Toàn bộ bước khai phá mất 2,4 giây. Mọi thống kê (từ vựng, IDF, từ dừng, $\delta$, FI, embedding) chỉ tính trên tập train.

**Huấn luyện.** Ba biến thể IT, FI, JOI dùng gensim Doc2Vec PV-DBOW: $d=128$, $K=5$ mẫu âm, 20 epoch, seed 1. Vector train và test đều suy luận theo Mục 2.4. Bộ phân loại là hồi quy logistic với C = 1. Trans2Vec-CAT có $3d=384$ chiều.

**Chọn mô hình.** Chúng tôi so CAT với bốn biến thể bằng CV 3 phần (fold) trên tập train, không dùng tập test (Bảng 2). CAT có Macro-F1 CV cao nhất.

**Bảng 2.** Macro-F1 trung bình qua 3 fold CV trên tập train.

| Ứng viên | Macro-F1 CV |
|---|---|
| **Trans2Vec-CAT** | **0,873** |
| Trans2Vec-JOI | 0,862 |
| TRANS-IT | 0,861 |
| Trans2Vec-IND | 0,858 |
| TRANS-FI | 0,844 |

**Mốc so sánh.** **Trans2Vec gốc** chạy theo mã nguồn của tác giả [@trans2vec]. Doc2Vec học trên toàn bộ 84.132 bài, gồm cả bài test nhưng không dùng nhãn (transductive). Cấu hình gồm 50 epoch, vector không chuẩn hóa và LinearSVC với C = 1. Chương trình khai phá FI gốc chỉ chạy trên Windows, nên chúng tôi dùng cùng bộ 3.586 FI ở trên. Mọi mô hình khác đều dùng cùng tập FI, cùng tiền xử lý và cùng cách chia dữ liệu.

**Độ đo.** Độ đo chính là Macro-F1, trung bình đều F1 của 10 chuyên mục:

$$\text{Macro-F1}=\frac{1}{C}\sum_{c=1}^{C}\frac{2\,P_c R_c}{P_c+R_c}.$$

Chúng tôi báo thêm Accuracy, Precision (macro) và Recall (macro).

**Phần cứng.** Mọi thực nghiệm chạy trên một MacBook Apple M3 Pro, RAM 18 GB. Mọi mô hình chạy trên CPU, không dùng GPU.

### 3.2 Kết quả chính

Bảng 3 trình bày kết quả trên 50.373 bài test.

<!-- docx:section-end cols=2 -->

**Bảng 3.** Kết quả phân loại trên tập test VNTC-10. Chi phí là tổng thời gian khai phá FI (nếu cần), huấn luyện embedding, suy luận 84.132 bài và huấn luyện bộ phân loại, trên CPU.

| Mô hình | Số chiều | Accuracy | Precision | Recall | **Macro-F1** | Chi phí |
|---|---|---|---|---|---|---|
| Trans2Vec gốc (LinearSVC) | 128 | 0,852 | 0,824 | 0,824 | 0,823 | 120 s |
| TRANS-FI | 128 | 0,854 | 0,827 | 0,826 | 0,826 | 49 s |
| Trans2Vec-IND | 128 | 0,870 | 0,844 | 0,841 | 0,842 | 135 s |
| TRANS-IT | 128 | 0,874 | 0,850 | 0,846 | 0,847 | 86 s |
| Trans2Vec-JOI | 128 | 0,875 | 0,851 | 0,848 | 0,849 | 94 s |
| **Trans2Vec-CAT** | 384 | **0,882** | **0,859** | **0,855** | **0,857** | **226 s** |

<!-- docx:section-end cols=1 -->

Trong họ Trans2Vec, CAT tốt nhất trên cả bốn độ đo. CAT hơn Trans2Vec gốc 0,033 Macro-F1 và hơn biến thể đơn tốt nhất (JOI) 0,008. Thứ tự của các biến thể trên tập test giữ nguyên như khi chọn bằng CV (Bảng 2). Như vậy, việc chọn CAT không phụ thuộc vào tập test. Ở các mô hình Trans2Vec, Precision và Recall chênh nhau dưới 0,01, tức không mô hình nào thiên hẳn về một phía.

Về chi phí, CAT dùng lại ba mô hình IT, FI và JOI, nên tốn gần bằng tổng của ba mô hình này: 226 giây so với 94 giây của JOI. CAT chậm hơn Trans2Vec gốc (120 giây) khoảng 1,9 lần. Đổi lại, CAT không cần thấy văn bản test khi huấn luyện, nên dùng được ngay cho bài mới.
