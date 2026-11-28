## 2. The Trans2Vec-CAT model

### 2.1 Documents as transactions

Let $\mathcal{D}$ be the set of training articles. After word segmentation, each article $t$ keeps only its $k$ words with the highest TF-IDF weight. These words form a transaction $T_t$, and each word is an item. The support of an itemset $X$ is

$$\operatorname{supp}(X)=\frac{\lvert\{T\in\mathcal{D}: X\subseteq T\}\rvert}{\lvert\mathcal{D}\rvert}.$$

The set of frequent itemsets is $\mathcal{F}=\{X : \operatorname{supp}(X)\ge\delta,\ \lvert X\rvert\le 3\}$. The minimum support $\delta$ is chosen automatically with the elbow method on the curve of the number of FIs against $\delta$, without using labels [@trans2vec]. Each article then yields two token sets:

$$I(T_t)=T_t,\qquad F(T_t)=\{X\in\mathcal{F}: X\subseteq T_t\}.$$

### 2.2 Three views: IT, FI and JOI

All three component variants are trained with PV-DBOW [@le2014] and negative sampling [@mikolov2013]. Let $S(T_t)$ be the input token set of article $t$, $\mathbf{v}_t\in\mathbb{R}^{d}$ its document vector and $\mathbf{u}_p$ the output vector of token $p$. The loss for one article is

$$\begin{aligned}\mathcal{L}(t)=-\sum_{p\in S(T_t)}\Big[&\log\sigma\big(\mathbf{u}_p^{\top}\mathbf{v}_t\big)\\&+\sum_{n=1}^{K}\mathbb{E}_{p_n\sim P_n}\log\sigma\big(-\mathbf{u}_{p_n}^{\top}\mathbf{v}_t\big)\Big],\end{aligned}$$

where $\sigma$ is the sigmoid function, $K$ the number of negative samples and $P_n$ the noise distribution. The three variants differ only in $S(T_t)$:

| Variant | Input tokens $S(T_t)$ | What the vector encodes |
|---|---|---|
| TRANS-IT | $I(T_t)$ | Single words |
| TRANS-FI | $F(T_t)$ | Word co-occurrence patterns |
| Trans2Vec-JOI | $I(T_t)\cup F(T_t)$ | Both, in one vector |

### 2.3 Concatenating the three views

Write $\tilde{\mathbf{v}}=\mathbf{v}/\lVert\mathbf{v}\rVert_2$ for an L2-normalised vector. Trans2Vec-CAT represents article $t$ by concatenating the three component vectors:

$$\mathbf{z}_t=\big[\,\tilde{\mathbf{v}}^{\mathrm{IT}}_t\ ;\ \tilde{\mathbf{v}}^{\mathrm{FI}}_t\ ;\ \tilde{\mathbf{v}}^{\mathrm{JOI}}_t\,\big]\in\mathbb{R}^{3d}.$$

Normalising each block separately puts the blocks on the same scale, so no view dominates the others through its norm. The classifier is multinomial logistic regression over $C$ categories:

$$P(y=c\mid\mathbf{z})=\frac{\exp\big(\mathbf{w}_c^{\top}\mathbf{z}+b_c\big)}{\sum_{c'=1}^{C}\exp\big(\mathbf{w}_{c'}^{\top}\mathbf{z}+b_{c'}\big)}.$$

The parameters minimise

$$\min_{W,\mathbf{b}}\ \tfrac{1}{2}\lVert W\rVert_F^{2}-\lambda\sum_{t\in\mathcal{D}}\log P(y_t\mid\mathbf{z}_t),$$

where $\lambda$ is the parameter called C in scikit-learn (larger $\lambda$ means weaker regularisation). Because $\mathbf{w}_c$ has separate coordinates for each block, the classifier learns how much to rely on each view for each category. The IND variant of the original work averages the vectors, $\tfrac{1}{2}(\tilde{\mathbf{v}}^{\mathrm{IT}}+\tilde{\mathbf{v}}^{\mathrm{FI}})$. This is a fixed linear combination of the first two blocks, so any linear classifier on IND can also be expressed on the CAT vector.

All combinations studied in this paper, including the controls in Section 3.3, are feature-level concatenations followed by a single classifier. None of them votes over several classifiers.

### 2.4 Consistent inference protocol

PV-DBOW learns the vectors $\mathbf{v}_t$ of training documents jointly with the model parameters. A new document gets its vector by inference: the token vectors $\{\mathbf{u}_p\}$ stay fixed and only $\mathbf{v}$ is optimised:

$$\hat{\mathbf{v}}_t=\arg\min_{\mathbf{v}}\ \mathcal{L}(t;\mathbf{v}).$$

A common practice takes the training vectors directly from the trained model but obtains the test vectors by inference. The classifier is then trained on one feature distribution and evaluated on another. We instead re-infer **all training vectors** with the same procedure used for test documents. Every vector the classifier sees, in training and in deployment, comes from the same mechanism. Section 4.1 measures the effect of this choice.
