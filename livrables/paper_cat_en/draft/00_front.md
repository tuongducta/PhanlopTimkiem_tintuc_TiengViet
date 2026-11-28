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
<!-- docx:section-end cols=1 -->
