"""E14 — phần dùng chung cho ba thực nghiệm bổ sung bằng chứng của bài Trans2Vec-CAT.
Kế hoạch: contexte/plans/KE_HOACH_E14_PAPER_CAT_BANG_CHUNG.md.

- Dữ liệu đọc từ MariaDB, CHỈ ĐỌC (không ghi bảng nào): bài, nhãn, transaction, vector của bài (seed 1).
- Tập FI là đúng tập của bài (run fim, src/system/models/run1_fim.pkl), không khai phá lại.
- Seed 1, d = 128 dùng lại mô hình và vector của bài (run 2 IT, 10 FI, 4 JOI) để số khớp Bảng 3.
  Seed khác, số chiều khác: huấn luyện mới, lưu ở src/system/models/e14/ (ngoài git) để chạy lại không phải học lại.
- Mọi bước ghi log có giờ vào src/experiments/logs/<tên>.log, đầu log có thông tin môi trường để kiểm chứng sau.
"""
import hashlib
import json
import os
import pickle
import platform
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src/system"))
sys.path.insert(0, str(ROOT / "src/system/pipeline"))
sys.path.insert(0, str(ROOT / "src/experiments"))
import t2v  # noqa: E402

MODELS = ROOT / "src/system/models"
CACHE = MODELS / "e14"
LOGDIR = ROOT / "src/experiments/logs"
RESULTS = ROOT / "src/experiments/results"
D, EPOCHS, K = 128, 20, 50
PAPER_RUNS = {"it": 2, "fi": 10, "joi": 4}  # run trong model_run của bài (seed 1, d = 128)
PAPER_MODEL_FILES = {"it": "run2_it.model", "fi": "run10_fi.model", "joi": "run4_joi.model"}
FIM_FILE = MODELS / "run1_fim.pkl"
CV_SEED = 0  # cùng cách chia fold với Bảng 2 của bài
C_GRID = [0.1, 1.0, 10.0, 100.0]


class Logger:
    def __init__(self, name):
        LOGDIR.mkdir(parents=True, exist_ok=True)
        self.path = LOGDIR / f"{name}.log"
        self.t0 = time.time()
        self.f = open(self.path, "a", encoding="utf-8")
        self("=" * 100)
        self(f"BẮT ĐẦU {name}", json.dumps(env_info(), ensure_ascii=False))

    def __call__(self, *items):
        msg = f"{time.strftime('%Y-%m-%d %H:%M:%S')} [{time.time() - self.t0:7.0f}s] " + " ".join(str(x) for x in items)
        print(msg, flush=True)
        self.f.write(msg + "\n")
        self.f.flush()


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def env_info():
    import gensim
    import sklearn

    def git(*a):
        try:
            return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, timeout=10).stdout.strip()
        except Exception as e:  # git không bắt buộc để chạy
            return f"lỗi: {e}"

    return {"python": platform.python_version(), "platform": platform.platform(), "machine": platform.machine(),
            "cpu": os.cpu_count(), "numpy": np.__version__, "sklearn": sklearn.__version__,
            "gensim": gensim.__version__, "git_head": git("rev-parse", "--short", "HEAD"),
            "git_dirty_files": len(git("status", "--porcelain").splitlines()),
            "fim_md5": md5(FIM_FILE) if FIM_FILE.exists() else None, "argv": sys.argv}


def save_json(name, key, value):
    """Ghi từng phần kết quả ngay khi xong, để chạy lại thì bỏ qua phần đã có."""
    path = RESULTS / f"{name}.json"
    data = json.loads(path.read_text()) if path.exists() else {}
    data[key] = value
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, default=float))


def load_json(name):
    path = RESULTS / f"{name}.json"
    return json.loads(path.read_text()) if path.exists() else {}


# ---------------------------------------------------------------- dữ liệu (chỉ đọc MariaDB)
_DATA = None


def load_data(log, with_text=False):
    global _DATA
    if _DATA is not None and (not with_text or "body_tr" in _DATA):
        return _DATA
    from config import connect_mariadb
    from train_models import load as load_db

    con = connect_mariadb()
    c = con.cursor()
    arts, trans, _ = load_db(c)
    tr = [a for a in arts if a[1] == "train"]
    te = [a for a in arts if a[1] == "test"]
    tr_ids, te_ids = [a[0] for a in tr], [a[0] for a in te]
    with open(FIM_FILE, "rb") as f:
        fis = pickle.load(f)["fis"]
    T_tr = [trans.get(i, frozenset()) for i in tr_ids]
    T_te = [trans.get(i, frozenset()) for i in te_ids]
    data = {"tr_ids": tr_ids, "te_ids": te_ids, "ytr": np.array([a[2] for a in tr]), "yte": np.array([a[2] for a in te]),
            "T_tr": T_tr, "T_te": T_te, "fis": fis, "F_tr": t2v.match_fi(T_tr, fis), "F_te": t2v.match_fi(T_te, fis)}
    if with_text:
        # PV-DBOW thường trên toàn văn: dùng body_seg (đã tách từ) và chỉ giữ từ trong từ vựng của bài
        # (item.idf không rỗng: đã bỏ từ dừng và từ hiếm), giữ nguyên thứ tự và số lần lặp.
        c.execute("SELECT token FROM item WHERE idf IS NOT NULL")
        vocab = {r[0] for r in c.fetchall()}
        c.execute("SELECT id, body_seg FROM article")
        body = {i: [w for w in (s or "").split() if w in vocab] for i, s in c.fetchall()}
        data["body_tr"] = [body[i] for i in tr_ids]
        data["body_te"] = [body[i] for i in te_ids]
    con.close()
    _DATA = data
    log(f"dữ liệu: train {len(tr_ids)}, test {len(te_ids)}, {len(fis)} FI (md5 {md5(FIM_FILE)}), toàn văn={with_text}")
    return data


