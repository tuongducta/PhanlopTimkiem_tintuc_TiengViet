"""E11 — Tăng Macro-F1 cho BamiBERT bằng cách chọn bộ phân loại và kết hợp với TF-IDF.

Kế hoạch: contexte/plans/KE_HOACH_E11_BAMIBERT_FUSION.md. Chỉ ĐỌC vector BamiBERT đã trích (E10) và corpus;
không gọi run_experiments.py vì module đó ghi thêm vào fi_curve.csv và log.txt ngay khi nạp.
Mọi lựa chọn (C, trọng số, cách ghép) làm bằng 3-fold CV trên train; test chỉ dùng để chấm.
Mỗi giai đoạn ghi vào e11_fusion.json ngay khi xong, chạy lại sẽ bỏ qua giai đoạn đã có.

Chạy:  .venv-exp/bin/python src/experiments/run_e11_fusion.py
"""
import json
import time
from pathlib import Path

import numpy as np
from scipy import sparse
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_predict
from sklearn.svm import LinearSVC

import t2v

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "sources/data/vntc/processed/corpus.tsv.gz"
VECTORS = ROOT / "src/system/models/bamibert/vectors_512.npy"
DONE = ROOT / "src/system/models/bamibert/done_512.npy"
OUT = ROOT / "src/experiments/results/e11_fusion.json"
LOG = ROOT / "src/experiments/e11_fusion.log"
GRID = [0.01, 0.1, 1, 10, 100]  # cùng lưới với E5
CV = StratifiedKFold(3, shuffle=True, random_state=0)
JOBS = 3  # giới hạn số tiến trình song song: lần fine-tune trước bị dừng vì máy thiếu RAM
WEIGHTS = [round(w, 2) for w in np.arange(0, 1.0001, 0.05)]


def log(*items):
    msg = time.strftime("%H:%M:%S ") + " ".join(str(x) for x in items)
    print(msg, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(msg + "\n")


def load_out():
    return json.loads(OUT.read_text()) if OUT.exists() else {}


def save(key, value):
    data = load_out()
    data[key] = value
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2, default=float))


def scores(y, pred):
    return {"acc": accuracy_score(y, pred), "macro_f1": f1_score(y, pred, average="macro")}


def lr(C):
    return LogisticRegression(C=C, max_iter=5000)


def grid(est, X, y, params):
    t0 = time.time()
    gs = GridSearchCV(est, params, scoring="f1_macro", cv=CV, n_jobs=JOBS).fit(X, y)
    cv = {json.dumps(p, sort_keys=True): float(s) for p, s in zip(gs.cv_results_["params"], gs.cv_results_["mean_test_score"])}
    return gs, {"best": gs.best_params_, "cv_f1": float(gs.best_score_), "all_cv": cv, "s": time.time() - t0}


def fuse(p_a, p_b, w, kind):
    # p_a, p_b có cùng thứ tự lớp (classes_ đã sắp); trung bình hình học làm việc trên log để tránh tràn số
    if kind == "arith":
        return w * p_a + (1 - w) * p_b
    return w * np.log(np.clip(p_a, 1e-12, 1)) + (1 - w) * np.log(np.clip(p_b, 1e-12, 1))


def bootstrap(y, pa, pb, n=1000, seed=0):
    """Khoảng tin cậy 95% của Macro-F1(pa) − Macro-F1(pb), lấy mẫu lại cùng chỉ số bài (ghép cặp)."""
    rng = np.random.default_rng(seed)
    diffs = []
    for _ in range(n):
        idx = rng.integers(0, len(y), len(y))
        diffs.append(f1_score(y[idx], pa[idx], average="macro") - f1_score(y[idx], pb[idx], average="macro"))
    diffs = np.array(diffs)
    return {"diff": f1_score(y, pa, average="macro") - f1_score(y, pb, average="macro"),
            "ci95": [float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))],
            "p_le_0": float((diffs <= 0).mean())}


