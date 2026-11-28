---
title: "Trans2Vec-CAT: Phương pháp kết hợp ba góc nhìn biểu diễn dựa trên item và tập phổ biến cho bài toán phân loại chuyên mục tin tức tiếng Việt"
author:
  - "Ta Duc Tuong, Bui Danh Huong"
  - "Trường Đại học Công nghệ TP.HCM (HUTECH)"
  - "Email: tuongduc.ta@gmail.com, bd.huong@hutech.edu.vn"
lang: vi-VN
abstract: |
  Bài báo này giới thiệu Trans2Vec-CAT, một phương pháp biểu diễn văn bản gọn nhẹ cho bài toán phân loại chuyên mục tin tức tiếng Việt. Mô hình được phát triển dựa trên Trans2Vec — kỹ thuật học vector nhúng (embedding) cho dữ liệu giao dịch từ các item và tập phổ biến (frequent itemset, FI). Cụ thể, Trans2Vec-CAT kết nối ba vector đã chuẩn hóa L2 của cùng một bài báo, bao gồm: vector học từ item (IT), vector học từ tập phổ biến (FI) và vector học kết hợp (JOI), rồi huấn luyện một bộ phân loại hồi quy logistic trên vector 384 chiều này, hoàn toàn trên CPU. Bên cạnh đó, chúng tôi chỉ ra một bất cập phổ biến trong giao thức đánh giá các mô hình họ PV-DBOW: sinh vector tập huấn luyện và tập kiểm thử bằng hai quy trình khác nhau gây lệch phân phối. Hiệu ứng này lặp lại ở cả 69 phép so sánh (ba biến thể Trans2Vec và PV-DBOW thường, ba số chiều, ba seed, hai bộ phân loại, hai tập dữ liệu), làm giảm 1–2 điểm Macro-F1 với PV-DBOW trên toàn văn và 3–9 điểm với biểu diễn dạng tập token hoặc tiêu đề ngắn. Thực nghiệm trên VNTC-10 (33.759 bài train, 50.373 bài test thuộc 10 chuyên mục) cho thấy Trans2Vec-CAT đạt Macro-F1 0,857, cao hơn Trans2Vec gốc 0,034 điểm và cao hơn biến thể đơn lẻ tốt nhất (JOI) 0,008 điểm (trung bình 10 seed, CAT thắng ở cả 10 seed). Thứ hạng các ứng viên không đổi khi kiểm định chéo học lại toàn bộ đường ống trong từng fold. Phân tích loại bỏ cho thấy FI đóng góp một phần nhỏ (+0,002, chỉ có ý nghĩa thống kê khi C = 1), còn phần lớn mức tăng đến từ việc ghép nhiều embedding: các đối chứng cùng 384 chiều, cùng bộ phân loại và cùng seed đạt độ chính xác tương đương hoặc cao hơn khi C được chọn bằng kiểm định chéo. Ưu điểm riêng của CAT là quyết định phân rã được theo từng khối và từng FI đọc được, minh họa bằng ví dụ thực tế. Toàn bộ quy trình chỉ mất 226 giây trên CPU.
---

## 1. Giới thiệu

Phân loại chuyên mục tin tức là một bài toán nền tảng trong lĩnh vực xử lý ngôn ngữ tự nhiên [1, 2]. Các mô hình học sâu hiện nay đạt độ chính xác cao trên nhiều tác vụ [3], song thường đòi hỏi tài nguyên GPU lớn để đảm bảo tốc độ huấn luyện và suy luận. Bên cạnh đó, tính chất "hộp đen" khiến các mô hình này thiếu khả năng giải thích, làm người dùng khó nắm bắt lý do bài báo được xếp vào một chuyên mục cụ thể. Do đó, đối với các hệ thống quy mô vừa và nhỏ, chỉ vận hành trên CPU hoặc cần cung cấp căn cứ giải thích trực quan cho biên tập viên, các phương pháp biểu diễn văn bản gọn nhẹ vẫn giữ vai trò thiết yếu.

Trans2Vec [4] là một phương pháp biểu diễn tiêu biểu đáp ứng các yêu cầu trên. Hướng tiếp cận này mô hình hóa mỗi văn bản như một giao dịch (transaction) và mỗi từ như một item. Trước hết, hệ thống tiến hành khai phá các tập phổ biến (FI) [5, 6]; sau đó sử dụng cả item lẫn FI làm các đơn vị đầu vào trong kiến trúc PV-DBOW [7] để học một vector đặc (dense vector) biểu diễn cho từng văn bản. Vì các FI là những cụm từ có nghĩa và đọc hiểu được, chúng có thể đóng vai trò làm bằng chứng giải thích cho quyết định phân loại. Nghiên cứu gốc đề xuất bốn biến thể gồm TRANS-IT, TRANS-FI, Trans2Vec-IND và Trans2Vec-JOI, nhưng mới chỉ đánh giá trên dữ liệu tiếng Anh và dữ liệu giao dịch thương mại mà chưa kiểm chứng trên văn bản tiếng Việt.

Các nghiên cứu phân loại tin tức tiếng Việt trên bộ dữ liệu VNTC đã khảo sát nhiều kỹ thuật biểu diễn khác nhau, trải dài từ mô hình túi từ (BoW) truyền thống đến các kiến trúc học sâu hiện đại [8, 9, 10]. Theo hiểu biết của chúng tôi, chưa có công trình nào đánh giá một cách hệ thống họ mô hình Trans2Vec trên dữ liệu tin tức tiếng Việt. Trong quá trình triển khai và thực nghiệm, chúng tôi nhận thấy hai vấn đề cốt lõi cần giải quyết:

- **Góc nhìn biểu diễn còn đơn lẻ.** Mỗi biến thể gốc chỉ khai thác bài báo dưới một khía cạnh riêng biệt: IT nắm bắt thông tin từ đơn, FI lưu giữ ngữ cảnh đồng xuất hiện của cụm từ, còn JOI hợp nhất cả hai vào một không gian vector duy nhất. Việc chỉ lựa chọn một biến thể đơn lẻ như nghiên cứu gốc đã bỏ qua thông tin bổ trợ lẫn nhau giữa các góc nhìn này.
- **Giao thức đánh giá thiếu nhất quán.** Trong nhiều cài đặt thực nghiệm PV-DBOW, vector của tập huấn luyện thường được trích xuất trực tiếp từ trạng thái mô hình sau khi huấn luyện, trong khi vector của tập kiểm thử lại được tính thông qua bước suy luận độc lập. Sự khác biệt này tạo ra hai phân phối đặc trưng không đồng nhất, dẫn đến kết quả đánh giá bị sụt giảm đáng kể so với năng lực thực tế của mô hình.

Những đóng góp chính của bài báo bao gồm:

