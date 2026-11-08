#!/usr/bin/env python3
"""Ghép báo cáo môn Hệ CSDL nâng cao từ report_db/draft/ thành .md rồi xuất .docx.

Bố cục (v3, 08/11/2026): trang 1 để trống cho bìa; phần đầu không đánh số trang gồm Mục lục,
Danh mục bảng, Danh mục hình, Danh mục từ viết tắt (draft/00_viet_tat.md); thân bài từ Chương 1
(draft/01_… trở đi) đánh số trang từ 1; cuối là Tài liệu tham khảo.

- Trích dẫn viết dạng [@key] hoặc [@key1; @key2]; số thứ tự theo lần xuất hiện đầu tiên (IEEE);
  danh mục lấy từ draft/refs.tsv, chỉ gồm tài liệu được trích dẫn.
- Chú thích bảng viết ngay SAU bảng: "**Bảng 2.1.** …". Chú thích hình là chú thích của ảnh
  (pandoc đặt dưới ảnh). Hai danh mục là trường TOC lọc theo style "Table Caption", "Image Caption".
- Một phông duy nhất Times New Roman (cả mã nguồn), A4, lề trên/dưới/phải 2 cm, trái 3 cm.

Chạy (từ thư mục gốc dự án):  python3 livrables/report_db/build.py [--word]
  --word: mở bằng Microsoft Word để cập nhật mục lục và hai danh mục, lưu lại .docx, xuất PDF.
Hình: chạy trước  .venv-exp/bin/python livrables/report_db/make_figures.py
"""
import importlib.util
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DRAFT = HERE / "draft"
OUT_MD = HERE / "BaoCao_CSDL_Trans2Vec.md"
OUT_DOCX = HERE / "BaoCao_CSDL_Trans2Vec.docx"
OUT_PDF = HERE / "BaoCao_CSDL_Trans2Vec.pdf"
REF_DOCX = HERE / "reference.docx"
ABBR = DRAFT / "00_viet_tat.md"
CITE = re.compile(r"\[(@[\w-]+(?:\s*;\s*@[\w-]+)*)\]")
TABLE_CAP = re.compile(r"^\*\*(Bảng \d+\.\d+\.)\*\*\s*(.+)$", re.M)

spec = importlib.util.spec_from_file_location("survey_docx", HERE.parent / "survey/draft/docx/build_docx.py")
survey_docx = importlib.util.module_from_spec(spec)
spec.loader.exec_module(survey_docx)
TNR, HEAD = survey_docx.TNR, survey_docx.HEAD_COLOR
PG = '<w:pgSz w:w="11906" w:h="16838" /><w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1701" w:header="567" w:footer="567" w:gutter="0" />'


def load_refs():
    refs = {}
    for line in (DRAFT / "refs.tsv").read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            key, text = line.split("\t", 1)
            refs[key.strip()] = text.strip()
    return refs


def build_md():
    refs = load_refs()
    chapters = [p for p in sorted(DRAFT.glob("[0-9][0-9]_*.md")) if p != ABBR]
    body = "\n\n".join(p.read_text(encoding="utf-8").rstrip() for p in chapters)
    order, missing = {}, set()

    def number(m):
        nums = []
        for k in (k.strip().lstrip("@") for k in m.group(1).split(";")):
            if k not in refs:
                missing.add(k)
                continue
            nums.append(order.setdefault(k, len(order) + 1))
        return "[" + ", ".join(str(n) for n in sorted(set(nums))) + "]"

    body = CITE.sub(number, body)
    if missing:
        sys.exit(f"Khóa trích dẫn không có trong refs.tsv: {sorted(missing)}")
    ref_lines = [f"[{n}] {refs[k]}" for k, n in sorted(order.items(), key=lambda kv: kv[1])]
    body += "\n\n## Tài liệu tham khảo\n\n" + "\n\n".join(ref_lines) + "\n"
    abbr = ABBR.read_text(encoding="utf-8").strip()
    OUT_MD.write_text("## Danh mục từ viết tắt\n\n" + abbr + "\n\n" + body, encoding="utf-8")
    check_numbering(body)
    unused = sorted(set(refs) - set(order))
    print(f"Đã ghi {OUT_MD.name}: {len(chapters)} chương, {len(order)} tài liệu, {len(body.split())} từ.")
    if unused:
        print(f"Tài liệu trong refs.tsv chưa được trích dẫn: {unused}")
    return body, abbr


