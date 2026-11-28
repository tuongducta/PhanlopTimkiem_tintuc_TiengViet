"""E14-C — Khả năng giải thích: FI đóng góp thế nào vào quyết định của Trans2Vec-CAT (góp ý G3).

Dùng đúng mô hình của bài: vector IT, FI, JOI seed 1 (CSDL), LR của CAT (src/system/models/run16_lr.pkl, C = 1),
mô hình gensim FI (run10_fi.model) và JOI (run4_joi.model).

C1  Phân rã quyết định theo khối. LR tuyến tính nên hiệu điểm giữa hai chuyên mục a, b tách đúng thành
    Σ_khối (w_a − w_b)·z_khối + (b_a − b_b). Với mỗi bài test: a = chuyên mục được chọn, b = chuyên mục đứng thứ hai.
    "FI quyết định" = hiệu điểm > 0 nhưng sẽ âm nếu bỏ phần của khối FI. Thêm: đặt z_FI = 0 rồi dự đoán lại;
    và McNemar CAT so với LR trên IT+JOI (cùng C = 1).
C2  Ví dụ cụ thể. Quy tắc chọn đặt trước, không chọn tay: trong các bài test mà CAT đúng, LR trên IT+JOI sai,
    khối FI quyết định và bài có ít nhất 3 FI nhiều từ, lấy 2 bài có phần đóng góp của khối FI
    (giữa nhãn đúng và nhãn mà IT+JOI chọn) lớn nhất. Với mỗi bài: bỏ lần lượt từng FI khỏi bài, suy luận lại
    vector FI và JOI (trung bình 10 lần suy luận, seed cố định) và đo hiệu điểm giảm bao nhiêu.
C3  FI mà mô hình dùng cho từng chuyên mục: xếp FI nhiều từ theo u_p · w_c^FI, với u_p là vector đầu ra (syn1neg)
    của FI trong mô hình FI, w_c^FI là trọng số khối FI của LR. Kèm độ hỗ trợ và tỉ lệ bài train chứa FI thuộc c.

Chạy:  .venv-exp/bin/python src/experiments/run_e14_explain.py
Kết quả: results/e14_explain.json; log: logs/e14_explain.log.
"""
import pickle
from collections import Counter

import numpy as np

import t2v
from e14_common import (MODELS, Logger, ROOT, load_data, lr, mcnemar, metrics, paper_vectors, save_json)

NAME = "e14_explain"
R = 10  # số lần suy luận lấy trung bình cho mỗi biến thể của bài
BLOCKS = {"IT": slice(0, 128), "FI": slice(128, 256), "JOI": slice(256, 384)}


def avg_infer(model, toks, epochs=20):
    toks = [t for t in toks if t in model.wv.key_to_index]
    if not toks:
        return np.zeros(model.vector_size, dtype=np.float32)
    out = []
    for s in range(R):
        model.random = np.random.RandomState(1000 + s)  # cố định để bản có và không có một FI so được với nhau
        out.append(model.infer_vector(toks, epochs=epochs))
    return np.mean(out, axis=0)


