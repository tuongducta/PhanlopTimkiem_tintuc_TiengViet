"""E13 — các biến thể BERT trên VNTC-10, so với BERT gốc (mBERT). Kế hoạch: contexte/plans/KE_HOACH_E13_BERT_VARIANTS.md.

Giữ đúng giao thức E10: văn bản gốc, mean pooling lớp cuối, chuẩn hóa L2, không fine-tune; cùng train/test,
cùng 1.000 truy vấn. Khác E10 ở chỗ C của LR được chọn bằng 3-fold CV trên train (như E11), để mỗi mô hình
được chỉnh như nhau và không mô hình nào hưởng lợi từ C chọn tay.

Chạy (.venv-bert):
  .venv-bert/bin/python src/experiments/run_e13_bert_variants.py smoke              # 300 bài mỗi mô hình
  .venv-bert/bin/python src/experiments/run_e13_bert_variants.py extract --model M0  # hoặc --model all
  .venv-bert/bin/python src/experiments/run_e13_bert_variants.py evaluate
PhoBERT (M3) cần chạy run_e13_segment.py trước (trong .venv-exp).
Chạy tiếp được sau lỗi: vector ghi dần ra memmap, bài nào xong được đánh dấu.
"""
import argparse
import gzip
import json
import random
import time
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModel, AutoTokenizer

import t2v
from run_bamibert import CORPUS, DEVICE, class_metrics, log, query_indices, read_text

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "src/system/models/bert_variants"
BAMI_VEC = ROOT / "src/system/models/bamibert/vectors_512.npy"
RESULT = ROOT / "src/experiments/results/e13_bert_variants.json"
PHOBERT_TEXT = CACHE / "phobert_text.txt.gz"

# max_len theo giới hạn vị trí của từng mô hình; PhoBERT chỉ có 256.
MODELS = {
    "M0": ("google-bert/bert-base-multilingual-cased", "mBERT (BERT gốc)", 512),
    "M1": ("distilbert/distilbert-base-multilingual-cased", "DistilmBERT", 512),
    "M2": ("FacebookAI/xlm-roberta-base", "XLM-R base", 512),
    "M3": ("vinai/phobert-base-v2", "PhoBERT-base-v2", 256),
    "M4": ("FPTAI/vibert-base-cased", "viBERT", 512),
    "M5": ("FPTAI/velectra-base-discriminator-cased", "vELECTRA", 512),
    "M6": ("Fsoft-AIC/videberta-base", "ViDeBERTa-base", 512),
}
# viBERT, vELECTRA không có tokenizer_config.json nên BertTokenizer mặc định chuyển chữ thường và bỏ dấu
# ("giá vàng" → "gia van ##g"); hai mô hình này là bản cased nên phải giữ nguyên chữ.
TOKENIZER_KW = {"M4": {"do_lower_case": False, "strip_accents": False},
                "M5": {"do_lower_case": False, "strip_accents": False}}
LABEL_M7 = "BamiBERT (vector E10)"
C_GRID = [0.1, 1.0, 10.0, 100.0]
HEAD_SHARE = 0.25  # C1: 128 đầu + 382 cuối khi max_len 512 (Sun và cs., 2019)


def base(code):
    """Mã có đuôi 'ht' (vd M2ht) là cùng mô hình nhưng lấy đầu + đuôi bài thay vì chỉ lấy đầu."""
    return code[:2]


def is_ht(code):
    return code.endswith("ht")


def label_of(code):
    if base(code) == "M7":
        return LABEL_M7
    return MODELS[base(code)][1] + (" đầu+đuôi" if is_ht(code) else "")


def load_result():
    return json.loads(RESULT.read_text()) if RESULT.exists() else {}


def save_result(key, value):
    data = load_result()
    data[key] = value
    RESULT.write_text(json.dumps(data, ensure_ascii=False, indent=2))


def load_rows():
    train, test = t2v.load_corpus(CORPUS)
    return train, test


class TextSource:
    """Trả văn bản đầu vào cho từng mô hình: văn bản gốc, riêng PhoBERT dùng bản đã tách từ."""

    def __init__(self, code, rows):
        self.rows = rows
        self.seg = None
        if base(code) == "M3":
            if not PHOBERT_TEXT.exists():
                raise SystemExit("Chưa có phobert_text.txt.gz; chạy run_e13_segment.py trong .venv-exp trước")
            with gzip.open(PHOBERT_TEXT, "rt", encoding="utf-8") as f:
                self.seg = f.read().split("\n")[:len(rows)]

    def get(self, i):
        return self.seg[i] if self.seg is not None else read_text(self.rows[i])


