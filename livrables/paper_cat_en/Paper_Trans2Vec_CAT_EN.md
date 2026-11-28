---
title: "Trans2Vec-CAT: Combining Item and Frequent-Itemset Embeddings for Vietnamese News Classification"
author:
  - "Ta Duc Tuong, Bui Danh Huong"
  - "Ho Chi Minh City University of Technology (HUTECH)"
  - "Email: tuongduc.ta@gmail.com, bd.huong@hutech.edu.vn"
lang: en-US
abstract: |
  We present Trans2Vec-CAT, a lightweight document representation for Vietnamese news category classification. It builds on Trans2Vec, which learns embeddings of transaction data from items and frequent itemsets (FIs). Trans2Vec-CAT concatenates three L2-normalised vectors of the same article, learned from items (IT), from FIs (FI) and from both together (JOI), and trains a logistic regression classifier on the resulting 384-dimensional vector, entirely on CPU. We also identify a common flaw in how PV-DBOW-type models are evaluated: training and test vectors are produced by two different procedures, which shifts their distributions. Re-inferring the training vectors removes the shift and improves Macro-F1 in all 69 comparisons we ran (three Trans2Vec variants and plain PV-DBOW, three dimensions, three seeds, two classifiers, two datasets), by 1–2 points for full-text PV-DBOW and by 3–9 points for token-set representations and short titles. On VNTC-10 (33,759 training and 50,373 test articles, 10 categories), Trans2Vec-CAT reaches a Macro-F1 of 0.857, 0.034 above the original Trans2Vec and 0.008 above the best single variant, JOI (means over 10 seeds; CAT wins on all 10). The ranking of candidates does not change when cross-validation re-learns the whole pipeline inside each fold. An ablation shows that FIs add a small gain (+0.002, significant only at C = 1). Most of the gain comes from combining several embeddings: 384-dimensional controls with the same classifier and seeds match or beat CAT once C is tuned by cross-validation. What CAT offers beyond these controls is a decision that can be decomposed by block and by readable FI, which we illustrate on a real article. The full pipeline runs in 226 seconds on CPU.
---

## 1. Introduction

News category classification is a basic task in natural language processing [1, 2]. Deep learning models reach high accuracy on many text classification benchmarks [3], but they usually need a GPU to train and serve at reasonable speed, and their decisions are hard to explain: an editor cannot easily see why an article was put in a given category. Small newsrooms and systems that run on CPU only, or that must show editors the evidence behind a label, still need lightweight document representations.

Trans2Vec [4] is one such representation. It treats each document as a transaction and each word as an item. It first mines frequent itemsets (FIs) [5, 6], then feeds both items and FIs as tokens to PV-DBOW [7] to learn a dense vector per document. FIs are short, readable word groups, so they can serve as evidence for a classification decision. The original paper proposed four variants (TRANS-IT, TRANS-FI, Trans2Vec-IND and Trans2Vec-JOI) and evaluated them on English text and on retail transaction data. It did not test Vietnamese.

Work on Vietnamese news classification with the VNTC corpus has covered representations from bag-of-words to deep neural networks [8, 9, 10]. To our knowledge, the Trans2Vec family has not been evaluated systematically on Vietnamese news. While implementing it we ran into two problems:

- **Each variant sees the article from one view only.** IT encodes single words, FI encodes co-occurring word groups, and JOI merges both into one vector. Picking a single variant, as the original paper does, ignores what the views might add to each other.
- **The usual evaluation protocol is inconsistent.** Many PV-DBOW experiments take training vectors from the trained model but compute test vectors with a separate inference step. The two sets of vectors follow different distributions, and the measured accuracy is lower than what the model can actually deliver.

This paper makes three contributions:

1. **Trans2Vec-CAT.** We concatenate the L2-normalised IT, FI and JOI vectors and let a linear classifier learn a weight for each block. The embeddings do not need retraining. CAT was selected by cross-validation (CV) on the training set against the four original variants, and the ranking holds when CV relearns the whole pipeline inside each fold. An ablation over 12 configurations (seven view combinations, same-dimension controls and multi-model controls, 10 seeds each) separates the part of the gain that comes from FIs from the part that comes from dimensionality and from combining several models.
2. **A consistent inference protocol for PV-DBOW.** All training vectors are re-inferred with the procedure used for test documents. We show that this helps in every variant, dimension, seed and classifier we tried, explain the mechanism by measuring how far the two kinds of vectors drift apart, and state when the effect is large or small.
3. **An evaluation on VNTC-10.** We compare Trans2Vec-CAT with the original Trans2Vec, its four variants and plain full-text PV-DBOW, with statistical tests and timing on the same CPU. We also analyse errors per category and show on a real article how FIs contribute to a decision.

## 2. The Trans2Vec-CAT model

