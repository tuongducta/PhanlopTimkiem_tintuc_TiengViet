"""E15-A — Kiểm định chéo "sạch": mỗi fold học lại toàn bộ đường ống chỉ trên phần huấn luyện của fold (góp ý 1 của thầy).
Kế hoạch: contexte/plans/KE_HOACH_E15_PAPER_CAT_GOP_Y_THAY.md.

CV của bài (Bảng 2, E14) học từ vựng/IDF, giao dịch top-50, δ, tập FI và ba mô hình PV-DBOW MỘT LẦN trên toàn bộ train,
rồi chỉ học lại LR trên từng fold. Bài ở fold kiểm định có tham gia các bước không giám sát đó.
Ở đây, với từng fold (cùng StratifiedKFold(3, shuffle, random_state=0) và cùng thứ tự bài như E14 nên cùng cách chia):
  1. t2v.Vocab trên body_seg của phần huấn luyện fold (min_df=3, max_df=0,3) → IDF, từ dừng.
  2. Giao dịch top-50 tf·idf cho cả hai phần; δ bằng elbow trên phần huấn luyện; khai phá FI (độ dài ≤ 3).
  3. Học IT, FI, JOI (d=128, seed 1), JOI d=384 (seed 1), JOI seed 4 và 7 (cho JOI×3) chỉ trên phần huấn luyện;
     suy luận nhất quán cả hai phần (20 epoch).
  4. LR (max_iter=3000) với C ∈ {0,1; 1; 10; 100}; Macro-F1 trên phần kiểm định.
So với CV cũ (E14 lần 1, cùng fold) để xem thứ hạng ứng viên có đổi không. Tập test không được dùng.

Chạy (nền):  .venv-exp/bin/python src/experiments/run_e15_nested_cv.py
Kết quả: results/e15_nested_cv.json; log: logs/e15_nested_cv.log. Chạy tiếp được theo từng fold.
"""
import time

import numpy as np

import t2v
from e14_common import C_GRID, CV_SEED, D, Logger, load_data, load_json, lr, save_json

NAME = "e15_nested_cv"
K = 50
DELTA_GRID = list(np.round(np.geomspace(0.001, 0.05, 15), 5))  # như train_models.py
MODELS = {  # tên → (mode, d, seed)
    "IT": ("it", D, 1), "FI": ("fi", D, 1), "JOI": ("joi", D, 1),
    "JOI-384": ("joi", 384, 1), "JOI_b": ("joi", D, 4), "JOI_c": ("joi", D, 7),
}
CONFIGS = {
    "IT": ["IT"], "FI": ["FI"], "JOI": ["JOI"], "IND": ["IND"], "IT+FI+JOI (CAT)": ["IT", "FI", "JOI"],
    "JOI-384": ["JOI-384"], "JOI×3 (3 seed)": ["JOI", "JOI_b", "JOI_c"],
}


def run_fold(k, a_idx, v_idx, body, y, log):
    from sklearn.metrics import f1_score

    t0 = time.time()
    docs_a, docs_v = [body[i] for i in a_idx], [body[i] for i in v_idx]
    vocab = t2v.Vocab(docs_a)
    T_a, T_v = t2v.transactions(docs_a, vocab, K), t2v.transactions(docs_v, vocab, K)
    delta, _ = t2v.choose_delta(T_a, DELTA_GRID)
    fis = t2v.mine_fi(T_a, delta)
    F_a, F_v = t2v.match_fi(T_a, fis), t2v.match_fi(T_v, fis)
    info = {"n_fit": len(a_idx), "n_val": len(v_idx), "vocab": len(vocab.idf), "delta": float(delta), "n_fi": len(fis),
            "n_fi_by_len": {str(n): sum(len(f) == n for f in fis) for n in (1, 2, 3)},
            "val_without_multi_fi": float(np.mean([not any(len(f) > 1 for f in F) for F in F_v])), "prep_s": 0.0}
    info["prep_s"] = time.time() - t0
    log(f"fold {k}: từ vựng {info['vocab']}, δ={delta}, {len(fis)} FI {info['n_fi_by_len']} ({info['prep_s']:.0f}s)")

    B = {}
    for name, (mode, d, seed) in MODELS.items():
        t1 = time.time()
        P_a, P_v = t2v.pattern_tokens(T_a, F_a, mode), t2v.pattern_tokens(T_v, F_v, mode)
        model, _ = t2v.train_pvdbow(P_a, d, seed)
        B[name] = (t2v.l2(t2v.infer(model, P_a)), t2v.l2(t2v.infer(model, P_v)))
        log(f"fold {k}: {name} ({mode}, d={d}, seed {seed}) học + suy luận {time.time() - t1:.0f}s")
    B["IND"] = (t2v.l2((B["IT"][0] + B["FI"][0]) / 2), t2v.l2((B["IT"][1] + B["FI"][1]) / 2))

    ya, yv = y[a_idx], y[v_idx]
    scores = {}
    for name, keys in CONFIGS.items():
        Xa, Xv = np.hstack([B[b][0] for b in keys]), np.hstack([B[b][1] for b in keys])
        scores[name] = {str(C): float(f1_score(yv, lr(C).fit(Xa, ya).predict(Xv), average="macro")) for C in C_GRID}
        log(f"fold {k}: {name:18s} " + "  ".join(f"C={C}: {v:.4f}" for C, v in scores[name].items()))
    info["fold_s"] = time.time() - t0
    return {"info": info, "f1": scores}


def main():
    from sklearn.model_selection import StratifiedKFold

    log = Logger(NAME)
    data = load_data(log)
    # Đọc body_seg gốc để từ vựng học theo fold.
    from config import connect_mariadb

    con = connect_mariadb()
    c = con.cursor()
    c.execute("SELECT id, body_seg FROM article WHERE split = 'train'")
    seg = {i: (s or "").split() for i, s in c.fetchall()}
    con.close()
    body = [seg[i] for i in data["tr_ids"]]
    y = data["ytr"]
    done = load_json(NAME).get("folds", {})
    folds = StratifiedKFold(3, shuffle=True, random_state=CV_SEED).split(np.zeros(len(y)), y)
    for k, (a_idx, v_idx) in enumerate(folds):
        if str(k) in done:
            continue
        done[str(k)] = run_fold(k, a_idx, v_idx, body, y, log)
        save_json(NAME, "folds", done)

    old = load_json("e14_ablation")["runs"]
    summary = {}
    for name in CONFIGS:
        clean = {C: float(np.mean([done[str(k)]["f1"][name][C] for k in range(3)])) for C in map(str, C_GRID)}
        prev = old[f"r1|{name}"]["cv_f1"]
        summary[name] = {"clean": clean, "clean_best_C": max(clean, key=clean.get), "old": prev,
                         "old_best_C": max(prev, key=prev.get)}
        log(f"TỔNG {name:18s} sạch C=1 {clean['1.0']:.4f}, tốt nhất {max(clean.values()):.4f} (C={summary[name]['clean_best_C']}) | "
            f"cũ C=1 {prev['1.0']:.4f}, tốt nhất {max(prev.values()):.4f}")
    rank = lambda key, C: sorted(CONFIGS, key=lambda n: -summary[n][key][C])
    summary["_rank"] = {"clean_C1": rank("clean", "1.0"), "old_C1": rank("old", "1.0")}
    save_json(NAME, "summary", summary)
    log("thứ hạng sạch C=1:", summary["_rank"]["clean_C1"])
    log("thứ hạng cũ   C=1:", summary["_rank"]["old_C1"])
    log("XONG E15-A")


if __name__ == "__main__":
    main()
