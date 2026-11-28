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