def paper_vectors(view, log):
    """Vector đã chuẩn hóa L2 mà bài dùng (train suy luận lại, test suy luận), đọc từ article_vector."""
    from config import connect_mariadb

    data = load_data(log)
    con = connect_mariadb()
    c = con.cursor()
    c.execute("SELECT article_id, vec FROM article_vector WHERE run_id = %s", (PAPER_RUNS[view],))
    d = {a: np.frombuffer(b, dtype="<f4") for a, b in c.fetchall()}
    con.close()
    return np.vstack([d[i] for i in data["tr_ids"]]), np.vstack([d[i] for i in data["te_ids"]])


def tokens(data, mode):
    if mode == "pvw":
        return data["body_tr"], data["body_te"]
    return (t2v.pattern_tokens(data["T_tr"], data["F_tr"], mode),
            t2v.pattern_tokens(data["T_te"], data["F_te"], mode))


def get_model(data, mode, d, seed, log, epochs=EPOCHS, infer_epochs=EPOCHS):
    """Trả về dict: dv_tr (vector train học trong lúc huấn luyện), inf_tr, inf_te (suy luận), các mốc thời gian.
    Vector chưa chuẩn hóa. Cache theo (mode, d, seed, infer_epochs)."""
    CACHE.mkdir(parents=True, exist_ok=True)
    tag = f"{mode}_d{d}_s{seed}"
    npz = CACHE / f"{tag}_inf{infer_epochs}.npz"
    if npz.exists():
        z = np.load(npz)
        return {k: z[k] for k in z.files}
    from gensim.models.doc2vec import Doc2Vec

    P_tr, P_te = tokens(data, mode)
    model_path = (MODELS / PAPER_MODEL_FILES[mode]) if (mode in PAPER_MODEL_FILES and d == D and seed == 1) \
        else CACHE / f"{tag}.model"
    t0 = time.time()
    if model_path.exists():
        model = Doc2Vec.load(str(model_path))
        train_s = float("nan")
        log(f"{tag}: dùng lại mô hình {model_path.relative_to(ROOT)}")
    else:
        model, _ = t2v.train_pvdbow(P_tr, d, seed, epochs=epochs)
        train_s = time.time() - t0
        model.save(str(model_path))
        log(f"{tag}: huấn luyện {train_s:.0f}s, lưu {model_path.relative_to(ROOT)}")
    dv_tr = np.vstack([model.dv[i] for i in range(len(P_tr))]).astype(np.float32)
    dv_tr[[len(t) == 0 for t in P_tr]] = 0.0
    t1 = time.time()
    inf_tr = t2v.infer(model, P_tr, epochs=infer_epochs)
    inf_te = t2v.infer(model, P_te, epochs=infer_epochs)
    infer_s = time.time() - t1
    log(f"{tag}: suy luận {len(P_tr) + len(P_te)} bài (infer_epochs={infer_epochs}) {infer_s:.0f}s")
    out = {"dv_tr": dv_tr, "inf_tr": inf_tr, "inf_te": inf_te, "train_s": np.array(train_s), "infer_s": np.array(infer_s)}
    np.savez(npz, **out)
    return out


# ---------------------------------------------------------------- đánh giá
def metrics(y, pred):
    from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score

    return {"acc": accuracy_score(y, pred), "precision": precision_score(y, pred, average="macro", zero_division=0),
            "recall": recall_score(y, pred, average="macro", zero_division=0),
            "macro_f1": f1_score(y, pred, average="macro")}


def lr(C=1.0):
    from sklearn.linear_model import LogisticRegression

    return LogisticRegression(C=C, max_iter=3000)  # như bài (train_variants.py)


def cv_scores(make, X, y, grid=C_GRID, jobs=3):
    from sklearn.model_selection import StratifiedKFold, cross_val_score

    cv = StratifiedKFold(3, shuffle=True, random_state=CV_SEED)
    return {str(C): float(cross_val_score(make(C), X, y, cv=cv, scoring="f1_macro", n_jobs=jobs).mean()) for C in grid}


def bootstrap(y, pa, pb, n=1000, seed=0):
    """Khoảng tin cậy 95% của Macro-F1(pa) − Macro-F1(pb), lấy mẫu lại cùng chỉ số bài (ghép cặp)."""
    from sklearn.metrics import f1_score

    rng = np.random.default_rng(seed)
    diffs = np.empty(n)
    for b in range(n):
        i = rng.integers(0, len(y), len(y))
        diffs[b] = f1_score(y[i], pa[i], average="macro") - f1_score(y[i], pb[i], average="macro")
    return {"diff": f1_score(y, pa, average="macro") - f1_score(y, pb, average="macro"),
            "ci95": [float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))],
            "p_le_0": float((diffs <= 0).mean()), "n_boot": n}


def mcnemar(y, pa, pb):
    """Kiểm định McNemar chính xác (nhị thức) trên các bài mà hai mô hình đúng/sai khác nhau."""
    from scipy.stats import binomtest

    a_only = int(((pa == y) & (pb != y)).sum())
    b_only = int(((pa != y) & (pb == y)).sum())
    p = binomtest(a_only, a_only + b_only, 0.5).pvalue if a_only + b_only else 1.0
    return {"a_right_b_wrong": a_only, "a_wrong_b_right": b_only, "p_value": float(p)}
