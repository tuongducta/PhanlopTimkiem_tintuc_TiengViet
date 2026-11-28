## 2. Mô hình Trans2Vec-CAT

### 2.1 Văn bản như giao dịch

Gọi $\mathcal{D}$ là tập bài báo train. Mỗi bài $t$ được tách từ, rồi chỉ giữ $k$ từ có trọng số tf·idf cao nhất. Tập từ đó là giao dịch $T_t$, và mỗi từ là một item. Độ hỗ trợ của một tập item $X$ là:

$$\operatorname{supp}(X)=\frac{\lvert\{T\in\mathcal{D}: X\subseteq T\}\rvert}{\lvert\mathcal{D}\rvert}.$$

Tập phổ biến là $\mathcal{F}=\{X : \operatorname{supp}(X)\ge\delta,\ \lvert X\rvert\le 3\}$. Ngưỡng $\delta$ được chọn bằng phương pháp elbow trên đường cong "số FI theo $\delta$", không dùng nhãn [@trans2vec]. Với mỗi bài, ta có hai tập token:

$$I(T_t)=T_t,\qquad F(T_t)=\{X\in\mathcal{F}: X\subseteq T_t\}.$$

### 2.2 Ba góc nhìn: IT, FI và JOI

Cả ba biến thể đều dùng PV-DBOW [@le2014] với negative sampling [@mikolov2013]. Gọi $S(T_t)$ là tập token của bài $t$, $\mathbf{v}_t\in\mathbb{R}^{d}$ là vector của bài và $\mathbf{u}_p$ là vector của token $p$. Hàm mất mát của một bài là:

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
