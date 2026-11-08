"""E10 — BamiBERT trên VNTC-10, cùng tập train/test và cùng hàm đo với các mô hình đã có.

Dùng văn bản gốc vì BamiBERT được thiết kế cho đầu vào thô; cột syl/word đã bỏ viết hoa và dấu câu
nên sẽ gây bất lợi cho mô hình. Thứ tự dòng lấy từ corpus.tsv.gz để truy vấn trùng giao thức cũ.

Chạy (môi trường riêng để không ảnh hưởng gensim trong .venv-exp):
  .venv-bert/bin/python src/experiments/run_bamibert.py smoke
  .venv-bert/bin/python src/experiments/run_bamibert.py extract
  .venv-bert/bin/python src/experiments/run_bamibert.py evaluate
  .venv-bert/bin/python src/experiments/run_bamibert.py finetune --seed 1
"""
import argparse
import json
import platform
import random
import time
import unicodedata
from pathlib import Path

import numpy as np
import torch
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from transformers import AutoModel, AutoModelForSequenceClassification, AutoTokenizer

import t2v

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "sources/data/vntc/raw"
CORPUS = ROOT / "sources/data/vntc/processed/corpus.tsv.gz"
CACHE = ROOT / "src/system/models/bamibert"
RESULT = ROOT / "src/experiments/results/bamibert.json"
MODEL = "Qualcomm-AI-Research/BamiBERT"
FOLDERS = {"XH": "Chinh tri Xa hoi", "DS": "Doi song", "KH": "Khoa hoc", "KD": "Kinh doanh", "PL": "Phap luat",
           "SK": "Suc khoe", "TG": "The gioi", "TT": "The thao", "VH": "Van hoa", "VT": "Vi tinh"}
SPLIT_DIR = {"train": "Train_Full", "test": "Test_Full"}
DEVICE = "mps" if torch.backends.mps.is_available() else "cpu"


def log(*items):
    print(time.strftime("%H:%M:%S"), *items, flush=True)


def load_rows():
    train, test = t2v.load_corpus(CORPUS)
    return train, test


def read_text(row):
    path = RAW / SPLIT_DIR[row["split"]] / FOLDERS[row["label"]] / row["file"]
    return unicodedata.normalize("NFC", path.read_bytes().decode("utf-16"))


def query_indices(yte):
    # Lặp đúng cách chọn của run_experiments.py để tập truy vấn trùng với các mô hình cũ.
    rng = np.random.default_rng(0)
    return np.concatenate([rng.choice(np.where(yte == c)[0], min(100, (yte == c).sum()), replace=False)
                           for c in sorted(set(yte))])


def load_result():
    return json.loads(RESULT.read_text()) if RESULT.exists() else {}


def save_result(key, value):
    data = load_result()
    data[key] = value
    RESULT.write_text(json.dumps(data, ensure_ascii=False, indent=2))


def encode(model, tokenizer, texts, max_len):
    batch = tokenizer(texts, padding=True, truncation=True, max_length=max_len, return_tensors="pt").to(DEVICE)
    with torch.inference_mode():
        hidden = model(**batch).last_hidden_state
    # Mean pooling bỏ qua padding, vì độ dài bài báo chênh lệch rất lớn.
    mask = batch["attention_mask"].unsqueeze(-1).float()
    return ((hidden * mask).sum(1) / mask.sum(1).clamp(min=1)).cpu().numpy().astype(np.float32)


def token_counts(tokenizer, texts):
    return np.array([len(ids) for ids in tokenizer(texts, truncation=False, add_special_tokens=True)["input_ids"]])


def load_encoder():
    tokenizer = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModel.from_pretrained(MODEL).to(DEVICE).eval()
    return tokenizer, model


