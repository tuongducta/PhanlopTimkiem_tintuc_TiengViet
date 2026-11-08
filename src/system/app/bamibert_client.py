"""Gọi tiến trình bamibert_worker.py (chạy bằng .venv-bert) để thêm BamiBERT vào trang Phân loại.

Mọi lỗi (thiếu .venv-bert, thiếu checkpoint, tiến trình chết) đều trả None để trang vẫn chạy như cũ
với các mô hình Trans2Vec.
"""
import json
import subprocess
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PYTHON = ROOT / ".venv-bert/bin/python"
WORKER = Path(__file__).resolve().parent / "bamibert_worker.py"
CHECKPOINT = ROOT / "src/system/models/bamibert/finetune_seed1"
RESULTS = ROOT / "src/experiments/results/bamibert.json"


class BamiBERT:
    kind = "bamibert"
    name = "BamiBERT fine-tune (đối chiếu)"
    note = "Encoder 2026, fine-tune dừng ở epoch 2, đọc văn bản thô, không tách từ"

    def __init__(self):
        self.proc, self.f1, self.error = None, None, None
        self.lock = threading.Lock()  # nhiều phiên Streamlit dùng chung một tiến trình
        if not (PYTHON.exists() and CHECKPOINT.exists() and RESULTS.exists()):
            self.error = "thiếu .venv-bert, checkpoint hoặc bamibert.json"
            return
        res = json.loads(RESULTS.read_text()).get("finetune_seed1_512")
        if not res:
            self.error = "bamibert.json chưa có kết quả fine-tune"
            return
        self.f1 = res["macro_f1"]
        try:
            self.proc = subprocess.Popen([str(PYTHON), str(WORKER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                         stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
            if not json.loads(self.proc.stdout.readline() or "{}").get("ready"):
                self._fail("tiến trình không nạp được mô hình")
        except Exception as exc:
            self._fail(repr(exc))

    def _fail(self, msg):
        self.error = msg
        if self.proc:
            self.proc.kill()
        self.proc = None

    @property
    def ok(self):
        return self.proc is not None and self.proc.poll() is None

    def predict(self, text, cat_name):
        """Trả dict cùng dạng với Classifier.predict()["models"][i], hoặc None nếu không chạy được."""
        if not self.ok:
            return None
        with self.lock:
            try:
                self.proc.stdin.write(json.dumps({"text": text}, ensure_ascii=False) + "\n")
                self.proc.stdin.flush()
                out = json.loads(self.proc.stdout.readline() or "{}")
            except Exception as exc:
                self._fail(repr(exc))
                return None
        if "proba" not in out:
            return None
        proba = sorted(out["proba"], key=lambda x: -x[1])
        return {"kind": self.kind, "name": self.name, "note": self.note, "run": None, "f1": self.f1,
                "improved": False, "external": True, "ms": out["ms"], "truncated": out["truncated"],
                "proba": [(c, cat_name.get(c, c), float(x)) for c, x in proba]}