### 2.1 Documents as transactions

Let $\mathcal{D}$ be the set of training articles. After word segmentation, each article $t$ keeps only its $k$ words with the highest TF-IDF weight. These words form a transaction $T_t$, and each word is an item. The support of an itemset $X$ is

$$\operatorname{supp}(X)=\frac{\lvert\{T\in\mathcal{D}: X\subseteq T\}\rvert}{\lvert\mathcal{D}\rvert}.$$

The set of frequent itemsets is $\mathcal{F}=\{X : \operatorname{supp}(X)\ge\delta,\ \lvert X\rvert\le 3\}$. The minimum support $\delta$ is chosen automatically with the elbow method on the curve of the number of FIs against $\delta$, without using labels [4]. Each article then yields two token sets:

$$I(T_t)=T_t,\qquad F(T_t)=\{X\in\mathcal{F}: X\subseteq T_t\}.$$

### 2.2 Three views: IT, FI and JOI

All three component variants are trained with PV-DBOW [7] and negative sampling [11]. Let $S(T_t)$ be the input token set of article $t$, $\mathbf{v}_t\in\mathbb{R}^{d}$ its document vector and $\mathbf{u}_p$ the output vector of token $p$. The loss for one article is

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

## 3. Experiments

### 3.1 Setup

**Data.** We use VNTC-10 [8], 84,132 Vietnamese news articles in 10 categories, with its standard split of 33,759 training and 50,373 test articles. The category distribution differs noticeably between the two splits (Table 1). Articles are 488 syllables long on average (median 351).

**Table 1.** Articles per category in VNTC-10.

| Category | Train | Test |
|---|---|---|
| Politics–Society (XH) | 5,219 | 7,567 |
| Sports (TT) | 5,298 | 6,667 |
| World (TG) | 2,898 | 6,716 |
| Culture (VH) | 3,080 | 6,250 |
| Health (SK) | 3,384 | 5,417 |
| Business (KD) | 2,552 | 5,276 |
| Computing (VT) | 2,481 | 4,560 |
| Law (PL) | 3,868 | 3,788 |
| Science (KH) | 1,820 | 2,096 |
| Life (DS) | 3,159 | 2,036 |
| **Total** | **33,759** | **50,373** |

**Preprocessing and FI mining.** Text is normalised to Unicode NFC, lower-cased, stripped of digits and punctuation, and word-segmented with pyvi. Stop words are the 78 words that occur in more than 30% of training articles; words that occur in fewer than 3 articles are also removed. Each article keeps its $k=50$ words with the highest TF-IDF weight. The elbow method gives $\delta=0.535\%$, i.e. at least 181 articles. Mining yields 3,586 FIs (2,102 single words, 1,069 pairs and 415 triples) in 2.4 seconds. The vocabulary, IDF weights, stop words, $\delta$, the FI set and the embedding models are learned on the training set only; the test set takes no part in any step before scoring (except in the transductive original Trans2Vec baseline, see Baselines).

**Training.** The three component models IT, FI and JOI are Doc2Vec PV-DBOW models in gensim with $d=128$, $K=5$ negative samples and 20 epochs. Every configuration is run with 10 seeds (1–10); seed 1 is the run used for the detailed analyses in Section 4. Training and test vectors are both inferred as described in Section 2.4 (20 inference epochs). The classifier is logistic regression with C = 1. The concatenated Trans2Vec-CAT vector has $3d=384$ dimensions.

**Model selection.** We compare Trans2Vec-CAT with the four original variants by stratified 3-fold cross-validation (CV, `random_state` = 0) on the training set; the test set is not used for selection. We run CV in two ways:

- **Fit-once CV** (used throughout the paper): the vocabulary, IDF, top-50 transactions, $\delta$, the FI set and the three PV-DBOW models are learned **once on the whole training set**; only the classifier is refitted in each fold. These steps use no labels, but articles in the validation part of a fold do take part in them.
- **Per-fold CV**: in each fold, the whole pipeline (vocabulary, IDF, transactions, $\delta$ by the elbow method, FI set, PV-DBOW models and classifier) is relearned on two thirds of the training set only, and validation vectors are inferred from those models. Nothing leaks from the validation part.

**Table 2.** Mean Macro-F1 over 3 CV folds on the training set (C = 1, seed 1).

| Candidate | Fit-once CV | Per-fold CV |
|---|---|---|
| **Trans2Vec-CAT** | **0.873** | **0.875** |
| Trans2Vec-JOI | 0.862 | 0.867 |
| TRANS-IT | 0.861 | 0.865 |
| Trans2Vec-IND | 0.858 | 0.862 |
| TRANS-FI | 0.844 | 0.848 |