def cmd_smoke(args):
    train, test = load_rows()
    rows = train + test
    missing = [r["file"] for r in rows if not (RAW / SPLIT_DIR[r["split"]] / FOLDERS[r["label"]] / r["file"]).exists()]
    yte = np.array([r["label"] for r in test])
    q_idx = query_indices(yte)
    log(f"train={len(train)} test={len(test)} thiếu_file={len(missing)} truy_vấn={len(q_idx)} thiết_bị={DEVICE}")
    if missing:
        raise SystemExit(f"Thiếu file gốc, ví dụ: {missing[:3]}")

    rng = random.Random(0)
    sample = rng.sample(rows, args.n)
    t0 = time.time()
    texts = [read_text(r) for r in sample]
    read_s = time.time() - t0
    tokenizer, model = load_encoder()
    counts = token_counts(tokenizer, texts)
    log(f"token: trung vị={np.median(counts):.0f} p90={np.percentile(counts, 90):.0f} "
        f"max={counts.max()} bị cắt ở {args.max_len}={np.mean(counts > args.max_len):.3f}")
    order = np.argsort(counts)
    t0 = time.time()
    for start in range(0, len(texts), args.batch):
        encode(model, tokenizer, [texts[i] for i in order[start:start + args.batch]], args.max_len)
    encode_s = time.time() - t0
    rate = args.n / encode_s
    report = {"n": args.n, "device": DEVICE, "max_len": args.max_len, "batch": args.batch, "read_s": read_s,
              "encode_s": encode_s, "docs_per_s": rate, "total_docs": len(rows),
              "estimated_extract_h": len(rows) / rate / 3600, "median_tokens": float(np.median(counts)),
              "p90_tokens": float(np.percentile(counts, 90)), "truncated_ratio": float(np.mean(counts > args.max_len)),
              "missing_files": 0, "queries": int(len(q_idx))}
    if DEVICE == "mps":
        report["mps_driver_mb"] = torch.mps.driver_allocated_memory() / 2**20
    save_result("smoke", report)
    log(json.dumps(report, ensure_ascii=False))


def cmd_extract(args):
    # Vector ghi dần ra memmap để máy tắt giữa chừng vẫn chạy tiếp được.
    train, test = load_rows()
    rows = train + test
    CACHE.mkdir(parents=True, exist_ok=True)
    vec_path, done_path = CACHE / f"vectors_{args.max_len}.npy", CACHE / f"done_{args.max_len}.npy"
    mode = "r+" if vec_path.exists() else "w+"
    vectors = np.lib.format.open_memmap(vec_path, mode=mode, dtype=np.float32, shape=(len(rows), 768))
    done = np.load(done_path) if done_path.exists() else np.zeros(len(rows), dtype=bool)
    tokenizer, model = load_encoder()
    pending = np.where(~done)[0]
    log(f"còn {len(pending)}/{len(rows)} bài")
    t0 = time.time()
    processed, truncated = 0, 0
    # Gom bài dài gần nhau trong từng cụm để giảm padding, mà không phải token hóa hết trước khi chạy.
    for chunk_start in range(0, len(pending), args.batch * 50):
        ids = pending[chunk_start:chunk_start + args.batch * 50]
        texts = [read_text(rows[i]) for i in ids]
        counts = token_counts(tokenizer, texts)
        truncated += int((counts > args.max_len).sum())
        order = np.argsort(counts)
        for start in range(0, len(ids), args.batch):
            part = order[start:start + args.batch]
            vectors[ids[part]] = encode(model, tokenizer, [texts[i] for i in part], args.max_len)
        done[ids] = True
        vectors.flush()
        np.save(done_path, done)
        processed += len(ids)
        rate = processed / (time.time() - t0)
        log(f"{processed}/{len(pending)} bài, {rate:.1f} bài/s, còn khoảng {(len(pending) - processed) / rate / 60:.0f} phút")
        if DEVICE == "mps":
            torch.mps.empty_cache()
    if len(pending):
        save_result(f"extract_{args.max_len}", {"device": DEVICE, "max_len": args.max_len, "batch": args.batch,
                                                "docs": processed, "encode_s": time.time() - t0,
                                                "truncated_ratio": truncated / processed})
    log("XONG trích vector")


