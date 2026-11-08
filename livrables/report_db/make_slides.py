"""Dựng CSDL_TrinhBay.pptx. Số thực nghiệm đọc thẳng từ JSON kết quả để slide không lệch với số đo.

Chạy bằng Python có python-pptx: python3 livrables/report_db/make_slides.py
"""
import json
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_MARKER_STYLE, XL_TICK_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
RES = HERE.parents[1] / "src/system/bench/results"
pg = json.loads((RES / "edb7_postgres.json").read_text())
pg_mem = json.loads((RES / "edb7_q4_more_memory.json").read_text())
es = json.loads((RES / "edb8_elastic.json").read_text())

rgb = RGBColor.from_string
INK, NAVY, ORANGE, GREY, TINT, RULE, PEACH, MUTED, WHITE = map(
    rgb, ["1E2733", "17305C", "D9531E", "8C98A6", "EEF2F7", "C8D3E0", "F4B79E", "5A6675", "FFFFFF"])
HEAD, BODY = "Cambria", "Calibri"
L, W, TOP = 0.6, 12.13, 1.5


def num(x, d=2):
    """Quy ước của dự án: thập phân dùng dấu phẩy, hàng nghìn dùng dấu chấm."""
    return f"{x:,.{d}f}".replace(",", "#").replace(".", ",").replace("#", ".")


def pg_row(q, e):
    return next(r for r in pg["rows"] if r["query"] == q and r["engine"] == e)


def txt(e, q):
    return next(r for r in es["text"] if r["engine"] == e and r["query"] == q)


def vec(e, ef):
    return next(r for r in es["vector"] if r["engine"] == e and r["ef"] == ef)