def check_numbering(body):
    """Mọi "Bảng/Hình/Mục x.y" được nhắc tới phải tồn tại; bảng, hình đánh số liên tục trong chương."""
    tables = re.findall(r"^\*\*Bảng (\d+\.\d+)\.\*\*", body, re.M)
    figures = re.findall(r"^!\[Hình (\d+\.\d+)\.", body, re.M)
    sections = set(re.findall(r"^#{3,4} (\d+(?:\.\d+)+) ", body, re.M))
    problems = []
    for kind, nums in [("Bảng", tables), ("Hình", figures)]:
        for prev, cur in zip(["0.0"] + nums, nums):
            (pc, pn), (cc, cn) = map(int, prev.split(".")), map(int, cur.split("."))
            if not ((cc == pc and cn == pn + 1) or (cc > pc and cn == 1)):
                problems.append(f"{kind} {cur} không nối tiếp {prev}")
        refs = set(re.findall(rf"{kind} (\d+\.\d+)(?!\.\d)", re.sub(r"^(\*\*Bảng|!\[Hình) .*$", "", body, flags=re.M)))
        problems += [f"Nhắc tới {kind} {r} nhưng không có" for r in sorted(refs - set(nums))]
        problems += [f"{kind} {n} không được nhắc tới trong bài" for n in nums if n not in refs]
    for r in sorted(set(re.findall(r"Mục (\d+(?:\.\d+)+)", body))):
        if r not in sections:
            problems.append(f"Nhắc tới Mục {r} nhưng không có")
    if problems:
        print("CẢNH BÁO đánh số:\n  " + "\n  ".join(problems))


# ------------------------------------------------------------------ Word
def field(instr, placeholder):
    return ('<w:p><w:r><w:fldChar w:fldCharType="begin" w:dirty="true" /></w:r>'
            f'<w:r><w:instrText xml:space="preserve"> {instr} </w:instrText></w:r>'
            '<w:r><w:fldChar w:fldCharType="separate" /></w:r>'
            f'<w:r><w:t>{placeholder}</w:t></w:r><w:r><w:fldChar w:fldCharType="end" /></w:r></w:p>')


def front_title(text, page_break=True):
    br = '<w:pageBreakBefore />' if page_break else ''
    return f'<w:p><w:pPr><w:pStyle w:val="FrontTitle" />{br}</w:pPr><w:r><w:t>{text}</w:t></w:r></w:p>'


def raw(xml):
    return "\n```{=openxml}\n" + xml + "\n```\n"


def widen(text, least=11):
    """Cột hẹp nhất cũng đủ cho "Bước", "E-DB1" khỏi bị ngắt giữa chữ (pandoc chia cột theo số dấu '-')."""
    return re.sub(r"^\|(-+\|)+$", lambda m: "|" + "|".join("-" * max(least, len(c)) for c in m.group(0).strip("|").split("|")) + "|",
                  text, flags=re.M)


def docx_markdown(body, abbr):
    hint = "Mở bằng Word: chuột phải, chọn Update Field để cập nhật."
    front = (
        '<w:p><w:r><w:br w:type="page" /></w:r></w:p>'  # trang 1 để trống cho bìa
        + front_title("MỤC LỤC", False) + field(r'TOC \o "1-3" \h \z \u', hint)
        + front_title("DANH MỤC BẢNG") + field(r'TOC \h \z \t "Table Caption,1"', hint)
        + '<w:p />' + front_title("DANH MỤC HÌNH", False) + field(r'TOC \h \z \t "Image Caption,1"', hint)
        + front_title("DANH MỤC TỪ VIẾT TẮT"))
    # Kết thúc section phần đầu: không có chân trang nên không hiện số trang.
    end_front = f'<w:p><w:pPr><w:sectPr>{PG}</w:sectPr></w:pPr></w:p>'
    body = TABLE_CAP.sub(lambda m: f'::: {{custom-style="Table Caption"}}\n{m.group(1)} {m.group(2)}\n:::', body)
    body = widen(survey_docx.size_table_columns(body))
    abbr = widen(survey_docx.size_table_columns(abbr))
    return "---\nlang: vi-VN\n---\n\n" + raw(front) + "\n" + abbr + "\n" + raw(end_front) + "\n" + body