def load_encoder(code):
    name = MODELS[base(code)][0]
    tokenizer = AutoTokenizer.from_pretrained(name, **TOKENIZER_KW.get(base(code), {}))
    # Ép fp32: checkpoint ViDeBERTa lưu fp16 nên transformers 5 nạp fp16 và lớp cuối tràn số thành NaN ở 29 bài.
    model = AutoModel.from_pretrained(name, dtype=torch.float32).to(DEVICE).eval()
    return tokenizer, model


def encode(model, tokenizer, texts, max_len):
    batch = tokenizer(texts, padding=True, truncation=True, max_length=max_len, return_tensors="pt").to(DEVICE)
    with torch.inference_mode():
        hidden = model(**batch).last_hidden_state
    mask = batch["attention_mask"].unsqueeze(-1).float()
    return ((hidden * mask).sum(1) / mask.sum(1).clamp(min=1)).float().cpu().numpy().astype(np.float32)


def encode_head_tail(model, tokenizer, texts, max_len):
    """C1: bài dài hơn max_len thì giữ phần đầu và phần cuối, bỏ đoạn giữa; bài ngắn giữ nguyên."""
    # Token hóa cả bài kèm token đặc biệt: token đầu ([CLS]/<s>) nằm trong phần đầu, token cuối ([SEP]/</s>)
    # nằm trong phần đuôi, nên cắt giữa vẫn giữ đúng khuôn đầu vào của mọi mô hình ở đây.
    n_head = 1 + int(round((max_len - 2) * HEAD_SHARE))
    seqs = []
    for ids in tokenizer(texts, add_special_tokens=True, truncation=False)["input_ids"]:
        if len(ids) > max_len:
            ids = ids[:n_head] + ids[len(ids) - (max_len - n_head):]
        seqs.append(ids)
    width = max(len(s) for s in seqs)
    pad = tokenizer.pad_token_id
    input_ids = torch.tensor([s + [pad] * (width - len(s)) for s in seqs], device=DEVICE)
    mask = torch.tensor([[1] * len(s) + [0] * (width - len(s)) for s in seqs], device=DEVICE)
    with torch.inference_mode():
        hidden = model(input_ids=input_ids, attention_mask=mask).last_hidden_state
    m = mask.unsqueeze(-1).float()
    return ((hidden * m).sum(1) / m.sum(1).clamp(min=1)).float().cpu().numpy().astype(np.float32)


def token_counts(tokenizer, texts):
    return np.array([len(x) for x in tokenizer(texts, truncation=False, add_special_tokens=True)["input_ids"]])


def codes_of(arg):
    return list(MODELS) if arg == "all" else arg.split(",")


def cmd_smoke(args):
    train, test = load_rows()
    rows = train + test
    sample = random.Random(0).sample(range(len(rows)), args.n)
    out = load_result().get("smoke", {})
    for code in codes_of(args.model):
        name, label, max_len = MODELS[code]
        try:
            src = TextSource(code, rows)
            texts = [src.get(i) for i in sample]
            t0 = time.time()
            tokenizer, model = load_encoder(code)
            load_s = time.time() - t0
            counts = token_counts(tokenizer, texts)
            order = np.argsort(counts)
            t0 = time.time()
            vecs = [encode(model, tokenizer, [texts[i] for i in order[s:s + args.batch]], max_len)
                    for s in range(0, len(texts), args.batch)]
            enc_s = time.time() - t0
            rate = args.n / enc_s
            out[code] = {"model": name, "label": label, "max_len": max_len, "batch": args.batch, "n": args.n,
                         "load_s": load_s, "docs_per_s": rate, "estimated_extract_min": len(rows) / rate / 60,
                         "median_tokens": float(np.median(counts)), "truncated_ratio": float(np.mean(counts > max_len)),
                         "dim": int(vecs[0].shape[1]), "params_m": sum(p.numel() for p in model.parameters()) / 1e6,
                         "nan": bool(np.isnan(np.concatenate(vecs)).any()),
                         "sample_tokens": tokenizer.tokenize(texts[0][:120])[:20]}
            log(code, json.dumps({k: v for k, v in out[code].items() if k != "sample_tokens"}, ensure_ascii=False))
            log(code, "token mẫu:", out[code]["sample_tokens"])
            del model
            if DEVICE == "mps":
                torch.mps.empty_cache()
        except Exception as e:  # một mô hình lỗi không chặn các mô hình còn lại
            out[code] = {"model": name, "error": repr(e)[:500]}
            log(code, "LỖI", repr(e)[:500])
    save_result("smoke", out)


