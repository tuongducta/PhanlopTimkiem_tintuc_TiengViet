#!/usr/bin/env python3
"""Ghép các phần trong survey_bert/draft/ thành Survey_BERT_VN_News.md và .docx.

- Trích dẫn viết dạng [@key] hoặc [@key1; @key2], đánh số theo lần xuất hiện đầu tiên (IEEE).
- Danh mục tham khảo lấy từ refs.tsv, chỉ gồm tài liệu được trích dẫn.
- .docx dựng bằng pandoc với mẫu chữ của survey chính (reference.docx, chỉ đọc) để hai tài liệu cùng kiểu.

Chạy:  python3 livrables/survey_bert/draft/build.py
"""
import re
import subprocess
import sys
from pathlib import Path

DRAFT = Path(__file__).resolve().parent
OUT_MD = DRAFT.parent / "Survey_BERT_VN_News.md"
OUT_DOCX = DRAFT.parent / "Survey_BERT_VN_News.docx"
REFERENCE = DRAFT.parents[1] / "survey" / "draft" / "docx" / "reference.docx"
CITE = re.compile(r"\[(@[\w-]+(?:\s*;\s*@[\w-]+)*)\]")


def load_refs():
    refs = {}
    for line in (DRAFT / "refs.tsv").read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            key, text = line.split("\t", 1)
            refs[key.strip()] = text.strip()
    return refs


def main():
    refs = load_refs()
    parts = sorted(DRAFT.glob("[0-9][0-9]_*.md"))
    body = "\n\n".join(p.read_text(encoding="utf-8").rstrip() for p in parts)
    order, missing = {}, set()

    def number(m):
        nums = []
        for k in (k.strip().lstrip("@") for k in m.group(1).split(";")):
            if k not in refs:
                missing.add(k)
                continue
            order.setdefault(k, len(order) + 1)
            nums.append(order[k])
        return "[" + ", ".join(str(n) for n in sorted(set(nums))) + "]"

    body = CITE.sub(number, body)
    if missing:
        sys.exit(f"Khóa trích dẫn không có trong refs.tsv: {sorted(missing)}")
    refs_md = "\n\n".join(f"[{n}] {refs[k]}" for k, n in sorted(order.items(), key=lambda kv: kv[1]))
    out = body + "\n\n## Tài liệu tham khảo\n\n" + refs_md + "\n"
    OUT_MD.write_text(out, encoding="utf-8")
    cmd = ["pandoc", str(OUT_MD), "-f", "markdown", "-o", str(OUT_DOCX)]
    if REFERENCE.exists():
        cmd += ["--reference-doc", str(REFERENCE)]
    subprocess.run(cmd, check=True)
    unused = sorted(set(refs) - set(order))
    print(f"Đã ghi {OUT_MD.name}, {OUT_DOCX.name}: {len(parts)} phần, {len(order)} tài liệu, {len(out.split())} từ.")
    if unused:
        print(f"Tài liệu trong refs.tsv chưa được trích dẫn: {unused}")


if __name__ == "__main__":
    main()