Both procedures give the same ranking, with CAT first. Under per-fold CV the elbow method still picks $\delta=0.535\%$ in all three folds, and the number of FIs ranges from 3,642 to 3,697 (3,586 on the full training set). Per-fold scores are 0.002–0.005 higher for every candidate, so fitting the unsupervised steps on the whole training set does not make CV optimistic. The 384-dimensional controls of Section 3.3 keep their order as well: at C = 1, JOI×3 (0.877) > CAT (0.875) > JOI with $d=384$ (0.867); when C is also tuned, JOI with $d=384$ (0.881), CAT (0.880) and JOI×3 (0.879) are practically tied.

**Baselines.** The original Trans2Vec is reproduced from the authors' published code [4]: Doc2Vec is trained transductively on all 84,132 documents (test documents included, labels not used) for 50 epochs, and LinearSVC (C = 1) is trained on the unnormalised vectors. The authors' FI mining tool runs only on Windows, so all models share the 3,586 FIs mined above, with the same preprocessing and split. Outside the Trans2Vec family we add one reference point, **plain full-text PV-DBOW**: the same Doc2Vec settings and vocabulary, but the input is the article's full word sequence (order and repetitions kept) instead of a set of items and FIs.

**Metrics.** The main metric is Macro-F1, the unweighted mean of per-category F1 over the 10 categories:

$$\text{Macro-F1}=\frac{1}{C}\sum_{c=1}^{C}\frac{2\,P_c R_c}{P_c+R_c}.$$

We also report accuracy, macro precision and macro recall.

**Stability and significance testing.** Tables 3 and 4 report means ± standard deviations over 10 seeds; the protocol analysis in Section 4.1 uses 3 seeds. We test two sources of variation separately. For variation across seeds, we count how many seeds one model wins and apply a paired Wilcoxon test over seeds (10/10 wins gives $p=0.002$). For variation over the test sample (seed 1), a paired bootstrap with 1,000 resamples gives a 95% confidence interval (CI) for the Macro-F1 difference, and an exact McNemar test compares the numbers of articles each model gets right. Code, time-stamped run logs and all intermediate results are kept for verification.

**Hardware.** All experiments run on a MacBook with an Apple M3 Pro and 18 GB of RAM, on CPU only.

### 3.2 Main results

Table 3 reports classification results on the 50,373 test articles.


**Table 3.** Classification results on the VNTC-10 test set. Metrics are means over 10 seeds, with standard deviations for accuracy and Macro-F1; times are for seed 1 and cover FI mining, embedding training, inference for 84,132 documents and classifier training on CPU. The last row is a reference outside the Trans2Vec family (3 seeds). Numbers are rounded to three decimals; all differences in the text are computed from unrounded values.

| Model | Dim. | Acc. | Prec. | Rec. | **Macro-F1** | Time |
|---|---|---|---|---|---|---|
| Original Trans2Vec (LinearSVC) | 128 | 0.851 ± 0.001 | 0.823 | 0.824 | 0.823 ± 0.001 | 120 s |
| TRANS-FI | 128 | 0.854 ± 0.001 | 0.826 | 0.826 | 0.826 ± 0.001 | 49 s |
| Trans2Vec-IND | 128 | 0.869 ± 0.001 | 0.845 | 0.842 | 0.843 ± 0.001 | 135 s |
| TRANS-IT | 128 | 0.873 ± 0.001 | 0.850 | 0.846 | 0.847 ± 0.001 | 86 s |
| Trans2Vec-JOI | 128 | 0.875 ± 0.001 | 0.851 | 0.848 | 0.849 ± 0.001 | 94 s |
| **Trans2Vec-CAT** | 384 | **0.882 ± 0.001** | **0.859** | **0.855** | **0.857 ± 0.001** | **226 s** |
| *Full-text PV-DBOW (reference)* | 128 | 0.885 | 0.866 | 0.859 | 0.862 ± 0.001 | 258 s |


CAT is the best Trans2Vec model on all four metrics. Averaged over 10 seeds, it beats the original Trans2Vec by 0.034 Macro-F1 (0.8569 vs. 0.8227; it wins on every seed, by 0.032–0.037) and the best single variant, JOI, by 0.008 (0.8569 vs. 0.8490; 10/10 wins, by 0.007–0.009 per seed). For seed 1 the gain over JOI is also significant with respect to the test sample: the 95% CI is [0.006, 0.010], and McNemar counts 1,066 articles that CAT gets right and JOI gets wrong against 703 the other way round ($p<10^{-17}$). The test ranking of the five candidates matches the CV ranking in Table 2, so choosing CAT among them does not depend on the test set. Precision and recall differ by less than 0.01 for every model.

Full-text PV-DBOW reaches 0.862 ± 0.001, about 0.005 above CAT. It uses information that the whole Trans2Vec family throws away when an article becomes a set of 50 items: word order and frequency. We include it to state the scope of our result correctly: CAT is the best variant **among item- and FI-set representations**, not the best representation for VNTC-10.