def main():
    t_all = time.time()
    train, test = t2v.load_corpus(CORPUS)
    ytr = np.array([r["label"] for r in train])
    yte = np.array([r["label"] for r in test])
    assert np.load(DONE).all(), "vector BamiBERT chưa trích đủ"
    vec = np.load(VECTORS, mmap_mode="r")
    assert vec.shape[0] == len(train) + len(test)
    Ztr, Zte = t2v.l2(np.asarray(vec[:len(train)])), t2v.l2(np.asarray(vec[len(train):]))

    # TF-IDF toàn văn đúng như E1 (run_experiments.tfidf, full=True): từ vựng train, bỏ từ dừng và token hiếm
    tr_docs = [r["word"].split() for r in train]
    te_docs = [r["word"].split() for r in test]
    vocab = t2v.Vocab(tr_docs)
    keep = lambda docs: [[t for t in d if t in vocab.idf] for d in docs]
    tf = TfidfVectorizer(analyzer=lambda x: x, vocabulary=sorted(vocab.idf))
    Xtr, Xte = tf.fit_transform(keep(tr_docs)), tf.transform(keep(te_docs))
    log(f"dữ liệu: train {len(train)}, test {len(test)}, TF-IDF {Xtr.shape[1]} chiều, BamiBERT {Ztr.shape[1]} chiều")
    out = load_out()

    # ---- 0. tái hiện hai mốc đã công bố
    if "sanity" not in out:
        s = {"tfidf_lr_c1": scores(yte, lr(1).fit(Xtr, ytr).predict(Xte)),
             "bami_lr_c1": scores(yte, lr(1).fit(Ztr, ytr).predict(Zte))}
        save("sanity", s)
        log("tái hiện:", s)
        out = load_out()

    # ---- 1. chọn bộ phân loại cho vector BamiBERT
    if "step1" not in out:
        res = {}
        for name, est in [("lr", LogisticRegression(max_iter=5000)), ("svm", LinearSVC(max_iter=10000))]:
            g = GRID
            gs, info = grid(est, Ztr, ytr, {"C": g})
            if gs.best_params_["C"] == g[-1]:  # C tốt nhất ở biên trên: mở rộng một nấc
                g = GRID + [1000]
                gs, info = grid(est, Ztr, ytr, {"C": g})
            info["grid"] = g
            info["test"] = scores(yte, gs.predict(Zte))
            res[name] = info
            log(f"bước 1 {name}: C={info['best']['C']} CV {info['cv_f1']:.4f} test {info['test']['macro_f1']:.4f}")
        res["chosen"] = max(("lr", "svm"), key=lambda k: res[k]["cv_f1"])
        save("step1", res)
        out = load_out()
    c_bami = out["step1"]["lr"]["best"]["C"]  # kết hợp muộn cần xác suất nên dùng LR

    # ---- 2. kết hợp muộn: xác suất ngoài fold trên train để chọn trọng số
    if "late" not in out:
        t0 = time.time()
        gs, info_tf = grid(LogisticRegression(max_iter=5000), Xtr, ytr, {"C": GRID})
        c_tf = gs.best_params_["C"]
        log(f"TF-IDF LR: C={c_tf} CV {info_tf['cv_f1']:.4f}")
        oof_tf = cross_val_predict(lr(c_tf), Xtr, ytr, cv=CV, method="predict_proba", n_jobs=JOBS)
        oof_bm = cross_val_predict(lr(c_bami), Ztr, ytr, cv=CV, method="predict_proba", n_jobs=JOBS)
        classes = np.unique(ytr)
        table = {}
        for kind in ("arith", "geo"):
            for w in WEIGHTS:
                table[f"{kind}:{w}"] = f1_score(ytr, classes[fuse(oof_tf, oof_bm, w, kind).argmax(1)], average="macro")
        best = max(table, key=table.get)
        kind, w = best.split(":")[0], float(best.split(":")[1])
        m_tf, m_bm = lr(c_tf).fit(Xtr, ytr), lr(c_bami).fit(Ztr, ytr)
        assert (m_tf.classes_ == classes).all() and (m_bm.classes_ == classes).all()
        p_tf, p_bm = m_tf.predict_proba(Xte), m_bm.predict_proba(Zte)
        pred = classes[fuse(p_tf, p_bm, w, kind).argmax(1)]
        res = {"c_tfidf": c_tf, "c_bami": c_bami, "tfidf_cv": info_tf, "oof_f1": table, "chosen": {"kind": kind, "w_tfidf": w,
               "oof_f1": table[best]}, "test": scores(yte, pred),
               "test_tfidf_alone": scores(yte, classes[p_tf.argmax(1)]),
               "test_bami_alone": scores(yte, classes[p_bm.argmax(1)]), "s": time.time() - t0}
        np.save(ROOT / "src/experiments/results/e11_late_pred.npy", pred)
        save("late", res)
        log(f"kết hợp muộn: {kind}, w_TFIDF={w}, OOF {table[best]:.4f}, test {res['test']['macro_f1']:.4f}")
        out = load_out()

    # ---- 3. kết hợp sớm: nối vector, chọn alpha và C bằng CV
    if "early" not in out:
        t0 = time.time()
        best = None
        cv_all = {}
        for alpha in (0.5, 1.0, 2.0):
            Htr = sparse.hstack([Xtr, sparse.csr_matrix(alpha * Ztr)], format="csr")
            gs, info = grid(LogisticRegression(max_iter=5000), Htr, ytr, {"C": [1, 10, 100]})
            for p, s in info["all_cv"].items():
                cv_all[f"alpha={alpha} {p}"] = s
            log(f"kết hợp sớm alpha={alpha}: C={info['best']['C']} CV {info['cv_f1']:.4f}")
            if best is None or info["cv_f1"] > best[1]["cv_f1"]:
                best = (alpha, info)
        alpha, info = best
        Htr = sparse.hstack([Xtr, sparse.csr_matrix(alpha * Ztr)], format="csr")
        Hte = sparse.hstack([Xte, sparse.csr_matrix(alpha * Zte)], format="csr")
        pred = lr(info["best"]["C"]).fit(Htr, ytr).predict(Hte)
        np.save(ROOT / "src/experiments/results/e11_early_pred.npy", pred)
        res = {"alpha": alpha, "C": info["best"]["C"], "cv_f1": info["cv_f1"], "all_cv": cv_all,
               "test": scores(yte, pred), "s": time.time() - t0}
        save("early", res)
        log(f"kết hợp sớm chọn alpha={alpha}, C={res['C']}: test {res['test']['macro_f1']:.4f}")
        out = load_out()

    # ---- 4. bootstrap ghép cặp cho cấu hình có CV cao nhất trong hai cách kết hợp
    if "bootstrap" not in out:
        pick = "late" if out["late"]["chosen"]["oof_f1"] >= out["early"]["cv_f1"] else "early"
        pred = np.load(ROOT / f"src/experiments/results/e11_{pick}_pred.npy", allow_pickle=True)
        p_tf1 = lr(1).fit(Xtr, ytr).predict(Xte)  # mốc TF-IDF đã công bố (E1, Bảng 9.3)
        p_tf = lr(out["late"]["c_tfidf"]).fit(Xtr, ytr).predict(Xte)  # TF-IDF với C chọn bằng CV
        p_bm = lr(1).fit(Ztr, ytr).predict(Zte)
        res = {"picked_by_cv": pick, "vs_tfidf_c1": bootstrap(yte, pred, p_tf1),
               "vs_tfidf_tuned": bootstrap(yte, pred, p_tf), "vs_bami_lr_c1": bootstrap(yte, pred, p_bm)}
        save("bootstrap", res)
        log("bootstrap:", json.dumps(res, ensure_ascii=False))
    log(f"XONG E11 trong {(time.time() - t_all) / 60:.1f} phút")


if __name__ == "__main__":
    main()
