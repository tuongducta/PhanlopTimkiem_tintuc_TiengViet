## 2. Mô hình Trans2Vec-CAT

### 2.1 Văn bản như giao dịch

Gọi $\mathcal{D}$ là tập dữ liệu bài báo huấn luyện. Mỗi bài báo $t$ sau khi tách từ sẽ chỉ giữ lại $k$ từ có trọng số TF-IDF cao nhất. Tập từ thu được tạo thành một giao dịch $T_t$, trong đó mỗi từ là một item. Độ hỗ trợ (support) của một tập item $X$ được định nghĩa là:

$$\operatorname{supp}(X)=\frac{\lvert\{T\in\mathcal{D}: X\subseteq T\}\rvert}{\lvert\mathcal{D}\rvert}.$$

Tập phổ biến là $\mathcal{F}=\{X : \operatorname{supp}(X)\ge\delta,\ \lvert X\rvert\le 3\}$. Ngưỡng hỗ trợ tối thiểu $\delta$ được xác định tự động bằng phương pháp khuỷu tay (elbow) trên đường cong biểu diễn số lượng FI theo $\delta$ mà không sử dụng thông tin nhãn [@trans2vec]. Với mỗi bài báo, ta thu được hai tập token đặc trưng:

$$I(T_t)=T_t,\qquad F(T_t)=\{X\in\mathcal{F}: X\subseteq T_t\}.$$

### 2.2 Ba góc nhìn: IT, FI và JOI

Cả ba biến thể thành phần đều được huấn luyện bằng mô hình PV-DBOW [@le2014] kết hợp kỹ thuật lấy mẫu âm (negative sampling) [@mikolov2013]. Gọi $S(T_t)$ là tập token đầu vào của bài báo $t$, $\mathbf{v}_t\in\mathbb{R}^{d}$ là vector biểu diễn văn bản và $\mathbf{u}_p$ là vector biểu diễn của token $p$. Hàm mất mát cho mỗi bài báo được xác định như sau:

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