CAT runs all three component models, so its total time is 226 seconds, roughly the sum of the three single models (JOI alone takes 94 seconds) and about 1.9 times the original Trans2Vec (120 seconds). In exchange, CAT is inductive: test documents need not be present at training time, so new articles can be classified as they arrive.

### 3.3 Ablation and same-dimension controls

Does CAT gain because it combines **three different views**, or simply because its vector is longer (384 vs. 128 dimensions), because it combines several models, or because of how the classifier is tuned? We compare 12 configurations, all with per-block L2 normalisation and the same logistic regression:

- **The seven combinations of the three views:** IT, FI, JOI, IT+FI, IT+JOI, FI+JOI and IT+FI+JOI (i.e. CAT), plus IND for comparison with Table 3.
- **One view at 384 dimensions:** JOI and IT trained directly with $d=384$.
- **Three models of the same view:** JOI×3 and IT×3, each block a 128-dimensional model trained with a different seed. These controls have the same dimension and the same concatenation as CAT but add no new view, which separates "combining several models" from "combining several views".

Each configuration is scored with two choices of C: C = 1 as above, and C chosen by 3-fold CV on the training set from {0.1, 1, 10, 100}. All configurations share the classifier, the C grid and the 10 seeds: in run $r$ ($r=1,\dots,10$) the views and the 384-dimensional models use seed $r$, and the ×3 controls use seeds $r$, $r+3$ and $r+6$. CAT and each control are therefore compared seed by seed. Table 4 gives the results.


**Table 4.** Ablation on VNTC-10 (means over 10 seeds; test scores with standard deviations). CV: 3-fold Macro-F1 on the training set (fit-once) at C = 1 and at the best C. Last two columns: mean test Macro-F1 difference between CAT and the configuration, with the number of seeds (out of 10) on which CAT wins in brackets; positive means CAT is better. 10/10 or 0/10 corresponds to Wilcoxon $p=0.002$.

| Configuration | Dim. | CV (C = 1) | CV (best C) | Test, C = 1 | Test, CV-tuned C | CAT − config., C = 1 | CAT − config., CV-tuned C |
|-------------|-------|-------|-------|------------|------------|------------|------------|
| IT | 128 | 0.8616 | 0.8650 | 0.8474 ± 0.0008 | 0.8492 ± 0.0010 | +0.0095 (10/10) | +0.0072 (10/10) |
| FI | 128 | 0.8449 | 0.8452 | 0.8258 ± 0.0008 | 0.8260 ± 0.0007 | +0.0311 (10/10) | +0.0304 (10/10) |
| JOI | 128 | 0.8632 | 0.8667 | 0.8490 ± 0.0012 | 0.8512 ± 0.0012 | +0.0079 (10/10) | +0.0053 (10/10) |
| IT+FI | 256 | 0.8679 | 0.8688 | 0.8516 ± 0.0007 | 0.8521 ± 0.0010 | +0.0053 (10/10) | +0.0044 (10/10) |
| IT+JOI | 256 | 0.8698 | 0.8722 | 0.8546 ± 0.0010 | 0.8557 ± 0.0012 | +0.0023 (10/10) | +0.0007 (7/10) |
| FI+JOI | 256 | 0.8677 | 0.8693 | 0.8525 ± 0.0009 | 0.8537 ± 0.0012 | +0.0044 (10/10) | +0.0027 (10/10) |
| **IT+FI+JOI (CAT)** | 384 | 0.8724 | 0.8733 | 0.8569 ± 0.0012 | 0.8564 ± 0.0013 | — | — |
| IND | 128 | 0.8586 | 0.8605 | 0.8430 ± 0.0009 | 0.8440 ± 0.0013 | +0.0139 (10/10) | +0.0124 (10/10) |
| JOI, $d=384$ | 384 | 0.8661 | 0.8742 | 0.8520 ± 0.0008 | **0.8594 ± 0.0008** | +0.0048 (10/10) | −0.0029 (0/10) |
| IT, $d=384$ | 384 | 0.8645 | 0.8739 | 0.8507 ± 0.0006 | 0.8584 ± 0.0011 | +0.0062 (10/10) | −0.0020 (1/10) |
| JOI×3 (3 models) | 384 | **0.8737** | **0.8743** | **0.8587 ± 0.0009** | 0.8583 ± 0.0011 | −0.0019 (1/10) | −0.0018 (0/10) |
| IT×3 (3 models) | 384 | 0.8728 | 0.8731 | 0.8577 ± 0.0011 | 0.8572 ± 0.0015 | −0.0008 (3/10) | −0.0008 (4/10) |


We draw four observations from Table 4.

