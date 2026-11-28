---
title: "Trans2Vec-CAT: Ghép biểu diễn item, tập phổ biến và biểu diễn kết hợp cho phân loại chuyên mục tin tức tiếng Việt"
author:
  - "[Tác giả 1], [Tác giả 2]"
  - "[Đơn vị]"
  - "[email]"
lang: vi-VN
abstract: |
  Bài báo này giới thiệu Trans2Vec-CAT, một biểu diễn văn bản nhẹ cho bài toán phân loại chuyên mục tin tức tiếng Việt. Mô hình dựa trên Trans2Vec, phương pháp học embedding cho dữ liệu giao dịch từ item và tập phổ biến (frequent itemset, FI). Trans2Vec-CAT nối ba vector đã chuẩn hóa của cùng một bài báo: vector học từ item (IT), vector học từ FI và vector học đồng thời (JOI). Sau đó, một bộ phân loại hồi quy logistic được huấn luyện trên vector 384 chiều này. Mô hình không cần huấn luyện thêm embedding và chạy hoàn toàn trên CPU. Chúng tôi cũng chỉ ra một lỗi trong giao thức đánh giá thường dùng với PV-DBOW: vector train và vector test được sinh bằng hai quy trình khác nhau. Lỗi này làm giảm 7–8 điểm Macro-F1. Trên VNTC-10 (33.759 bài train, 50.373 bài test, 10 chuyên mục), Trans2Vec-CAT đạt Macro-F1 0,857. Kết quả này cao hơn Trans2Vec gốc 0,033 và cao hơn biến thể đơn tốt nhất (JOI) 0,008. Toàn bộ quy trình mất 226 giây trên CPU, và kết quả giải thích được bằng các cụm từ phổ biến.
---


## 1. Giới thiệu

Phân loại chuyên mục tin tức là một bài toán cơ bản của xử lý văn bản [1, 2]. Các mô hình học sâu cho độ chính xác cao trên nhiều tác vụ [3], nhưng thường cần GPU để huấn luyện và suy luận nhanh. Ngoài ra, khó giải thích vì sao chúng gán một bài vào một chuyên mục. Trong các hệ thống nhỏ, chạy trên CPU, hoặc cần giải thích cho biên tập viên, biểu diễn nhẹ vẫn có chỗ đứng.

Trans2Vec [4] là một biểu diễn như vậy. Phương pháp coi mỗi văn bản là một giao dịch (transaction), mỗi từ là một item. Trước hết, phương pháp khai phá các tập phổ biến (FI) [5, 6]. Sau đó, item và FI được dùng như "từ" trong mô hình PV-DBOW [7] để học một vector dày cho mỗi văn bản. FI là các cụm từ đọc được, nên có thể dùng để giải thích kết quả. Bài gốc đề xuất bốn biến thể: TRANS-IT, TRANS-FI, Trans2Vec-IND và Trans2Vec-JOI. Các biến thể được đánh giá trên dữ liệu tiếng Anh và dữ liệu giao dịch, chưa thử trên tiếng Việt.

Các nghiên cứu phân loại tin tức tiếng Việt trên VNTC đã thử nhiều biểu diễn, từ biểu diễn túi từ đến học sâu [8, 9, 10]. Theo hiểu biết của chúng tôi, chưa có công trình nào đánh giá Trans2Vec trên tin tức tiếng Việt. Khi đánh giá, chúng tôi gặp hai vấn đề:

- **Mỗi biến thể chỉ nhìn bài báo theo một góc.** IT giữ thông tin từ đơn, FI giữ thông tin đồng xuất hiện, JOI trộn cả hai vào một vector. Bài gốc chọn một biến thể duy nhất và bỏ phần bổ sung giữa chúng.
- **Giao thức đánh giá chưa nhất quán.** Vector train thường lấy trực tiếp từ mô hình đã huấn luyện, còn vector test được suy luận lại. Hai quy trình này cho hai phân phối khác nhau, nên điểm số thấp hơn thực tế.

