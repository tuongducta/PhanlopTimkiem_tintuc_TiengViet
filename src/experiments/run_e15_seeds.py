"""E15-B — Mở rộng ablation E14-A từ 3 lên 10 lần lặp (góp ý 4 của thầy), thêm Trans2Vec gốc qua 10 seed.
Kế hoạch: contexte/plans/KE_HOACH_E15_PAPER_CAT_GOP_Y_THAY.md.

- 12 cấu hình, cách tạo khối giống hệt E14-A (run_e14_ablation.blocks_for): lần r dùng seed r cho IT, FI, JOI và d=384;
  đối chứng ×3 dùng seed r, r+3, r+6. Lần 1–3 lấy lại từ results/e14_ablation.json (không chạy lại).
- Trans2Vec gốc: như train_variants.py (mã tác giả) — item + mọi FI (tiền tố "fi:"), PV-DBOW d=128, 50 epoch,
  min_count=0, học transductive trên train+test không nhãn, vector model.dv không chuẩn hóa, LinearSVC C=1
  (max_iter=10000). Seed 1 lấy từ CSDL (eval_result run 9) để khớp Bảng 3; seed 2–10 học mới.
- Tổng hợp: trung bình ± độ lệch chuẩn (10 lần); CAT so với từng cấu hình: số lần thắng /10, chênh trung bình,
  t-test ghép cặp và Wilcoxon theo lần lặp (dao động do seed), ở C = 1 và ở C chọn bằng CV.

Chạy (nền):  .venv-exp/bin/python src/experiments/run_e15_seeds.py
Kết quả: results/e15_seeds.json; log: logs/e15_seeds.log. Chạy tiếp được: phần đã có trong JSON thì bỏ qua.
"""
import time

import numpy as np

import t2v
from e14_common import CACHE, D, Logger, cv_scores, load_data, load_json, lr, metrics, save_json
from run_e14_ablation import CONFIGS, blocks_for

NAME = "e15_seeds"
REPS = list(range(1, 11))
CAT = "IT+FI+JOI (CAT)"
ORIG = "Trans2Vec gốc"
ORIG_EPOCHS = 50
FI_PREFIX = "fi:"


def orig_run(data, seed, log):
    from gensim.models.doc2vec import Doc2Vec, TaggedDocument
    from sklearn.svm import LinearSVC

    t0 = time.time()
    T, F = data["T_tr"] + data["T_te"], data["F_tr"] + data["F_te"]
    docs = [TaggedDocument(sorted(t) + [FI_PREFIX + t2v.fi_token(f) for f in sorted(fs, key=lambda f: (len(f), f))], [i])
            for i, (t, fs) in enumerate(zip(T, F))]
    model = Doc2Vec(dm=0, vector_size=D, min_count=0, epochs=ORIG_EPOCHS, workers=8, seed=seed)
    model.build_vocab(docs)
    model.train(docs, total_examples=model.corpus_count, epochs=model.epochs)
    V = np.vstack([model.dv[i] for i in range(len(docs))])
    n = len(data["T_tr"])
    pred = LinearSVC(max_iter=10000).fit(V[:n], data["ytr"]).predict(V[n:])
    log(f"{ORIG} seed {seed}: {time.time() - t0:.0f}s")
    return {"rep": seed, "config": ORIG, "test_c1": metrics(data["yte"], pred), "s": time.time() - t0}


def orig_seed1():
    """Seed 1 = đúng lần chạy trong CSDL (Bảng 3)."""
    from config import connect_mariadb

    con = connect_mariadb()
    c = con.cursor()
    c.execute("SELECT r.id FROM model_run r JOIN model_run p ON p.id = r.parent_id "
              "WHERE r.kind = 'svm' AND p.kind = 'trans2vec-orig' ORDER BY r.id DESC LIMIT 1")
    run = c.fetchone()[0]
    c.execute("SELECT metric, value FROM eval_result WHERE run_id = %s AND task = 'classify'", (run,))
    res = dict(c.fetchall())
    con.close()
    return {"rep": 1, "config": ORIG, "run_id": run, "test_c1": {"acc": res["acc"], "macro_f1": res["macro_f1"]}}


def paired(a, b):
    from scipy.stats import ttest_rel, wilcoxon

    d = np.array(a) - np.array(b)
    w = wilcoxon(a, b).pvalue if np.any(d != 0) else 1.0
    return {"wins": int((d > 0).sum()), "n": len(d), "diff_mean": float(d.mean()), "diff_sd": float(d.std(ddof=1)),
            "diff_min": float(d.min()), "diff_max": float(d.max()),
            "t_p": float(ttest_rel(a, b).pvalue), "wilcoxon_p": float(w)}


