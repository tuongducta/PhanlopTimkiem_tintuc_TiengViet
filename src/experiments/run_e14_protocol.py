"""E14-B — Tính tổng quát và điều kiện áp dụng của giao thức suy luận nhất quán (góp ý G1).

Hai giao thức, cùng một mô hình PV-DBOW:
  không nhất quán  train = vector học trong lúc huấn luyện (model.dv), test = vector suy luận (infer_vector)
  nhất quán        train và test đều suy luận bằng infer_vector (cách của bài, Mục 2.4)
Thêm mốc transductive (học trên train + test, không nhãn; dùng model.dv cho cả hai) cho JOI d = 128 seed 1.

B1  Lưới trên VNTC-10: biến thể IT, FI, JOI và PV-DBOW thường trên toàn văn (PVW, không có FI) × d ∈ {64, 128, 256}
    (64 và 256 chỉ cho JOI và PVW) × seed 1, 2, 3; bộ phân loại LR C = 1, LinearSVC C = 1 (vector chuẩn hóa L2),
    và LinearSVC trên vector thô (như mã gốc của Trans2Vec, d = 128). Với JOI và PVW d = 128 còn chọn C bằng CV
    để kiểm tra nhận định "giao thức không nhất quán làm CV chọn C quá lớn".
B2  Cơ chế: với mỗi mô hình đo trên train (cùng một bài): cosine giữa model.dv và vector suy luận, tỉ số chuẩn,
    và độ chính xác của bộ phân loại phân biệt hai loại vector (0,5 = không phân biệt được). Đối chứng: phân biệt
    vector suy luận của train với của test. Thêm độ nhạy theo số epoch suy luận (5, 20, 50) cho JOI và PVW d = 128 seed 1.
B3  Văn bản ngắn: UIT-ViON (tiêu đề tin, 13 chuyên mục). Lấy mẫu phân tầng 50.000 tiêu đề train (seed 0), giữ nguyên
    26.000 tiêu đề test. PVW d = 128, seed 1, 2, 3. Tiêu đề quá ngắn để khai phá FI nên không chạy biến thể có FI.

Chạy (nền):  .venv-exp/bin/python src/experiments/run_e14_protocol.py
Kết quả: results/e14_protocol.json; log: logs/e14_protocol.log. Chạy tiếp được (bỏ qua phần đã có).
"""
import csv
import time

import numpy as np

import t2v
from e14_common import CACHE, ROOT, Logger, cv_scores, get_model, load_data, load_json, lr, metrics, save_json

NAME = "e14_protocol"
GRID = [(m, 128, s) for m in ("it", "fi", "joi", "pvw") for s in (1, 2, 3)] + \
       [(m, d, s) for m in ("joi", "pvw") for d in (64, 256) for s in (1, 2, 3)]
UITVION = ROOT / "sources/repos/UIT-ViON-Dataset/data"


def svm(C=1.0):
    from sklearn.svm import LinearSVC

    return LinearSVC(C=C, max_iter=10000)


def evaluate(Xtr_bad, Xtr_good, Xte, ytr, yte, raw=None, with_cv=False):
    """So hai giao thức với cùng bộ phân loại. raw = (dv_tr, inf_tr, inf_te) chưa chuẩn hóa cho LinearSVC thô."""
    out = {}
    clfs = [("lr", lr, (Xtr_bad, Xtr_good, Xte)), ("svm", svm, (Xtr_bad, Xtr_good, Xte))]
    if raw is not None:
        clfs.append(("svm_raw", svm, raw))
    for name, make, (A, B, T) in clfs:
        pa, pb = make(1.0).fit(A, ytr).predict(T), make(1.0).fit(B, ytr).predict(T)
        out[name] = {"inconsistent": metrics(yte, pa), "consistent": metrics(yte, pb)}
        out[name]["gap_f1"] = out[name]["consistent"]["macro_f1"] - out[name]["inconsistent"]["macro_f1"]
    if with_cv:
        for proto, A in [("inconsistent", Xtr_bad), ("consistent", Xtr_good)]:
            cv = cv_scores(lr, A, ytr)
            c = float(max(cv, key=cv.get))
            out[f"lr_cv_{proto}"] = {"cv_f1": cv, "c_cv": c,
                                     "test_f1_at_c_cv": metrics(yte, lr(c).fit(A, ytr).predict(Xte))["macro_f1"],
                                     "test_f1_by_c": {str(C): metrics(yte, lr(C).fit(A, ytr).predict(Xte))["macro_f1"]
                                                      for C in (0.1, 1.0, 10.0, 100.0)}}
    return out


