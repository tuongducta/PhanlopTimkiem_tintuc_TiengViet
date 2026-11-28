## 4. Discussion

### 4.1 The consistent inference protocol: how general it is and when it matters

To isolate the effect of how training vectors are produced, we keep the trained embedding model and the classifier fixed and change only the training vectors: (a) **inconsistent**: training vectors are the ones learned during training (`model.dv`), test vectors are inferred; (b) **consistent**: training vectors are re-inferred with the procedure used for test documents. We repeat the comparison for the three Trans2Vec variants and for plain PV-DBOW without FIs, with three dimensions, three seeds and two classifiers (logistic regression with C = 1 and LinearSVC with C = 1, both on L2-normalised vectors). To check short texts, we also run PV-DBOW on the UIT-ViON news title corpus [@uitvion]: 13 categories, a stratified sample of 50,000 training titles and all 26,000 test titles. Titles average 7.7 words, too short to mine meaningful FIs, so we do not run the FI-based variants there. Table 5 gives the results.

<!-- docx:section-end cols=2 -->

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

<!-- docx:section-end cols=1 -->

**Generality.** The consistent protocol wins in **all 69 comparisons** (24 variant × dimension × seed settings on VNTC-10 and 3 seeds on UIT-ViON, each with two or three classifiers). The sign never flips. With LinearSVC on unnormalised vectors, as in the original Trans2Vec code, the gaps are similar: +0.059 to +0.073 for the three Trans2Vec variants, +0.013 for full-text PV-DBOW and +0.062 on UIT-ViON. The JOI + LinearSVC comparison (0.766 → 0.844) reproduces the 7–8 point gap we saw in our first experiments. The **size** of the effect varies a lot, though: 3–4 points with logistic regression and 6–9 points with LinearSVC for the Trans2Vec variants, only 1–2 points for full-text PV-DBOW, and up to 9 points on short titles.

**Mechanism.** The last two columns of Table 5 show why. For token-set representations (IT, FI, JOI) and for short titles, the learned and the re-inferred vector of the same document differ systematically: a linear classifier separates them with 87–97% accuracy, and learned vectors are only 0.70–0.76 times as long as inferred ones. The classifier is trained on one distribution and tested on another. On full text the two kinds of vectors are much closer (cosine 0.96–0.98, separability 58–65%), and the gap is small. A plausible explanation: when a document has only a few dozen distinct, non-repeated tokens, its vector is weakly constrained, so where it ends up depends heavily on the optimisation path (trained jointly with the token vectors, or alone at inference time). Under the consistent protocol, inferred training and test vectors are almost indistinguishable (0.50 on UIT-ViON; 0.57 on VNTC-10, where the residual reflects the different category mix of the two splits in Table 1).

**Inference epochs.** For JOI ($d=128$, seed 1), more inference epochs move the inferred vector further from the learned one (cosine 0.981 → 0.938 → 0.847 for 5, 20 and 50 epochs), and the gap grows with it (+0.013 → +0.034 → +0.078). For full-text PV-DBOW the gap hardly changes (+0.012, +0.011, +0.013). Under the inconsistent protocol, results therefore depend on a hyperparameter that papers rarely report.

**Consequence for hyperparameter selection.** The inconsistent protocol breaks CV on the training set. For JOI ($d=128$) with training vectors from `model.dv`, CV Macro-F1 (seed 1) rises steadily with C (0.837, 0.858, 0.869, 0.870 for C = 0.1, 1, 10, 100), so CV picks C = 100 for all 3 seeds. Test Macro-F1 falls steadily at the same time (0.823, 0.815, 0.773, 0.733). CV picks the worst setting on the test set: the classifier fits the `model.dv` distribution very well and does not transfer to inferred vectors. Under the consistent protocol, CV picks C = 10 for all 3 seeds and test Macro-F1 reaches 0.852 ± 0.001. Our early experiments with the inconsistent protocol also showed "gains from FIs" of up to 4 points; these almost vanish under consistent evaluation.

**Comparison with transductive training.** The original Trans2Vec avoids the mismatch by learning test vectors together with training vectors. We retrained JOI this way on train + test (without labels) and used the same logistic regression: Macro-F1 is 0.850, level with the inductive consistent protocol (0.849). The consistent protocol thus matches transductive training without seeing test documents in advance, so it can be used on a live news stream.

