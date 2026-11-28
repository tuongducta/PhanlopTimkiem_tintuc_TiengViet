"""E14-A — Ablation ba góc nhìn của Trans2Vec-CAT và đối chứng "chỉ tăng số chiều" (góp ý G2).

Câu hỏi: lợi ích của CAT đến từ thông tin bổ sung giữa IT, FI, JOI, hay chỉ vì vector dài hơn (384 so với 128 chiều),
hay vì ghép nhiều mô hình, hay vì chỉnh bộ phân loại?

Cấu hình (mọi khối chuẩn hóa L2 riêng, cùng LR max_iter = 3000 như bài):
  A1  IT, FI, JOI, IT+FI, IT+JOI, FI+JOI, IT+FI+JOI (= CAT), IND (bài gốc, để đối chiếu Bảng 3)
  A2  JOI-384, IT-384 (một góc nhìn, d = 384); JOI×3, IT×3 (cùng góc nhìn, 3 seed khác nhau, ghép thành 384 chiều)
  A3  lặp 3 lần (r = 1, 2, 3). Lần r: IT, FI, JOI seed r; đối chứng ×3 dùng seed r, r+3, r+6; d = 384 dùng seed r.
      Lần 1 dùng đúng vector của bài (CSDL), nên số của lần 1 phải khớp Bảng 3.
Mỗi cấu hình: LR C = 1 (như bài) và C chọn bằng 3-fold CV trên train (lưới 0,1; 1; 10; 100). Test chỉ để chấm.
Bootstrap ghép cặp 1.000 lần (lần 1, C = 1): CAT so với từng cấu hình.

Chạy (nền):  .venv-exp/bin/python src/experiments/run_e14_ablation.py
Kết quả: results/e14_ablation.json; log: logs/e14_ablation.log; dự đoán: src/system/models/e14/pred_*.npy.
Chạy tiếp được: cấu hình đã có trong JSON thì bỏ qua; mô hình đã học thì đọc lại từ cache.
"""
import time

import numpy as np

import t2v
from e14_common import (CACHE, D, Logger, bootstrap, cv_scores, get_model, load_data, load_json, lr, metrics,
                        paper_vectors, save_json)

NAME = "e14_ablation"
REPS = [1, 2, 3]
CONFIGS = {  # tên → danh sách khối (khóa trong dict blocks)
    "IT": ["IT"], "FI": ["FI"], "JOI": ["JOI"],
    "IT+FI": ["IT", "FI"], "IT+JOI": ["IT", "JOI"], "FI+JOI": ["FI", "JOI"], "IT+FI+JOI (CAT)": ["IT", "FI", "JOI"],
    "IND": ["IND"],
    "JOI-384": ["JOI384"], "IT-384": ["IT384"],
    "JOI×3 (3 seed)": ["JOI", "JOI_b", "JOI_c"], "IT×3 (3 seed)": ["IT", "IT_b", "IT_c"],
}


def blocks_for(rep, data, log):
    """Các khối vector (đã chuẩn hóa L2) của lần lặp rep."""
    def inferred(mode, d, seed):
        m = get_model(data, mode, d, seed, log)
        return t2v.l2(m["inf_tr"]), t2v.l2(m["inf_te"])

    B = {}
    for view, mode in [("IT", "it"), ("FI", "fi"), ("JOI", "joi")]:
        B[view] = paper_vectors(mode, log) if rep == 1 else inferred(mode, D, rep)
    B["IND"] = (t2v.l2((B["IT"][0] + B["FI"][0]) / 2), t2v.l2((B["IT"][1] + B["FI"][1]) / 2))
    for view, mode in [("IT", "it"), ("JOI", "joi")]:
        B[f"{view}_b"] = inferred(mode, D, rep + 3)
        B[f"{view}_c"] = inferred(mode, D, rep + 6)
        B[f"{view}384"] = inferred(mode, 384, rep)
    return B