**(1) Every view adds information.** Each two-view combination beats both of its single views, and at C = 1 CAT beats all three two-view combinations on all 10 seeds. The FI contribution alone (CAT vs. IT+JOI) is small: +0.0023 Macro-F1 at C = 1 (10/10 wins; for seed 1, McNemar 689 vs. 555 articles, $p=0.0002$). FI is the weakest view on its own (0.826), yet it carries some signal that IT and JOI lack.

**(2) The order of combinations hardly depends on how C is chosen.** With either choice of C, the single views rank JOI > IT > FI, and no combination is worse than its components. The one exception: with CV-tuned C, CAT leads IT+JOI by only 0.0007 (7/10 seeds, Wilcoxon $p=0.13$), which is not distinguishable from zero. The FI contribution is only visible at C = 1.

**(3) Against JOI with 384 dimensions, the verdict depends on C.** With the same classifier, the same seeds and C = 1, CAT beats JOI-384 by 0.0048 on all 10 seeds. A single 384-dimensional model, however, needs weaker regularisation: with CV-tuned C (C = 10 on every seed), JOI-384 reaches 0.8594 and **beats** CAT (0.8564) on all 10 seeds; IT-384 beats CAT on 9 of 10. If both the configuration and C are chosen by CV on the training set, JOI×3 and JOI-384 have the highest CV scores (0.8743 and 0.8742, against 0.8733 for CAT).

**(4) Three models of one view match CAT.** JOI×3 beats CAT by 0.0019 (CAT wins on 1/10 seeds at C = 1 and 0/10 with CV-tuned C); IT×3 is level with CAT (CAT wins 3/10 and 4/10, $p\ge0.13$). The benefit of concatenation thus comes mainly from **combining independently trained embeddings**, perhaps because it averages out the run-to-run noise of PV-DBOW training, and is not specific to the IT, FI and JOI views.

The answer to the question at the start of this section is therefore **partly**. CAT beats every original variant and every sub-combination consistently across 10 seeds, and FIs add a small gain that is significant only at C = 1. Against 384-dimensional controls with properly tuned C, or against several seeds of one view, CAT has no accuracy advantage. What remains specific to CAT is that each block is tied to one kind of readable unit (words, FIs), so the decision can be decomposed by block (Section 4.3). JOI×3 or a single 384-dimensional model has no such meaningful blocks.

## 4. Discussion

### 4.1 The consistent inference protocol: how general it is and when it matters

To isolate the effect of how training vectors are produced, we keep the trained embedding model and the classifier fixed and change only the training vectors: (a) **inconsistent**: training vectors are the ones learned during training (`model.dv`), test vectors are inferred; (b) **consistent**: training vectors are re-inferred with the procedure used for test documents. We repeat the comparison for the three Trans2Vec variants and for plain PV-DBOW without FIs, with three dimensions, three seeds and two classifiers (logistic regression with C = 1 and LinearSVC with C = 1, both on L2-normalised vectors). To check short texts, we also run PV-DBOW on the UIT-ViON news title corpus [12]: 13 categories, a stratified sample of 50,000 training titles and all 26,000 test titles. Titles average 7.7 words, too short to mine meaningful FIs, so we do not run the FI-based variants there. Table 5 gives the results.


**Table 5.** Effect of the training-vector protocol (test Macro-F1, mean over 3 seeds; the standard deviation of every gap is at most 0.004). The last two columns compare the learned and the re-inferred vector of the same training document: mean cosine similarity, and the accuracy of a linear classifier trained to tell the two kinds apart (0.5 means indistinguishable).

| Representation | Data | $d$ | LR: inconsistent → consistent | LinearSVC: gap | cos | Separability |
|-----------------|----------|----|---------------------------|----------|-------|---------|
| TRANS-IT | VNTC-10 | 128 | 0.809 → 0.848 (+0.039) | +0.071 | 0.933 | 0.974 |
| TRANS-FI | VNTC-10 | 128 | 0.797 → 0.827 (+0.029) | +0.062 | 0.921 | 0.870 |
| Trans2Vec-JOI | VNTC-10 | 64 | 0.815 → 0.843 (+0.028) | +0.062 | 0.945 | 0.927 |
| Trans2Vec-JOI | VNTC-10 | 128 | 0.814 → 0.849 (+0.035) | +0.078 | 0.938 | 0.944 |
| Trans2Vec-JOI | VNTC-10 | 256 | 0.810 → 0.851 (+0.041) | +0.086 | 0.936 | 0.949 |
| Full-text PV-DBOW | VNTC-10 | 64 | 0.847 → 0.857 (+0.010) | +0.009 | 0.984 | 0.575 |
| Full-text PV-DBOW | VNTC-10 | 128 | 0.850 → 0.862 (+0.012) | +0.012 | 0.977 | 0.601 |
| Full-text PV-DBOW | VNTC-10 | 256 | 0.848 → 0.864 (+0.015) | +0.019 | 0.961 | 0.650 |
| Title PV-DBOW | UIT-ViON | 128 | 0.406 → 0.497 (+0.091) | +0.095 | 0.937 | 0.928 |