**When to apply it.** We draw three conclusions:

- The protocol should be used for **every** PV-DBOW-type model used inductively, i.e. whenever test vectors are inferred. The only extra cost is re-inferring the training set (33,759 of 84,132 documents, about 40% of inference time). Transductive training does not need it, but cannot handle new documents.
- The effect is **large** for short, non-repeating token sets (Trans2Vec, titles), many inference epochs, high dimensions and LinearSVC. It is **small** (1–2 points) for PV-DBOW on long full texts.
- A quick label-free check is possible on any dataset: if a linear classifier separates learned from inferred vectors of the same training documents clearly better than 0.5, results under the inconsistent protocol will be pulled down.

### 4.2 Per-category performance and errors

Table 6 shows that the two models find the same categories easy or hard. Sports (TT) has the highest F1 thanks to its distinctive vocabulary. Life (DS) and Science (KH) are the hardest. They are the two smallest test categories and their content overlaps with several others. They are also where Trans2Vec-CAT improves most over the original model (+0.063 and +0.052 F1).

**Table 6.** Per-category F1 on the test set.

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

**Whole test set.** With $a$ the predicted category and $b$ the runner-up, the FI block accounts on average for 24.5% of the total magnitude of the three block terms (IT 37.8%, JOI 37.7%). For 4,111 articles (8.2% of the test set) the FI block is **decisive**: removing its term reverses the order of $a$ and $b$. These are hard articles (CAT is right on 61.9% of them, against 88.2% overall). Against IT+JOI retrained without FIs, CAT gets 689 more articles right and 555 more wrong (McNemar $p=0.0002$), consistent with the +0.003 gain in Section 3.3.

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
| KH | {bạn, hãy} (7%); {bạn, ấy} (8%); {phụ_nữ, đàn_ông} (26%) |

For eight categories, the top FIs are readable, characteristic phrases, and most articles containing them belong to the category (e.g. {giải, vô_địch} "tournament, champion" for Sports; {bệnh, thuốc} "disease, medicine" for Health). TG and KH are different. Most articles containing the top KH FIs are not in KH (only 7–8%; {bạn, hãy} "you, let's" is 62% DS), and the top TG FI, {vụ, điều_tra} "case, investigation", is only 9% TG. A high weight here means the FI helps **separate** the category from its neighbours in vector space, not that the FI is typical of it. These are the two categories where FI explanations convince least, and KH is among the hardest categories in Table 6.

**Cost and reliability of probabilities.** The whole Trans2Vec-CAT pipeline, from FI mining through training three embedding spaces, inferring vectors for 84,132 documents and training the classifier, takes 226 seconds on CPU. Its probabilities are useful for triage: if articles are labelled automatically only when the top probability is at least 0.9, 62.1% of articles are handled automatically with accuracy 0.983. Among misclassified articles, the correct label is ranked second in 71.9% of cases.

### 4.4 Summary

Our three questions have the following answers.

- **The consistent inference protocol** is the most robust finding of the paper. It helps for every variant, dimension, seed and classifier we tried, on long news articles and short titles alike, and it matches transductive training while still handling new documents. The size of the effect depends on the representation, from 1–2 points for full-text PV-DBOW to 3–9 points for token-set representations.
- **Concatenating the three views** gives the best Trans2Vec model, stable over 10 seeds. Most of the gain, however, is not specific to the three views: three JOI models trained with different seeds, or one 384-dimensional model with CV-tuned C, do as well or better. The FI contribution on its own is small (+0.002) and significant only at C = 1.
- **Explainability** is CAT's real advantage over controls of equal accuracy. Each block is tied to one kind of readable unit, so a decision can be decomposed by block and by individual FI. FI-based explanations are clear for eight of the ten categories but weak for KH and TG.

We therefore recommend Trans2Vec-CAT when a model must run on CPU and explain its decisions with phrases. If only accuracy matters, full-text PV-DBOW with the consistent protocol (0.862) is the better choice among the lightweight models we tried. The whole Trans2Vec family shares one built-in limitation: its set-based representation ignores word order and frequency within each document, and the full-text PV-DBOW reference suggests this information is worth about 0.005 Macro-F1 on VNTC-10.