def main():
    log = Logger(NAME)
    data = load_data(log)
    ytr, yte = data["ytr"], data["yte"]
    done = load_json(NAME).get("runs", {})
    for k, v in load_json("e14_ablation")["runs"].items():  # lần 1–3 của E14-A
        done.setdefault(k, v)

    for rep in REPS:
        B = None
        for name, keys in CONFIGS.items():
            key = f"r{rep}|{name}"
            if key in done:
                continue
            if B is None:
                B = blocks_for(rep, data, log)
            Xtr, Xte = np.hstack([B[k][0] for k in keys]), np.hstack([B[k][1] for k in keys])
            t0 = time.time()
            p1 = lr(1.0).fit(Xtr, ytr).predict(Xte)
            cv = cv_scores(lr, Xtr, ytr)
            c_best = float(max(cv, key=cv.get))
            p_cv = p1 if c_best == 1.0 else lr(c_best).fit(Xtr, ytr).predict(Xte)
            np.save(CACHE / f"pred_r{rep}_{name.split(' ')[0]}.npy", p1)
            done[key] = {"rep": rep, "config": name, "blocks": keys, "dim": int(Xtr.shape[1]),
                         "test_c1": metrics(yte, p1), "cv_f1": cv, "c_cv": c_best, "test_ccv": metrics(yte, p_cv),
                         "s": time.time() - t0}
            save_json(NAME, "runs", done)
            log(f"r{rep} {name:18s} F1(C=1)={done[key]['test_c1']['macro_f1']:.4f}  C_cv={c_best:g} "
                f"F1(C_cv)={done[key]['test_ccv']['macro_f1']:.4f}  ({time.time() - t0:.0f}s)")
        key = f"r{rep}|{ORIG}"
        if key not in done:
            done[key] = orig_seed1() if rep == 1 else orig_run(data, rep, log)
            save_json(NAME, "runs", done)
            log(f"r{rep} {ORIG:18s} F1={done[key]['test_c1']['macro_f1']:.4f}")

    # ---- tổng hợp 10 lần lặp
    summary, comp = {}, {}
    f1 = lambda name, kind="test_c1": [done[f"r{r}|{name}"][kind]["macro_f1"] for r in REPS]
    for name in list(CONFIGS) + [ORIG]:
        s = {"test_f1_c1": f1(name)}
        s["test_f1_c1_mean"], s["test_f1_c1_sd"] = float(np.mean(s["test_f1_c1"])), float(np.std(s["test_f1_c1"], ddof=1))
        acc = [done[f"r{r}|{name}"]["test_c1"]["acc"] for r in REPS]
        s["acc_mean"], s["acc_sd"] = float(np.mean(acc)), float(np.std(acc, ddof=1))
        if name in CONFIGS:
            s["test_f1_ccv"] = f1(name, "test_ccv")
            s["test_f1_ccv_mean"], s["test_f1_ccv_sd"] = float(np.mean(s["test_f1_ccv"])), float(np.std(s["test_f1_ccv"], ddof=1))
            cv1 = [done[f"r{r}|{name}"]["cv_f1"]["1.0"] for r in REPS]
            cvb = [max(done[f"r{r}|{name}"]["cv_f1"].values()) for r in REPS]
            s["cv_f1_c1_mean"], s["cv_f1_best_mean"] = float(np.mean(cv1)), float(np.mean(cvb))
            s["c_cv"] = [done[f"r{r}|{name}"]["c_cv"] for r in REPS]
            for kk in ("precision", "recall"):
                s[f"{kk}_mean"] = float(np.mean([done[f"r{r}|{name}"]["test_c1"][kk] for r in REPS]))
        summary[name] = s
        log(f"TỔNG {name:18s} C=1 {s['test_f1_c1_mean']:.4f} ± {s['test_f1_c1_sd']:.4f}" +
            (f" | C_cv {s['test_f1_ccv_mean']:.4f} ± {s['test_f1_ccv_sd']:.4f} | C {s['c_cv']}" if name in CONFIGS else ""))
        if name != CAT:
            comp[name] = {"c1": paired(f1(CAT), f1(name))}
            if name in CONFIGS:
                comp[name]["ccv"] = paired(f1(CAT, "test_ccv"), f1(name, "test_ccv"))
            log(f"  CAT − {name}: C=1 {comp[name]['c1']['diff_mean']:+.4f} thắng {comp[name]['c1']['wins']}/10 "
                f"p_t={comp[name]['c1']['t_p']:.2g}" + (f" | C_cv {comp[name]['ccv']['diff_mean']:+.4f} thắng "
                f"{comp[name]['ccv']['wins']}/10 p_t={comp[name]['ccv']['t_p']:.2g}" if "ccv" in comp[name] else ""))
    save_json(NAME, "summary", summary)
    save_json(NAME, "cat_vs", comp)
    log("XONG E15-B")


if __name__ == "__main__":
    main()
