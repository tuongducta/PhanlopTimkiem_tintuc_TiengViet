"""Tiến trình phân loại bằng BamiBERT fine-tune (E10), chạy bằng .venv-bert.

Ứng dụng Streamlit chạy trong .venv-exp (gensim) không có torch; thay vì cài torch vào đó, ứng dụng mở
tiến trình này một lần rồi trao đổi qua stdin/stdout, mỗi dòng một JSON:
  vào: {"text": "..."}   ra: {"proba": [[mã, xác_suất], ...], "ms": ...}  hoặc {"error": "..."}
Dòng đầu tiên in ra là {"ready": true, ...} sau khi nạp xong mô hình.
"""
import json
import sys
import time
import unicodedata
from pathlib import Path

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

ROOT = Path(__file__).resolve().parents[3]
CHECKPOINT = ROOT / "src/system/models/bamibert/finetune_seed1"
TOKENIZER = "Qualcomm-AI-Research/BamiBERT"
# Thứ tự nhãn lúc huấn luyện là sorted(mã VNTC) (run_bamibert.py); checkpoint chỉ lưu LABEL_0..9.
LABELS = sorted(["XH", "DS", "KH", "KD", "PL", "SK", "TG", "TT", "VH", "VT"])
MAX_LEN = 512


def main():
    # Chạy CPU: GPU của máy đã thiếu bộ nhớ khi fine-tune; một bài mỗi lần nên CPU vẫn đủ nhanh.
    torch.set_grad_enabled(False)
    tokenizer = AutoTokenizer.from_pretrained(TOKENIZER)
    model = AutoModelForSequenceClassification.from_pretrained(CHECKPOINT).eval()
    print(json.dumps({"ready": True, "labels": LABELS}), flush=True)
    for line in sys.stdin:
        try:
            t0 = time.perf_counter()
            text = unicodedata.normalize("NFC", json.loads(line)["text"])
            batch = tokenizer(text, truncation=True, max_length=MAX_LEN, return_tensors="pt")
            p = torch.softmax(model(**batch).logits[0], -1).tolist()
            out = {"proba": [[c, x] for c, x in zip(LABELS, p)], "ms": (time.perf_counter() - t0) * 1000,
                   "truncated": len(tokenizer(text)["input_ids"]) > MAX_LEN}
        except Exception as exc:  # trả lỗi về ứng dụng thay vì làm chết tiến trình
            out = {"error": repr(exc)}
        print(json.dumps(out), flush=True)


if __name__ == "__main__":
    main()