**Generality.** The consistent protocol wins in **all 69 comparisons** (24 variant × dimension × seed settings on VNTC-10 and 3 seeds on UIT-ViON, each with two or three classifiers). The sign never flips. With LinearSVC on unnormalised vectors, as in the original Trans2Vec code, the gaps are similar: +0.059 to +0.073 for the three Trans2Vec variants, +0.013 for full-text PV-DBOW and +0.062 on UIT-ViON. The JOI + LinearSVC comparison (0.766 → 0.844) reproduces the 7–8 point gap we saw in our first experiments. The **size** of the effect varies a lot, though: 3–4 points with logistic regression and 6–9 points with LinearSVC for the Trans2Vec variants, only 1–2 points for full-text PV-DBOW, and up to 9 points on short titles.

**Mechanism.** The last two columns of Table 5 show why. For token-set representations (IT, FI, JOI) and for short titles, the learned and the re-inferred vector of the same document differ systematically: a linear classifier separates them with 87–97% accuracy, and learned vectors are only 0.70–0.76 times as long as inferred ones. The classifier is trained on one distribution and tested on another. On full text the two kinds of vectors are much closer (cosine 0.96–0.98, separability 58–65%), and the gap is small. A plausible explanation: when a document has only a few dozen distinct, non-repeated tokens, its vector is weakly constrained, so where it ends up depends heavily on the optimisation path (trained jointly with the token vectors, or alone at inference time). Under the consistent protocol, inferred training and test vectors are almost indistinguishable (0.50 on UIT-ViON; 0.57 on VNTC-10, where the residual reflects the different category mix of the two splits in Table 1).

**Inference epochs.** For JOI ($d=128$, seed 1), more inference epochs move the inferred vector further from the learned one (cosine 0.981 → 0.938 → 0.847 for 5, 20 and 50 epochs), and the gap grows with it (+0.013 → +0.034 → +0.078). For full-text PV-DBOW the gap hardly changes (+0.012, +0.011, +0.013). Under the inconsistent protocol, results therefore depend on a hyperparameter that papers rarely report.

**Consequence for hyperparameter selection.** The inconsistent protocol breaks CV on the training set. For JOI ($d=128$) with training vectors from `model.dv`, CV Macro-F1 (seed 1) rises steadily with C (0.837, 0.858, 0.869, 0.870 for C = 0.1, 1, 10, 100), so CV picks C = 100 for all 3 seeds. Test Macro-F1 falls steadily at the same time (0.823, 0.815, 0.773, 0.733). CV picks the worst setting on the test set: the classifier fits the `model.dv` distribution very well and does not transfer to inferred vectors. Under the consistent protocol, CV picks C = 10 for all 3 seeds and test Macro-F1 reaches 0.852 ± 0.002. Our early experiments with the inconsistent protocol also showed "gains from FIs" of up to 4 points; these almost vanish under consistent evaluation.

**Comparison with transductive training.** The original Trans2Vec avoids the mismatch by learning test vectors together with training vectors. We retrained JOI this way on train + test (without labels) and used the same logistic regression: Macro-F1 is 0.850, level with the inductive consistent protocol (0.849). The consistent protocol thus matches transductive training without seeing test documents in advance, so it can be used on a live news stream.

**When to apply it.** We draw three conclusions:

- The protocol should be used for **every** PV-DBOW-type model used inductively, i.e. whenever test vectors are inferred. The only extra cost is re-inferring the training set (33,759 of 84,132 documents, about 40% of inference time). Transductive training does not need it, but cannot handle new documents.
- The effect is **large** for short, non-repeating token sets (Trans2Vec, titles), many inference epochs, high dimensions and LinearSVC. It is **small** (1–2 points) for PV-DBOW on long full texts.
- A quick label-free check is possible on any dataset: if a linear classifier separates learned from inferred vectors of the same training documents clearly better than 0.5, results under the inconsistent protocol will be pulled down.

### 4.2 Per-category performance and errors

Table 6 shows that the two models find the same categories easy or hard. Sports (TT) has the highest F1 thanks to its distinctive vocabulary. Life (DS) and Science (KH) are the hardest. They are the two smallest test categories and their content overlaps with several others. They are also where Trans2Vec-CAT improves most over the original model (+0.063 and +0.052 F1).

**Table 6.** Per-category F1 on the test set (seed 1).