def main():
    log = Logger(NAME)
    data = load_data(log)
    ytr, yte = data["ytr"], data["yte"]
    done = load_json(NAME).get("runs", {})
    for rep in REPS:
        B = None
        for name, keys in CONFIGS.items():
            key = f"r{rep}|{name}"
            if key in done:
                continue
            if B is None:
                B = blocks_for(rep, data, log)
            Xtr = np.hstack([B[k][0] for k in keys])
            Xte = np.hstack([B[k][1] for k in keys])
            t0 = time.time()
            m1 = lr(1.0).fit(Xtr, ytr)
            p1 = m1.predict(Xte)
            fit_s = time.time() - t0
            cv = cv_scores(lr, Xtr, ytr)
            c_best = float(max(cv, key=cv.get))
            p_cv = p1 if c_best == 1.0 else lr(c_best).fit(Xtr, ytr).predict(Xte)
            np.save(CACHE / f"pred_r{rep}_{name.split(' ')[0]}.npy", p1)
            done[key] = {"rep": rep, "config": name, "blocks": keys, "dim": int(Xtr.shape[1]),
                         "test_c1": metrics(yte, p1), "cv_f1": cv, "c_cv": c_best, "test_ccv": metrics(yte, p_cv),
                         "fit_s_c1": fit_s, "s": time.time() - t0}
            save_json(NAME, "runs", done)
            log(f"r{rep} {name:18s} dim={Xtr.shape[1]:3d}  F1(C=1)={done[key]['test_c1']['macro_f1']:.4f}  "
                f"CV(C=1)={cv['1.0']:.4f}  C_cv={c_best:g} F1(C_cv)={done[key]['test_ccv']['macro_f1']:.4f}  "
                f"({time.time() - t0:.0f}s)")

    # ---- tổng hợp 3 lần lặp
    summary = {}
    for name in CONFIGS:
        rows = [done[f"r{r}|{name}"] for r in REPS]
        f1 = np.array([r["test_c1"]["macro_f1"] for r in rows])
        f1cv = np.array([r["test_ccv"]["macro_f1"] for r in rows])
        cv1 = np.array([r["cv_f1"]["1.0"] for r in rows])
        summary[name] = {"dim": rows[0]["dim"], "test_f1_c1_mean": f1.mean(), "test_f1_c1_sd": f1.std(ddof=1),
                         "test_f1_ccv_mean": f1cv.mean(), "test_f1_ccv_sd": f1cv.std(ddof=1),
                         "cv_f1_c1_mean": cv1.mean(), "cv_f1_c1_sd": cv1.std(ddof=1),
                         "c_cv": [r["c_cv"] for r in rows], "test_f1_c1_per_rep": f1.tolist()}
        log(f"TỔNG {name:18s} F1 test C=1 {f1.mean():.4f} ± {f1.std(ddof=1):.4f} | C_cv {f1cv.mean():.4f} ± "
            f"{f1cv.std(ddof=1):.4f} | CV {cv1.mean():.4f} | C chọn {summary[name]['c_cv']}")
    save_json(NAME, "summary", summary)

    # ---- CAT hơn cấu hình khác ở bao nhiêu lần lặp (cùng seed, ghép cặp)
    wins = {name: sum(done[f"r{r}|IT+FI+JOI (CAT)"]["test_c1"]["macro_f1"] > done[f"r{r}|{name}"]["test_c1"]["macro_f1"]
                      for r in REPS) for name in CONFIGS if name != "IT+FI+JOI (CAT)"}
    save_json(NAME, "cat_wins_of_3", wins)
    log("CAT hơn (số lần /3):", wins)

    # ---- bootstrap lần 1, C = 1
    boot = load_json(NAME).get("bootstrap_r1", {})
    p_cat = np.load(CACHE / "pred_r1_IT+FI+JOI.npy", allow_pickle=True)
    for name in CONFIGS:
        if name == "IT+FI+JOI (CAT)" or name in boot:
            continue
        p = np.load(CACHE / f"pred_r1_{name.split(' ')[0]}.npy", allow_pickle=True)
        boot[name] = bootstrap(yte, p_cat, p)
        save_json(NAME, "bootstrap_r1", boot)
        log(f"bootstrap CAT − {name}: {boot[name]['diff']:+.4f} CI95 [{boot[name]['ci95'][0]:+.4f}; "
            f"{boot[name]['ci95'][1]:+.4f}] p(≤0)={boot[name]['p_le_0']:.3f}")
    log("XONG E14-A")


if __name__ == "__main__":
    main()