def mechanism(dv_tr, inf_tr, inf_te, n=10000, seed=0):
    """Độ lệch giữa vector học (dv) và vector suy luận của CÙNG bài train."""
    from sklearn.model_selection import cross_val_score

    ok = (np.linalg.norm(dv_tr, axis=1) > 0) & (np.linalg.norm(inf_tr, axis=1) > 0)
    a, b = t2v.l2(dv_tr[ok]), t2v.l2(inf_tr[ok])
    cos = (a * b).sum(1)
    ratio = np.linalg.norm(dv_tr[ok], axis=1) / np.linalg.norm(inf_tr[ok], axis=1)
    rng = np.random.default_rng(seed)

    def separability(X1, X2):
        i, j = rng.choice(len(X1), min(n, len(X1)), replace=False), rng.choice(len(X2), min(n, len(X2)), replace=False)
        X = np.vstack([X1[i], X2[j]])
        y = np.r_[np.zeros(len(i)), np.ones(len(j))]
        return float(cross_val_score(lr(1.0), X, y, cv=2, scoring="accuracy").mean())

    te_ok = np.linalg.norm(inf_te, axis=1) > 0
    return {"cos_mean": float(cos.mean()), "cos_median": float(np.median(cos)), "norm_ratio_mean": float(ratio.mean()),
            "sep_dv_vs_inf_train": separability(a, b),
            "sep_inf_train_vs_inf_test": separability(b, t2v.l2(inf_te[te_ok]))}


def b1_b2(log, res):
    data = load_data(log, with_text=True)
    ytr, yte = data["ytr"], data["yte"]
    grid = res.setdefault("grid", {})
    for mode, d, seed in GRID:
        key = f"{mode}|d{d}|s{seed}"
        if key in grid:
            continue
        t0 = time.time()
        m = get_model(data, mode, d, seed, log)
        dv, itr, ite = m["dv_tr"], m["inf_tr"], m["inf_te"]
        raw = (dv, itr, ite) if d == 128 else None
        r = evaluate(t2v.l2(dv), t2v.l2(itr), t2v.l2(ite), ytr, yte, raw=raw,
                     with_cv=(d == 128 and mode in ("joi", "pvw")))
        r["mechanism"] = mechanism(dv, itr, ite)
        r["train_s"], r["infer_s"] = float(m["train_s"]), float(m["infer_s"])
        grid[key] = r
        save_json(NAME, "grid", grid)
        log(f"B1 {key:14s} LR: {r['lr']['inconsistent']['macro_f1']:.4f} → {r['lr']['consistent']['macro_f1']:.4f} "
            f"(+{r['lr']['gap_f1']:.4f}) | SVM: +{r['svm']['gap_f1']:.4f}"
            + (f" | SVM thô: +{r['svm_raw']['gap_f1']:.4f}" if raw else "")
            + f" | cos(dv,inf)={r['mechanism']['cos_mean']:.3f} tách dv/inf={r['mechanism']['sep_dv_vs_inf_train']:.3f}"
              f" tách train/test={r['mechanism']['sep_inf_train_vs_inf_test']:.3f} ({time.time() - t0:.0f}s)")

    # ---- B2: số epoch suy luận
    ep = res.setdefault("infer_epochs", {})
    for mode in ("joi", "pvw"):
        for e in (5, 20, 50):
            key = f"{mode}|d128|s1|e{e}"
            if key in ep:
                continue
            m = get_model(data, mode, 128, 1, log, infer_epochs=e)
            r = evaluate(t2v.l2(m["dv_tr"]), t2v.l2(m["inf_tr"]), t2v.l2(m["inf_te"]), ytr, yte)
            r["mechanism"] = mechanism(m["dv_tr"], m["inf_tr"], m["inf_te"])
            r["infer_s"] = float(m["infer_s"])
            ep[key] = r
            save_json(NAME, "infer_epochs", ep)
            log(f"B2 {key}: LR {r['lr']['inconsistent']['macro_f1']:.4f} → {r['lr']['consistent']['macro_f1']:.4f}, "
                f"cos(dv,inf)={r['mechanism']['cos_mean']:.3f}, suy luận {r['infer_s']:.0f}s")

    # ---- mốc transductive: JOI d = 128 seed 1, học trên train + test (không nhãn), model.dv cho cả hai
    if "transductive_joi" not in res:
        npz = CACHE / "joi_d128_s1_transductive.npz"
        if npz.exists():
            V = np.load(npz)["V"]
        else:
            P_tr, P_te = t2v.pattern_tokens(data["T_tr"], data["F_tr"], "joi"), \
                t2v.pattern_tokens(data["T_te"], data["F_te"], "joi")
            t0 = time.time()
            _, V = t2v.train_pvdbow(P_tr + P_te, 128, 1)
            np.savez(npz, V=V)
            log(f"transductive JOI: huấn luyện {time.time() - t0:.0f}s")
        n = len(ytr)
        Ztr, Zte = t2v.l2(V[:n]), t2v.l2(V[n:])
        res["transductive_joi"] = {"lr": metrics(yte, lr(1.0).fit(Ztr, ytr).predict(Zte)),
                                   "svm": metrics(yte, svm(1.0).fit(Ztr, ytr).predict(Zte)),
                                   "svm_raw": metrics(yte, svm(1.0).fit(V[:n], ytr).predict(V[n:]))}
        save_json(NAME, "transductive_joi", res["transductive_joi"])
        log("transductive JOI:", {k: round(v["macro_f1"], 4) for k, v in res["transductive_joi"].items()})