def median(xs):
    return sorted(xs)[len(xs) // 2]


q4d = {"my": pg_row("Q4", "mariadb")["p50_ms"], "pg": pg_row("Q4", "postgres")["p50_ms"]}
q4m = {"my": median(pg_mem["ms_sorted"]["mariadb"]), "pg": median(pg_mem["ms_sorted"]["postgres"])}
q5 = {"my": pg_row("Q5", "mariadb")["p50_ms"], "pg": pg_row("Q5", "postgres")["p50_ms"]}
# Câu chữ của slide 11 và 15 cũng tính từ JSON, để đo lại không còn sót số cũ trong lời.
q2 = {"my": pg_row("Q2", "mariadb")["p50_ms"], "pg": pg_row("Q2", "postgres")["p50_ms"]}
lookup_max = max(pg_row(q, e)["p50_ms"] for q in ["Q1", "Q2", "Q3"] for e in ["mariadb", "postgres"])
lookup_cap = "0,5" if lookup_max < .5 else "1"
rtt = {e: pg["baseline_select1"][e]["p50_ms"] for e in ["mariadb", "postgres"]}
rtt_txt = "–".join(sorted({num(v) for v in rtt.values()}))  # "0,23" hoặc "0,23–0,24"
gb = {e: sum(pg["sizes"][k].values()) / 1e9 for e, k in [("my", "mariadb_bytes"), ("pg", "postgres_bytes")]}
MH, EH, MS = "manticore-http", "elastic-http", "manticore-sql"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
# Sửa theme gốc để phông và màu đổi được ở một chỗ khi chỉnh tiếp trên PowerPoint.
for rel in prs.slide_master.part.rels.values():
    if rel.reltype.endswith("/theme"):
        part = rel.target_part
        part._blob = part.blob.replace(b'<a:latin typeface="Calibri"/>', f'<a:latin typeface="{BODY}"/>'.encode())
LAYOUT = prs.slide_layouts[5]  # Title Only
for ph in list(LAYOUT.placeholders):
    if ph.placeholder_format.type != 1 and ph.placeholder_format.idx != 0:
        ph._element.getparent().remove(ph._element)
lt = LAYOUT.placeholders[0]
lt.left, lt.top, lt.width, lt.height = Inches(L), Inches(0.4), Inches(W), Inches(0.9)
for ph in list(prs.slide_master.placeholders):
    if ph.placeholder_format.idx in (10, 11, 12) or ph.placeholder_format.type in (13, 15, 16):
        ph._element.getparent().remove(ph._element)


def text(s, content, x, y, w, h, size=15, color=INK, bold=False, font=BODY, anchor=MSO_ANCHOR.TOP, bullets=False, name=None):
    """content: chuỗi, hoặc danh sách đoạn; mỗi đoạn là chuỗi hoặc (chuỗi, đậm)."""
    b = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        b.name = name
    tf = b.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    paras = content if isinstance(content, list) else [content]
    for i, para in enumerate(paras):
        t, bd = para if isinstance(para, tuple) else (para, bold)
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        r = p.add_run()
        r.text = t
        r.font.size, r.font.bold, r.font.name = Pt(size), bd, font
        r.font.color.rgb = color
        if bullets:
            p.space_after = Pt(7)
            pPr = p._p.get_or_add_pPr()
            pPr.set("marL", "200000")
            pPr.set("indent", "-200000")
            bu = pPr.makeelement(qn("a:buChar"), {"char": "•"})
            pPr.append(bu)
    return b


def card(s, x, y, w, h, color=TINT):
    c = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    c.adjustments[0] = min(0.08 / min(w, h), 0.5)
    c.fill.solid()
    c.fill.fore_color.rgb = color
    c.line.fill.background()
    c.shadow.inherit = False
    return c


def dot(s, label, x, y, color=NAVY, d=0.56):
    c = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    c.fill.solid()
    c.fill.fore_color.rgb = color
    c.line.fill.background()
    c.shadow.inherit = False
    tf = c.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = str(label)
    r.font.size, r.font.bold, r.font.name = Pt(16), True, BODY
    r.font.color.rgb = WHITE


def slide(title, notes, dark=False):
    s = prs.slides.add_slide(LAYOUT)
    t = s.shapes.title
    t.text = title
    p = t.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    t.text_frame.vertical_anchor = MSO_ANCHOR.BOTTOM if dark else MSO_ANCHOR.MIDDLE
    t.text_frame.margin_left = t.text_frame.margin_right = 0
    r = p.runs[0]
    r.font.bold, r.font.name = True, HEAD
    r.font.size = Pt(40 if dark else 34)
    r.font.color.rgb = WHITE if dark else NAVY
    s.notes_slide.notes_text_frame.text = notes
    if dark:
        t.left, t.top, t.width, t.height = Inches(0.8), Inches(2.0), Inches(11.7), Inches(2.1)
        s.background.fill.solid()
        s.background.fill.fore_color.rgb = NAVY
    else:
        text(s, "Hệ cơ sở dữ liệu nâng cao · HUTECH", L, 7.0, 6, 0.3, 11, MUTED)
        n = text(s, "", 12.03, 7.0, 0.7, 0.3, 11, MUTED)
        par = n.text_frame.paragraphs[0]
        par.alignment = PP_ALIGN.RIGHT
        run = par.runs[0]._r
        fld = run.makeelement(qn("a:fld"), {"id": "{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}", "type": "slidenum"})
        fld.append(run.find(qn("a:rPr")))
        tx = fld.makeelement(qn("a:t"), {})
        tx.text = str(len(prs.slides))
        fld.append(tx)
        run.getparent().replace(run, fld)
    return s


def table(s, rows, x, y, col_w, row_h=0.52, size=14, right_from=1, section_rows=(), bold_first=False):
    gf = s.shapes.add_table(len(rows), len(col_w), Inches(x), Inches(y), Inches(sum(col_w)), Inches(row_h * len(rows)))
    t = gf.table
    # Bỏ style mặc định để bảng không mang màu Office; màu nền đặt theo từng ô.
    t._tbl.tblPr.find(qn("a:tableStyleId")).text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"
    for j, w in enumerate(col_w):
        t.columns[j].width = Inches(w)
    for i, row in enumerate(rows):
        t.rows[i].height = Inches(row_h)
        for j, val in enumerate(row):
            c = t.cell(i, j)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.margin_left = c.margin_right = Inches(0.1)
            c.margin_top = c.margin_bottom = Inches(0.03)
            c.fill.solid()
            head, sec = i == 0, i in section_rows
            c.fill.fore_color.rgb = NAVY if head else TINT if (sec or i % 2 == 0) else WHITE
            p = c.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.RIGHT if j >= right_from else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = val
            r.font.size, r.font.name = Pt(size), BODY
            r.font.bold = head or sec or (bold_first and j == 0)
            r.font.color.rgb = WHITE if head else NAVY if (sec or (bold_first and j == 0)) else INK
    for i in section_rows:
        t.cell(i, 0).merge(t.cell(i, len(col_w) - 1))
    return t


def chart(s, kind, title, cats, series, colors, x, y, w, h, vmin=0, vmax=None, major=None, fmt="0", stacked_gap=70, cat_title=None):
    data = CategoryChartData()
    data.categories = cats
    for n, v in series:
        data.add_series(n, v)
    ch = s.shapes.add_chart(kind, Inches(x), Inches(y), Inches(w), Inches(h), data).chart
    ch.font.size, ch.font.name = Pt(13), BODY
    ch.font.color.rgb = INK
    ch.has_title = True
    ch.chart_title.text_frame.text = title
    r = ch.chart_title.text_frame.paragraphs[0].runs[0]
    r.font.size, r.font.bold = Pt(14), True
    ch.has_legend = True
    ch.legend.position = XL_LEGEND_POSITION.BOTTOM
    ch.legend.include_in_layout = False
    va, ca = ch.value_axis, ch.category_axis
    va.minimum_scale = vmin
    if vmax is not None:
        va.maximum_scale = vmax
    if major is not None:
        va.major_unit = major
    va.tick_labels.number_format, va.tick_labels.number_format_is_linked = fmt, False
    va.tick_labels.font.size = Pt(12)
    va.tick_labels.font.color.rgb = MUTED
    va.major_gridlines.format.line.color.rgb = RULE
    va.format.line.fill.background()
    ca.format.line.color.rgb = GREY
    ca.tick_labels.font.size = Pt(13)
    if cat_title:
        ca.has_title = True
        ca.axis_title.text_frame.text = cat_title
        ca.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(13)
        ca.axis_title.text_frame.paragraphs[0].runs[0].font.bold = False
    plot = ch.plots[0]
    if kind == XL_CHART_TYPE.LINE_MARKERS:
        for se, col in zip(plot.series, colors):
            se.format.line.color.rgb = col
            se.format.line.width = Pt(3)
            se.smooth = False
            se.marker.style = XL_MARKER_STYLE.CIRCLE
            se.marker.size = 9
            se.marker.format.fill.solid()
            se.marker.format.fill.fore_color.rgb = col
            se.marker.format.line.color.rgb = col
    else:
        plot.gap_width = stacked_gap
        for se, col in zip(plot.series, colors):
            se.format.fill.solid()
            se.format.fill.fore_color.rgb = col
    return ch


# 1
s = slide("MariaDB và Manticore Search cho hệ thống tin tức tiếng Việt", """MỞ ĐẦU (khoảng 1 phút)

Kính chào thầy/cô và các bạn. Em xin trình bày phần cơ sở dữ liệu của đề tài: hệ thống tìm kiếm và phân loại chuyên mục tin tức tiếng Việt với biểu diễn Trans2Vec.

Bài trình bày gồm bốn phần: mục tiêu đề tài; giới thiệu MariaDB, Manticore Search và vai trò của chúng trong dự án; dữ liệu; thực nghiệm so sánh thời gian truy vấn với PostgreSQL và Elasticsearch.

Chuyển ý: trước hết là mục tiêu đề tài.""", dark=True)
text(s, "Vai trò trong dự án và so sánh thời gian truy vấn với PostgreSQL, Elasticsearch", 0.8, 4.3, 11.2, 0.5, 20, WHITE)
text(s, "Môn Hệ cơ sở dữ liệu nâng cao · Sau đại học HUTECH · 10/2026", 0.8, 6.3, 11, 0.4, 14, RULE)

# 2
s = slide("Mục tiêu đề tài", """MỤC TIÊU ĐỀ TÀI (khoảng 1,5 phút)

Đề tài xây dựng hệ thống tìm kiếm và phân loại chuyên mục tin tức tiếng Việt. Bài báo được biểu diễn thành vector bằng Trans2Vec, phương pháp dựa trên tập phổ biến (FI – Frequent Itemset).

Ba mục tiêu:
- Phân loại: gán một bài báo vào một trong 10 chuyên mục.
- Tìm kiếm: theo từ khóa, theo vector, hoặc kết hợp cả hai (hybrid), kể cả khi người dùng gõ không dấu.
- Lưu trữ: giữ dữ liệu, mô hình và kết quả có ràng buộc toàn vẹn, truy vết được kết quả đến từ mô hình nào.

Phần môn cơ sở dữ liệu trả lời câu hỏi ở khung dưới: chọn hệ lưu trữ nào, và so với các hệ phổ biến khác thì thời gian truy vấn ra sao.

Chuyển ý: em giới thiệu hai hệ được chọn.""")
card(s, L, TOP, 4.9, 5.1, NAVY)
text(s, "Xây dựng hệ thống tìm kiếm và phân loại chuyên mục tin tức tiếng Việt với biểu diễn Trans2Vec, trên nền lưu trữ đủ tin cậy và đủ nhanh", L + .35, TOP + .4, 4.2, 3.1, 24, WHITE, font=HEAD)
text(s, "Corpus VNTC-10, ứng dụng Streamlit 4 trang", L + .35, TOP + 4.1, 4.2, .6, 14, RULE)
for i, (a, b) in enumerate([("Phân loại", "Gán bài báo vào 1 trong 10 chuyên mục"), ("Tìm kiếm", "Từ khóa, vector và hybrid; gõ có dấu hay không dấu đều tìm được"), ("Lưu trữ", "Ràng buộc toàn vẹn; truy vết được kết quả về đúng mô hình")]):
    y = TOP + .05 + i * 1.15
    dot(s, i + 1, 5.9, y)
    text(s, a, 6.7, y - .04, 6, .35, 18, NAVY, True)
    text(s, b, 6.7, y + .33, 6, .6)
card(s, 5.9, TOP + 3.6, 6.83, 1.5)
text(s, "Câu hỏi của phần CSDL", 6.15, TOP + 3.75, 6.3, .35, 15, NAVY, True)
text(s, "MariaDB và Manticore được dùng vào đâu, và nhanh hay chậm hơn PostgreSQL, Elasticsearch trên chính dữ liệu này?", 6.15, TOP + 4.12, 6.3, .85)


def intro(title, notes, color, lead, version, facts):
    s = slide(title, notes)
    card(s, L, TOP, 5.1, 5.06, color)
    text(s, lead, L + .35, TOP + .4, 4.4, 2.6, 24, WHITE, font=HEAD)
    text(s, version, L + .35, TOP + 3.45, 4.4, .75, 40, WHITE, True, HEAD, MSO_ANCHOR.BOTTOM)
    text(s, "phiên bản dùng trong dự án", L + .35, TOP + 4.25, 4.4, .4, 14, WHITE)
    for i, (a, b) in enumerate(facts):
        y = TOP + i * 1.3
        card(s, 6.0, y, 6.73, 1.14)
        dot(s, i + 1, 6.2, y + .29, color)
        text(s, a, 7.0, y + .14, 5.55, .33, 16, NAVY, True)
        text(s, b, 7.0, y + .48, 5.55, .56, 14)


intro("MariaDB: hệ quản trị CSDL quan hệ", """GIỚI THIỆU MARIADB (khoảng 1,5 phút)

MariaDB là hệ quản trị cơ sở dữ liệu quan hệ mã nguồn mở, tách nhánh từ MySQL năm 2009 do người sáng lập MySQL khởi xướng.

Bốn điểm chính:
- SQL và InnoDB: InnoDB là engine lưu trữ mặc định, có giao dịch ACID (Atomicity, Consistency, Isolation, Durability) và khóa ngoại.
- Dữ liệu bán cấu trúc: có hàm JSON và cột sinh (generated column).
- Vector: có kiểu VECTOR và chỉ mục MHNSW (MariaDB Hierarchical Navigable Small World).
- Tiếng Việt: có collation vietnamese_as_ci, phân biệt dấu thanh.

Dự án dùng bản 11.8.9.""", NAVY, "Hệ quan hệ mã nguồn mở, tách nhánh từ MySQL năm 2009", "11.8.9", [
    ("SQL và giao dịch ACID", "InnoDB: giao dịch, khóa ngoại, chỉ mục B+tree"),
    ("JSON và cột sinh", "Lưu tham số linh hoạt, chỉ mục trên giá trị tính sẵn"),
    ("Kiểu VECTOR", "Lưu vector và tìm gần nhất bằng chỉ mục MHNSW"),
    ("Collation tiếng Việt", "vietnamese_as_ci phân biệt dấu thanh: bàn ≠ bán")])
intro("Manticore Search: engine tìm kiếm", """GIỚI THIỆU MANTICORE SEARCH (khoảng 1,5 phút)

Manticore Search là engine tìm kiếm mã nguồn mở viết bằng C++, tách nhánh từ Sphinx Search năm 2017. Khác với hệ quan hệ, nó được thiết kế để tìm và xếp hạng văn bản.

Bốn điểm chính:
- Toàn văn: chỉ mục đảo và xếp hạng BM25 (Best Matching 25).
- Vector: chỉ mục HNSW (Hierarchical Navigable Small World) để tìm láng giềng gần nhất.
- Giao tiếp: nói giao thức MySQL nên dùng SQL và chung thư viện Python với MariaDB; cũng có HTTP JSON.
- Tùy biến ký tự: charset_table quy định ký tự nào thuộc từ, điều này quan trọng với tiếng Việt.

Dự án dùng bản 29.9.0.

Chuyển ý: tiếp theo là hai hệ nằm ở đâu trong kiến trúc.""", ORANGE, "Engine tìm kiếm mã nguồn mở viết bằng C++, tách nhánh từ Sphinx năm 2017", "29.9.0", [
    ("Tìm toàn văn BM25", "Chỉ mục đảo, xếp hạng theo độ liên quan"),
    ("Tìm vector HNSW", "Từ khóa và vector nằm cùng một bảng"),
    ("Giao thức MySQL", "Truy vấn bằng SQL qua cùng thư viện Python; có cả HTTP"),
    ("charset_table tùy chỉnh", "Giữ dấu và ký tự nối từ ghép: giá_vàng là một token")])

# 5
s = slide("Kiến trúc: MariaDB là gốc, Manticore là phái sinh", """VỊ TRÍ TRONG KIẾN TRÚC (khoảng 1,5 phút)

Sơ đồ đọc từ trái sang phải:
- Dữ liệu vào từ VNTC-10 và RSS (Really Simple Syndication) của 3 báo.
- Các script Python xử lý theo lô rồi ghi vào MariaDB.
- Script sync_manticore đọc MariaDB và dựng lại bảng news trong Manticore.
- Ứng dụng Streamlit đọc cả hai: Manticore để tìm kiếm, MariaDB để lấy chi tiết, đánh giá và ghi nhật ký.

Nguyên tắc: mọi dữ liệu trong Manticore đều dựng lại được từ MariaDB. Mất Manticore thì dựng lại, không mất dữ liệu.

Chuyển ý: em đi vào từng hệ.""")
pic = s.shapes.add_picture(str(HERE / "figures/fig_arch.png"), Inches(1.6), Inches(1.32), Inches(10.13), Inches(5.56))
pic._element.nvPicPr.cNvPr.set("descr", "Kiến trúc: VNTC-10 và RSS qua script Python vào MariaDB; sync_manticore dựng bảng news trong Manticore; Streamlit đọc cả hai")


def usage(title, notes, rows):
    s = slide(title, notes)
    table(s, [["Dùng tính năng gì", "Áp dụng vào đâu"], *rows], L, TOP, [4.3, 7.83], .6, 15, right_from=9, bold_first=True)


usage("MariaDB dùng vào đâu trong dự án", """MARIADB TRONG DỰ ÁN (khoảng 2 phút)

MariaDB giữ mọi dữ liệu gốc: 16 bảng và 5 view.

Đọc bảng theo từng dòng:
- InnoDB, khóa ngoại, giao dịch: bảng bài báo và transaction. Nạp theo lô, mỗi lô 1.000 bài là một giao dịch; lỗi giữa chừng thì hoàn tác lô đó. Transaction ở đây là tập từ đặc trưng của một bài.
- Collation giữ dấu: mặc định 'bàn' = 'bán'; với vietnamese_as_ci thì hai từ khác nhau.
- JSON và khóa ngoại tự tham chiếu: bảng model_run lưu lịch sử mô hình và siêu tham số, truy vết được kết quả đến từ mô hình nào.
- VECTOR(128): bảng article_vector lưu vector của các lần huấn luyện, chặn vector sai số chiều ngay ở CSDL.
- Cột sinh body_md5: phát hiện bài trùng nội dung.
- Phân vùng theo tháng: bảng nhật ký search_log và classify_log, xóa tháng cũ rất nhanh.
- View và truy vấn tổng hợp: trang Dữ liệu và đánh giá của ứng dụng.

Chuyển ý: phần tìm kiếm thì giao cho Manticore.""", [
    ["InnoDB, khóa ngoại, giao dịch", "Bài báo, transaction; nạp lô 1.000 bài mỗi giao dịch"],
    ["Collation vietnamese_as_ci", "So sánh văn bản giữ dấu thanh"],
    ["JSON, khóa ngoại tự tham chiếu", "model_run: lịch sử mô hình, siêu tham số"],
    ["Kiểu VECTOR(128)", "article_vector: lưu vector gốc, chặn sai số chiều"],
    ["Cột sinh body_md5 có chỉ mục", "Phát hiện bài trùng nội dung"],
    ["Phân vùng theo tháng", "Nhật ký search_log, classify_log"],
    ["View và truy vấn tổng hợp", "Trang Dữ liệu và đánh giá; tin RSS mới nhất"]])
usage("Manticore dùng vào đâu trong dự án", """MANTICORE TRONG DỰ ÁN (khoảng 2 phút)

Manticore phục vụ trang Tìm kiếm thông qua một bảng tên news, chứa 84.132 tài liệu.

Đọc bảng theo từng dòng:
- BM25: tìm từ khóa trên title_seg và body_seg, là văn bản đã tách từ bằng pyvi.
- HNSW cosine: tìm bài tương tự trên vector Trans2Vec-JOI 128 chiều, cấu hình M = 16.
- charset_table riêng: giữ dấu và ký tự gạch dưới. Manticore không có bộ tách từ tiếng Việt, nên hệ thống tách từ trước rồi đưa vào đây.
- Trường gộp dấu title_fold, body_fold: dành cho người gõ không dấu. Truy vấn không có dấu nào sẽ tự đi nhánh này.
- Lọc thuộc tính: lọc theo chuyên mục và tập train/test ngay trong engine.
- Hybrid RRF (Reciprocal Rank Fusion): ứng dụng gộp hai danh sách BM25 và vector theo thứ hạng, k = 60.
- Giao thức MySQL: Python dùng chung thư viện kết nối với MariaDB.

Chuyển ý: đặt hai hệ cạnh nhau để thấy ưu điểm từng bên.""", [
    ["BM25 trên văn bản đã tách từ", "Tìm từ khóa trên title_seg, body_seg của bảng news"],
    ["HNSW cosine, M = 16", "Tìm bài tương tự trên vector Trans2Vec-JOI 128 chiều"],
    ["charset_table tùy chỉnh", "Giữ dấu và giữ từ ghép giá_vàng thành một token"],
    ["Trường gộp dấu", "title_fold, body_fold cho truy vấn gõ không dấu"],
    ["Lọc thuộc tính", "Lọc category_id, split ngay trong engine"],
    ["Kết hợp BM25 và vector", "Hybrid RRF k = 60 ở trang Tìm kiếm"],
    ["Giao thức MySQL", "Dùng chung thư viện pymysql với MariaDB"]])

# 8
s = slide("Ưu điểm của mỗi hệ và lý do dùng cả hai", """ƯU ĐIỂM VÀ LÝ DO DÙNG CẢ HAI (khoảng 1,5 phút)

MariaDB mạnh về độ tin cậy của dữ liệu: giao dịch ACID, khóa ngoại, truy vấn SQL phong phú. Nhờ đó nó làm được nguồn dữ liệu gốc.

Manticore mạnh về tìm kiếm. Số trên slide lấy từ thực nghiệm E-DB1 của dự án trên 1.000 truy vấn: so với InnoDB FULLTEXT, Manticore nhanh hơn 7–19 lần theo độ trễ trung vị, và nDCG@10 cao hơn 0,06–0,14.

Vì sao không dùng một hệ:
- MariaDB làm tìm kiếm toàn văn kém rõ rệt, truy vấn dài chỉ đạt 14 QPS.
- Manticore không có khóa ngoại và các truy vấn phân tích phong phú, nên không làm nguồn gốc được.

Đổi lại, hai hệ có nguy cơ lệch dữ liệu. Dự án xử lý bằng cách dựng lại Manticore từ MariaDB, mất khoảng 100 giây.

Chuyển ý: tiếp theo là dữ liệu của dự án.""")
for x, name, col, mark, items in [
    (L, "MariaDB", NAVY, "DB", ["ACID và khóa ngoại giữ dữ liệu đúng", "SQL phong phú: nối bảng, view, truy vấn đệ quy", "Một nơi cho quan hệ, JSON và vector", "Collation tiếng Việt có sẵn"]),
    (6.87, "Manticore Search", ORANGE, "IR", ["Nhanh hơn InnoDB FULLTEXT 7–19 lần (E-DB1)", "nDCG@10 cao hơn 0,06–0,14 nhờ BM25 chuẩn", "BM25 và vector trong cùng một bảng", "Dựng lại được toàn bộ từ MariaDB"])]:
    card(s, x, TOP, 5.86, 3.75)
    dot(s, mark, x + .3, TOP + .28, col)
    text(s, name, x + 1.05, TOP + .33, 4.5, .45, 22, col, True, HEAD)
    text(s, items, x + .32, TOP + 1.05, 5.25, 2.55, 18, bullets=True)
card(s, L, TOP + 3.98, W, 1.12, NAVY)
text(s, "Không hệ nào làm tốt cả hai việc: MariaDB giữ dữ liệu đúng, Manticore tìm nhanh. Mất Manticore thì dựng lại từ MariaDB trong khoảng 100 giây.", L + .35, TOP + 4.14, W - .7, .8, 18, WHITE, anchor=MSO_ANCHOR.MIDDLE)

# 9
s = slide("Dữ liệu: VNTC-10 và các bảng dẫn xuất", """DỮ LIỆU (khoảng 1,5 phút)

Dữ liệu chính là VNTC-10 (Vietnamese News Text Classification corpus): 84.132 bài báo thuộc 10 chuyên mục, chia sẵn 33.759 bài train và 50.373 bài test. Mọi số trên slide đếm trực tiếp từ CSDL.

Từ bài báo, pipeline sinh ra:
- 135.546 từ trong từ vựng;
- 4,15 triệu dòng transaction, mỗi bài giữ tối đa 50 từ có tf·idf cao nhất;
- 3.586 tập phổ biến;
- 420.660 dòng vector của các lần huấn luyện.

Ngoài ra có 1.154 tin RSS thu từ 3 báo, chỉ dùng cho trang Tin mới nhất và không tham gia thực nghiệm.

Biểu đồ: các chuyên mục lệch nhau khá nhiều, và tập test lớn hơn train. Đây là cách chia gốc của VNTC.

Chuyển ý: em chuyển sang thực nghiệm.""")
for i, (a, b) in enumerate([("84.132", "bài báo (33.759 train, 50.373 test)"), ("4,15 triệu", "dòng transaction article_item"), ("420.660", "dòng vector trong article_vector"), ("135.546", "từ trong từ vựng")]):
    x, y = L + (i % 2) * 2.75, TOP + .1 + (i // 2) * 1.85
    text(s, a, x, y, 2.55, .72, 34, NAVY, True, HEAD, MSO_ANCHOR.BOTTOM)
    text(s, b, x, y + .76, 2.55, .6, 14, MUTED)
text(s, "Thêm 3.586 tập phổ biến và 1.154 tin RSS. Nguồn: đếm trực tiếp từ MariaDB, 31/10/2026.", L, TOP + 4.05, 5.1, .8, 13, MUTED)
cats = [("Chính trị Xã hội", 5219, 7567), ("Thể thao", 5298, 6667), ("Thế giới", 2898, 6716), ("Văn hóa", 3080, 6250), ("Sức khỏe", 3384, 5417), ("Kinh doanh", 2552, 5276), ("Pháp luật", 3868, 3788), ("Vi tính", 2481, 4560), ("Đời sống", 3159, 2036), ("Khoa học", 1820, 2096)]
ch = chart(s, XL_CHART_TYPE.BAR_STACKED, "Số bài theo chuyên mục", [c[0] for c in cats], [("Train", [c[1] for c in cats]), ("Test", [c[2] for c in cats])], [NAVY, GREY], 6.0, 1.4, 6.73, 5.4, major=4000, stacked_gap=45)
ch.plots[0].overlap = 100
ch.category_axis.reverse_order = True

# 10
s = slide("Thiết lập thực nghiệm", """THIẾT LẬP THỰC NGHIỆM (khoảng 2 phút)

Hai thực nghiệm chạy trên cùng một máy, bằng Docker trên macOS, và dùng chính dữ liệu của dự án.

E-DB7, MariaDB so với PostgreSQL:
- chép nguyên bốn bảng category, article, item, article_item, cùng chỉ mục;
- bộ đệm hai bên đều 1 GB;
- 5 truy vấn lấy từ cách hệ thống dùng dữ liệu; hai engine chạy xen kẽ 3 vòng;
- kết quả được so khớp và giống nhau ở cả 5 truy vấn, nên đúng là cùng một câu hỏi.

E-DB8, Manticore so với Elasticsearch:
- 1.000 truy vấn, gồm kw (3 từ khóa) và doc (50 từ, mô phỏng tìm bài tương tự);
- cùng cột văn bản, BM25 k1 = 1,2, b = 0,75; vector 128 chiều, M = 16;
- Elasticsearch chỉ có HTTP nên so sánh chính đều đi qua HTTP.

Độ đo: p50 là trung vị độ trễ, p95 là mức 95% truy vấn nhanh hơn. QPS là số truy vấn mỗi giây với 4 luồng. nDCG@10 chấm chất lượng 10 kết quả đầu. Recall@10 là tỉ lệ kết quả trùng với tìm vét cạn.

Giới hạn cần nói rõ: chỉ đo trên một máy, không tinh chỉnh sâu. Kết quả đúng cho dữ liệu và cấu hình này, không phải kết luận chung về engine.""")
for x, name, col, items in [
    (L, "E-DB7: quan hệ", NAVY, ["MariaDB 11.8.9 và PostgreSQL 17.11", "4 bảng, cùng chỉ mục, bộ đệm 1 GB", "5 truy vấn, xen kẽ 3 vòng", "Đã so khớp: kết quả hai bên giống nhau"]),
    (6.87, "E-DB8: tìm kiếm", ORANGE, ["Manticore 29.9.0 và Elasticsearch 8.19.5", "1.000 truy vấn kw (3 từ) và doc (50 từ)", "BM25 k1 = 1,2, b = 0,75; vector M = 16", "So sánh chính qua HTTP; heap Elasticsearch 2 GB"])]:
    card(s, x, TOP, 5.86, 3.3)
    text(s, name, x + .32, TOP + .25, 5.2, .45, 22, col, True, HEAD)
    text(s, items, x + .32, TOP + .9, 5.25, 2.25, 17, bullets=True)
dot(s, "!", L, TOP + 3.72, MUTED)
text(s, "Giới hạn", L + .8, TOP + 3.62, 11, .35, 16, NAVY, True)
text(s, "Một máy, Docker trên macOS, cấu hình gần mặc định. Kết quả đúng cho dữ liệu và cấu hình này, không phải kết luận chung về engine.", L + .8, TOP + 3.98, 11.3, .7)

# 11
s = slide(f"E-DB7: truy vấn đơn giản đều dưới {lookup_cap} ms", f"""E-DB7, TRUY VẤN ĐƠN GIẢN (khoảng 1,5 phút)

Ba truy vấn này đại diện cho thao tác ứng dụng thực hiện liên tục. Mỗi truy vấn có 1.000 giá trị, lặp 3 vòng, tổng 3.000 lần đo.

Kết quả: cả hai đều dưới {lookup_cap} ms; Q1 và Q3 gần như ngang nhau. Mốc SELECT 1, tức một lượt khứ hồi không làm gì cả, đã mất khoảng {rtt_txt} ms ở cả hai bên. Vậy phần lớn thời gian của Q1 và Q3 là chi phí đường truyền và client, không phải engine.

Q2 chênh nhiều nhất: {num(q2['my'])} so với {num(q2['pg'])} ms. Tuy nhiên thư viện pymysql của MariaDB viết thuần Python, còn psycopg của PostgreSQL dùng libpq viết bằng C, nên chênh lệch này có thể đến từ client. Phần đó chưa được tách riêng.

Kết luận: với kiểu truy vấn tra cứu này, chưa có lý do để chọn engine này thay engine kia.

Chuyển ý: khác biệt lớn xuất hiện ở truy vấn tổng hợp.""")
qs = ["Q1", "Q2", "Q3"]
ch = chart(s, XL_CHART_TYPE.COLUMN_CLUSTERED, "Độ trễ p50, càng thấp càng tốt (số ở bảng bên phải)", qs, [("MariaDB", [pg_row(q, "mariadb")["p50_ms"] for q in qs]), ("PostgreSQL", [pg_row(q, "postgres")["p50_ms"] for q in qs])], [NAVY, GREY], L, 1.4, 5.6, 5.4, vmax=.6 if lookup_max < .5 else 1.0, major=.2, fmt="0.0")
# Bỏ nhãn trục: dấu thập phân của biểu đồ theo máy người xem, có thể trái quy ước dấu phẩy; số chính xác ở bảng.
ch.value_axis.tick_label_position = XL_TICK_LABEL_POSITION.NONE
names = {"Q1": "Q1 Tra bài theo khóa chính", "Q2": "Q2 Transaction của một bài", "Q3": "Q3 Đếm số bài chứa một từ"}
table(s, [["Truy vấn", "MariaDB (ms)", "PostgreSQL (ms)"], *[[names[q], num(pg_row(q, "mariadb")["p50_ms"]), num(pg_row(q, "postgres")["p50_ms"])] for q in qs],
          ["SELECT 1 (mốc)", num(pg["baseline_select1"]["mariadb"]["p50_ms"]), num(pg["baseline_select1"]["postgres"]["p50_ms"])]], 6.5, TOP + .1, [3.03, 1.5, 1.7])
card(s, 6.5, TOP + 3.1, 6.23, 1.75)
text(s, f"Khoảng {rtt_txt} ms là chi phí khứ hồi của cả hai bên. Phần chênh ở Q2 có thể do thư viện client khác nhau, chưa tách riêng.", 6.75, TOP + 3.28, 5.75, 1.4, 16, anchor=MSO_ANCHOR.MIDDLE)

# 12
s = slide("E-DB7: truy vấn tổng hợp PostgreSQL nhanh hơn", f"""E-DB7, TRUY VẤN TỔNG HỢP (khoảng 2,5 phút)

Q4 tính 20 từ phổ biến nhất của mỗi chuyên mục, nối 4 bảng rồi dùng hàm cửa sổ. Q5 tìm bài test trùng nội dung với bài train qua cột body_md5.

Q4 với cấu hình mặc định: MariaDB {num(q4d['my'] / 1000, 1)} giây, PostgreSQL {num(q4d['pg'] / 1000, 1)} giây, chênh khoảng {num(q4d['my'] / q4d['pg'], 0)} lần.

Con số đó một phần do cấu hình. Mặc định MariaDB chỉ cho bảng tạm trong bộ nhớ 16 MB. Khi tăng bộ nhớ tạm lên 1 GB cho cả hai bên (MariaDB tmp_table_size, PostgreSQL work_mem), MariaDB giảm còn {num(q4m['my'] / 1000, 1)} giây, PostgreSQL {num(q4m['pg'] / 1000, 1)} giây. PostgreSQL vẫn nhanh hơn, nhưng chỉ khoảng {num(q4m['my'] / q4m['pg'], 1)} lần. Bài học: so sánh engine với cấu hình mặc định có thể phóng đại chênh lệch.

Q5: MariaDB {num(q5['my'], 0)} ms, PostgreSQL {num(q5['pg'], 0)} ms, chênh khoảng {num(q5['my'] / q5['pg'], 1)} lần. Kế hoạch thực thi của PostgreSQL có Memoize, tức nhớ lại kết quả tra chỉ mục cho các giá trị lặp lại. Q5 chỉ có 9 lần đo mỗi bên, nên đây là số tham khảo.

Về dung lượng 4 bảng: MariaDB {num(gb['my'])} GB, PostgreSQL {num(gb['pg'])} GB. Khác biệt chủ yếu ở bảng article, có lẽ do PostgreSQL tự nén văn bản dài (cơ chế TOAST). Điểm này chưa được kiểm chứng riêng.

Ý nghĩa với dự án: kiểu Q4, Q5 không nằm trên đường đi tìm kiếm, nên kết quả này chưa buộc phải đổi hệ. Với trang thống kê thì nên tăng bộ nhớ tạm của MariaDB.""")
lab = ["Q4 mặc định", "Q4 bộ nhớ tạm 1 GB"]
chart(s, XL_CHART_TYPE.COLUMN_CLUSTERED, "Q4 top từ theo chuyên mục: p50 (giây)", lab, [("MariaDB", [q4d["my"] / 1000, q4m["my"] / 1000]), ("PostgreSQL", [q4d["pg"] / 1000, q4m["pg"] / 1000])], [NAVY, GREY], L, 1.4, 5.6, 5.4, vmax=20, major=5)
table(s, [["Truy vấn", "MariaDB", "PostgreSQL", "Chênh"],
          ["Q4 mặc định", num(q4d["my"] / 1000, 1) + " s", num(q4d["pg"] / 1000, 1) + " s", num(q4d["my"] / q4d["pg"], 0) + " lần"],
          ["Q4 bộ nhớ tạm 1 GB", num(q4m["my"] / 1000, 1) + " s", num(q4m["pg"] / 1000, 1) + " s", num(q4m["my"] / q4m["pg"], 1) + " lần"],
          ["Q5 bài trùng", num(q5["my"], 0) + " ms", num(q5["pg"], 0) + " ms", num(q5["my"] / q5["pg"], 1) + " lần"]], 6.5, TOP + .1, [2.53, 1.25, 1.35, 1.1])
card(s, 6.5, TOP + 2.65, 6.23, 2.2)
text(s, ["Tăng bộ nhớ tạm, chênh lệch Q4 giảm mạnh: cấu hình mặc định phóng đại khoảng cách", "Q4, Q5 là truy vấn thống kê, không nằm trên đường đi tìm kiếm"], 6.75, TOP + 2.82, 5.75, 1.9, 16, anchor=MSO_ANCHOR.MIDDLE, bullets=True)

# 13
s = slide("E-DB8: toàn văn, mỗi bên mạnh một loại truy vấn", f"""E-DB8, TOÀN VĂN (khoảng 2,5 phút)

Hai loại truy vấn: kw là 3 từ khóa, mô phỏng người dùng gõ; doc là 50 từ, mô phỏng tìm bài tương tự.

Cùng đi qua HTTP:
- Truy vấn ngắn: Manticore nhanh hơn, {num(txt(MH, 'kw')['p50_ms'])} so với {num(txt(EH, 'kw')['p50_ms'])} ms, thông lượng {num(txt(MH, 'kw')['qps_4thread'], 0)} so với {num(txt(EH, 'kw')['qps_4thread'], 0)} QPS.
- Truy vấn dài: Elasticsearch nhanh hơn, {num(txt(EH, 'doc')['p50_ms'])} so với {num(txt(MH, 'doc')['p50_ms'])} ms.

Hệ thống thật gọi Manticore qua cổng SQL, nhanh hơn HTTP rõ rệt ở truy vấn ngắn: {num(txt(MS, 'kw')['p50_ms'])} ms. Elasticsearch không có cổng tương đương nên phần này không hoàn toàn cùng điều kiện.

Về chất lượng, Elasticsearch cao hơn ở cả hai loại, nhất là truy vấn dài: nDCG@10 {num(txt(EH, 'doc')['ndcg@10'], 3)} so với {num(txt(MH, 'doc')['ndcg@10'], 3)}. Hai bên cùng k1, b, nhưng công thức idf và cách tính khác nhau. Các cấu hình idf khác của Manticore chưa được thử, nên chưa khẳng định đây là khác biệt cố hữu của engine.

Chi phí: chỉ mục toàn văn của Manticore 113 MB, Elasticsearch 202 MB, thời gian dựng gần nhau (19,8 và 17,9 giây). Container Elasticsearch dùng khoảng 2,56 GiB bộ nhớ.

Chuyển ý: phần vector.""")
ks = ["kw", "doc"]
chart(s, XL_CHART_TYPE.COLUMN_CLUSTERED, "Độ trễ p50 (ms), càng thấp càng tốt", ["kw (3 từ)", "doc (50 từ)"], [(n, [txt(e, q)["p50_ms"] for q in ks]) for n, e in [("Manticore SQL", MS), ("Manticore HTTP", MH), ("Elasticsearch HTTP", EH)]], [ORANGE, PEACH, GREY], L, 1.4, 5.6, 5.4, vmax=12, major=3, stacked_gap=60)


def trow(n, e, q):
    r = txt(e, q)
    return [n, num(r["p50_ms"]), num(r["qps_4thread"], 0), num(r["ndcg@10"], 3)]


table(s, [["Cấu hình", "p50 (ms)", "QPS", "nDCG@10"], ["Truy vấn kw", "", "", ""], trow("Manticore SQL", MS, "kw"), trow("Manticore HTTP", MH, "kw"), trow("Elasticsearch HTTP", EH, "kw"),
          ["Truy vấn doc", "", "", ""], trow("Manticore SQL", MS, "doc"), trow("Manticore HTTP", MH, "doc"), trow("Elasticsearch HTTP", EH, "doc")], 6.5, TOP, [2.63, 1.15, 1.1, 1.35], .42, section_rows=(1, 5))
text(s, "Elasticsearch cao hơn về nDCG@10 dù cùng k1, b; chưa rõ nguyên nhân. Chỉ mục: Manticore 113 MB, Elasticsearch 202 MB.", 6.5, TOP + 4.0, 6.23, .95)

# 14
efs = [r["ef"] for r in es["vector"] if r["engine"] == EH]
s = slide("E-DB8: vector, Elasticsearch có recall cao hơn", f"""E-DB8, VECTOR (khoảng 2 phút)

33.759 vector Trans2Vec-JOI 128 chiều, HNSW với M = 16, khoảng cách cosine. Recall@10 so với tìm vét cạn: trong 10 kết quả của chỉ mục, bao nhiêu kết quả trùng 10 láng giềng gần nhất thật.

ef là số ứng viên được xét khi tìm, càng lớn càng chính xác và càng tốn. Bên Elasticsearch tham số tương ứng là num_candidates, không hoàn toàn cùng nghĩa.

Kết quả:
- Từ ef = 40 trở lên, Elasticsearch có recall cao hơn. Ở ef = 40 là {num(vec(EH, 40)['recall@10'], 3)} so với {num(vec(MH, 40)['recall@10'], 3)}.
- Ở ef = 10 thì ngược lại: Manticore {num(vec(MH, 10)['recall@10'], 3)}, Elasticsearch {num(vec(EH, 10)['recall@10'], 3)}.
- Ở ef = 400, Manticore đạt {num(vec(MH, 400)['recall@10'], 3)}, khoảng cách còn rất nhỏ.

Về độ trễ: cả hai khoảng 1–4 ms qua HTTP, nhưng các số dao động không đều theo ef. Chi phí HTTP và JSON lấn át phần tìm kiếm, nên chưa thể kết luận bên nào nhanh hơn từ các số này.

Chuyển ý: em tổng hợp kết quả.""")
chart(s, XL_CHART_TYPE.LINE_MARKERS, "Recall@10 so với tìm vét cạn (M = 16)", [str(e) for e in efs], [("Manticore", [vec(MH, e)["recall@10"] for e in efs]), ("Elasticsearch", [vec(EH, e)["recall@10"] for e in efs])], [ORANGE, GREY], L, 1.4, 5.9, 5.4, vmin=.85, vmax=1, major=.05, fmt="0%", cat_title="ef / num_candidates")
table(s, [["ef", "Manticore recall", "Elastic recall", "p50 ms M / E"], *[[str(e), num(vec(MH, e)["recall@10"], 3), num(vec(EH, e)["recall@10"], 3), num(vec(MH, e)["p50_ms"], 1) + " / " + num(vec(EH, e)["p50_ms"], 1)] for e in efs]], 6.8, TOP + .1, [.7, 1.75, 1.6, 1.88], .44)
card(s, 6.8, TOP + 3.05, 5.93, 1.8)
text(s, "Độ trễ 1–4 ms qua HTTP dao động không đều theo ef vì chi phí HTTP và JSON lấn át, nên chưa đủ để kết luận bên nào nhanh hơn.", 7.05, TOP + 3.2, 5.43, 1.5, 16, anchor=MSO_ANCHOR.MIDDLE)

# 15
s = slide("Kết quả: không engine nào thắng ở mọi mặt", f"""KẾT QUẢ (khoảng 2,5 phút)

MariaDB so với PostgreSQL:
- Truy vấn tra cứu đều dưới {lookup_cap} ms; Q1 và Q3 gần như ngang nhau.
- PostgreSQL nhanh hơn rõ ở truy vấn tổng hợp, và lưu gọn hơn.

Manticore so với Elasticsearch:
- Manticore nhanh hơn ở truy vấn ngắn, chỉ mục nhỏ hơn.
- Elasticsearch nhanh hơn ở truy vấn dài, có nDCG@10 và recall cao hơn trên cấu hình đã đo.

Kết quả không cho thấy MariaDB hay Manticore là nhanh nhất. Đề tài vẫn giữ hai hệ này vì:
- Đường đi chính của ứng dụng là tra cứu và tìm từ khóa ngắn, nơi hai hệ này không thua rõ; truy vấn tổng hợp là phần thống kê. Đây là nhận định về thiết kế, em chưa đo tải thật của người dùng.
- Manticore dùng cổng SQL, chung thư viện với MariaDB.
- Nếu ưu tiên chất lượng cho truy vấn dài, Elasticsearch đáng cân nhắc.

Việc nên đo tiếp: thử cấu hình idf khác của Manticore để biết nDCG có bắt kịp không; đo tải đồng thời; đo PostgreSQL với pgvector, vì lần này chưa so phần vector phía PostgreSQL.

Em xin cảm ơn thầy/cô và các bạn đã lắng nghe, rất mong nhận được câu hỏi và góp ý.""")
for x, name, col, mark, items in [
    (L, "MariaDB và PostgreSQL", NAVY, "DB", [f"Tra cứu: đều dưới {lookup_cap} ms, Q1 và Q3 ngang nhau", f"Q4: PostgreSQL nhanh hơn {num(q4d['my'] / q4d['pg'], 0)} lần, còn {num(q4m['my'] / q4m['pg'], 1)} lần khi tăng bộ nhớ tạm", f"Q5: PostgreSQL nhanh hơn {num(q5['my'] / q5['pg'], 1)} lần", f"4 bảng: {num(gb['my'])} GB so với {num(gb['pg'])} GB"]),
    (6.87, "Manticore và Elasticsearch", ORANGE, "IR", [f"Từ khóa ngắn: Manticore nhanh hơn ({num(txt(MH, 'kw')['p50_ms'], 1)} và {num(txt(EH, 'kw')['p50_ms'], 1)} ms)", f"Truy vấn dài: Elasticsearch nhanh hơn ({num(txt(EH, 'doc')['p50_ms'], 1)} và {num(txt(MH, 'doc')['p50_ms'], 1)} ms)", f"nDCG@10 doc: Elasticsearch {num(txt(EH, 'doc')['ndcg@10'], 3)}, Manticore {num(txt(MH, 'doc')['ndcg@10'], 3)}", "Chỉ mục toàn văn: 113 MB so với 202 MB"])]:
    card(s, x, TOP, 5.86, 3.2)
    dot(s, mark, x + .28, TOP + .22, col)
    text(s, name, x + 1.0, TOP + .3, 4.7, .42, 20, col, True, HEAD)
    text(s, items, x + .3, TOP + .98, 5.3, 2.1, 15, bullets=True)
card(s, L, TOP + 3.42, W, 1.68, NAVY)
text(s, [("Đề xuất: giữ MariaDB và Manticore.", True), ("Đường đi chính là tra cứu và từ khóa ngắn, nơi hai hệ không thua rõ; tổng hợp là phần thống kê. Nếu ưu tiên chất lượng truy vấn dài, Elasticsearch đáng cân nhắc. Cảm ơn thầy/cô và các bạn.", False)], L + .35, TOP + 3.55, W - .7, 1.42, 17, WHITE, anchor=MSO_ANCHOR.MIDDLE)

prs.save(HERE / "CSDL_TrinhBay.pptx")
print("Đã ghi", len(prs.slides), "slide")