1. **Đề xuất kiến trúc Trans2Vec-CAT:** Kết nối ba vector biểu diễn đã chuẩn hóa L2 từ các góc nhìn IT, FI và JOI, sau đó sử dụng bộ phân loại tuyến tính để tự động học trọng số cho từng thành phần. Phương pháp này không đòi hỏi huấn luyện lại tầng embedding và được lựa chọn thông qua kiểm định chéo (CV) trên tập train cùng với bốn biến thể gốc; thứ hạng giữ nguyên khi CV học lại toàn bộ đường ống trong từng fold. Phân tích loại bỏ với 12 cấu hình (bảy tổ hợp góc nhìn, các đối chứng cùng 384 chiều và đối chứng ghép nhiều seed), mỗi cấu hình chạy 10 seed, xác định rõ phần nào của mức tăng đến từ FI, phần nào đến từ số chiều và việc ghép nhiều mô hình.
2. **Thiết lập và kiểm chứng giao thức đánh giá nhất quán cho PV-DBOW:** Toàn bộ vector của tập huấn luyện đều được suy luận lại bằng chính quy trình áp dụng cho tập kiểm thử. Chúng tôi chỉ ra hiệu ứng này đúng ở mọi biến thể, số chiều, seed và bộ phân loại đã thử, giải thích cơ chế bằng độ lệch đo được giữa hai loại vector, và nêu điều kiện hiệu ứng lớn hay nhỏ.
3. **Đánh giá toàn diện trên bộ dữ liệu VNTC-10:** Đối chiếu Trans2Vec-CAT với Trans2Vec gốc, bốn biến thể và PV-DBOW toàn văn, kèm kiểm định thống kê; đo chi phí tính toán trên cùng một cấu hình CPU; phân tích lỗi theo chuyên mục; và minh họa cách FI đóng góp vào quyết định bằng ví dụ cụ thể.

## 2. Mô hình Trans2Vec-CAT

### 2.1 Văn bản như giao dịch

Gọi $\mathcal{D}$ là tập dữ liệu bài báo huấn luyện. Mỗi bài báo $t$ sau khi tách từ sẽ chỉ giữ lại $k$ từ có trọng số TF-IDF cao nhất. Tập từ thu được tạo thành một giao dịch $T_t$, trong đó mỗi từ là một item. Độ hỗ trợ (support) của một tập item $X$ được định nghĩa là:

$$\operatorname{supp}(X)=\frac{\lvert\{T\in\mathcal{D}: X\subseteq T\}\rvert}{\lvert\mathcal{D}\rvert}.$$

Tập phổ biến là $\mathcal{F}=\{X : \operatorname{supp}(X)\ge\delta,\ \lvert X\rvert\le 3\}$. Ngưỡng hỗ trợ tối thiểu $\delta$ được xác định tự động bằng phương pháp khuỷu tay (elbow) trên đường cong biểu diễn số lượng FI theo $\delta$ mà không sử dụng thông tin nhãn [4]. Với mỗi bài báo, ta thu được hai tập token đặc trưng:

$$I(T_t)=T_t,\qquad F(T_t)=\{X\in\mathcal{F}: X\subseteq T_t\}.$$

### 2.2 Ba góc nhìn: IT, FI và JOI

Cả ba biến thể thành phần đều được huấn luyện bằng mô hình PV-DBOW [7] kết hợp kỹ thuật lấy mẫu âm (negative sampling) [11]. Gọi $S(T_t)$ là tập token đầu vào của bài báo $t$, $\mathbf{v}_t\in\mathbb{R}^{d}$ là vector biểu diễn văn bản và $\mathbf{u}_p$ là vector biểu diễn của token $p$. Hàm mất mát cho mỗi bài báo được xác định như sau:

$$\begin{aligned}\mathcal{L}(t)=-\sum_{p\in S(T_t)}\Big[&\log\sigma\big(\mathbf{u}_p^{\top}\mathbf{v}_t\big)\\&+\sum_{n=1}^{K}\mathbb{E}_{p_n\sim P_n}\log\sigma\big(-\mathbf{u}_{p_n}^{\top}\mathbf{v}_t\big)\Big],\end{aligned}$$

trong đó $\sigma$ là hàm sigmoid, $K$ là số lượng mẫu âm và $P_n$ là phân phối nhiễu. Ba biến thể chỉ khác nhau ở cách thiết lập tập token $S(T_t)$ như tổng hợp dưới đây:

| Biến thể | Tập token đầu vào $S(T_t)$ | Thông tin giữ lại |
|---|---|---|
| TRANS-IT | $I(T_t)$ | Từ đơn |
| TRANS-FI | $F(T_t)$ | Ngữ cảnh đồng xuất hiện của các từ |
| Trans2Vec-JOI | $I(T_t)\cup F(T_t)$ | Hợp nhất cả hai trong một vector |

### 2.3 Ghép ba góc nhìn

Ký hiệu $\tilde{\mathbf{v}}=\mathbf{v}/\lVert\mathbf{v}\rVert_2$ là vector đã được chuẩn hóa L2. Trans2Vec-CAT biểu diễn bài báo $t$ thông qua phép nối (concatenation) ba vector thành phần:

$$\mathbf{z}_t=\big[\,\tilde{\mathbf{v}}^{\mathrm{IT}}_t\ ;\ \tilde{\mathbf{v}}^{\mathrm{FI}}_t\ ;\ \tilde{\mathbf{v}}^{\mathrm{JOI}}_t\,\big]\in\mathbb{R}^{3d}.$$

Việc chuẩn hóa riêng lẻ từng khối vector giúp cân bằng thang đo, ngăn ngừa tình trạng một thành phần lấn át các thành phần còn lại về độ lớn. Bộ phân loại sử dụng mô hình hồi quy logistic đa lớp trên $C$ chuyên mục:

$$P(y=c\mid\mathbf{z})=\frac{\exp\big(\mathbf{w}_c^{\top}\mathbf{z}+b_c\big)}{\sum_{c'=1}^{C}\exp\big(\mathbf{w}_{c'}^{\top}\mathbf{z}+b_{c'}\big)}.$$

Tham số được học bằng cách cực tiểu hóa:

$$\min_{W,\mathbf{b}}\ \tfrac{1}{2}\lVert W\rVert_F^{2}-\lambda\sum_{t\in\mathcal{D}}\log P(y_t\mid\mathbf{z}_t),$$

trong đó $\lambda$ là hệ số điều chuẩn, chính là tham số C trong thư viện scikit-learn ($\lambda$ càng lớn thì điều chuẩn càng yếu). Bộ phân loại học các vector trọng số $\mathbf{w}_c$ riêng biệt trên từng khối đặc trưng, qua đó tự động điều chỉnh mức độ tin cậy dành cho từng góc nhìn đối với mỗi chuyên mục. Lưu ý rằng biến thể IND trong nghiên cứu gốc tính trung bình cộng $\tfrac{1}{2}(\tilde{\mathbf{v}}^{\mathrm{IT}}+\tilde{\mathbf{v}}^{\mathrm{FI}})$; đây thực chất là một tổ hợp tuyến tính cố định của hai khối vector đầu tiên, do đó không gian biểu diễn của CAT hoàn toàn bao hàm được IND.

### 2.4 Giao thức suy luận nhất quán

Mô hình PV-DBOW học trực tiếp các vector $\mathbf{v}_t$ cho các văn bản thuộc tập huấn luyện ngay trong quá trình tối ưu tham số. Ngược lại, đối với văn bản mới, vector biểu diễn phải được suy luận bằng cách giữ cố định bộ tham số từ vựng $\{\mathbf{u}_p\}$ và tối ưu hóa riêng vector $\mathbf{v}$:

$$\hat{\mathbf{v}}_t=\arg\min_{\mathbf{v}}\ \mathcal{L}(t;\mathbf{v}).$$

Cách tiếp cận phổ biến hiện nay là trích xuất trực tiếp vector tập huấn luyện từ mô hình đã học nhưng lại dùng quy trình tối ưu trên để suy luận vector tập kiểm thử. Điều này dẫn đến sự lệch pha phân phối: bộ phân loại được huấn luyện trên một phân phối đặc trưng nhưng lại được đánh giá trên một phân phối khác. Để khắc phục, chúng tôi thực hiện suy luận lại **toàn bộ vector của tập huấn luyện** bằng chính quy trình áp dụng cho tập kiểm thử. Nhờ vậy, các vector đầu vào của bộ phân loại luôn được sinh ra từ một cơ chế đồng nhất trong cả giai đoạn huấn luyện lẫn triển khai thực tế. Mức độ tác động của cải tiến này sẽ được phân tích định lượng ở Mục 4.1.

## 3. Thực nghiệm

### 3.1 Thiết lập

**Dữ liệu.** Thực nghiệm sử dụng bộ dữ liệu VNTC-10 [8] gồm 84.132 bài báo tiếng Việt thuộc 10 chuyên mục. Chúng tôi giữ nguyên cách phân chia tiêu chuẩn của bộ dữ liệu gồm 33.759 bài train và 50.373 bài test. Phân bố số lượng bài giữa các chuyên mục ở hai tập có sự chênh lệch rõ rệt (Bảng 1). Độ dài trung bình của mỗi bài báo là 488 âm tiết (trung vị đạt 351 âm tiết).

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

**Mô hình đối chứng.** Phiên bản Trans2Vec gốc được tái lập theo đúng mã nguồn công bố của nhóm tác giả [4]. Trong thiết lập này, Doc2Vec được huấn luyện theo cơ chế truyền dẫn (transductive) trên toàn bộ 84.132 văn bản (bao gồm cả tập test nhưng không sử dụng nhãn) trong 50 epoch, sử dụng vector không chuẩn hóa kết hợp bộ phân loại LinearSVC (C = 1). Do công cụ khai phá FI nguyên bản chỉ hỗ trợ hệ điều hành Windows, chúng tôi sử dụng chung bộ 3.586 FI đã khai phá ở trên cho toàn bộ các mô hình; đồng thời đảm bảo tính công bằng bằng cách áp dụng cùng quy trình tiền xử lý và phân chia dữ liệu. Ngoài họ Trans2Vec, chúng tôi đưa thêm một mốc tham chiếu là **PV-DBOW thường trên toàn văn**: cùng cấu hình Doc2Vec, cùng từ vựng, nhưng đầu vào là toàn bộ chuỗi từ của bài (giữ thứ tự và số lần lặp) thay vì tập item và FI.

**Độ đo đánh giá.** Độ đo chính được sử dụng là Macro-F1, tính trung bình cộng không trọng số chỉ số F1 của cả 10 chuyên mục:

$$\text{Macro-F1}=\frac{1}{C}\sum_{c=1}^{C}\frac{2\,P_c R_c}{P_c+R_c}.$$

Bên cạnh đó, chúng tôi cũng báo cáo thêm các chỉ số Accuracy, Precision (macro) và Recall (macro) để có cái nhìn toàn diện.

**Độ ổn định và kiểm định thống kê.** Bảng 3 và Bảng 4 báo trung bình ± độ lệch chuẩn qua 10 seed; phân tích giao thức ở Mục 4.1 dùng 3 seed. Hai loại dao động được kiểm định riêng. Dao động do seed: với mỗi cặp mô hình, chúng tôi đếm số seed mô hình này thắng và dùng kiểm định Wilcoxon ghép cặp theo seed (thắng 10/10 tương ứng $p=0{,}002$). Dao động do mẫu test (seed 1): bootstrap ghép cặp 1.000 lần cho khoảng tin cậy 95% của chênh Macro-F1 (ký hiệu CI), và McNemar dạng chính xác cho số bài đúng/sai. Mã nguồn, nhật ký chạy có dấu thời gian và toàn bộ kết quả trung gian được lưu lại để có thể kiểm chứng.

**Cấu hình phần cứng.** Toàn bộ thực nghiệm được triển khai trên máy tính MacBook trang bị vi xử lý Apple M3 Pro, bộ nhớ RAM 18 GB. Tất cả các mô hình đều được thực hiện hoàn toàn trên CPU và không sử dụng GPU.

### 3.2 Kết quả chính

Bảng 3 tổng hợp hiệu năng phân loại của các mô hình trên tập kiểm thử gồm 50.373 bài báo.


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


CAT đạt kết quả cao nhất trong họ Trans2Vec trên cả bốn độ đo. Trung bình qua 10 seed, CAT hơn Trans2Vec gốc 0,034 Macro-F1 (0,8569 so với 0,8227; thắng ở cả 10 seed, chênh từng seed 0,032–0,037) và hơn biến thể đơn tốt nhất là JOI 0,008 (0,8569 so với 0,8490; thắng 10/10, chênh từng seed 0,007–0,009). Ở seed 1, mức hơn JOI cũng có ý nghĩa xét theo mẫu test: CI 95% là [0,006; 0,010], McNemar cho 1.066 bài CAT đúng mà JOI sai so với 703 bài ngược lại ($p<10^{-17}$). Thứ hạng của năm ứng viên trên tập test trùng khớp với kết quả kiểm định chéo ở Bảng 2, nên việc chọn CAT trong năm ứng viên này không phụ thuộc vào tập kiểm thử. Ngoài ra, độ chênh lệch giữa Precision và Recall trên các mô hình đều nhỏ hơn 0,01, phản ánh sự cân bằng tốt giữa độ chính xác và độ phủ.

Mốc tham chiếu PV-DBOW trên toàn văn đạt 0,862 ± 0,001, cao hơn CAT khoảng 0,005. Mốc này dùng thông tin mà cả họ Trans2Vec bỏ đi khi biến bài báo thành tập 50 item: thứ tự và tần suất từ. Chúng tôi báo cáo mốc này để định vị đúng phạm vi của kết quả: CAT là biến thể tốt nhất **trong họ biểu diễn dựa trên tập item và FI**, chứ không phải biểu diễn tốt nhất cho VNTC-10.

Về chi phí tính toán, do kết hợp đồng thời cả ba mô hình thành phần IT, FI và JOI, tổng thời gian thực thi của CAT là 226 giây, xấp xỉ tổng thời gian của ba mô hình đơn lẻ (so với 94 giây của JOI) và chậm hơn khoảng 1,9 lần so với Trans2Vec gốc (120 giây). Bù lại, CAT vận hành theo cơ chế quy nạp (inductive), không yêu cầu dữ liệu kiểm thử phải xuất hiện trong lúc huấn luyện, nên có thể dự đoán ngay cho các bài báo mới phát sinh.

### 3.3 Phân tích loại bỏ và đối chứng số chiều

Phần này trả lời câu hỏi: mức tăng của CAT có thật sự đến từ việc ghép **ba góc nhìn khác nhau**, hay chỉ do vector dài hơn (384 so với 128 chiều), do ghép nhiều mô hình, hoặc do cách chỉnh bộ phân loại? Chúng tôi so sánh 12 cấu hình, đều dùng chuẩn hóa L2 từng khối và cùng một bộ phân loại hồi quy logistic:

- **Bảy tổ hợp của ba góc nhìn:** IT, FI, JOI, IT+FI, IT+JOI, FI+JOI và IT+FI+JOI (chính là CAT), kèm IND để đối chiếu với Bảng 3.
- **Cùng 384 chiều nhưng chỉ một góc nhìn:** JOI và IT huấn luyện trực tiếp với $d=384$.
- **Ghép ba mô hình của cùng một góc nhìn:** JOI×3 và IT×3, mỗi khối là một mô hình 128 chiều học với seed khác nhau. Đối chứng này có cùng số chiều và cùng cách ghép với CAT, nhưng không thêm góc nhìn mới; nó tách hiệu ứng "ghép nhiều mô hình" khỏi hiệu ứng "nhiều góc nhìn".

Mỗi cấu hình được chấm theo hai cách chọn C: C = 1 như bài, và C chọn bằng 3-fold CV trên tập train trong lưới {0,1; 1; 10; 100}. Mọi cấu hình dùng cùng bộ phân loại, cùng lưới C và cùng 10 seed: ở lần $r$ ($r=1,\dots,10$), các góc nhìn và các mô hình 384 chiều dùng seed $r$; các đối chứng ×3 dùng seed $r$, $r+3$, $r+6$. Như vậy CAT và các đối chứng được so ghép cặp theo từng seed. Kết quả ở Bảng 4.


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


Bảng 4 cho bốn nhận xét.

**(1) Mỗi góc nhìn đều thêm thông tin.** Mỗi tổ hợp hai góc nhìn đều tốt hơn từng góc nhìn thành phần của nó; ở C = 1, CAT tốt hơn cả ba tổ hợp hai góc nhìn ở cả 10 seed. Riêng phần đóng góp của FI (CAT so với IT+JOI) nhỏ: +0,0023 Macro-F1 ở C = 1 (thắng 10/10; ở seed 1, McNemar 689 bài so với 555 bài, $p=0{,}0002$). Như vậy, FI dù yếu nhất khi đứng riêng (0,826) vẫn mang tín hiệu mà IT và JOI chưa có.

**(2) Thứ tự giữa các tổ hợp gần như không phụ thuộc cách chọn C.** Ở cả hai cách chọn C, thứ tự là JOI > IT > FI với góc nhìn đơn, và mỗi tổ hợp đều không kém các góc nhìn thành phần của nó. Ngoại lệ duy nhất: khi C chọn bằng CV, CAT chỉ hơn IT+JOI 0,0007 (thắng 7/10 seed, Wilcoxon $p=0{,}13$), tức không phân biệt được; phần đóng góp của FI chỉ thấy rõ ở C = 1.

**(3) So với JOI 384 chiều: kết luận phụ thuộc cách chọn C.** Với cùng bộ phân loại, cùng seed và C = 1, CAT hơn JOI 384 chiều 0,0048 ở cả 10 seed. Nhưng mô hình một góc nhìn 384 chiều cần điều chuẩn yếu hơn: khi C được chọn bằng CV (cả 10 seed đều chọn C = 10), JOI 384 chiều đạt 0,8594, **cao hơn** CAT (0,8564) ở cả 10 seed; IT 384 chiều cũng cao hơn CAT ở 9/10 seed. Nếu chọn cả cấu hình lẫn C bằng CV trên tập train, JOI×3 và JOI 384 chiều có điểm CV cao nhất (0,8743 và 0,8742, so với 0,8733 của CAT).

**(4) Ghép ba mô hình cùng một góc nhìn cũng đạt mức của CAT.** JOI×3 hơn CAT 0,0019 (CAT chỉ thắng 1/10 seed ở C = 1 và 0/10 ở C chọn bằng CV); IT×3 ngang CAT (CAT thắng 3/10 và 4/10, $p\ge0{,}13$). Như vậy, lợi ích của phép ghép chủ yếu đến từ việc **ghép nhiều embedding học độc lập** (có thể do trung bình hóa được phần nhiễu ngẫu nhiên của từng lần huấn luyện PV-DBOW), chứ không đặc thù cho ba góc nhìn IT, FI, JOI.

Tóm lại, câu trả lời cho câu hỏi đầu mục là **một phần**. CAT tốt hơn mọi biến thể gốc và mọi tổ hợp con một cách ổn định qua 10 seed, và FI đóng góp một phần nhỏ, chỉ có ý nghĩa thống kê ở C = 1. Tuy nhiên, khi so với các đối chứng cùng 384 chiều được chỉnh C đúng cách hoặc ghép nhiều seed, CAT không còn ưu thế về độ chính xác. Điểm khác biệt còn lại của CAT là mỗi khối gắn với một loại đơn vị đọc được (từ, FI), nhờ đó có thể phân rã quyết định theo khối (Mục 4.3). Với JOI×3 hoặc một mô hình 384 chiều, các khối không mang nghĩa riêng nên không có cách phân rã này.

## 4. Thảo luận

### 4.1 Giao thức suy luận nhất quán: tính tổng quát và điều kiện áp dụng

Để cô lập ảnh hưởng của quy trình sinh vector, chúng tôi giữ nguyên mô hình đã huấn luyện và bộ phân loại, chỉ thay đổi cách lấy vector của tập train: (a) **không nhất quán**, lấy trực tiếp vector học được trong lúc huấn luyện (`model.dv`), còn vector test được suy luận; (b) **nhất quán**, suy luận lại vector train bằng đúng quy trình áp dụng cho tập test. Phép so sánh được lặp trên ba biến thể Trans2Vec, trên PV-DBOW thường (không có FI), với ba số chiều, ba seed và hai bộ phân loại (hồi quy logistic C = 1 và LinearSVC C = 1 trên vector chuẩn hóa L2). Để kiểm tra trên văn bản ngắn, chúng tôi lặp lại phép so sánh cho PV-DBOW trên bộ tiêu đề tin UIT-ViON [12]: 13 chuyên mục, lấy mẫu phân tầng 50.000 tiêu đề train và giữ nguyên 26.000 tiêu đề test (tiêu đề trung bình 7,7 từ, quá ngắn để khai phá FI có nghĩa nên không chạy biến thể có FI). Kết quả ở Bảng 5.


**Bảng 5.** Ảnh hưởng của giao thức sinh vector train (Macro-F1 test, trung bình 3 seed; độ lệch chuẩn của mức chênh đều ≤ 0,004). Hai cột cuối đo độ lệch giữa vector học được và vector suy luận lại của cùng một bài train: cosine trung bình, và độ chính xác của một bộ phân loại tuyến tính khi phân biệt hai loại vector (0,5 nghĩa là không phân biệt được).

| Biểu diễn | Dữ liệu | $d$ | LR: không nhất quán → nhất quán | LinearSVC: chênh | cos | Phân biệt được |
|-----------------|----------|----|---------------------------|----------|-------|---------|
| TRANS-IT | VNTC-10 | 128 | 0,809 → 0,848 (+0,039) | +0,071 | 0,933 | 0,974 |
| TRANS-FI | VNTC-10 | 128 | 0,797 → 0,827 (+0,029) | +0,062 | 0,921 | 0,870 |
| Trans2Vec-JOI | VNTC-10 | 64 | 0,815 → 0,843 (+0,028) | +0,062 | 0,945 | 0,927 |
| Trans2Vec-JOI | VNTC-10 | 128 | 0,814 → 0,849 (+0,035) | +0,078 | 0,938 | 0,944 |
| Trans2Vec-JOI | VNTC-10 | 256 | 0,810 → 0,851 (+0,041) | +0,086 | 0,936 | 0,949 |
| PV-DBOW toàn văn | VNTC-10 | 64 | 0,847 → 0,857 (+0,010) | +0,009 | 0,984 | 0,575 |
| PV-DBOW toàn văn | VNTC-10 | 128 | 0,850 → 0,862 (+0,012) | +0,012 | 0,977 | 0,601 |
| PV-DBOW toàn văn | VNTC-10 | 256 | 0,848 → 0,864 (+0,015) | +0,019 | 0,961 | 0,650 |
| PV-DBOW tiêu đề | UIT-ViON | 128 | 0,406 → 0,497 (+0,091) | +0,095 | 0,937 | 0,928 |


**Tính tổng quát.** Giao thức nhất quán cho kết quả tốt hơn ở **cả 69 phép so sánh** (24 cấu hình biến thể × số chiều × seed trên VNTC-10 và 3 seed trên UIT-ViON, mỗi cấu hình với hai hoặc ba bộ phân loại). Không có trường hợp nào đổi chiều. Với LinearSVC trên vector không chuẩn hóa như mã gốc của Trans2Vec, mức chênh cũng tương tự (+0,059 đến +0,073 ở ba biến thể Trans2Vec, +0,013 ở PV-DBOW toàn văn, +0,062 ở UIT-ViON). Phép so sánh JOI + LinearSVC (0,766 → 0,844) lặp lại đúng mức 7–8 điểm đã quan sát trong các thực nghiệm ban đầu. Tuy vậy, **độ lớn** của hiệu ứng thay đổi nhiều: 3–4 điểm với hồi quy logistic và 6–9 điểm với LinearSVC ở các biến thể Trans2Vec, chỉ 1–2 điểm với PV-DBOW trên toàn văn, và lên tới 9 điểm trên tiêu đề tin ngắn.

**Cơ chế.** Hai cột cuối của Bảng 5 cho thấy lý do. Với biểu diễn dạng tập token (IT, FI, JOI) và với tiêu đề ngắn, vector học được và vector suy luận lại của cùng một bài khác nhau một cách có hệ thống: một bộ phân loại tuyến tính phân biệt được hai loại vector với độ chính xác 87–97%, và độ dài của vector học được chỉ bằng 0,70–0,76 lần vector suy luận. Như vậy, bộ phân loại được huấn luyện trên một phân phối nhưng được chấm trên một phân phối khác. Với toàn văn, hai loại vector gần nhau hơn nhiều (cosine 0,96–0,98, chỉ phân biệt được 58–65%), nên mức chênh nhỏ. Một cách giải thích hợp lý là: khi mỗi văn bản chỉ có vài chục token khác nhau, không lặp lại, vector văn bản bị ràng buộc yếu, nên vị trí cuối cùng của nó phụ thuộc nhiều vào quá trình tối ưu (học đồng thời với vector từ hay học riêng khi suy luận). Ngược lại, khi giao thức đã nhất quán, vector suy luận của train và của test gần như không phân biệt được (độ chính xác 0,50 trên UIT-ViON; 0,57 trên VNTC-10, phần dư phản ánh đúng sự khác biệt phân bố chuyên mục giữa hai tập ở Bảng 1).

**Số epoch suy luận.** Với JOI ($d=128$, seed 1), tăng số epoch suy luận làm vector suy luận rời xa vector học được (cosine 0,981 → 0,938 → 0,847 với 5, 20, 50 epoch) và mức chênh tăng theo (+0,013 → +0,034 → +0,078). Với PV-DBOW toàn văn, mức chênh gần như không đổi (+0,012; +0,011; +0,013). Vì vậy, khi dùng giao thức không nhất quán, kết quả còn phụ thuộc vào một siêu tham số thường không được báo cáo.

**Hệ quả lên việc chọn siêu tham số.** Giao thức không nhất quán làm CV trên tập train mất tác dụng. Với JOI ($d=128$), khi vector train lấy từ `model.dv`, Macro-F1 CV (seed 1) tăng đều theo C (0,837; 0,858; 0,869; 0,870 với C = 0,1; 1; 10; 100) nên CV chọn C = 100 ở cả 3 seed. Trong khi đó, Macro-F1 test lại giảm đều (0,823; 0,815; 0,773; 0,733). Nghĩa là CV chọn đúng cấu hình xấu nhất trên tập test: bộ phân loại khớp rất tốt với phân phối của `model.dv` nhưng không tổng quát hóa sang vector suy luận. Khi giao thức nhất quán, CV chọn C = 10 ở cả 3 seed và Macro-F1 test đạt 0,852 ± 0,001. Ngoài ra, các thực nghiệm ban đầu của chúng tôi với giao thức không nhất quán từng cho những mức "cải thiện nhờ FI" lên tới +4 điểm; các mức này gần như biến mất khi đánh giá nhất quán.

**So với học transductive.** Trans2Vec gốc tránh được lệch phân phối bằng cách học vector test cùng lúc với vector train. Chúng tôi học lại JOI theo cách này trên train + test (không dùng nhãn) với cùng hồi quy logistic: Macro-F1 đạt 0,850, ngang với giao thức nhất quán dạng quy nạp (0,849). Như vậy, giao thức nhất quán đạt được mức của học transductive mà không cần thấy dữ liệu test trước, nên dùng được cho luồng tin mới.

**Điều kiện áp dụng.** Từ các kết quả trên, chúng tôi rút ra ba điều kiện:

- Giao thức cần áp dụng cho **mọi** mô hình họ PV-DBOW dùng theo kiểu quy nạp, tức khi vector test phải suy luận. Chi phí thêm chỉ là suy luận lại tập train (33.759 trên 84.132 bài, khoảng 40% thời gian suy luận). Với học transductive thì không cần, nhưng cách đó không dùng được cho bài mới.
- Hiệu ứng **lớn** khi văn bản được biểu diễn bằng tập token ngắn, không lặp (như Trans2Vec, hoặc tiêu đề), khi số epoch suy luận lớn, khi số chiều lớn và khi dùng LinearSVC. Hiệu ứng **nhỏ** (1–2 điểm) với PV-DBOW trên toàn văn dài.
- Có thể kiểm tra nhanh trên dữ liệu của mình mà không cần nhãn: nếu một bộ phân loại tuyến tính phân biệt được vector học và vector suy luận của cùng các bài train rõ hơn nhiều so với mức 0,5, thì kết quả theo giao thức không nhất quán sẽ bị kéo xuống.

### 4.2 Phân tích hiệu năng và lỗi theo chuyên mục

Bảng 6 cho thấy mức độ phân biệt của từng chuyên mục có sự tương đồng cao giữa hai mô hình. Chuyên mục Thể thao (TT) đạt điểm F1 cao nhất nhờ hệ thống từ vựng đặc thù và ít trùng lặp. Ngược lại, Đời sống (DS) và Khoa học (KH) là hai chuyên mục khó phân loại nhất. Đây là hai chuyên mục nhỏ nhất của tập test và có nội dung thường mang tính giao thoa với nhiều lĩnh vực khác. Chính tại hai chuyên mục này, Trans2Vec-CAT ghi nhận mức cải thiện lớn nhất so với mô hình gốc (lần lượt +0,063 và +0,052 điểm F1).

**Bảng 6.** F1 theo chuyên mục trên tập test.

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

Trên tổng số 50.373 bài kiểm thử, Trans2Vec-CAT phân loại nhầm 5.925 trường hợp, trong đó 5 cặp chuyên mục dễ nhầm lẫn nhất chiếm tới 39% tổng số lỗi. Ba cặp đứng đầu giống nhau ở cả CAT lẫn Trans2Vec gốc, bao gồm: Kinh doanh – Xã hội (các bài về bất động sản, quy hoạch đô thị), Pháp luật – Xã hội (các bài tin án hình sự) và Đời sống – Văn hóa (các bài văn nghệ, giải trí). Điều này cho thấy phần lớn sai số xuất phát từ ranh giới ngữ nghĩa mờ nhạt giữa các chuyên mục trong bộ dữ liệu VNTC hơn là hạn chế riêng của một biến thể. Bên cạnh đó, khảo sát dữ liệu phát hiện có 553 bài test trùng lặp nội dung với bài khác nhưng lại được gán nhãn chuyên mục khác nhau; do đó, một phần lỗi dự đoán bắt nguồn từ nhiễu nhãn của tập dữ liệu và không thể khắc phục chỉ bằng việc cải tiến mô hình. Xét theo độ dài văn bản, tỷ lệ lỗi phân bố theo dạng đường cong chữ U: các bài ngắn dưới 150 từ có tỷ lệ sai 14,5%, nhóm bài độ dài trung bình (150–600 từ) có tỷ lệ sai thấp nhất ở mức 10,6%, trong khi các bài dài từ 1.200 từ trở lên có tỷ lệ sai tăng lên 17,8%.

### 4.3 Khả năng giải thích: FI đóng góp vào quyết định như thế nào

Vì bộ phân loại là tuyến tính, hiệu điểm giữa hai chuyên mục $a$ và $b$ của một bài tách đúng thành tổng ba phần theo khối cộng với hiệu hệ số chặn:

$$s_a-s_b=\sum_{k\in\{\mathrm{IT},\mathrm{FI},\mathrm{JOI}\}}\big(\mathbf{w}^{k}_a-\mathbf{w}^{k}_b\big)^{\top}\tilde{\mathbf{v}}^{k}+(b_a-b_b).$$

Chúng tôi dùng phân rã này ở ba mức: toàn tập test, một bài cụ thể và từng chuyên mục.

**Trên toàn tập test.** Với $a$ là chuyên mục được chọn và $b$ là chuyên mục đứng thứ hai, khối FI chiếm trung bình 24,5% tổng độ lớn của ba phần (IT 37,8%, JOI 37,7%). Ở 4.111 bài (8,2% tập test), khối FI là **quyết định**: bỏ phần của khối FI thì thứ tự giữa $a$ và $b$ đảo ngược. Đây là các bài khó (CAT đúng 61,9% trong nhóm này, so với 88,2% trên toàn tập). Khi so với IT+JOI học lại không có FI, CAT đúng thêm 689 bài và sai thêm 555 bài (McNemar $p=0{,}0002$), khớp với mức +0,002 ở Mục 3.3.

**Một bài cụ thể.** Để tránh chọn ví dụ theo ý muốn, chúng tôi đặt trước quy tắc chọn: trong các bài test mà CAT đúng, IT+JOI sai, khối FI là quyết định và bài có ít nhất 3 FI nhiều từ (222 bài), lấy bài có phần đóng góp của khối FI lớn nhất. Đóng góp của từng FI được đo bằng cách bỏ lần lượt từng FI khỏi bài, suy luận lại vector FI và JOI (trung bình 10 lần suy luận với seed cố định), rồi đo hiệu điểm giảm bao nhiêu. Bảng 7 trình bày bài đứng thứ hai theo quy tắc này. Bài đứng thứ nhất ("Đề nghị cung cấp hồ sơ điện kế điện tử Linkton") có hiệu điểm cuối cùng chỉ 0,002, tức hai chuyên mục gần như ngang nhau, nên ít giá trị minh họa.

**Bảng 7.** Phân rã quyết định của CAT cho bài "Tiếp tục phanh phui các sinh viên 'rởm'" (VnExpress, nhãn đúng XH).

| Mục | Giá trị |
|------------|------------------------------|
| Dự đoán | CAT: XH (xác suất 0,713); IT+JOI: PL (CAT cho PL xác suất 0,258) |
| Số FI của bài | 34 FI, trong đó 8 FI nhiều từ |
| Hiệu điểm XH − PL theo khối | IT −2,00; **FI +3,45**; JOI −1,49; hệ số chặn +1,05; tổng +1,02 |
| FI kéo về XH (giảm hiệu điểm khi bỏ) | {mùa} +0,21; {ưu_tiên} +0,19; {dễ_dàng} +0,19; {thi} +0,09; {công_tác} +0,06 |
| FI kéo về PL | {giả} −0,23; {phát_hiện} −0,14; {sinh_viên} −0,07 |

Bài là cuộc trao đổi với Chánh thanh tra Bộ GD&ĐT về các thí sinh làm giả giấy chứng nhận kết quả thi để trúng tuyển đại học trong mùa tuyển sinh. Khối IT và JOI nghiêng về Pháp luật, phù hợp với các từ như "giả", "phát hiện". Khối FI kéo bài về Xã hội nhờ ngữ cảnh tuyển sinh ("mùa", "thi", "ưu tiên"), vốn thuộc mảng giáo dục của chuyên mục XH trong VNTC (xem các FI {gd, đt}, {thi, đh} ở Bảng 8). Cần lưu ý hai điểm. Thứ nhất, các FI đóng góp nhiều nhất ở bài này đều là FI một từ; FI nhiều từ không chiếm ưu thế. Thứ hai, đóng góp được đo bằng cách bỏ từng FI nên không cộng dồn chính xác thành phần của cả khối; phép đo này cho biết FI nào quan trọng, không phải một phân rã cộng tính.

**Theo từng chuyên mục.** Để biết mô hình "dùng" FI nào cho mỗi chuyên mục, chúng tôi xếp hạng các FI nhiều từ theo $\mathbf{u}_p^{\top}\mathbf{w}^{\mathrm{FI}}_c$, trong đó $\mathbf{u}_p$ là vector đầu ra của FI $p$ trong mô hình FI và $\mathbf{w}^{\mathrm{FI}}_c$ là trọng số khối FI của chuyên mục $c$. Bảng 8 liệt kê ba FI đứng đầu và tỉ lệ bài train chứa FI đó thuộc đúng chuyên mục.

**Bảng 8.** Ba FI nhiều từ có trọng số cao nhất của mỗi chuyên mục (trong ngoặc: tỉ lệ bài train chứa FI thuộc chuyên mục đó).

| Chuyên mục | FI có trọng số cao nhất |
|----------|---------------------------------|
| TT | {giải, đội} (99%); {giải, vô_địch} (99%); {vô_địch, đội} (99%) |
| VH | {khán_giả, tôi} (96%); {ca_sĩ, hát} (96%); {hát, tôi} (95%) |
| SK | {bệnh, thuốc} (93%); {bệnh, điều_trị} (94%); {dùng, thuốc} (95%) |
| PL | {vụ, án} (91%); {công_an, vụ} (94%); {công_an, điều_tra} (93%) |
| XH | {gd, đt} (96%); {thi, thí_sinh} (61%); {thi, đh} (88%) |
| VT | {dịch_vụ, mạng} (84%); {cung_cấp, dịch_vụ} (78%); {dịch_vụ, internet} (86%) |
| DS | {bạn, hãy} (62%); {món, ăn} (77%); {bạn, đừng} (77%) |
| KD | {doanh_nghiệp, đầu_tư} (70%); {công_ty, doanh_nghiệp} (57%); {công_ty, đầu_tư} (53%) |
| TG | {vụ, điều_tra} (9%); {cảnh_sát, vụ} (41%); {iraq, mỹ} (95%) |
| KH | {bạn, hãy} (7%); {bạn, ấy} (8%); {phụ_nữ, đàn_ông} (26%) |

Ở tám chuyên mục, FI có trọng số cao là các cụm từ đặc trưng, đọc được và phần lớn bài chứa chúng thuộc đúng chuyên mục. Ở TG và KH thì không: phần lớn bài chứa các FI đứng đầu của KH không thuộc KH (chỉ 7–8%; riêng {bạn, hãy} có 62% thuộc DS), và FI đứng đầu của TG là {vụ, điều_tra}, chỉ 9% thuộc TG. Trọng số cao ở đây cho thấy FI đó giúp **tách** chuyên mục khỏi các chuyên mục gần nó trong không gian vector, chứ không phải là FI đặc trưng của chuyên mục. Đây cũng là hai chuyên mục mà lời giải thích bằng FI kém thuyết phục nhất, và KH thuộc nhóm chuyên mục khó nhất ở Bảng 6.

**Chi phí vận hành và độ tin cậy của xác suất.** Toàn bộ chuỗi xử lý của Trans2Vec-CAT, từ khai phá tập phổ biến, huấn luyện ba không gian embedding, suy luận biểu diễn cho 84.132 văn bản đến huấn luyện bộ phân loại, chỉ tiêu tốn 226 giây trên CPU. Xác suất dự đoán của mô hình có độ tin cậy cao: nếu chỉ tự động gán nhãn khi xác suất lớn nhất đạt từ 0,9 trở lên, hệ thống có thể xử lý tự động 62,1% lượng bài báo với độ chính xác 0,983. Trong những trường hợp bị phân loại sai, nhãn đúng vẫn nằm ở vị trí thứ hai trong 71,9% số bài.

### 4.4 Nhận định tổng kết

Ba câu hỏi đặt ra cho nghiên cứu có câu trả lời như sau.

- **Giao thức suy luận nhất quán** là phát hiện vững nhất của bài: đúng ở mọi biến thể, số chiều, seed và bộ phân loại đã thử, trên cả tin tức dài lẫn tiêu đề ngắn, và đạt được mức của học transductive mà vẫn dùng được cho bài mới. Độ lớn của hiệu ứng phụ thuộc vào loại biểu diễn, từ 1–2 điểm với PV-DBOW toàn văn đến 3–9 điểm với biểu diễn dạng tập token.
- **Phép ghép ba góc nhìn** cho kết quả tốt nhất trong họ Trans2Vec, ổn định qua 10 seed. Tuy nhiên, phần lớn mức tăng không đặc thù cho ba góc nhìn: ghép ba mô hình JOI học với seed khác nhau, hoặc một mô hình 384 chiều được chọn C bằng CV, đạt mức tương đương hoặc cao hơn. Phần đóng góp riêng của FI nhỏ (+0,002) và chỉ có ý nghĩa thống kê ở C = 1.
- **Khả năng giải thích** là ưu điểm thật của CAT so với các đối chứng cùng độ chính xác: mỗi khối gắn với một loại đơn vị đọc được, nên quyết định có thể phân rã theo khối và theo từng FI. Lời giải thích bằng FI rõ ở tám trên mười chuyên mục, nhưng yếu ở KH và TG.

Do đó, chúng tôi khuyến nghị dùng Trans2Vec-CAT khi cần một mô hình chạy trên CPU và cần giải thích quyết định bằng cụm từ. Nếu chỉ cần độ chính xác cao nhất, PV-DBOW trên toàn văn với giao thức nhất quán (0,862) là lựa chọn tốt hơn trong các mô hình gọn nhẹ đã thử. Hạn chế cố hữu của toàn bộ họ Trans2Vec là cách biểu diễn dựa trên tập hợp (set-based), bỏ qua thứ tự và tần suất xuất hiện của từ trong từng văn bản; mốc PV-DBOW toàn văn cho thấy thông tin này đáng giá khoảng 0,005 Macro-F1 trên VNTC-10.

## 5. Kết luận

Bài báo này đã đề xuất Trans2Vec-CAT, một phương pháp biểu diễn văn bản gọn nhẹ cho bài toán phân loại chuyên mục tin tức tiếng Việt. Bằng cách kết nối ba vector đặc trưng đã chuẩn hóa L2 từ các góc nhìn IT, FI và JOI để huấn luyện bộ phân loại hồi quy logistic, đồng thời áp dụng giao thức suy luận đồng nhất cho cả tập huấn luyện và tập kiểm thử, mô hình đạt Macro-F1 0,857 ± 0,001 trên VNTC-10 (10 seed), cao hơn Trans2Vec gốc 0,034 điểm và cao hơn biến thể đơn tốt nhất 0,008 điểm (thắng ở cả 10 seed), với tổng thời gian thực thi 226 giây trên CPU.

Phân tích loại bỏ cho thấy mỗi góc nhìn đều đóng góp; FI bổ sung một phần nhỏ (+0,002), chỉ có ý nghĩa thống kê khi C = 1. Tuy nhiên, các đối chứng cùng 384 chiều (một mô hình 384 chiều chọn C bằng CV, hoặc ghép ba mô hình cùng góc nhìn) đạt độ chính xác tương đương hoặc cao hơn; vì vậy ưu điểm riêng của CAT nằm ở khả năng phân rã quyết định theo khối và theo từng FI đọc được, chứ không ở độ chính xác. Giao thức suy luận nhất quán là kết quả tổng quát nhất: đúng ở cả 69 phép so sánh trên hai tập dữ liệu, với mức chênh từ 1–2 điểm (PV-DBOW toàn văn) đến 3–9 điểm Macro-F1 (biểu diễn dạng tập token và tiêu đề ngắn).

Trong các nghiên cứu tiếp theo, chúng tôi dự kiến tập trung vào hai hướng: tích hợp thông tin tần suất và thứ tự từ vào không gian biểu diễn (ví dụ thông qua các tập phổ biến có trọng số), nhằm thu hẹp khoảng cách với PV-DBOW toàn văn; và đánh giá Trans2Vec-CAT trên thêm các bộ dữ liệu tin tức tiếng Việt có văn bản đủ dài để khai phá FI.

## Hạn chế của nghiên cứu

- Trans2Vec-CAT mới được đánh giá trên một bộ dữ liệu (VNTC-10, thu thập giai đoạn 2003–2006 với 10 chuyên mục) theo một kịch bản phân chia train/test cố định. Bộ UIT-ViON chỉ dùng để kiểm tra giao thức suy luận, vì tiêu đề quá ngắn để khai phá FI.
- Độ ổn định được đánh giá qua 10 seed (phân tích giao thức ở Mục 4.1 qua 3 seed); khoảng tin cậy bootstrap và kiểm định McNemar chỉ phản ánh dao động do mẫu test, còn dao động do cách chia train/test chưa được đánh giá vì VNTC-10 có cách chia cố định.
- Phân bố chuyên mục giữa tập train và tập test có sự chênh lệch đáng kể, đồng thời dữ liệu tồn tại nhiễu nhãn do các bài báo trùng lặp nội dung nhưng khác chuyên mục.
- Mô hình đối chứng Trans2Vec gốc được chạy lại bằng tập FI do nhóm nghiên cứu khai phá thay vì sử dụng công cụ khai phá nguyên bản của tác giả.
- Phần giải thích đo đóng góp của từng FI bằng cách bỏ lần lượt từng FI; cách đo này không cộng tính và chưa được đánh giá với người dùng thật (biên tập viên).

## Tài liệu tham khảo

[1] F. Sebastiani, "Machine learning in automated text categorization," *ACM Computing Surveys*, vol. 34, no. 1, pp. 1–47, 2002, doi: 10.1145/505282.505283.

[2] Q. Li, H. Peng, J. Li, C. Xia, R. Yang, L. Sun, P. S. Yu, and L. He, "A survey on text classification: From traditional to deep learning," *ACM Trans. Intelligent Systems and Technology*, vol. 13, no. 2, Art. no. 31, pp. 1–41, 2022, doi: 10.1145/3495162.

[3] S. Minaee, N. Kalchbrenner, E. Cambria, N. Nikzad, M. Chenaghlu, and J. Gao, "Deep learning–based text classification: A comprehensive review," *ACM Computing Surveys*, vol. 54, no. 3, Art. no. 62, pp. 1–40, 2021, doi: 10.1145/3439726.

[4] D. Nguyen, T. D. Nguyen, W. Luo, and S. Venkatesh, "Trans2Vec: Learning transaction embedding via items and frequent itemsets," in *Advances in Knowledge Discovery and Data Mining (PAKDD 2018)*, LNAI vol. 10939, Springer, 2018, pp. 361–372, doi: 10.1007/978-3-319-93040-4_29.

[5] R. Agrawal and R. Srikant, "Fast algorithms for mining association rules in large databases," in *Proc. 20th Int. Conf. Very Large Data Bases (VLDB)*, 1994, pp. 487–499. [Online]. Available: https://www.vldb.org/conf/1994/P487.PDF

[6] J. Han, J. Pei, and Y. Yin, "Mining frequent patterns without candidate generation," in *Proc. ACM SIGMOD Int. Conf. Management of Data*, 2000, pp. 1–12, doi: 10.1145/342009.335372.

[7] Q. Le and T. Mikolov, "Distributed representations of sentences and documents," in *Proc. 31st Int. Conf. Machine Learning (ICML)*, 2014, pp. 1188–1196. [Online]. Available: https://proceedings.mlr.press/v32/le14.html

[8] V. C. D. Hoang, D. Dinh, N. L. Nguyen, and H. Q. Ngo, "A comparative study on Vietnamese text classification methods," in *Proc. IEEE Int. Conf. Research, Innovation and Vision for the Future (RIVF)*, 2007, pp. 267–273, doi: 10.1109/RIVF.2007.369167.

[9] H.-T. Duong and V. T. Hoang, "A survey on the multiple classifier for new benchmark dataset of Vietnamese news classification," in *Proc. 11th Int. Conf. Knowledge and Smart Technology (KST)*, 2019, pp. 23–28, doi: 10.1109/KST.2019.8687509.

[10] N. T. Hien, B. T. Thoa, and L. N. H. Hoa, "A study on deep learning for Vietnamese text classification," *J. Military Science and Technology*, no. 95, pp. 85–94, 2024, doi: 10.54939/1859-1043.j.mst.95.2024.85-94.

[11] T. Mikolov, I. Sutskever, K. Chen, G. S. Corrado, and J. Dean, "Distributed representations of words and phrases and their compositionality," in *Advances in Neural Information Processing Systems (NIPS)*, 2013, pp. 3111–3119. [Online]. Available: https://papers.nips.cc/paper/2013/hash/9aa42b31882ec039965f3c4923ce901b-Abstract.html

[12] K. Q. Tran, P. N. Trinh, K. N.-A. Tran, A. T.-H. Le, L. V. Ha, and K. V. Nguyen, "An empirical investigation of online news classification on an open-domain, large-scale and high-quality dataset in Vietnamese," in *New Trends in Intelligent Software Methodologies, Tools and Techniques* (Frontiers in Artificial Intelligence and Applications). IOS Press, 2021, doi: 10.3233/FAIA210036.