def main():
    from gensim.models.doc2vec import Doc2Vec

    from config import connect_mariadb

    log = Logger(NAME)
    data = load_data(log)
    ytr, yte = data["ytr"], data["yte"]
    V = {v: paper_vectors(v.lower(), log) for v in ("IT", "FI", "JOI")}
    Ztr = np.hstack([V[v][0] for v in BLOCKS])
    Zte = np.hstack([V[v][1] for v in BLOCKS])
    with open(MODELS / "run16_lr.pkl", "rb") as f:
        cat = pickle.load(f)
    classes = cat.classes_
    pred = cat.predict(Zte)
    m_cat = metrics(yte, pred)
    log(f"CAT (run16_lr.pkl): Macro-F1 {m_cat['macro_f1']:.4f} (bài: 0,857)")
    W, b0 = cat.coef_, cat.intercept_

    # ---------------- C1
    S = Zte @ W.T + b0
    order = np.argsort(-S, axis=1)
    a, b = order[:, 0], order[:, 1]
    rows = np.arange(len(yte))
    terms = {k: ((W[a, sl] - W[b, sl]) * Zte[:, sl]).sum(1) for k, sl in BLOCKS.items()}
    margin = S[rows, a] - S[rows, b]
    correct = classes[a] == yte
    share = {k: float(np.mean(np.abs(t) / sum(np.abs(u) for u in terms.values()))) for k, t in terms.items()}
    decisive = {k: (margin - t) < 0 for k, t in terms.items()}
    c1 = {"cat_metrics": m_cat, "mean_abs_share": share}
    for k in BLOCKS:
        Zk = Zte.copy()
        Zk[:, BLOCKS[k]] = 0
        pk = cat.predict(Zk)
        c1[f"zero_{k}"] = {"right_to_wrong": int(((pred == yte) & (pk != yte)).sum()),
                           "wrong_to_right": int(((pred != yte) & (pk == yte)).sum()),
                           "macro_f1": metrics(yte, pk)["macro_f1"]}
        c1[f"decisive_{k}"] = {"n": int(decisive[k].sum()), "share_of_test": float(decisive[k].mean()),
                               "accuracy_among": float(correct[decisive[k]].mean())}
    Xij_tr, Xij_te = np.hstack([V["IT"][0], V["JOI"][0]]), np.hstack([V["IT"][1], V["JOI"][1]])
    p_ij = lr(1.0).fit(Xij_tr, ytr).predict(Xij_te)
    c1["it_joi_metrics"] = metrics(yte, p_ij)
    c1["mcnemar_cat_vs_it_joi"] = mcnemar(yte, pred, p_ij)
    for v in ("IT", "JOI"):
        pv = lr(1.0).fit(V[v][0], ytr).predict(V[v][1])
        c1[f"mcnemar_cat_vs_{v}"] = mcnemar(yte, pred, pv)
    save_json(NAME, "c1", c1)
    log("C1 tỉ trọng |đóng góp| trung bình:", {k: round(v, 3) for k, v in share.items()})
    log("C1 khối quyết định:", {k: c1[f"decisive_{k}"] for k in BLOCKS})
    log("C1 đặt khối = 0:", {k: c1[f"zero_{k}"] for k in BLOCKS})
    log("C1 McNemar CAT vs IT+JOI:", c1["mcnemar_cat_vs_it_joi"], "| IT+JOI F1", round(c1["it_joi_metrics"]["macro_f1"], 4))

    # ---------------- C2
    m_fi = Doc2Vec.load(str(MODELS / "run10_fi.model"))
    m_joi = Doc2Vec.load(str(MODELS / "run4_joi.model"))
    cidx = {c: i for i, c in enumerate(classes)}
    y_i = np.array([cidx[c] for c in yte])
    ij_i = np.array([cidx[c] for c in p_ij])
    fi_term_true_vs_ij = ((W[y_i, BLOCKS["FI"]] - W[ij_i, BLOCKS["FI"]]) * Zte[:, BLOCKS["FI"]]).sum(1)
    n_multi = np.array([sum(len(f) > 1 for f in F) for F in data["F_te"]])
    cand = np.where((pred == yte) & (p_ij != yte) & decisive["FI"] & (n_multi >= 3))[0]
    picks = cand[np.argsort(-fi_term_true_vs_ij[cand])][:2]
    log(f"C2 ứng viên: {len(cand)} bài (CAT đúng, IT+JOI sai, FI quyết định, ≥ 3 FI nhiều từ); chọn {picks.tolist()}")
    con = connect_mariadb()
    c = con.cursor()
    examples = []
    for i in picks:
        aid = data["te_ids"][i]
        c.execute("SELECT title, source_file FROM article WHERE id = %s", (aid,))
        title, src = c.fetchone()
        T, F = data["T_te"][i], data["F_te"][i]
        yt, yo = cidx[yte[i]], ij_i[i]

        def margin_with(fi_list):
            zf = t2v.l2(avg_infer(m_fi, t2v.pattern_tokens([T], [fi_list], "fi")[0])[None])[0]
            zj = t2v.l2(avg_infer(m_joi, t2v.pattern_tokens([T], [fi_list], "joi")[0])[None])[0]
            z = np.concatenate([Zte[i, BLOCKS["IT"]], zf, zj])
            s = W @ z + b0
            p = np.exp(s - s.max())
            return s[yt] - s[yo], p / p.sum(), z

        base, prob, zb = margin_with(F)
        contrib = []
        for f in F:
            mf, _, _ = margin_with([g for g in F if g != f])
            contrib.append({"fi": " ".join(f), "len": len(f), "support": int(data["fis"][f]), "delta_margin": float(base - mf)})
        contrib.sort(key=lambda r: -r["delta_margin"])
        blk = {k: float(((W[yt, sl] - W[yo, sl]) * zb[sl]).sum()) for k, sl in BLOCKS.items()}
        ex = {"article_id": int(aid), "source_file": src, "title": title, "true": yte[i], "cat_pred": pred[i],
              "it_joi_pred": p_ij[i], "cat_prob_true": float(prob[yt]), "cat_prob_it_joi_class": float(prob[yo]),
              "n_fi": len(F), "n_fi_multi": int(n_multi[i]), "margin_true_vs_itjoi_class": float(base),
              "block_terms": blk, "top_positive": contrib[:5], "top_negative": contrib[-3:][::-1],
              "items": sorted(T)}
        examples.append(ex)
        save_json(NAME, "c2_examples", examples)
        log(f"C2 bài {aid} ({src}) '{title}': đúng {yte[i]}, CAT {pred[i]} (p={prob[yt]:.3f}), IT+JOI {p_ij[i]}; "
            f"đóng góp khối {blk}; FI kéo về {yte[i]}: {[(r['fi'], round(r['delta_margin'], 3)) for r in contrib[:5]]}")
    con.close()

    # ---------------- C3
    fi_multi = [f for f in data["fis"] if len(f) > 1]
    tok = {f: t2v.fi_token(f) for f in fi_multi}
    U = np.vstack([m_fi.syn1neg[m_fi.wv.key_to_index[tok[f]]] for f in fi_multi])
    in_class = Counter()
    has = Counter()
    for F, y in zip(data["F_tr"], ytr):
        for f in F:
            if len(f) > 1:
                has[f] += 1
                in_class[(f, y)] += 1
    c3 = {}
    for k, cl in enumerate(classes):
        sc = U @ W[k, BLOCKS["FI"]]
        top = np.argsort(-sc)[:8]
        c3[cl] = [{"fi": " ".join(fi_multi[j]), "score": float(sc[j]), "support": int(data["fis"][fi_multi[j]]),
                   "train_share_in_class": in_class[(fi_multi[j], cl)] / max(has[fi_multi[j]], 1)} for j in top]
        log(f"C3 {cl}: " + "; ".join(f"{r['fi']} ({r['train_share_in_class']:.0%})" for r in c3[cl][:5]))
    save_json(NAME, "c3_top_fi", c3)
    log("XONG E14-C")


if __name__ == "__main__":
    main()
