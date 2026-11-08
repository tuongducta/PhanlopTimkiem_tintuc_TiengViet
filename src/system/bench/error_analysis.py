"""Bước 09 — Phân tích lỗi phân loại trên 50.373 bài test (chỉ đọc MariaDB, không ghi log).

  0. Accuracy, Precision, Recall, F1 (macro, weighted) cho cả 7 mô hình đã lưu trong CSDL.
Phân tích chi tiết: Trans2Vec-CAT (LR) so với TF-IDF (LR) và Trans2Vec gốc (SVM):
  1. P/R/F1 từng chuyên mục;
  2. các cặp (thật → đoán) nhầm nhiều nhất;
  3. lỗi chung / lỗi riêng giữa CAT và TF-IDF;
  4. độ tin cậy của lỗi (xác suất lớn nhất, nhãn thật có nằm ở hạng 2 không);
  5. tỉ lệ lỗi theo độ dài bài;
  6. bài trùng nội dung (body_md5) mang nhãn khác nhau — nhiễu nhãn của VNTC;
  7. ví dụ lỗi tự tin cao ở cặp nhầm nhiều nhất.

Chạy: .venv-exp/bin/python src/system/bench/error_analysis.py
Kết quả: bench/results/error_analysis.json
"""
import json
from collections import Counter, defaultdict

import numpy as np
from sklearn.metrics import precision_recall_fscore_support

from common import RESULTS, connect_mariadb

# bảng tổng hợp: cả 7 mô hình; phân tích chi tiết: 3 mô hình đầu
RUNS = {"cat": "trans2vec-cat", "tfidf": "tfidf", "orig": "trans2vec-orig"}
ALL_RUNS = {"orig": "trans2vec-orig", "it": "trans-it", "fi": "trans-fi", "ind": "trans2vec-ind",
            "joi": "trans2vec-joi", "cat": "trans2vec-cat", "tfidf": "tfidf"}
EMPTY_MD5 = "D41D8CD98F00B204E9800998ECF8427E"  # md5 của chuỗi rỗng: bài VNTC chỉ có một dòng (nội dung nằm ở title)
LEN_BINS = [0, 150, 300, 600, 1200, 10**9]


def run_ids(c):
    """Lần chạy bộ phân loại mới nhất cho mỗi biểu diễn (con của model_run biểu diễn)."""
    out = {}
    for key, kind in ALL_RUNS.items():
        c.execute("SELECT l.id FROM model_run l JOIN model_run p ON p.id = l.parent_id"
                  " WHERE p.kind = %s AND l.kind IN ('lr','svm') ORDER BY l.id DESC LIMIT 1", (kind,))
        row = c.fetchone()
        if row:
            out[key] = row[0]
    return out


