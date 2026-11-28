"""E13 — tách từ văn bản gốc cho PhoBERT (M3) bằng pyvi.

PhoBERT được huấn luyện trên văn bản đã tách từ nhưng còn chữ hoa và dấu câu; cột `word` của corpus đã bỏ cả hai,
nên tách lại từ file gốc. Chạy trong .venv-exp (có pyvi, không cần torch):
  .venv-exp/bin/python src/experiments/run_e13_segment.py
Kết quả: src/system/models/bert_variants/phobert_text.txt.gz, mỗi dòng một bài theo thứ tự train + test.
Chạy tiếp được: nếu file đã đủ dòng thì bỏ qua.
"""
import gzip
import sys
import time
import unicodedata
from pathlib import Path

from pyvi import ViTokenizer

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t2v  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "sources/data/vntc/raw"
CORPUS = ROOT / "sources/data/vntc/processed/corpus.tsv.gz"
OUT = ROOT / "src/system/models/bert_variants/phobert_text.txt.gz"
FOLDERS = {"XH": "Chinh tri Xa hoi", "DS": "Doi song", "KH": "Khoa hoc", "KD": "Kinh doanh", "PL": "Phap luat",
           "SK": "Suc khoe", "TG": "The gioi", "TT": "The thao", "VH": "Van hoa", "VT": "Vi tinh"}
SPLIT_DIR = {"train": "Train_Full", "test": "Test_Full"}


def main():
    train, test = t2v.load_corpus(CORPUS)
    rows = train + test
    OUT.parent.mkdir(parents=True, exist_ok=True)
    if OUT.exists():
        with gzip.open(OUT, "rt", encoding="utf-8") as f:
            if sum(1 for _ in f) == len(rows):
                print("đã có đủ", len(rows), "dòng, bỏ qua")
                return
    tmp = OUT.with_suffix(".tmp.gz")
    t0 = time.time()
    with gzip.open(tmp, "wt", encoding="utf-8") as f:
        for i, r in enumerate(rows, 1):
            path = RAW / SPLIT_DIR[r["split"]] / FOLDERS[r["label"]] / r["file"]
            text = unicodedata.normalize("NFC", path.read_bytes().decode("utf-16"))
            # Gộp dòng: mỗi bài phải nằm trên đúng một dòng của file đầu ra.
            f.write(ViTokenizer.tokenize(" ".join(text.split())) + "\n")
            if i % 5000 == 0:
                print(f"{i}/{len(rows)} bài, {(time.time() - t0) / 60:.1f} phút", flush=True)
    tmp.rename(OUT)
    print("XONG", len(rows), "bài", f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
