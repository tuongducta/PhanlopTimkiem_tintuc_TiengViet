"""E13 — phân tích phụ từ dự đoán đã lưu: F1 theo chuyên mục, tỉ lệ trùng lỗi. Chỉ đọc, ghi results/e13_analysis.json.

Chạy: .venv-exp/bin/python src/experiments/run_e13_analysis.py
"""
import json, sys
from pathlib import Path
import numpy as np
from sklearn.metrics import f1_score
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src/experiments"))
import t2v
C = ROOT / "src/system/models/bert_variants"
_, test = t2v.load_corpus(ROOT / "sources/data/vntc/processed/corpus.tsv.gz")
y = np.array([r["label"] for r in test]); classes = np.unique(y)
P = {k: np.load(C / f"{k}_pred_test.npy", allow_pickle=True) for k in ["M0","M1","M2","M3","M4","M5","M7","M3ht","M4ht"]}
P["TFIDF"] = classes[np.load(C / "TFIDF_proba_test.npy").argmax(1)]
P["C2_M7"] = np.load(C / "c2_M7_pred_test.npy", allow_pickle=True)
P["C3"] = np.load(C / "c3_pred_test.npy", allow_pickle=True)
out = {"classes": classes.tolist(), "support": {c: int((y == c).sum()) for c in classes},
       "per_class_f1": {k: dict(zip(classes.tolist(), map(float, f1_score(y, p, average=None, labels=classes)))) for k, p in P.items()},
       "error_rate": {k: float((p != y).mean()) for k, p in P.items()}}
W = {k: p != y for k, p in P.items()}
pairs = {}
for a in ["M3", "M7", "M4", "M0"]:
    for b in ["TFIDF", "M3", "M7", "M4", "M0"]:
        if a != b:
            both = (W[a] & W[b]).sum(); either = (W[a] | W[b]).sum()
            pairs[f"{a}|{b}"] = {"both_wrong": int(both), "jaccard": float(both / either),
                                 "oracle_acc": float(1 - both / len(y))}
out["error_overlap"] = pairs
bert = ["M0","M1","M2","M3","M4","M5","M7"]
out["all_bert_wrong"] = int(np.all([W[k] for k in bert], axis=0).sum())
out["all_bert_and_tfidf_wrong"] = int(np.all([W[k] for k in bert + ["TFIDF"]], axis=0).sum())
(ROOT / "src/experiments/results/e13_analysis.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
for k in ["M0","M3","M7","M4","TFIDF","C3"]:
    print(k, {c: round(v, 3) for c, v in out["per_class_f1"][k].items()})
print({k: (v["jaccard"].__round__(3), v["oracle_acc"].__round__(4)) for k, v in pairs.items()})
print("all bert wrong", out["all_bert_wrong"], "plus tfidf", out["all_bert_and_tfidf_wrong"], "n", len(y))