def main():
    con = connect_mariadb()
    c = con.cursor()
    rid = run_ids(c)
    c.execute("SELECT a.id, cat.code, a.n_word, HEX(a.body_md5) FROM article a"
              " JOIN category cat ON cat.id = a.category_id WHERE a.split = 'test' ORDER BY a.id")
    test = c.fetchall()
    ids = [r[0] for r in test]
    y = np.array([r[1] for r in test])
    nword = np.array([r[2] for r in test])
    codes = sorted(set(y))

    pred, proba = {}, {}
    for key, run in rid.items():
        c.execute("SELECT p.article_id, cat.code, p.proba FROM prediction p"
                  " JOIN category cat ON cat.id = p.pred_category_id WHERE p.run_id = %s", (run,))
        m = {a: (code, json.loads(pj)) for a, code, pj in c.fetchall()}
        pred[key] = np.array([m[a][0] for a in ids])
        proba[key] = [m[a][1] for a in ids]

    res = {"run_ids": rid, "n_test": len(ids)}

    # 0. Bảng tổng hợp: accuracy, precision, recall, F1 (macro và weighted) cho mọi mô hình
    summary = {}
    for key in rid:
        row = {"acc": round(float((pred[key] == y).mean()), 4)}
        for avg in ("macro", "weighted"):
            p, r, f, _ = precision_recall_fscore_support(y, pred[key], average=avg, zero_division=0)
            row.update({f"p_{avg}": round(p, 4), f"r_{avg}": round(r, 4), f"f1_{avg}": round(f, 4)})
        summary[key] = row
    res["summary"] = summary

    # 1. P/R/F1 từng chuyên mục
    per_class = {}
    for key in RUNS:
        p, r, f, s = precision_recall_fscore_support(y, pred[key], labels=codes, zero_division=0)
        per_class[key] = {cd: {"p": round(p[i], 4), "r": round(r[i], 4), "f1": round(f[i], 4), "n": int(s[i])}
                          for i, cd in enumerate(codes)}
        per_class[key]["_macro_f1"] = round(float(f.mean()), 4)
        per_class[key]["_acc"] = round(float((pred[key] == y).mean()), 4)
    res["per_class"] = per_class

    # 2. Cặp nhầm nhiều nhất
    pairs = {}
    for key in RUNS:
        err = pred[key] != y
        cnt = Counter(zip(y[err], pred[key][err]))
        tot = int(err.sum())
        pairs[key] = {"n_err": tot, "top": [
            {"true": t, "pred": q, "n": n, "share": round(n / tot, 4),
             "rate_of_true": round(n / int((y == t).sum()), 4)} for (t, q), n in cnt.most_common(10)]}
        # nhầm hai chiều: gộp (a,b) và (b,a)
        sym = Counter()
        for (t, q), n in cnt.items():
            sym[tuple(sorted((t, q)))] += n
        pairs[key]["top_sym"] = [{"pair": "↔".join(k), "n": n, "share": round(n / tot, 4)}
                                 for k, n in sym.most_common(5)]
    res["pairs"] = pairs

    # 3. Lỗi chung / riêng
    e_cat, e_tf, e_or = pred["cat"] != y, pred["tfidf"] != y, pred["orig"] != y
    res["overlap"] = {
        "cat_err": int(e_cat.sum()), "tfidf_err": int(e_tf.sum()),
        "both_err": int((e_cat & e_tf).sum()),
        "only_cat_err": int((e_cat & ~e_tf).sum()), "only_tfidf_err": int((~e_cat & e_tf).sum()),
        "both_err_same_pred": int((e_cat & e_tf & (pred["cat"] == pred["tfidf"])).sum()),
        "all3_err": int((e_cat & e_tf & e_or).sum()),
        "oracle_acc_cat_or_tfidf": round(float((~(e_cat & e_tf)).mean()), 4),
    }

    # 4. Độ tin cậy
    conf = {}
    for key in RUNS:
        pmax = np.array([max(d.values()) for d in proba[key]])
        rank_true = np.array([sorted(d, key=d.get, reverse=True).index(t) + 1 for d, t in zip(proba[key], y)])
        err = pred[key] != y
        conf[key] = {
            "mean_pmax_correct": round(float(pmax[~err].mean()), 4),
            "mean_pmax_error": round(float(pmax[err].mean()), 4),
            "err_true_rank2": round(float((rank_true[err] == 2).mean()), 4),
            "err_true_top3": round(float((rank_true[err] <= 3).mean()), 4),
            "err_pmax_ge_0.9": int((err & (pmax >= 0.9)).sum()),
            # lỗi theo dải tin cậy: nếu từ chối bài có pmax < ngưỡng thì accuracy phần còn lại là bao nhiêu
            "selective": [{"thr": t, "coverage": round(float((pmax >= t).mean()), 4),
                           "acc": round(float((~err[pmax >= t]).mean()), 4)} for t in (0.5, 0.7, 0.9)],
        }
        proba[key + "_pmax"] = pmax
    res["confidence"] = conf

    # 5. Theo độ dài bài (số từ)
    by_len = []
    for lo, hi in zip(LEN_BINS, LEN_BINS[1:]):
        m = (nword >= lo) & (nword < hi)
        by_len.append({"range": f"{lo}-{hi if hi < 10**9 else '∞'}", "n": int(m.sum()),
                       **{f"err_{k}": round(float((pred[k][m] != y[m]).mean()), 4) for k in RUNS}})
    res["by_length"] = by_len

    # 6. Trùng nội dung: test trùng train/test khác nhãn
    c.execute("SELECT HEX(a.body_md5), cat.code, a.split FROM article a JOIN category cat ON cat.id = a.category_id")
    labels_of = defaultdict(set)
    for h, code, _ in c.fetchall():
        labels_of[h].add(code)
    empty = np.array([r[3] == EMPTY_MD5 for r in test])
    conflict = np.array([len(labels_of[r[3]]) > 1 for r in test]) & ~empty
    res["empty_body"] = {"n_test": int(empty.sum()),
                         **{f"err_{k}": round(float((pred[k][empty] != y[empty]).mean()), 4) for k in RUNS},
                         **{f"err_{k}_rest": round(float((pred[k][~empty] != y[~empty]).mean()), 4) for k in RUNS}}
    dup = Counter(r[3] for r in test if r[3] != EMPTY_MD5)
    res["duplicates"] = {
        "test_with_conflicting_label": int(conflict.sum()),
        "cat_err_among_conflict": int((e_cat & conflict).sum()),
        "share_of_cat_err": round(float((e_cat & conflict).sum() / e_cat.sum()), 4),
        # nhãn đoán trùng nhãn của một bản sao khác → "lỗi" do nhiễu nhãn, không phải do mô hình
        "cat_err_pred_is_dup_label": int(sum(e_cat[i] and pred["cat"][i] in labels_of[test[i][3]]
                                             for i in np.where(conflict)[0])),
        "cat_acc_excl_conflict": round(float((~e_cat[~conflict]).mean()), 4),
        "tfidf_acc_excl_conflict": round(float((~e_tf[~conflict]).mean()), 4),
        "label_pairs_in_conflict": Counter("↔".join(sorted(labels_of[test[i][3]]))
                                           for i in np.where(conflict)[0]).most_common(5),
        "test_bodies_repeated": int(sum(n for n in dup.values() if n > 1)),
    }

    # 7. Ví dụ: lỗi CAT tự tin cao, cả TF-IDF cũng sai giống vậy, ở 2 cặp nhầm nhiều nhất
    examples = []
    pmax = proba["cat_pmax"]
    for pr in pairs["cat"]["top"][:3]:
        m = np.where((y == pr["true"]) & (pred["cat"] == pr["pred"]))[0]
        m = m[np.argsort(-pmax[m])][:3]
        for i in m:
            c.execute("SELECT title, LEFT(body, 400) FROM article WHERE id = %s", (ids[i],))
            title, body = c.fetchone()
            examples.append({"id": ids[i], "true": y[i], "pred_cat": pred["cat"][i], "pred_tfidf": pred["tfidf"][i],
                             "pmax_cat": round(float(pmax[i]), 3), "n_word": int(nword[i]),
                             "conflict_dup": bool(conflict[i]), "title": title, "head": " ".join(body.split())[:300]})
    res["examples"] = examples
    con.close()

    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "error_analysis.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str))
    print(json.dumps({k: v for k, v in res.items() if k != "examples"}, ensure_ascii=False, indent=1, default=str))
    for e in examples:
        print(e)


if __name__ == "__main__":
    main()