Đóng góp của bài báo gồm:

1. **Trans2Vec-CAT**: nối ba vector IT, FI và JOI đã chuẩn hóa, rồi để bộ phân loại tuyến tính tự học trọng số cho từng góc nhìn. Cách làm này không cần huấn luyện thêm embedding. Mô hình được chọn bằng kiểm định chéo (CV) trên tập train, cùng với bốn biến thể của bài gốc.
2. **Một giao thức đánh giá nhất quán** cho PV-DBOW: vector train được suy luận lại bằng đúng quy trình của vector test. Chỉ riêng thay đổi này đã tăng 7–8 điểm Macro-F1.
3. **Đánh giá đầy đủ trên VNTC-10**: so với Trans2Vec gốc và bốn biến thể; đo chi phí trên cùng một máy; phân tích lỗi theo chuyên mục.

## 2. Mô hình Trans2Vec-CAT

### 2.1 Văn bản như giao dịch

Gọi $\mathcal{D}$ là tập bài báo train. Mỗi bài $t$ được tách từ, rồi chỉ giữ $k$ từ có trọng số tf·idf cao nhất. Tập từ đó là giao dịch $T_t$, và mỗi từ là một item. Độ hỗ trợ của một tập item $X$ là:

$$\operatorname{supp}(X)=\frac{\lvert\{T\in\mathcal{D}: X\subseteq T\}\rvert}{\lvert\mathcal{D}\rvert}.$$

Tập phổ biến là $\mathcal{F}=\{X : \operatorname{supp}(X)\ge\delta,\ \lvert X\rvert\le 3\}$. Ngưỡng $\delta$ được chọn bằng phương pháp elbow trên đường cong "số FI theo $\delta$", không dùng nhãn [4]. Với mỗi bài, ta có hai tập token:

$$I(T_t)=T_t,\qquad F(T_t)=\{X\in\mathcal{F}: X\subseteq T_t\}.$$

### 2.2 Ba góc nhìn: IT, FI và JOI

Cả ba biến thể đều dùng PV-DBOW [7] với negative sampling [11]. Gọi $S(T_t)$ là tập token của bài $t$, $\mathbf{v}_t\in\mathbb{R}^{d}$ là vector của bài và $\mathbf{u}_p$ là vector của token $p$. Hàm mất mát của một bài là:

$$\begin{aligned}\mathcal{L}(t)=-\sum_{p\in S(T_t)}\Big[&\log\sigma\big(\mathbf{u}_p^{\top}\mathbf{v}_t\big)\\&+\sum_{n=1}^{K}\mathbb{E}_{p_n\sim P_n}\log\sigma\big(-\mathbf{u}_{p_n}^{\top}\mathbf{v}_t\big)\Big],\end{aligned}$$

trong đó $\sigma$ là hàm sigmoid, $K$ là số mẫu âm và $P_n$ là phân phối nhiễu. Ba biến thể chỉ khác nhau ở $S(T_t)$:

| Biến thể | Tập token $S(T_t)$ | Thông tin giữ lại |
|---|---|---|
| TRANS-IT | $I(T_t)$ | Từ đơn |
| TRANS-FI | $F(T_t)$ | Đồng xuất hiện của các từ |
| Trans2Vec-JOI | $I(T_t)\cup F(T_t)$ | Cả hai, trộn trong một vector |

### 2.3 Ghép ba góc nhìn

Gọi $\tilde{\mathbf{v}}=\mathbf{v}/\lVert\mathbf{v}\rVert_2$ là vector đã chuẩn hóa L2. Trans2Vec-CAT biểu diễn bài $t$ bằng:

$$\mathbf{z}_t=\big[\,\tilde{\mathbf{v}}^{\mathrm{IT}}_t\ ;\ \tilde{\mathbf{v}}^{\mathrm{FI}}_t\ ;\ \tilde{\mathbf{v}}^{\mathrm{JOI}}_t\,\big]\in\mathbb{R}^{3d}.$$

