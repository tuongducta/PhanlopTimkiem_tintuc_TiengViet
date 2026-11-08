"""E12: tái hiện kết quả BamiBERT trên PhoNER_COVID19 (bài BamiBERT, Bảng 2: F1 = 94,90).

Quy trình theo Mục 3.1 của bài: fine-tune bằng AdamW, batch 32, 30 epoch; chọn tốc độ học trong
{1e-5, 2e-5, 5e-5} theo F1 trên tập validation; báo F1 test của checkpoint có F1 validation cao nhất.
Đầu vào là văn bản thô mức âm tiết (data/syllable/), vì BamiBERT đọc văn bản thô, không cần tách từ.

Những gì bài không nói, chọn theo mặc định của transformers.Trainer: lịch tốc độ học giảm tuyến tính về 0,
không warmup, weight decay 0, cắt gradient ở 1,0, fp32. Nhãn chỉ gắn vào mảnh BPE đầu tiên của mỗi âm tiết.
F1 là micro-F1 mức thực thể kiểu conlleval (thực thể đúng khi trùng cả biên lẫn loại), tự cài để không cần seqeval.
Tập test không tham gia chọn epoch hay tốc độ học: test được chấm mỗi epoch chỉ để khỏi lưu checkpoint,
rồi chỉ lấy số của epoch có F1 validation cao nhất.

Chạy (nền, khoảng vài giờ trên GPU M3 Pro):
  .venv-bert/bin/python src/experiments/run_e12_phoner.py            # đủ lưới 3 tốc độ học
  .venv-bert/bin/python src/experiments/run_e12_phoner.py --smoke    # thử nhanh 1 epoch trên 300 câu
Chạy tiếp được sau lỗi: tốc độ học nào đã xong thì đọc lại từ tệp kết quả; tốc độ học dở dang chạy lại từ đầu.
"""
import argparse
import json
import math
import random
import time
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModelForTokenClassification, AutoTokenizer, get_linear_schedule_with_warmup

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "sources/data/PhoNER_COVID19/data/syllable"
OUT = ROOT / "src/experiments/results/e12_phoner.json"
MODEL = "Qualcomm-AI-Research/BamiBERT"
LRS = [1e-5, 2e-5, 5e-5]
EPOCHS, BATCH, SEED, MAX_LEN = 30, 32, 42, 512
DEVICE = "mps" if torch.backends.mps.is_available() else "cpu"


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def load(split):
    return [json.loads(l) for l in (DATA / f"{split}_syllable.json").read_text(encoding="utf-8").splitlines() if l.strip()]


def spans(tags):
    """Tập (loại, đầu, cuối) theo quy ước conlleval: I- không có B- đứng trước vẫn mở thực thể mới."""
    out, start, typ = set(), None, None
    for i, t in enumerate(list(tags) + ["O"]):
        p, _, ty = t.partition("-")
        if start is not None and (p != "I" or ty != typ):
            out.add((typ, start, i))
            start = None
        if p == "B" or (p == "I" and start is None):
            start, typ = i, ty
    return out


def f1(gold, pred):
    tp = fp = fn = 0
    for g, p in zip(gold, pred):
        G, P = spans(g), spans(p)
        tp += len(G & P)
        fp += len(P - G)
        fn += len(G - P)
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    return {"f1": 2 * prec * rec / (prec + rec) if prec + rec else 0.0, "precision": prec, "recall": rec,
            "tp": tp, "fp": fp, "fn": fn}


def encode(tok, rows, lab2id):
    enc = tok([r["words"] for r in rows], is_split_into_words=True, truncation=True, max_length=MAX_LEN)
    items, cut = [], 0
    for i, r in enumerate(rows):
        wid = enc.word_ids(i)
        labels, prev = [], None
        for w in wid:
            labels.append(-100 if w is None or w == prev else lab2id[r["tags"][w]])
            prev = w
        cut += len({w for w in wid if w is not None}) < len(r["words"])
        items.append((enc["input_ids"][i], labels, wid))
    return items, cut


def batches(items, size, shuffle, rng, pad_id):
    order = list(range(len(items)))
    if shuffle:
        rng.shuffle(order)
    for s in range(0, len(order), size):
        idx = order[s:s + size]
        L = max(len(items[i][0]) for i in idx)
        ids = torch.full((len(idx), L), pad_id)
        lab = torch.full((len(idx), L), -100)
        att = torch.zeros((len(idx), L), dtype=torch.long)
        for j, i in enumerate(idx):
            n = len(items[i][0])
            ids[j, :n], lab[j, :n], att[j, :n] = torch.tensor(items[i][0]), torch.tensor(items[i][1]), 1
        yield idx, ids.to(DEVICE), att.to(DEVICE), lab.to(DEVICE)