def patch_reference():
    """Mẫu của survey + những gì báo cáo cần thêm: một phông, chú thích, tiêu đề phần đầu, số trang từ 1."""
    survey_docx.REF = REF_DOCX  # dựng vào report_db/, không ghi đè mẫu của survey
    survey_docx.make_reference()
    with zipfile.ZipFile(REF_DOCX) as z:
        files = {n: z.read(n) for n in z.namelist()}
    s = files["word/styles.xml"].decode("utf-8")
    ps, sr, sp = survey_docx.patch_style, survey_docx.set_rpr, survey_docx.set_ppr
    # Mã nguồn cũng dùng Times New Roman (yêu cầu một phông cho toàn bài)
    s = ps(s, "VerbatimChar", lambda b: sr(b, 24))
    s = ps(s, "SourceCode", lambda b: sr(sp(b, '<w:wordWrap w:val="off" /><w:spacing w:before="60" w:after="60" w:line="240" w:lineRule="auto" />'
                                             '<w:shd w:val="clear" w:color="auto" w:fill="F2F2F2" />'), 22))
    cap = ('<w:keepLines /><w:spacing w:before="60" w:after="240" w:line="264" w:lineRule="auto" />'
           '<w:jc w:val="center" />')
    for sid in ["TableCaption", "ImageCaption"]:
        s = ps(s, sid, lambda b: sr(sp(b, cap), 24).replace("<w:rPr>", "<w:rPr><w:i /><w:iCs />", 1))
    for sid in ["Figure", "CaptionedFigure"]:
        if f'w:styleId="{sid}"' in s:
            s = ps(s, sid, lambda b: sp(b, '<w:keepNext /><w:spacing w:before="120" w:after="0" /><w:jc w:val="center" />'))
    # Mục lục và hai danh mục: giãn dòng đơn để Mục lục đủ ba cấp vẫn vừa một trang.
    for sid, name, ind in [("TOC1", "toc 1", 0), ("TOC2", "toc 2", 260), ("TOC3", "toc 3", 520), ("TableofFigures", "table of figures", 0)]:
        s = s.replace("</w:styles>",
            f'<w:style w:type="paragraph" w:styleId="{sid}"><w:name w:val="{name}" /><w:basedOn w:val="Normal" />'
            f'<w:next w:val="Normal" /><w:uiPriority w:val="39" /><w:unhideWhenUsed />'
            f'<w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9061" /></w:tabs>'
            f'<w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto" /><w:ind w:left="{ind}" /></w:pPr>'
            f'<w:rPr>{TNR}<w:sz w:val="24" /><w:szCs w:val="24" /></w:rPr></w:style></w:styles>')
    s = s.replace("</w:styles>",
        '<w:style w:type="paragraph" w:customStyle="1" w:styleId="FrontTitle"><w:name w:val="Front Title" />'
        '<w:basedOn w:val="Normal" /><w:pPr><w:keepNext /><w:spacing w:before="0" w:after="360" /><w:jc w:val="center" /></w:pPr>'
        f'<w:rPr>{TNR}<w:b /><w:bCs /><w:color w:val="{HEAD}" /><w:sz w:val="32" /><w:szCs w:val="32" /></w:rPr></w:style></w:styles>')
    files["word/styles.xml"] = s.encode("utf-8")
    d = files["word/document.xml"].decode("utf-8")
    d = d.replace('w:gutter="0" /></w:sectPr>', 'w:gutter="0" /><w:pgNumType w:start="1" /></w:sectPr>')
    files["word/document.xml"] = d.encode("utf-8")
    with zipfile.ZipFile(REF_DOCX, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            z.writestr(name, data)


def postprocess():
    with zipfile.ZipFile(OUT_DOCX) as z:
        files = {n: z.read(n) for n in z.namelist()}
    d = files["word/document.xml"].decode("utf-8")
    # Chương 1 mở section mới (đã sang trang), nên bỏ "sang trang trước" để không sinh trang trắng.
    i = d.index("<w:sectPr>")
    j = d.index('<w:pStyle w:val="Heading1" />', i)
    j += len('<w:pStyle w:val="Heading1" />')
    d = d[:j] + '<w:pageBreakBefore w:val="0" />' + d[j:]
    files["word/document.xml"] = d.encode("utf-8")
    # Một phông: ký tự đầu dòng của pandoc dùng Symbol/Wingdings/Courier New, theme dùng Aptos.
    n = files["word/numbering.xml"].decode("utf-8")
    n = re.sub(r'<w:rFonts [^>]*/>', TNR.replace(" />", "/>"), n)
    n = re.sub(r'(<w:lvl w:ilvl="(\d)"[^>]*>(?:(?!</w:lvl>).)*?<w:lvlText w:val=")[\uf000-\uf0ff o§]?(")',
               lambda m: m.group(1) + ("•" if m.group(2) in "0369" else "–" if m.group(2) in "147" else "◦") + m.group(3), n, flags=re.S)
    lvl_rpr = "<w:rPr>" + TNR + "</w:rPr></w:lvl>"
    n = re.sub(r"(<w:lvl [^>]*>(?:(?!<w:rPr>|</w:lvl>).)*)</w:lvl>", lambda m: m.group(1) + lvl_rpr, n, flags=re.S)
    files["word/numbering.xml"] = n.encode("utf-8")
    t = files["word/theme/theme1.xml"].decode("utf-8")
    t = re.sub(r'<a:latin typeface="[^"]*"', '<a:latin typeface="Times New Roman"', t)
    t = re.sub(r'(<a:font script="\w+" typeface=")[^"]*"', r'\1Times New Roman"', t)  # gồm cả script="Viet" (Arial)
    files["word/theme/theme1.xml"] = t.encode("utf-8")
    st = files["word/settings.xml"].decode("utf-8")
    if "<w:updateFields" not in st:  # Word hỏi cập nhật mục lục và hai danh mục khi mở
        st = st.replace("</w:settings>", '<w:updateFields w:val="true" /></w:settings>')
    files["word/settings.xml"] = st.encode("utf-8")
    with zipfile.ZipFile(OUT_DOCX, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            z.writestr(name, data)


def build_docx(body, abbr):
    patch_reference()
    md = HERE / "_report_for_docx.md"
    md.write_text(docx_markdown(body, abbr), encoding="utf-8")
    subprocess.run([
        "pandoc", str(md),
        "-f", "markdown-subscript-superscript-fancy_lists+lists_without_preceding_blankline",
        "-o", str(OUT_DOCX), "--reference-doc", str(REF_DOCX),
        "--shift-heading-level-by=-1",
        "--resource-path", str(HERE),  # ảnh trong report_db/figures/
    ], check=True)
    md.unlink()
    postprocess()
    print(f"Đã ghi {OUT_DOCX.name} ({OUT_DOCX.stat().st_size // 1024} KB)")


def word_update():
    """Cập nhật mọi trường TOC bằng Word, lưu đè .docx và xuất .pdf (Word chỉ ghi được trong container của nó)."""
    w = Path.home() / "Library/Containers/com.microsoft.Word/Data"
    tmp_docx, tmp_pdf = w / "report_db_build.docx", w / "report_db_build.pdf"
    shutil.copy(OUT_DOCX, tmp_docx)
    survey_docx.strip_update_fields(tmp_docx)  # hộp thoại "update fields?" chặn AppleScript
    tmp_pdf.unlink(missing_ok=True)
    script = f'''
with timeout of 600 seconds
tell application "Microsoft Word"
    open POSIX file "{tmp_docx}"
    set t to 0
    repeat while (count of documents) = 0 and t < 30
        delay 1
        set t to t + 1
    end repeat
    set d to active document
    repeat with i from 1 to (count of tables of contents of d)
        update (table of contents i of d)
    end repeat
    save d
    save as d file name "{tmp_pdf}" file format format PDF
    close d saving no
end tell
end timeout'''
    subprocess.run(["osascript", "-e", script], check=True)
    shutil.copy(tmp_docx, OUT_DOCX)
    shutil.copy(tmp_pdf, OUT_PDF)
    pages = subprocess.run(["osascript", "-l", "JavaScript", "-e",
                            f"ObjC.import('PDFKit'); $.PDFDocument.alloc.initWithURL($.NSURL.fileURLWithPath('{OUT_PDF}')).pageCount"],
                           capture_output=True, text=True, check=True).stdout.strip()
    print(f"Word đã cập nhật mục lục; {OUT_PDF.name}: {pages} trang")


if __name__ == "__main__":
    build_docx(*build_md())
    if "--word" in sys.argv:
        word_update()