Mỗi khối được chuẩn hóa riêng, nên không khối nào lấn át khối khác về độ lớn. Bộ phân loại là hồi quy logistic đa lớp trên $C$ chuyên mục:

$$P(y=c\mid\mathbf{z})=\frac{\exp\big(\mathbf{w}_c^{\top}\mathbf{z}+b_c\big)}{\sum_{c'=1}^{C}\exp\big(\mathbf{w}_{c'}^{\top}\mathbf{z}+b_{c'}\big)}.$$

Tham số được học bằng cách cực tiểu hóa:

$$\min_{W,\mathbf{b}}\ \tfrac{1}{2}\lVert W\rVert_F^{2}-\lambda\sum_{t\in\mathcal{D}}\log P(y_t\mid\mathbf{z}_t).$$

Trong đó $\lambda$ là hệ số điều chuẩn, ứng với tham số C của scikit-learn. Bộ phân loại học trọng số $\mathbf{w}_c$ riêng trên từng khối, nên tự quyết định nên tin góc nhìn nào cho mỗi chuyên mục. Biến thể IND của bài gốc lấy trung bình $\tfrac{1}{2}(\tilde{\mathbf{v}}^{\mathrm{IT}}+\tilde{\mathbf{v}}^{\mathrm{FI}})$. Đây là một tổ hợp tuyến tính cố định của hai khối đầu, nên CAT bao hàm được IND.

### 2.4 Giao thức suy luận nhất quán

PV-DBOW học $\mathbf{v}_t$ cho các bài train ngay trong lúc huấn luyện. Bài mới thì phải suy luận: giữ cố định $\{\mathbf{u}_p\}$ rồi tối ưu riêng $\mathbf{v}$:

$$\hat{\mathbf{v}}_t=\arg\min_{\mathbf{v}}\ \mathcal{L}(t;\mathbf{v}).$$

Cách làm phổ biến là lấy vector train từ mô hình và suy luận vector test. Như vậy, bộ phân loại học trên một phân phối nhưng được chấm trên một phân phối khác. Chúng tôi suy luận lại **cả vector train** bằng đúng quy trình dùng cho bài test. Vector đưa vào bộ phân loại vì vậy luôn được sinh cùng một cách, ở cả lúc huấn luyện lẫn lúc dùng thật. Ảnh hưởng của lựa chọn này được đo ở Mục 4.

## 3. Thực nghiệm

### 3.1 Thiết lập

**Dữ liệu.** VNTC-10 [8] gồm 84.132 bài báo thuộc 10 chuyên mục. Chúng tôi giữ nguyên cách chia gốc: 33.759 bài train và 50.373 bài test. Phân phối chuyên mục ở hai tập khác nhau rõ rệt (Bảng 1). Bài dài trung bình 488 âm tiết, trung vị 351.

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

**Mốc so sánh.** **Trans2Vec gốc** chạy theo mã nguồn của tác giả [4]. Doc2Vec học trên toàn bộ 84.132 bài, gồm cả bài test nhưng không dùng nhãn (transductive). Cấu hình gồm 50 epoch, vector không chuẩn hóa và LinearSVC với C = 1. Chương trình khai phá FI gốc chỉ chạy trên Windows, nên chúng tôi dùng cùng bộ 3.586 FI ở trên. Mọi mô hình khác đều dùng cùng tập FI, cùng tiền xử lý và cùng cách chia dữ liệu.

**Độ đo.** Độ đo chính là Macro-F1, trung bình đều F1 của 10 chuyên mục:

$$\text{Macro-F1}=\frac{1}{C}\sum_{c=1}^{C}\frac{2\,P_c R_c}{P_c+R_c}.$$

Chúng tôi báo thêm Accuracy, Precision (macro) và Recall (macro).

**Phần cứng.** Mọi thực nghiệm chạy trên một MacBook Apple M3 Pro, RAM 18 GB. Mọi mô hình chạy trên CPU, không dùng GPU.

### 3.2 Kết quả chính

Bảng 3 trình bày kết quả trên 50.373 bài test.


**Bảng 3.** Kết quả phân loại trên tập test VNTC-10. Chi phí là tổng thời gian khai phá FI (nếu cần), huấn luyện embedding, suy luận 84.132 bài và huấn luyện bộ phân loại, trên CPU.

| Mô hình | Số chiều | Accuracy | Precision | Recall | **Macro-F1** | Chi phí |
|---|---|---|---|---|---|---|
| Trans2Vec gốc (LinearSVC) | 128 | 0,852 | 0,824 | 0,824 | 0,823 | 120 s |
| TRANS-FI | 128 | 0,854 | 0,827 | 0,826 | 0,826 | 49 s |
| Trans2Vec-IND | 128 | 0,870 | 0,844 | 0,841 | 0,842 | 135 s |
| TRANS-IT | 128 | 0,874 | 0,850 | 0,846 | 0,847 | 86 s |
| Trans2Vec-JOI | 128 | 0,875 | 0,851 | 0,848 | 0,849 | 94 s |
| **Trans2Vec-CAT** | 384 | **0,882** | **0,859** | **0,855** | **0,857** | **226 s** |


Trong họ Trans2Vec, CAT tốt nhất trên cả bốn độ đo. CAT hơn Trans2Vec gốc 0,033 Macro-F1 và hơn biến thể đơn tốt nhất (JOI) 0,008. Thứ tự của các biến thể trên tập test giữ nguyên như khi chọn bằng CV (Bảng 2). Như vậy, việc chọn CAT không phụ thuộc vào tập test. Ở các mô hình Trans2Vec, Precision và Recall chênh nhau dưới 0,01, tức không mô hình nào thiên hẳn về một phía.

Về chi phí, CAT dùng lại ba mô hình IT, FI và JOI, nên tốn gần bằng tổng của ba mô hình này: 226 giây so với 94 giây của JOI. CAT chậm hơn Trans2Vec gốc (120 giây) khoảng 1,9 lần. Đổi lại, CAT không cần thấy văn bản test khi huấn luyện, nên dùng được ngay cho bài mới.

## 4. Thảo luận

**Kết quả tổng thể.** Ghép ba góc nhìn có lợi, nhưng mức tăng nhỏ. CAT hơn JOI 0,008 Macro-F1 trên tập test và 0,011 trên CV. Chênh lệch này chưa được kiểm định thống kê. Phần lớn mức tăng so với Trans2Vec gốc (+0,033) đến từ hai nguồn: giao thức suy luận nhất quán cùng bộ phân loại logistic (JOI đã hơn bản gốc 0,026), và phép ghép (thêm 0,008). FI đứng riêng thì yếu nhất (0,826). Tuy vậy, khi được ghép với IT và JOI, FI vẫn góp phần thông tin mà hai vector kia không có.

**Ảnh hưởng của giao thức đánh giá.** Chúng tôi giữ nguyên mô hình JOI và LinearSVC với C = 1, chỉ đổi cách sinh vector train. Lấy vector train trực tiếp từ mô hình cho Macro-F1 0,766 (trung bình 3 seed). Suy luận lại vector train như vector test cho 0,842. Mức chênh 7–8 điểm này lớn hơn mọi khác biệt giữa các biến thể. Giao thức không nhất quán còn gây hai hệ quả phụ:

- CV trên train chọn C quá lớn (10–100), trong khi điểm test lại giảm;
- xuất hiện những "cải thiện nhờ FI" giả, lên tới +4 điểm, và chúng gần như biến mất khi đánh giá nhất quán.

Bản gốc chạy transductive đạt 0,823. Nó tránh được lệch phân phối vì vector test được học cùng lúc với vector train. Đổi lại, bản này phải thấy văn bản test khi huấn luyện, nên không dùng được cho bài mới đến. Khuyến nghị của chúng tôi: với mọi mô hình họ PV-DBOW, vector train và vector test phải được sinh bằng cùng một quy trình.

**Ảnh hưởng theo chuyên mục.** Bảng 4 cho thấy độ khó của các chuyên mục giống nhau ở cả hai mô hình. Thể thao dễ nhất nhờ từ vựng đặc thù. Đời sống và Khoa học khó nhất. Đây là hai chuyên mục nhỏ nhất của tập test và có nội dung "lai". CAT cải thiện so với bản gốc nhiều nhất chính ở hai chuyên mục này (+0,063 và +0,052 F1).

**Bảng 4.** F1 theo chuyên mục trên tập test.

| Chuyên mục | Trans2Vec gốc | CAT | Chênh lệch |
|---|---|---|---|
| DS | 0,567 | 0,630 | +0,063 |
| KH | 0,690 | 0,742 | +0,052 |
| XH | 0,774 | 0,825 | +0,051 |
| KD | 0,820 | 0,860 | +0,040 |
| PL | 0,852 | 0,872 | +0,020 |
| SK | 0,876 | 0,903 | +0,027 |
| VH | 0,880 | 0,913 | +0,033 |
| VT | 0,902 | 0,923 | +0,021 |
| TG | 0,908 | 0,923 | +0,015 |
| TT | 0,965 | 0,974 | +0,009 |

CAT sai 5.925 bài. Năm cặp chuyên mục hay nhầm nhất chiếm 39% số lỗi. Ba cặp đứng đầu giống nhau ở cả CAT và bản gốc: Kinh doanh và Xã hội (bài bất động sản, đô thị), Pháp luật và Xã hội (bài án hình sự), Đời sống và Văn hóa (bài văn nghệ, giải trí). Điều này gợi ý rằng phần lớn lỗi đến từ ranh giới mờ giữa các chuyên mục của VNTC, không phải do một biến thể cụ thể. Ngoài ra, 553 bài test trùng nội dung với một bài khác nhưng mang nhãn khác. Do đó, ít nhất 4,3% số lỗi của CAT là không thể tránh. Theo độ dài bài, tỉ lệ lỗi có hình chữ U: bài dưới 150 từ sai 14,5%, bài 150–600 từ sai 10,6%, bài từ 1.200 từ trở lên sai 17,8%.

**Chi phí và khả năng giải thích.** Toàn bộ quy trình CAT, từ khai phá FI, huấn luyện ba mô hình, suy luận 84.132 bài đến huấn luyện bộ phân loại, mất 226 giây trên CPU. Vector CAT có 384 chiều, vẫn là vector dày và nhỏ. Xác suất của CAT khá đáng tin. Nếu chỉ tự động gán nhãn khi xác suất lớn nhất từ 0,9 trở lên, mô hình phủ 62,1% số bài với độ chính xác 0,983. Trong các bài bị gán sai, nhãn đúng đứng thứ hai ở 71,9% trường hợp. Ngoài ra, FI của mỗi chuyên mục là các cụm từ đọc được, nên có thể dùng để giải thích vì sao một bài được xếp vào một chuyên mục.

**Kết luận rút ra.** Trans2Vec-CAT là mô hình tốt nhất trong họ Trans2Vec trên tin tức tiếng Việt. Mô hình chỉ cần CPU và vài phút huấn luyện. Phần lớn mức tăng so với bản gốc đến từ giao thức suy luận nhất quán cùng bộ phân loại logistic; phép ghép thêm một phần nhỏ, thấy được trên cả CV lẫn tập test. CAT phù hợp khi tài nguyên tính toán hạn chế hoặc khi cần giải thích kết quả. Hạn chế còn lại của cả họ Trans2Vec là biểu diễn dạng tập hợp, bỏ qua tần suất từ trong bài.

## 5. Kết luận

Bài báo này trình bày Trans2Vec-CAT, một biểu diễn văn bản cho phân loại chuyên mục tin tức tiếng Việt. Mô hình ghép ba vector Trans2Vec đã chuẩn hóa (IT, FI, JOI), rồi học bộ phân loại logistic trên vector ghép. Chúng tôi cũng đề xuất suy luận vector train và test theo cùng một quy trình. Trên VNTC-10, Trans2Vec-CAT đạt Macro-F1 0,857, cao hơn Trans2Vec gốc 0,033. Toàn bộ quy trình chạy trên CPU trong 226 giây. Hướng tiếp theo gồm hai việc: đưa thông tin tần suất trở lại biểu diễn, ví dụ bằng FI có trọng số; và kiểm định thống kê mức chênh giữa các biến thể.

## Hạn chế

- Chỉ đánh giá trên một tập dữ liệu (VNTC-10, giai đoạn 2003–2006, 10 chuyên mục), với một lần chia train và test.
- Các biến thể Trans2Vec chạy với một seed. Chênh lệch giữa CAT và JOI (0,008) chưa được kiểm định thống kê.
- Phân phối chuyên mục của train và test khác nhau. Nhãn có nhiễu: ít nhất 553 bài test trùng nội dung với một bài khác nhưng mang nhãn khác.
- Trans2Vec gốc được chạy lại bằng bộ FI của chúng tôi, không dùng chương trình khai phá gốc của tác giả.

## Tài liệu tham khảo

[1] F. Sebastiani, "Machine learning in automated text categorization," *ACM Computing Surveys*, vol. 34, no. 1, pp. 1–47, 2002.

[2] Q. Li, H. Peng, J. Li, C. Xia, R. Yang, L. Sun, P. S. Yu, and L. He, "A survey on text classification: From traditional to deep learning," *ACM Trans. Intelligent Systems and Technology*, vol. 13, no. 2, Art. no. 31, pp. 1–41, 2022, doi: 10.1145/3495162.

[3] S. Minaee, N. Kalchbrenner, E. Cambria, N. Nikzad, M. Chenaghlu, and J. Gao, "Deep learning–based text classification: A comprehensive review," *ACM Computing Surveys*, vol. 54, no. 3, Art. no. 62, pp. 1–40, 2021, doi: 10.1145/3439726.

[4] D. Nguyen, T. D. Nguyen, W. Luo, and S. Venkatesh, "Trans2Vec: Learning transaction embedding via items and frequent itemsets," in *Advances in Knowledge Discovery and Data Mining (PAKDD 2018)*, LNAI vol. 10939, Springer, 2018, pp. 361–372, doi: 10.1007/978-3-319-93040-4_29.

[5] R. Agrawal and R. Srikant, "Fast algorithms for mining association rules in large databases," in *Proc. 20th Int. Conf. Very Large Data Bases (VLDB)*, 1994, pp. 487–499.

[6] J. Han, J. Pei, and Y. Yin, "Mining frequent patterns without candidate generation," in *Proc. ACM SIGMOD Int. Conf. Management of Data*, 2000, pp. 1–12, doi: 10.1145/342009.335372.

[7] Q. Le and T. Mikolov, "Distributed representations of sentences and documents," in *Proc. 31st Int. Conf. Machine Learning (ICML)*, 2014, pp. 1188–1196.

[8] V. C. D. Hoang, D. Dinh, N. L. Nguyen, and H. Q. Ngo, "A comparative study on Vietnamese text classification methods," in *Proc. IEEE Int. Conf. Research, Innovation and Vision for the Future (RIVF)*, 2007, pp. 267–273.

[9] H.-T. Duong and V. T. Hoang, "A survey on the multiple classifier for new benchmark dataset of Vietnamese news classification," in *Proc. 11th Int. Conf. Knowledge and Smart Technology (KST)*, 2019, pp. 23–28.

[10] N. T. Hien, B. T. Thoa, and L. N. H. Hoa, "A study on deep learning for Vietnamese text classification," *J. Military Science and Technology*, no. 95, pp. 85–94, 2024, doi: 10.54939/1859-1043.j.mst.95.2024.85-94.

[11] T. Mikolov, I. Sutskever, K. Chen, G. S. Corrado, and J. Dean, "Distributed representations of words and phrases and their compositionality," in *Advances in Neural Information Processing Systems (NIPS)*, 2013, pp. 3111–3119.