@torch.no_grad()
def predict(model, items, rows, id2lab, pad_id):
    model.eval()
    preds = [None] * len(items)
    for idx, ids, att, _ in batches(items, 64, False, None, pad_id):
        logits = model(input_ids=ids, attention_mask=att).logits.argmax(-1).cpu().numpy()
        for j, i in enumerate(idx):
            tags, prev = ["O"] * len(rows[i]["words"]), None
            for k, w in enumerate(items[i][2]):
                if w is not None and w != prev:
                    tags[w] = id2lab[int(logits[j, k])]
                prev = w
            preds[i] = tags
    return preds


def run_lr(lr, tok, data, labels, epochs, rng_seed):
    random.seed(rng_seed)
    np.random.seed(rng_seed)
    torch.manual_seed(rng_seed)
    lab2id = {l: i for i, l in enumerate(labels)}
    id2lab = dict(enumerate(labels))
    model = AutoModelForTokenClassification.from_pretrained(MODEL, num_labels=len(labels), id2label=id2lab,
                                                            label2id=lab2id).to(DEVICE)
    tr_items, dv_items, te_items = data["enc"]["train"], data["enc"]["dev"], data["enc"]["test"]
    steps = math.ceil(len(tr_items) / BATCH) * epochs
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.0)
    sched = get_linear_schedule_with_warmup(opt, 0, steps)
    rng = random.Random(rng_seed)
    hist, best = [], None
    for ep in range(1, epochs + 1):
        model.train()
        t0, tot = time.time(), 0.0
        for _, ids, att, lab in batches(tr_items, BATCH, True, rng, tok.pad_token_id):
            loss = model(input_ids=ids, attention_mask=att, labels=lab).loss
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            sched.step()
            opt.zero_grad()
            tot += loss.item()
        dv = f1([r["tags"] for r in data["dev"]], predict(model, dv_items, data["dev"], id2lab, tok.pad_token_id))
        te = f1([r["tags"] for r in data["test"]], predict(model, te_items, data["test"], id2lab, tok.pad_token_id))
        h = {"epoch": ep, "train_loss": tot / math.ceil(len(tr_items) / BATCH), "dev": dv, "test": te,
             "seconds": time.time() - t0}
        hist.append(h)
        if best is None or dv["f1"] > best["dev"]["f1"]:
            best = h
        log(f"lr={lr:g} epoch {ep}/{epochs}: loss={h['train_loss']:.4f} devF1={dv['f1']:.4f} "
            f"(test {te['f1']:.4f}) {h['seconds']:.0f}s; best dev ở epoch {best['epoch']}")
    del model
    if DEVICE == "mps":
        torch.mps.empty_cache()
    return {"lr": lr, "best_epoch": best["epoch"], "dev": best["dev"], "test": best["test"], "history": hist}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()
    data = {s: load(s) for s in ["train", "dev", "test"]}
    epochs = EPOCHS
    out = OUT
    if args.smoke:
        data["train"], data["dev"], data["test"] = data["train"][:300], data["dev"][:200], data["test"][:200]
        epochs, out = 1, OUT.with_name("e12_phoner_smoke.json")
    labels = sorted({t for r in data["train"] for t in r["tags"]} | {t for s in ["dev", "test"] for r in data[s] for t in r["tags"]})
    tok = AutoTokenizer.from_pretrained(MODEL, add_prefix_space=True)
    data["enc"], cuts = {}, {}
    for s in ["train", "dev", "test"]:
        data["enc"][s], cuts[s] = encode(tok, data[s], {l: i for i, l in enumerate(labels)})
    lens = [len(x[0]) for x in data["enc"]["train"]]
    log(f"thiết bị {DEVICE}; nhãn {labels}; câu {[len(data[s]) for s in ['train', 'dev', 'test']]}; "
        f"mảnh BPE/câu train: trung bình {np.mean(lens):.1f}, max {max(lens)}; câu bị cắt {cuts}")
    state = json.loads(out.read_text()) if out.exists() else {"runs": {}}
    state.update({"model": MODEL, "data": "PhoNER_COVID19 syllable", "labels": labels, "epochs": epochs,
                  "batch": BATCH, "seed": SEED, "device": DEVICE, "truncated": cuts,
                  "paper_test_f1": 0.9490})
    for lr in LRS:
        key = f"{lr:g}"
        if key in state["runs"]:
            log(f"lr={key} đã có kết quả, bỏ qua")
            continue
        t0 = time.time()
        state["runs"][key] = {**run_lr(lr, tok, data, labels, epochs, SEED), "minutes": (time.time() - t0) / 60}
        out.write_text(json.dumps(state, ensure_ascii=False, indent=1))
    best_lr = max(state["runs"], key=lambda k: state["runs"][k]["dev"]["f1"])
    state["selected"] = {"lr": best_lr, "dev_f1": state["runs"][best_lr]["dev"]["f1"],
                         "test_f1": state["runs"][best_lr]["test"]["f1"],
                         "best_epoch": state["runs"][best_lr]["best_epoch"]}
    out.write_text(json.dumps(state, ensure_ascii=False, indent=1))
    log("CHỌN theo dev:", state["selected"], "| bài báo: test F1 0,9490")


if __name__ == "__main__":
    main()
