"""E13 S3 — thử cải tiến so với mọi biến thể BERT. Kế hoạch: contexte/plans/KE_HOACH_E13_BERT_VARIANTS.md Mục 5.

Đọc vector đã trích (run_e13_bert_variants.py) và kết quả `evaluate` (C chọn bằng CV); không trích lại gì.
- C2: kết hợp muộn TF-IDF + từng biến thể (trung bình hình học xác suất, trọng số chọn trên xác suất ngoài fold),
  chọn biến thể theo OOF.
- C3: chọn nhóm nguồn theo cách tham lam (Caruana và cs., 2004): mỗi bước thêm (có lặp lại) nguồn làm Macro-F1 OOF
  tăng nhiều nhất; số lần được chọn là trọng số.
- C1 (đầu + đuôi) do run_e13_bert_variants.py headtail sinh ra; ở đây chỉ đưa vào làm nguồn như các biến thể khác.
Mọi lựa chọn bằng 3-fold CV trên train (random_state=0); test chỉ để chấm. So với biến thể đơn tốt nhất
theo CV, với mBERT và với TF-IDF bằng bootstrap ghép cặp 1.000 lần.

Chạy:  .venv-exp/bin/python src/experiments/run_e13_improve.py   (CPU, chạy tiếp được: xác suất đã tính được lưu lại)
"""
import json
import time
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict

import t2v

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "sources/data/vntc/processed/corpus.tsv.gz"
CACHE = ROOT / "src/system/models/bert_variants"
BAMI_VEC = ROOT / "src/system/models/bamibert/vectors_512.npy"
E13 = ROOT / "src/experiments/results/e13_bert_variants.json"
E11 = ROOT / "src/experiments/results/e11_fusion.json"
OUT = ROOT / "src/experiments/results/e13_improve.json"
CV = StratifiedKFold(3, shuffle=True, random_state=0)
JOBS = 3  # giới hạn RAM như E11
WEIGHTS = [round(w, 2) for w in np.arange(0, 1.0001, 0.05)]
GREEDY_STEPS = 15


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def load_out():
    return json.loads(OUT.read_text()) if OUT.exists() else {}


def save(key, value):
    data = load_out()
    data[key] = value
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2, default=float))


def metrics(y, pred):
    return {"acc": accuracy_score(y, pred), "precision": precision_score(y, pred, average="macro"),
            "recall": recall_score(y, pred, average="macro"), "macro_f1": f1_score(y, pred, average="macro")}


def bootstrap(y, pa, pb, n=1000, seed=0):
    rng = np.random.default_rng(seed)
    d = []
    for _ in range(n):
        i = rng.integers(0, len(y), len(y))
        d.append(f1_score(y[i], pa[i], average="macro") - f1_score(y[i], pb[i], average="macro"))
    d = np.array(d)
    return {"diff": f1_score(y, pa, average="macro") - f1_score(y, pb, average="macro"),
            "ci95": [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))], "p_le_0": float((d <= 0).mean())}


def probs(name, Xtr, ytr, Xte, C):
    """Xác suất ngoài fold trên train và xác suất trên test; lưu đĩa để chạy lại không phải tính lại."""
    p_oof, p_te = CACHE / f"{name}_proba_oof.npy", CACHE / f"{name}_proba_test.npy"
    if p_oof.exists() and p_te.exists():
        return np.load(p_oof), np.load(p_te)
    t0 = time.time()
    oof = cross_val_predict(LogisticRegression(C=C, max_iter=5000), Xtr, ytr, cv=CV, method="predict_proba", n_jobs=JOBS)
    te = LogisticRegression(C=C, max_iter=5000).fit(Xtr, ytr).predict_proba(Xte)
    np.save(p_oof, oof)
    np.save(p_te, te)
    log(f"xác suất {name} (C={C}) {time.time() - t0:.0f}s")
    return oof, te


def logp(p):
    return np.log(np.clip(p, 1e-12, 1))


