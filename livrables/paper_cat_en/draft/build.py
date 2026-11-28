#!/usr/bin/env python3
"""Bản tiếng Anh của bài Trans2Vec-CAT (dịch từ livrables/paper_cat/draft). Cách build giống bản tiếng Việt:

- Trích dẫn [@key] được đánh số theo lần xuất hiện đầu tiên (IEEE), danh mục lấy từ refs.tsv.
- Công thức viết dạng $...$ / $$...$$; pandoc chuyển thành công thức Word (OMML) để sửa được trong Word.
- Bố cục: tiêu đề và tóm tắt một cột, thân bài hai cột. Word chỉ đổi số cột theo từng section,
  nên bản nháp đánh dấu chỗ kết thúc section bằng <!-- docx:section-end cols=N -->
  (N là số cột của section vừa kết thúc). Dùng để cho bảng rộng trải hết bề ngang, như table* của LaTeX.
- Mẫu chữ lấy từ reference.docx của survey (chỉ đọc), rồi thu nhỏ cỡ chữ cho hợp khổ hai cột.

Chạy:  python3 livrables/paper_cat_en/draft/build.py
"""
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

DRAFT = Path(__file__).resolve().parent
ROOT = DRAFT.parent
OUT_MD = ROOT / "Paper_Trans2Vec_CAT_EN.md"
OUT_DOCX = ROOT / "Paper_Trans2Vec_CAT_EN.docx"
SURVEY_REF = ROOT.parent / "survey" / "draft" / "docx" / "reference.docx"
CITE = re.compile(r"\[(@[\w-]+(?:\s*;\s*@[\w-]+)*)\]")
MARK = re.compile(r"<!--\s*docx:section-end cols=(\d)\s*-->")

# Trang A4, lề 2 cm, khoảng cách giữa hai cột 0,6 cm (đơn vị twip: 1 cm = 567).
PAGE = ('<w:footerReference r:id="rIdFooter1" w:type="default" />'
        '<w:pgSz w:h="16838" w:w="11906" />'
        '<w:pgMar w:bottom="1134" w:footer="567" w:gutter="0" w:header="567" '
        'w:left="1134" w:right="1134" w:top="1134" />')


def sect_pr(cols, first=False):
    # Section đầu bắt đầu ở trang mới; các section sau nối tiếp trên cùng trang.
    kind = "" if first else '<w:type w:val="continuous" />'
    return f'<w:sectPr>{PAGE}{kind}<w:cols w:num="{cols}" w:space="340" /></w:sectPr>'


def load_refs():
    refs = {}
    for line in (DRAFT / "refs.tsv").read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            key, text = line.split("\t", 1)
            refs[key.strip()] = text.strip()
    return refs


def patch_style(xml, sid, fn):
    m = re.search(r'<w:style [^>]*w:styleId="%s">.*?</w:style>' % sid, xml, re.S)
    return xml if not m else xml[: m.start()] + fn(m.group(0)) + xml[m.end():]


def set_size(block, half_points):
    block = re.sub(r'<w:sz w:val="\d+" />\s*<w:szCs w:val="\d+" />',
                   f'<w:sz w:val="{half_points}" /><w:szCs w:val="{half_points}" />', block)
    return block


def make_reference(path):
    """Mẫu của survey dùng chữ 13pt, giãn dòng 1,3; khổ hai cột cần chữ 11pt, giãn dòng gần 1."""
    with zipfile.ZipFile(SURVEY_REF) as z:
        files = {n: z.read(n) for n in z.namelist()}
    s = files["word/styles.xml"].decode("utf-8")
    s = re.sub(r'(<w:rPrDefault>.*?)<w:sz w:val="\d+" />\s*<w:szCs w:val="\d+" />',
               r'\1<w:sz w:val="22" /><w:szCs w:val="22" />', s, count=1, flags=re.S)
    for sid in ("BodyText", "FirstParagraph", "Abstract"):
        s = patch_style(s, sid, lambda b: b.replace('w:after="120" w:line="312"', 'w:after="60" w:line="252"'))
    s = patch_style(s, "Title", lambda b: set_size(b, 30))
    s = patch_style(s, "Heading2", lambda b: set_size(b, 24).replace('w:before="240" w:after="120"',
                                                                     'w:before="180" w:after="80"'))
    s = patch_style(s, "Heading3", lambda b: set_size(b, 22).replace('w:before="200" w:after="80"',
                                                                     'w:before="120" w:after="60"'))
    files["word/styles.xml"] = s.encode("utf-8")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for n, data in files.items():
            z.writestr(n, data)


def small_tables(xml):
    """Chữ trong bảng 9pt để bảng vừa một cột."""
    def shrink(tbl):
        t = tbl.group(0)
        t = re.sub(r"<w:r>(?!<w:rPr>)", '<w:r><w:rPr><w:sz w:val="18" /><w:szCs w:val="18" /></w:rPr>', t)
        return re.sub(r"<w:r><w:rPr>(?!<w:sz)", '<w:r><w:rPr><w:sz w:val="18" /><w:szCs w:val="18" />', t)
    return re.sub(r"<w:tbl>.*?</w:tbl>", shrink, xml, flags=re.S)


def postprocess(docx):
    with zipfile.ZipFile(docx) as z:
        files = {n: z.read(n) for n in z.namelist()}
    xml = files["word/document.xml"].decode("utf-8")
    # Section cuối (thân bài) hai cột; thay sectPr pandoc sinh ra bằng bản có số cột.
    # Chỉ thay sectPr cuối cùng (cấp body); các sectPr giữa bài là dấu ngắt section, phải giữ nguyên.
    start = xml.rfind("<w:sectPr>")
    end = xml.index("</w:sectPr>", start) + len("</w:sectPr>")
    xml = xml[:start] + sect_pr(2) + xml[end:]
    files["word/document.xml"] = small_tables(xml).encode("utf-8")
    with zipfile.ZipFile(docx, "w", zipfile.ZIP_DEFLATED) as z:
        for n, data in files.items():
            z.writestr(n, data)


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
    full = body + "\n\n## References\n\n" + refs_md + "\n"

    # Bản .md để đọc: bỏ dấu section. Bản cho Word: đổi dấu thành đoạn chứa sectPr.
    OUT_MD.write_text(re.sub(r"\n?" + MARK.pattern + r"\n?", "\n", full), encoding="utf-8")
    seen = [0]

    def to_openxml(m):
        seen[0] += 1
        return f"\n```{{=openxml}}\n<w:p><w:pPr>{sect_pr(int(m.group(1)), seen[0] == 1)}</w:pPr></w:p>\n```\n"

    with tempfile.TemporaryDirectory() as tmp:
        src, ref = Path(tmp) / "paper.md", Path(tmp) / "reference.docx"
        src.write_text(MARK.sub(to_openxml, full), encoding="utf-8")
        make_reference(ref)
        subprocess.run(["pandoc", str(src), "-f", "markdown", "-o", str(OUT_DOCX), "--reference-doc", str(ref)],
                       check=True)
    postprocess(OUT_DOCX)
    unused = sorted(set(refs) - set(order))
    print(f"Đã ghi {OUT_MD.name}, {OUT_DOCX.name}: {len(parts)} phần, {len(order)} tài liệu, {seen[0]} ngắt section.")
    if unused:
        print(f"Chưa trích dẫn: {unused}")


if __name__ == "__main__":
    main()