def cmd_extract(args):
    train, test = load_rows()
    rows = train + test
    CACHE.mkdir(parents=True, exist_ok=True)
    for code in codes_of(args.model):
        name, _, max_len = MODELS[base(code)]
        label = label_of(code)
        enc = encode_head_tail if is_ht(code) else encode
        vec_path, done_path = CACHE / f"{code}_vectors.npy", CACHE / f"{code}_done.npy"
        done = np.load(done_path) if done_path.exists() else np.zeros(len(rows), dtype=bool)
        if done.all():
            log(code, "đã xong, bỏ qua")
            continue
        src = TextSource(code, rows)
        tokenizer, model = load_encoder(code)
        dim = model.config.hidden_size
        vectors = np.lib.format.open_memmap(vec_path, mode="r+" if vec_path.exists() else "w+",
                                            dtype=np.float32, shape=(len(rows), dim))
        pending = np.where(~done)[0]
        log(code, label, f"còn {len(pending)}/{len(rows)} bài, max_len {max_len}, batch {args.batch}")
        t0, processed, truncated = time.time(), 0, 0
        for c0 in range(0, len(pending), args.batch * 50):
            ids = pending[c0:c0 + args.batch * 50]
            texts = [src.get(i) for i in ids]
            counts = token_counts(tokenizer, texts)
            truncated += int((counts > max_len).sum())
            order = np.argsort(counts)  # gom bài dài gần nhau để giảm padding
            for s in range(0, len(ids), args.batch):
                part = order[s:s + args.batch]
                vectors[ids[part]] = enc(model, tokenizer, [texts[i] for i in part], max_len)
            done[ids] = True
            vectors.flush()
            np.save(done_path, done)
            processed += len(ids)
            rate = processed / (time.time() - t0)
            if (c0 // (args.batch * 50)) % 5 == 0 or processed == len(pending):
                log(code, f"{processed}/{len(pending)}, {rate:.1f} bài/s, còn ~{(len(pending) - processed) / rate / 60:.0f} phút")
            if DEVICE == "mps":
                torch.mps.empty_cache()
        info = load_result().get("extract", {})
        prev = info.get(code, {})
        info[code] = {"model": name, "label": label, "device": DEVICE, "max_len": max_len, "batch": args.batch,
                      "docs": int(prev.get("docs", 0)) + processed,
                      "encode_s": float(prev.get("encode_s", 0)) + time.time() - t0,
                      "truncated": int(prev.get("truncated", 0)) + truncated}
        info[code]["truncated_ratio"] = info[code]["truncated"] / info[code]["docs"]
        save_result("extract", info)
        log(code, "XONG", info[code])
        del model
        if DEVICE == "mps":
            torch.mps.empty_cache()


def load_vectors(code, n):
    if code == "M7":
        return np.load(BAMI_VEC)
    done = np.load(CACHE / f"{code}_done.npy")
    if not done.all():
        raise SystemExit(f"{code}: còn {(~done).sum()} bài chưa có vector")
    V = np.load(CACHE / f"{code}_vectors.npy")
    n_bad = int(np.isnan(V).any(1).sum())
    if n_bad:
        raise SystemExit(f"{code}: {n_bad} vector có NaN")
    return V


def choose_c(Ztr, ytr):
    """Chọn C bằng 3-fold CV trên train, như E11; test không tham gia."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import StratifiedKFold, cross_val_score

    cv = StratifiedKFold(3, shuffle=True, random_state=0)
    scores = {c: float(cross_val_score(LogisticRegression(C=c, max_iter=5000), Ztr, ytr, cv=cv,
                                       scoring="f1_macro", n_jobs=3).mean()) for c in C_GRID}
    return max(scores, key=scores.get), scores


def bootstrap_diff(y, pa, pb, n=1000, seed=0):
    from sklearn.metrics import f1_score

    rng = np.random.default_rng(seed)
    base = f1_score(y, pa, average="macro") - f1_score(y, pb, average="macro")
    diffs = []
    for _ in range(n):
        i = rng.integers(0, len(y), len(y))
        diffs.append(f1_score(y[i], pa[i], average="macro") - f1_score(y[i], pb[i], average="macro"))
    diffs = np.array(diffs)
    return {"diff": float(base), "ci95": [float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))],
            "share_le_0": float(np.mean(diffs <= 0))}


def cmd_evaluate(args):
    from sklearn.linear_model import LogisticRegression

    train, test = load_rows()
    ytr = np.array([r["label"] for r in train])
    yte = np.array([r["label"] for r in test])
    q_idx = query_indices(yte)
    res = load_result()
    evals = res.get("evaluate", {})
    codes = list(MODELS) + ["M7"] if args.model == "all" else codes_of(args.model)
    for code in codes:
        if code in evals and not args.force:
            log(code, "đã đánh giá, bỏ qua")
            continue
        V = load_vectors(code, len(train) + len(test))
        Ztr, Zte = t2v.l2(V[:len(train)]), t2v.l2(V[len(train):])
        t0 = time.time()
        best_c, cv_scores = choose_c(Ztr, ytr)
        out = {"label": label_of(code), "cv": cv_scores, "best_c": best_c,
               "cv_s": time.time() - t0}
        for key, c in [("lr_c1", 1.0), ("lr_cv", best_c)]:
            clf = LogisticRegression(C=c, max_iter=5000).fit(Ztr, ytr)
            pred = clf.predict(Zte)
            out[key] = class_metrics(yte, pred)
            if key == "lr_cv":
                np.save(CACHE / f"{code}_pred_test.npy", pred)
        r = t2v.retrieval(Ztr, ytr, Zte[q_idx], yte[q_idx])
        out["retrieval"] = {k: float(v) for k, v in r.items()}
        evals[code] = out
        save_result("evaluate", evals)
        log(code, out["label"], f"C={best_c} F1={out['lr_cv']['macro_f1']:.4f} (C=1: {out['lr_c1']['macro_f1']:.4f})",
            f"nDCG@10={out['retrieval'].get('ndcg@10', float('nan')):.3f}", f"{out['cv_s']:.0f}s")
    # So từng mô hình với BERT gốc M0, dùng dự đoán của C chọn bằng CV.
    if (CACHE / "M0_pred_test.npy").exists():
        base = np.load(CACHE / "M0_pred_test.npy", allow_pickle=True)
        vs = {}
        for code in evals:
            if code != "M0" and (CACHE / f"{code}_pred_test.npy").exists():
                vs[code] = bootstrap_diff(yte, np.load(CACHE / f"{code}_pred_test.npy", allow_pickle=True), base)
                log(code, "so với M0:", vs[code])
        save_result("vs_M0", vs)


def top_by_cv(k):
    """Chọn k biến thể tốt nhất theo Macro-F1 CV trên train (không nhìn test). BamiBERT (M7) không chạy lại được
    bằng script này nên không nằm trong danh sách."""
    evals = load_result().get("evaluate", {})
    ranked = sorted((c for c in evals if c in MODELS), key=lambda c: -max(evals[c]["cv"].values()))
    return ranked[:k]


def cmd_headtail(args):
    """C1: trích lại vector đầu + đuôi cho k biến thể có CV cao nhất, rồi chấm như các mô hình khác."""
    codes = [c + "ht" for c in top_by_cv(args.top)]
    log("C1 đầu+đuôi cho", codes)
    save_result("c1_codes", codes)
    args.model = ",".join(codes)
    cmd_extract(args)
    cmd_evaluate(args)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["smoke", "extract", "evaluate", "headtail"])
    p.add_argument("--top", type=int, default=2)
    p.add_argument("--model", default="all", help="M0..M6, danh sách cách nhau dấu phẩy, hoặc all")
    p.add_argument("--n", type=int, default=300)
    p.add_argument("--batch", type=int, default=16)
    p.add_argument("--force", action="store_true")
    args = p.parse_args()
    log(args.cmd, args.model, "thiết bị", DEVICE, "torch", torch.__version__)
    {"smoke": cmd_smoke, "extract": cmd_extract, "evaluate": cmd_evaluate, "headtail": cmd_headtail}[args.cmd](args)


if __name__ == "__main__":
    main()