def main():
    t_all = time.time()
    train, test = t2v.load_corpus(CORPUS)
    ytr = np.array([r["label"] for r in train])
    yte = np.array([r["label"] for r in test])
    classes = np.unique(ytr)
    n_tr = len(train)
    evals = json.loads(E13.read_text())["evaluate"]

    # ---- nguồn 1: TF-IDF đúng như E1/E11, C lấy từ CV của E11
    c_tf = json.loads(E11.read_text())["late"]["c_tfidf"]
    tr_docs = [r["word"].split() for r in train]
    te_docs = [r["word"].split() for r in test]
    vocab = t2v.Vocab(tr_docs)
    keep = lambda docs: [[t for t in d if t in vocab.idf] for d in docs]
    tf = TfidfVectorizer(analyzer=lambda x: x, vocabulary=sorted(vocab.idf))
    Xtr, Xte = tf.fit_transform(keep(tr_docs)), tf.transform(keep(te_docs))
    sources = {"TFIDF": probs("TFIDF", Xtr, ytr, Xte, c_tf)}
    labels = {"TFIDF": f"TF-IDF (C={c_tf})"}

    # ---- nguồn 2: mọi biến thể đã chấm (kể cả đầu+đuôi), C chọn bằng CV ở bước evaluate
    for code, ev in evals.items():
        path = BAMI_VEC if code == "M7" else CACHE / f"{code}_vectors.npy"
        V = np.load(path)
        Ztr, Zte = t2v.l2(V[:n_tr]), t2v.l2(V[n_tr:])
        sources[code] = probs(code, Ztr, ytr, Zte, ev["best_c"])
        labels[code] = ev["label"]
    oof_f1 = {k: f1_score(ytr, classes[v[0].argmax(1)], average="macro") for k, v in sources.items()}
    log("Macro-F1 OOF từng nguồn:", {k: round(v, 4) for k, v in oof_f1.items()})

    variants = [k for k in sources if k != "TFIDF"]
    best_single = max(variants, key=lambda k: oof_f1[k])  # chọn theo OOF, không nhìn test
    pred = {k: classes[v[1].argmax(1)] for k, v in sources.items()}
    singles = {k: {"label": labels[k], "oof_f1": oof_f1[k], "test": metrics(yte, pred[k])} for k in sources}

    # ---- C2: TF-IDF + từng biến thể
    c2 = {}
    for k in variants:
        table = {w: f1_score(ytr, classes[(w * logp(sources["TFIDF"][0]) + (1 - w) * logp(sources[k][0])).argmax(1)],
                             average="macro") for w in WEIGHTS}
        w = max(table, key=table.get)
        p = classes[(w * logp(sources["TFIDF"][1]) + (1 - w) * logp(sources[k][1])).argmax(1)]
        c2[k] = {"label": labels[k], "w_tfidf": w, "oof_f1": table[w], "test": metrics(yte, p)}
        np.save(CACHE / f"c2_{k}_pred_test.npy", p)
        log(f"C2 TF-IDF + {k}: w={w} OOF {table[w]:.4f} test {c2[k]['test']['macro_f1']:.4f}")
    c2_pick = max(c2, key=lambda k: c2[k]["oof_f1"])

    # ---- C3: chọn nhóm nguồn tham lam trên OOF, có lặp lại
    L_oof = {k: logp(v[0]) for k, v in sources.items()}
    counts, acc, path = {}, None, []
    for step in range(GREEDY_STEPS):
        cand = {}
        for k in sources:
            s = L_oof[k] if acc is None else acc + L_oof[k]
            cand[k] = f1_score(ytr, classes[s.argmax(1)], average="macro")
        k = max(cand, key=cand.get)
        acc = L_oof[k] if acc is None else acc + L_oof[k]
        counts[k] = counts.get(k, 0) + 1
        path.append({"step": step + 1, "add": k, "oof_f1": cand[k]})
    best_step = max(path, key=lambda r: r["oof_f1"])["step"]  # dừng ở bước có OOF cao nhất
    counts = {}
    for r in path[:best_step]:
        counts[r["add"]] = counts.get(r["add"], 0) + 1
    s_te = sum(c * logp(sources[k][1]) for k, c in counts.items())
    p3 = classes[s_te.argmax(1)]
    np.save(CACHE / "c3_pred_test.npy", p3)
    c3 = {"weights": counts, "steps_used": best_step, "path": path, "oof_f1": path[best_step - 1]["oof_f1"],
          "test": metrics(yte, p3)}
    log(f"C3 trọng số {counts}: OOF {c3['oof_f1']:.4f} test {c3['test']['macro_f1']:.4f}")

    # ---- bootstrap: cấu hình chọn theo OOF so với biến thể tốt nhất, mBERT, TF-IDF
    p2 = np.load(CACHE / f"c2_{c2_pick}_pred_test.npy", allow_pickle=True)
    final = "C3" if c3["oof_f1"] >= c2[c2_pick]["oof_f1"] else "C2"
    pf = p3 if final == "C3" else p2
    best_test_variant = max(variants, key=lambda k: singles[k]["test"]["macro_f1"])  # mốc khó nhất, để đối chiếu
    boot = {}
    for name, p in [("C2", p2), ("C3", p3)]:
        boot[name] = {"vs_best_variant_by_cv": bootstrap(yte, p, pred[best_single]),
                      "vs_best_variant_on_test": bootstrap(yte, p, pred[best_test_variant]),
                      "vs_TFIDF": bootstrap(yte, p, pred["TFIDF"])}
        if "M0" in pred:
            boot[name]["vs_mBERT_M0"] = bootstrap(yte, p, pred["M0"])
        log(name, json.dumps(boot[name]))
    save("result", {"singles": singles, "best_single_by_cv": best_single, "best_variant_on_test": best_test_variant,
                    "c2": c2, "c2_pick": c2_pick, "c3": c3, "final_by_cv": final, "bootstrap": boot,
                    "minutes": (time.time() - t_all) / 60})
    log(f"XONG S3 trong {(time.time() - t_all) / 60:.1f} phút; chọn theo OOF: {final}")


if __name__ == "__main__":
    main()