def class_metrics(y_true, y_pred):
    return {"acc": accuracy_score(y_true, y_pred), "precision": precision_score(y_true, y_pred, average="macro"),
            "recall": recall_score(y_true, y_pred, average="macro"), "macro_f1": f1_score(y_true, y_pred, average="macro")}


def cmd_evaluate(args):
    from sklearn.linear_model import LogisticRegression
    from sklearn.svm import LinearSVC

    train, test = load_rows()
    ytr = np.array([r["label"] for r in train])
    yte = np.array([r["label"] for r in test])
    done = np.load(CACHE / f"done_{args.max_len}.npy")
    if not done.all():
        raise SystemExit(f"Còn {(~done).sum()} bài chưa có vector")
    vectors = np.load(CACHE / f"vectors_{args.max_len}.npy")
    Ztr, Zte = t2v.l2(vectors[:len(train)]), t2v.l2(vectors[len(train):])
    out = {"max_len": args.max_len}
    for name, clf in [("lr", LogisticRegression(max_iter=3000)), ("lr_c10", LogisticRegression(C=10.0, max_iter=3000)), ("svm", LinearSVC(C=1.0, max_iter=5000))]:
        t0 = time.time()
        clf.fit(Ztr, ytr)
        fit_s = time.time() - t0
        t0 = time.time()
        pred = clf.predict(Zte)
        out[name] = {**class_metrics(yte, pred), "fit_s": fit_s, "predict_s": time.time() - t0}
        log(name, out[name])
    q_idx = query_indices(yte)
    t0 = time.time()
    out["retrieval"] = {k: float(v) for k, v in t2v.retrieval(Ztr, ytr, Zte[q_idx], yte[q_idx]).items()}
    out["retrieval"]["s"] = time.time() - t0
    out["retrieval"]["queries"] = int(len(q_idx))
    log(out["retrieval"])
    save_result(f"frozen_{args.max_len}", out)


class TextSet(torch.utils.data.Dataset):
    def __init__(self, rows, labels):
        self.rows, self.labels = rows, labels

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, i):
        return read_text(self.rows[i]), int(self.labels[i])


def predict(model, tokenizer, rows, args):
    # Sắp theo độ dài ký tự để giảm padding; trả lại đúng thứ tự ban đầu.
    model.eval()
    if DEVICE == "mps":
        torch.mps.empty_cache()  # trả bộ nhớ của bước huấn luyện trước khi suy luận
    texts = [read_text(r) for r in rows]
    order = np.argsort([len(t) for t in texts])
    pred = np.zeros(len(rows), dtype=int)
    with torch.inference_mode():
        for start in range(0, len(rows), args.eval_batch):
            part = order[start:start + args.eval_batch]
            batch = tokenizer([texts[i] for i in part], padding=True, truncation=True, max_length=args.max_len,
                              return_tensors="pt").to(DEVICE)
            pred[part] = model(**batch).logits.argmax(-1).cpu().numpy()
    return pred