def b3(log, res):
    """Văn bản ngắn: tiêu đề UIT-ViON (đã chữ thường, đã tách từ bằng dấu _)."""
    from sklearn.model_selection import train_test_split

    def read(split):
        with open(UITVION / f"UIT-ViON_{split}.csv", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        return [r["title"].split() for r in rows], np.array([r["label"] for r in rows])

    out = res.setdefault("uitvion", {})
    Xtr_all, ytr_all = read("train")
    Xte, yte = read("test")
    idx, _ = train_test_split(np.arange(len(ytr_all)), train_size=50000, stratify=ytr_all, random_state=0)
    idx = np.sort(idx)
    P_tr, ytr = [Xtr_all[i] for i in idx], ytr_all[idx]
    out["data"] = {"train_sampled": len(P_tr), "train_full": len(ytr_all), "test": len(Xte), "classes": len(set(ytr)),
                   "mean_tokens_train": float(np.mean([len(t) for t in P_tr])),
                   "median_tokens_train": float(np.median([len(t) for t in P_tr]))}
    log("B3 UIT-ViON:", out["data"])
    for seed in (1, 2, 3):
        key = f"pvw|d128|s{seed}"
        if key in out:
            continue
        npz = CACHE / f"uitvion_pvw_d128_s{seed}.npz"
        t0 = time.time()
        if npz.exists():
            z = np.load(npz)
            dv, itr, ite = z["dv"], z["itr"], z["ite"]
        else:
            model, dv = t2v.train_pvdbow(P_tr, 128, seed)
            itr, ite = t2v.infer(model, P_tr), t2v.infer(model, Xte)
            np.savez(npz, dv=dv, itr=itr, ite=ite)
        r = evaluate(t2v.l2(dv), t2v.l2(itr), t2v.l2(ite), ytr, yte, raw=(dv, itr, ite), with_cv=(seed == 1))
        r["mechanism"] = mechanism(dv, itr, ite)
        out[key] = r
        save_json(NAME, "uitvion", out)
        log(f"B3 {key}: LR {r['lr']['inconsistent']['macro_f1']:.4f} → {r['lr']['consistent']['macro_f1']:.4f} "
            f"(+{r['lr']['gap_f1']:.4f}) | SVM +{r['svm']['gap_f1']:.4f} | SVM thô +{r['svm_raw']['gap_f1']:.4f} | "
            f"cos(dv,inf)={r['mechanism']['cos_mean']:.3f} ({time.time() - t0:.0f}s)")


def main():
    log = Logger(NAME)
    res = load_json(NAME)
    b1_b2(log, res)
    b3(log, res)
    log("XONG E14-B")


if __name__ == "__main__":
    main()
