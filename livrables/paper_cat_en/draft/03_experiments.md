## 3. Experiments

### 3.1 Setup

**Data.** We use VNTC-10 [@hoang2007], 84,132 Vietnamese news articles in 10 categories, with its standard split of 33,759 training and 50,373 test articles. The category distribution differs noticeably between the two splits (Table 1). Articles are 488 syllables long on average (median 351).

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

**Baselines.** The original Trans2Vec is reproduced from the authors' published code [@trans2vec]: Doc2Vec is trained transductively on all 84,132 documents (test documents included, labels not used) for 50 epochs, and LinearSVC (C = 1) is trained on the unnormalised vectors. The authors' FI mining tool runs only on Windows, so all models share the 3,586 FIs mined above, with the same preprocessing and split. Outside the Trans2Vec family we add one reference point, **plain full-text PV-DBOW**: the same Doc2Vec settings and vocabulary, but the input is the article's full word sequence (order and repetitions kept) instead of a set of items and FIs.

**Metrics.** The main metric is Macro-F1, the unweighted mean of per-category F1 over the 10 categories:

$$\text{Macro-F1}=\frac{1}{C}\sum_{c=1}^{C}\frac{2\,P_c R_c}{P_c+R_c}.$$

We also report accuracy, macro precision and macro recall.

**Stability and significance testing.** Tables 3 and 4 report means ± standard deviations over 10 seeds; the protocol analysis in Section 4.1 uses 3 seeds. We test two sources of variation separately. For variation across seeds, we count how many seeds one model wins and apply a paired Wilcoxon test over seeds (10/10 wins gives $p=0.002$). For variation over the test sample (seed 1), a paired bootstrap with 1,000 resamples gives a 95% confidence interval (CI) for the Macro-F1 difference, and an exact McNemar test compares the numbers of articles each model gets right. Code, time-stamped run logs and all intermediate results are kept for verification.

**Hardware.** All experiments run on a MacBook with an Apple M3 Pro and 18 GB of RAM, on CPU only.

### 3.2 Main results

Table 3 reports classification results on the 50,373 test articles.

<!-- docx:section-end cols=2 -->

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

<!-- docx:section-end cols=1 -->

CAT is the best Trans2Vec model on all four metrics. Averaged over 10 seeds, it beats the original Trans2Vec by 0.034 Macro-F1 (0.8569 vs. 0.8227; it wins on every seed, by 0.032–0.037) and the best single variant, JOI, by 0.008 (0.8569 vs. 0.8490; 10/10 wins, by 0.007–0.009 per seed). For seed 1 the gain over JOI is also significant with respect to the test sample: the 95% CI is [0.006, 0.010], and McNemar counts 1,066 articles that CAT gets right and JOI gets wrong against 703 the other way round ($p<10^{-17}$). The test ranking of the five candidates matches the CV ranking in Table 2, so choosing CAT among them does not depend on the test set. Precision and recall differ by less than 0.01 for every model.

Full-text PV-DBOW reaches 0.862 ± 0.001, about 0.005 above CAT. It uses information that the whole Trans2Vec family throws away when an article becomes a set of 50 items: word order and frequency. We include it to state the scope of our result correctly: CAT is the best variant **among item- and FI-set representations**, not the best representation for VNTC-10.

CAT runs all three component models, so its total time is 226 seconds, roughly the sum of the three single models (JOI alone takes 94 seconds) and about 1.9 times the original Trans2Vec (120 seconds). In exchange, CAT is inductive: test documents need not be present at training time, so new articles can be classified as they arrive.

### 3.3 Ablation and same-dimension controls

Does CAT gain because it combines **three different views**, or simply because its vector is longer (384 vs. 128 dimensions), because it combines several models, or because of how the classifier is tuned? We compare 12 configurations, all with per-block L2 normalisation and the same logistic regression:

- **The seven combinations of the three views:** IT, FI, JOI, IT+FI, IT+JOI, FI+JOI and IT+FI+JOI (i.e. CAT), plus IND for comparison with Table 3.
- **One view at 384 dimensions:** JOI and IT trained directly with $d=384$.
- **Three models of the same view:** JOI×3 and IT×3, each block a 128-dimensional model trained with a different seed. These controls have the same dimension and the same concatenation as CAT but add no new view, which separates "combining several models" from "combining several views".

Each configuration is scored with two choices of C: C = 1 as above, and C chosen by 3-fold CV on the training set from {0.1, 1, 10, 100}. All configurations share the classifier, the C grid and the 10 seeds: in run $r$ ($r=1,\dots,10$) the views and the 384-dimensional models use seed $r$, and the ×3 controls use seeds $r$, $r+3$ and $r+6$. CAT and each control are therefore compared seed by seed. Table 4 gives the results.

<!-- docx:section-end cols=2 -->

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

<!-- docx:section-end cols=1 -->

We draw four observations from Table 4.

**(1) Every view adds information.** Each two-view combination beats both of its single views, and at C = 1 CAT beats all three two-view combinations on all 10 seeds. The FI contribution alone (CAT vs. IT+JOI) is small: +0.0023 Macro-F1 at C = 1 (10/10 wins; for seed 1, McNemar 689 vs. 555 articles, $p=0.0002$). FI is the weakest view on its own (0.826), yet it carries some signal that IT and JOI lack.

**(2) The order of combinations hardly depends on how C is chosen.** With either choice of C, the single views rank JOI > IT > FI, and no combination is worse than its components. The one exception: with CV-tuned C, CAT leads IT+JOI by only 0.0007 (7/10 seeds, Wilcoxon $p=0.13$), which is not distinguishable from zero. The FI contribution is only visible at C = 1.

**(3) Against JOI with 384 dimensions, the verdict depends on C.** With the same classifier, the same seeds and C = 1, CAT beats JOI-384 by 0.0048 on all 10 seeds. A single 384-dimensional model, however, needs weaker regularisation: with CV-tuned C (C = 10 on every seed), JOI-384 reaches 0.8594 and **beats** CAT (0.8564) on all 10 seeds; IT-384 beats CAT on 9 of 10. If both the configuration and C are chosen by CV on the training set, JOI×3 and JOI-384 have the highest CV scores (0.8743 and 0.8742, against 0.8733 for CAT).

**(4) Three models of one view match CAT.** JOI×3 beats CAT by 0.0019 (CAT wins on 1/10 seeds at C = 1 and 0/10 with CV-tuned C); IT×3 is level with CAT (CAT wins 3/10 and 4/10, $p\ge0.13$). The benefit of concatenation thus comes mainly from **combining independently trained embeddings**, perhaps because it averages out the run-to-run noise of PV-DBOW training, and is not specific to the IT, FI and JOI views.

The answer to the question at the start of this section is therefore **partly**. CAT beats every original variant and every sub-combination consistently across 10 seeds, and FIs add a small gain that is significant only at C = 1. Against 384-dimensional controls with properly tuned C, or against several seeds of one view, CAT has no accuracy advantage. What remains specific to CAT is that each block is tied to one kind of readable unit (words, FIs), so the decision can be decomposed by block (Section 4.3). JOI×3 or a single 384-dimensional model has no such meaningful blocks.