| Category | Original Trans2Vec | CAT | Gain |
|---|---|---|---|
| DS | 0.567 | 0.630 | +0.063 |
| KH | 0.690 | 0.742 | +0.052 |
| XH | 0.774 | 0.825 | +0.051 |
| KD | 0.820 | 0.860 | +0.040 |
| PL | 0.852 | 0.872 | +0.020 |
| SK | 0.876 | 0.903 | +0.027 |
| VH | 0.880 | 0.913 | +0.033 |
| VT | 0.902 | 0.923 | +0.021 |
| TG | 0.908 | 0.923 | +0.015 |
| TT | 0.965 | 0.974 | +0.009 |

Out of 50,373 test articles, Trans2Vec-CAT misclassifies 5,925; the five most confused category pairs account for 39% of the errors. The top three pairs are the same for CAT and the original Trans2Vec: Business–Society (real estate, urban planning), Law–Society (criminal trial reports) and Life–Culture (arts and entertainment). Most errors thus come from blurred category boundaries in VNTC rather than from a weakness of one variant. We also found 553 test articles whose content duplicates another article that carries a different label, so part of the error is label noise that no model can fix. Error rate against length is U-shaped: 14.5% for articles under 150 words, a minimum of 10.6% for 150–600 words, and 17.8% for articles of 1,200 words or more.

### 4.3 Explainability: how FIs contribute to a decision

Because the classifier is linear, the score difference between categories $a$ and $b$ for an article splits exactly into one term per block plus the difference of intercepts:

$$s_a-s_b=\sum_{k\in\{\mathrm{IT},\mathrm{FI},\mathrm{JOI}\}}\big(\mathbf{w}^{k}_a-\mathbf{w}^{k}_b\big)^{\top}\tilde{\mathbf{v}}^{k}+(b_a-b_b).$$

We use this decomposition at three levels: the whole test set, one article, and each category.

**Whole test set.** With $a$ the predicted category and $b$ the runner-up, the FI block accounts on average for 24.5% of the total magnitude of the three block terms (IT 37.8%, JOI 37.7%). For 4,111 articles (8.2% of the test set) the FI block is **decisive**: removing its term reverses the order of $a$ and $b$. These are hard articles (CAT is right on 61.9% of them, against 88.2% overall). Against IT+JOI retrained without FIs, CAT gets 689 more articles right and 555 more wrong (McNemar $p=0.0002$), consistent with the +0.002 gain in Section 3.3.

**One article.** To avoid cherry-picking, we fixed the selection rule in advance: among test articles that CAT gets right and IT+JOI gets wrong, where the FI block is decisive and the article has at least 3 multi-word FIs (222 articles), take the one with the largest FI-block contribution. The contribution of a single FI is measured by removing it from the article, re-inferring the FI and JOI vectors (mean of 10 inferences with fixed seeds), and recording how much the score difference drops. Table 7 shows the second article under this rule. The first one ("Request for documents on Linkton electronic meters") ends with a score difference of only 0.002, i.e. the two categories are nearly tied, so it illustrates little.

**Table 7.** Decomposition of CAT's decision for the article "Tiếp tục phanh phui các sinh viên 'rởm'" ("More fake students exposed", VnExpress, true label XH).

| Item | Value |
|------------|------------------------------|
| Prediction | CAT: XH (probability 0.713); IT+JOI: PL (CAT gives PL 0.258) |
| FIs in the article | 34, of which 8 multi-word |
| XH − PL score by block | IT −2.00; **FI +3.45**; JOI −1.49; intercept +1.05; total +1.02 |
| FIs pulling towards XH (drop when removed) | {mùa} +0.21; {ưu_tiên} +0.19; {dễ_dàng} +0.19; {thi} +0.09; {công_tác} +0.06 |
| FIs pulling towards PL | {giả} −0.23; {phát_hiện} −0.14; {sinh_viên} −0.07 |

The article is an interview with the chief inspector of the Ministry of Education and Training about candidates who forged exam result certificates to enter university during the admission season. The IT and JOI blocks lean towards Law, in line with words such as "giả" (fake) and "phát hiện" (discover). The FI block pulls the article back to Society through the admission context ("mùa" season, "thi" exam, "ưu tiên" priority), which in VNTC belongs to the education coverage of the XH category (see the FIs {gd, đt} and {thi, đh} in Table 8). Two caveats apply. First, the most influential FIs in this article are all single-word FIs; multi-word FIs do not dominate. Second, the leave-one-out contributions do not add up exactly to the block term; they show which FIs matter, not an additive decomposition.

**Per category.** To see which FIs the model "uses" for each category, we rank multi-word FIs by $\mathbf{u}_p^{\top}\mathbf{w}^{\mathrm{FI}}_c$, where $\mathbf{u}_p$ is the output vector of FI $p$ in the FI model and $\mathbf{w}^{\mathrm{FI}}_c$ the FI-block weights of category $c$. Table 8 lists the top three FIs and the share of training articles containing each FI that belong to that category.