def cmd_finetune(args):
    random.seed(args.seed)
    np.random.seed(args.seed)
    torch.manual_seed(args.seed)
    train, test = load_rows()
    labels = sorted(FOLDERS)
    to_id = {c: i for i, c in enumerate(labels)}
    y = np.array([to_id[r["label"]] for r in train])
    yte = np.array([to_id[r["label"]] for r in test])
    idx_fit, idx_val = train_test_split(np.arange(len(train)), test_size=0.1, stratify=y, random_state=args.seed)
    tokenizer = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL, num_labels=len(labels)).to(DEVICE)
    loader = torch.utils.data.DataLoader(TextSet([train[i] for i in idx_fit], y[idx_fit]), batch_size=args.batch,
                                         shuffle=True, collate_fn=lambda b: tuple(zip(*b)))
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01)
    steps = args.epochs * len(loader)
    scheduler = torch.optim.lr_scheduler.LambdaLR(optimizer, lambda s: max(0.0, 1 - s / steps))
    best_path = CACHE / f"finetune_seed{args.seed}"
    best_f1, best_epoch, history = -1.0, 0, []
    t0 = time.time()
    for epoch in range(1, args.epochs + 1):
        model.train()
        for step, (texts, ys) in enumerate(loader, 1):
            batch = tokenizer(list(texts), padding=True, truncation=True, max_length=args.max_len,
                              return_tensors="pt").to(DEVICE)
            loss = model(**batch, labels=torch.tensor(ys, device=DEVICE)).loss
            optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            scheduler.step()
            if step % 100 == 0:
                log(f"epoch {epoch} bước {step}/{len(loader)} loss={loss.item():.4f} đã chạy {(time.time() - t0) / 60:.0f} phút")
        val_f1 = f1_score(y[idx_val], predict(model, tokenizer, [train[i] for i in idx_val], args), average="macro")
        history.append({"epoch": epoch, "val_macro_f1": val_f1, "elapsed_s": time.time() - t0})
        log(history[-1])
        if val_f1 > best_f1:
            # Chọn epoch trên validation; tập test không tham gia vào quyết định này.
            best_f1, best_epoch = val_f1, epoch
            model.save_pretrained(best_path)
    train_s = time.time() - t0
    model = AutoModelForSequenceClassification.from_pretrained(best_path).to(DEVICE)
    t0 = time.time()
    pred = predict(model, tokenizer, test, args)
    out = {**class_metrics(yte, pred), "seed": args.seed, "best_epoch": best_epoch, "val_macro_f1": best_f1,
           "history": history, "train_s": train_s, "test_infer_s": time.time() - t0, "device": DEVICE,
           "max_len": args.max_len, "batch": args.batch, "lr": args.lr, "epochs": args.epochs}
    save_result(f"finetune_seed{args.seed}_{args.max_len}", out)
    log(out)


def cmd_test_checkpoint(args):
    # Lần fine-tune bị dừng giữa epoch 3 do máy thiếu bộ nhớ; chấm checkpoint đã chọn trên validation.
    _, test = load_rows()
    to_id = {c: i for i, c in enumerate(sorted(FOLDERS))}
    yte = np.array([to_id[r["label"]] for r in test])
    tokenizer = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForSequenceClassification.from_pretrained(CACHE / f"finetune_seed{args.seed}").to(DEVICE)
    t0 = time.time()
    pred = predict(model, tokenizer, test, args)
    out = {**class_metrics(yte, pred), "seed": args.seed, "best_epoch": 2, "stopped_in_epoch": 3, "completed": False,
           "planned_epochs": 3, "history": [{"epoch": 1, "val_macro_f1": 0.917981762780391, "elapsed_s": 4156.0881152153015},
                                            {"epoch": 2, "val_macro_f1": 0.9327720987192427, "elapsed_s": 9514.518482208252}],
           "test_infer_s": time.time() - t0, "device": DEVICE, "max_len": args.max_len, "train_batch": 8,
           "eval_batch": args.eval_batch, "lr": 2e-5}
    save_result(f"finetune_seed{args.seed}_{args.max_len}", out)
    log(out)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("cmd", choices=["smoke", "extract", "evaluate", "finetune", "test-checkpoint"])
    parser.add_argument("--n", type=int, default=500)
    parser.add_argument("--max-len", type=int, default=512)
    parser.add_argument("--batch", type=int, default=16)
    parser.add_argument("--eval-batch", type=int, default=16)
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--lr", type=float, default=2e-5)
    parser.add_argument("--seed", type=int, default=1)
    args = parser.parse_args()
    log(f"{args.cmd} {platform.machine()} thiết_bị={DEVICE} torch={torch.__version__}")
    {"smoke": cmd_smoke, "extract": cmd_extract, "evaluate": cmd_evaluate, "finetune": cmd_finetune,
     "test-checkpoint": cmd_test_checkpoint}[args.cmd](args)


if __name__ == "__main__":
    main()