**Table 8.** Top three multi-word FIs by weight for each category (in brackets: share of training articles containing the FI that belong to the category).

| Category | Highest-weighted FIs |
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
| KH | {bạn, hãy} (8%); {bạn, ấy} (8%); {phụ_nữ, đàn_ông} (26%) |

For eight categories, the top FIs are readable, characteristic phrases, and most articles containing them belong to the category (e.g. {giải, vô_địch} "tournament, champion" for Sports; {bệnh, thuốc} "disease, medicine" for Health). TG and KH are different. Most articles containing the top KH FIs are not in KH (only 8%; {bạn, hãy} "you, let's" is 62% DS), and the top TG FI, {vụ, điều_tra} "case, investigation", is only 9% TG. A high weight here means the FI helps **separate** the category from its neighbours in vector space, not that the FI is typical of it. These are the two categories where FI explanations convince least, and KH is among the hardest categories in Table 6.

**Cost and reliability of probabilities.** The whole Trans2Vec-CAT pipeline, from FI mining through training three embedding spaces, inferring vectors for 84,132 documents and training the classifier, takes 226 seconds on CPU. Its probabilities are useful for triage: if articles are labelled automatically only when the top probability is at least 0.9, 62.1% of articles are handled automatically with accuracy 0.983. Among misclassified articles, the correct label is ranked second in 71.9% of cases.

### 4.4 Summary

The results come down to three points.

- **The consistent inference protocol** is the most robust finding of the paper. It helps for every variant, dimension, seed and classifier we tried, on long news articles and short titles alike, and it matches transductive training while still handling new documents. The size of the effect depends on the representation, from 1–2 points for full-text PV-DBOW to 3–9 points for token-set representations.
- **Concatenating the three views** gives the best Trans2Vec model, stable over 10 seeds. Most of the gain, however, is not specific to the three views: three JOI models trained with different seeds, or one 384-dimensional model with CV-tuned C, do as well or better. The FI contribution on its own is small (+0.002) and significant only at C = 1.
- **Explainability** is CAT's real advantage over controls of equal accuracy. Each block is tied to one kind of readable unit, so a decision can be decomposed by block and by individual FI. FI-based explanations are clear for eight of the ten categories but weak for KH and TG.

We therefore recommend Trans2Vec-CAT when a model must run on CPU and explain its decisions with phrases. If only accuracy matters, full-text PV-DBOW with the consistent protocol (0.862) is the better choice among the lightweight models we tried. The whole Trans2Vec family shares one built-in limitation: its set-based representation ignores word order and frequency within each document, and the full-text PV-DBOW reference suggests this information is worth about 0.005 Macro-F1 on VNTC-10.

## 5. Conclusion

We proposed Trans2Vec-CAT, a lightweight representation for Vietnamese news classification. It concatenates L2-normalised IT, FI and JOI vectors, trains a logistic regression classifier on them, and produces training and test vectors with the same inference procedure. On VNTC-10 it reaches a Macro-F1 of 0.857 ± 0.001 over 10 seeds, 0.034 above the original Trans2Vec and 0.008 above the best single variant (winning on all 10 seeds), with a total run time of 226 seconds on CPU.

The ablation shows that each view contributes, and that FIs add a small gain (+0.002) that is significant only at C = 1. Same-dimension controls (one 384-dimensional model with CV-tuned C, or three models of the same view) match or beat CAT in accuracy, so CAT's specific advantage is that its decision can be decomposed by block and by readable FI, not its accuracy. The consistent inference protocol is our most general result: it holds in all 69 comparisons on two datasets, with gains from 1–2 points (full-text PV-DBOW) to 3–9 points of Macro-F1 (token-set representations and short titles).

Two directions follow. One is to bring word frequency and order back into the representation, for example through weighted frequent itemsets, to close the gap to full-text PV-DBOW. The other is to evaluate Trans2Vec-CAT on further Vietnamese news datasets whose texts are long enough for FI mining.

## Limitations

- Trans2Vec-CAT is evaluated on one dataset (VNTC-10, collected in 2003–2006, 10 categories) with one fixed train/test split. UIT-ViON is used only to test the inference protocol, because its titles are too short for FI mining.
- Stability is assessed over 10 seeds (3 seeds for the protocol analysis in Section 4.1). Bootstrap intervals and McNemar tests capture only variation over the test sample; variation over train/test splits is not assessed because VNTC-10 has a fixed split.
- The category distributions of the training and test sets differ considerably, and the data contain label noise from duplicated articles filed under different categories.
- The original Trans2Vec baseline uses our FI set rather than the authors' mining tool.
- FI contributions are measured by leaving one FI out at a time; this measure is not additive and has not been evaluated with real users (editors).

## References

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
