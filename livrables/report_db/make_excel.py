"""Xuất số liệu bốn thực nghiệm của báo cáo CSDL (E-DB1, E-DB2, E-DB4, E-DB5) ra Excel.

Số liệu đọc thẳng từ src/system/bench/results/*.json (đầy đủ mọi cấu hình đã đo, không chỉ các dòng
in trong Bảng 4.1–4.4); các dòng có trong báo cáo được tô đậm. Cột MB là công thức tính từ cột byte.
Chạy bằng Python có xlsxwriter (python3 của hệ thống):  python3 livrables/report_db/make_excel.py
"""
import json
from pathlib import Path

import xlsxwriter

HERE = Path(__file__).resolve().parent
RES = HERE.parents[1] / "src/system/bench/results"
OUT = HERE / "ThucNghiem_CSDL_EDB1-2-4-5.xlsx"
FONT = "Times New Roman"

# (khóa JSON hoặc hàm, tiêu đề cột, định dạng số)
METRICS = [("p@10", "P@10", "0.000"), ("map@100", "MAP@100", "0.000"), ("ndcg@10", "nDCG@10", "0.000"),
           ("empty", "Truy vấn rỗng", "0.0%")]
LAT = [("p50_ms", "p50 (ms)", "0.00"), ("p95_ms", "p95 (ms)", "0.00"), ("mean_ms", "Trung bình (ms)", "0.00"),
       ("qps_1thread", "QPS (1 luồng)", "#,##0")]

wb = xlsxwriter.Workbook(str(OUT))
_fmt = {}


def fmt(num=None, bold=False, head=False, title=False, note=False):
    key = (num, bold, head, title, note)
    if key not in _fmt:
        p = {"font_name": FONT, "font_size": 11}
        if title:
            p.update(bold=True, font_size=12, font_color="#1F3864")
        elif note:
            p.update(italic=True, font_size=10, font_color="#595959")
        else:
            p.update(border=1, border_color="#8C8C8C")
        if head:
            p.update(bold=True, bg_color="#D9E2F3", align="center", valign="vcenter", text_wrap=True)
        if bold:
            p["bold"] = True
        if num:
            p["num_format"] = num
        _fmt[key] = wb.add_format(p)
    return _fmt[key]


def load(name):
    return json.loads((RES / f"{name}.json").read_text(encoding="utf-8"))


def table(ws, row, title, cols, rows, bold_if=lambda r: False, mb_from=None):
    """Ghi một bảng bắt đầu ở hàng `row` (0-based); trả về hàng trống kế tiếp."""
    ws.write(row, 0, title, fmt(title=True))
    row += 1
    heads = [h for _, h, _ in cols] + (["Dung lượng (MB)"] if mb_from else [])
    for c, h in enumerate(heads):
        ws.write(row, c, h, fmt(head=True))
    ws.set_row(row, 30)
    byte_col = next((i for i, (k, _, _) in enumerate(cols) if k == mb_from), None)
    for r in rows:
        row += 1
        b = bold_if(r)
        for c, (key, _, num) in enumerate(cols):
            v = key(r) if callable(key) else r.get(key)
            if v in ("", None):
                ws.write_blank(row, c, None, fmt(num, b))
            else:
                ws.write(row, c, v, fmt(num, b))
        if mb_from:
            ref = xlsxwriter.utility.xl_rowcol_to_cell(row, byte_col)
            v = r.get(mb_from)
            ws.write_formula(row, len(cols), f'=IF({ref}="","",{ref}/1048576)', fmt("#,##0.0", b),
                             "" if v in ("", None) else v / 1048576)
    return row + 2


def sheet(name, widths, freeze_col, source):
    ws = wb.add_worksheet(name)
    for i, w in enumerate(widths):
        ws.set_column(i, i, w)
    ws.freeze_panes(3, freeze_col)  # hàng 1 nguồn, hàng 2 tên bảng, hàng 3 tiêu đề cột
    ws.write(0, 0, source, fmt(note=True))
    return ws


def vn_int(n):
    return f"{n:,}".replace(",", ".")


# ---------------------------------------------------------------- E-DB1
d = load("edb1_fulltext")
engine = {"innodb": "InnoDB FULLTEXT", "manticore": "Manticore BM25"}
ws = sheet("E-DB1 Toàn văn", [18, 10] + [11] * 13, 2,
           "Nguồn: src/system/bench/results/edb1_fulltext.json. 1.000 truy vấn trên 33.759 bài train; "
           "độ liên quan = cùng chuyên mục. Báo cáo: Bảng 4.1.")
cols = ([(lambda r: engine[r["engine"]], "Engine", None), ("query", "Truy vấn", None)] + METRICS + LAT
        + [("qps_4threads", "QPS (4 luồng)", "#,##0"), ("build_s", "Thời gian dựng (s)", "0.0"),
           ("index_bytes", "Chỉ mục (byte)", "#,##0")])
r = table(ws, 1, "E-DB1: InnoDB FULLTEXT so với Manticore BM25 (cùng cột body_seg)", cols, d["rows"],
          lambda x: True, mb_from="index_bytes")
ws.write(r, 0, f"Cấu hình InnoDB: innodb_ft_min_token_size = {d['env']['innodb_ft_min_token_size']}, "
               f"innodb_ft_enable_stopword = {d['env']['innodb_ft_enable_stopword']}; {d['env']['mariadb']}.",
         fmt(note=True))

# ---------------------------------------------------------------- E-DB2
d = load("edb2_vector")
engine = {"numpy-exact": "Vét cạn (numpy)", "mariadb": "MariaDB MHNSW", "manticore": "Manticore HNSW",
          "mariadb-scan": "MariaDB quét toàn bảng"}
ws = sheet("E-DB2 Vector", [24, 6, 6] + [11] * 12, 3,
           f"Nguồn: src/system/bench/results/edb2_vector.json. {vn_int(d['n_train'])} vector Trans2Vec-JOI 128 chiều "
           f"(model_run {d['run_id']}), {vn_int(d['n_queries'])} truy vấn, cosine; recall@10 so với vét cạn. "
           "Báo cáo: Bảng 4.2 (tô đậm: M = 16, ef = 10, 40, 200).")
cols = ([(lambda r: engine[r["engine"]], "Engine", None), ("M", "M", None), ("ef", "ef", None),
         ("recall@10", "Recall@10", "0.000"), ("p@10", "P@10", "0.000"),
         # map@100 của các dòng ANN chỉ tính trên LIMIT 10; map@100_at100 là MAP trên 100 kết quả
         (lambda r: r.get("map@100_at100", r.get("map@100")), "MAP@100", "0.000"), ("ndcg@10", "nDCG@10", "0.000")]
        + [("p50_ms", "p50 (ms)", "0.00"), ("p95_ms", "p95 (ms)", "0.00"), ("mean_ms", "Trung bình (ms)", "0.00"),
           ("qps_1thread", "QPS (1 luồng)", "#,##0"), ("build_s", "Thời gian dựng (s)", "0.0"),
           ("index_bytes", "Dung lượng (byte)", "#,##0")])
r = table(ws, 1, "E-DB2: Chỉ mục vector MariaDB MHNSW so với Manticore HNSW", cols, d["rows"],
          lambda x: x["M"] == 16 and x["ef"] in (10, 40, 200), mb_from="index_bytes")
ws.write(r, 0, "Dung lượng của MariaDB gồm cả dữ liệu và chỉ mục; ô trống là chỉ số không đo ở cấu hình đó.",
         fmt(note=True))

# ---------------------------------------------------------------- E-DB4
d = load("edb4_hybrid")


def method(m):
    if m == "bm25":
        return "BM25"
    if m == "knn":
        return "Vector (JOI)"
    if m == "hybrid":
        return "Hybrid RRF"
    k, dd = m.split()[1:]
    return f"Hybrid RRF ({k}, {dd})"


ws = sheet("E-DB4 Hybrid", [14, 11, 11, 24] + [11] * 9, 4,
           "Nguồn: src/system/bench/results/edb4_hybrid.json. Bảng news của Manticore; RRF với hằng số k và d ứng viên "
           "mỗi nguồn; độ trễ vector gồm cả suy luận. Báo cáo: Bảng 4.3 (tô đậm: nhóm 'tất cả' với BM25, Vector, "
           "Hybrid k = 60, d = 100).")
cols = ([("query", "Truy vấn", None), ("subset", "Nhóm", None), ("n", "Số truy vấn", "#,##0"),
         (lambda r: method(r["method"]), "Phương pháp", None)] + METRICS + LAT
        + [("knn_only_p50_ms", "p50 riêng nhánh vector (ms)", "0.00")])
r = table(ws, 1, "E-DB4: Hybrid BM25 và vector", cols, d["rows"],
          lambda x: x["subset"] == "tất cả" and x["method"] in ("bm25", "knn", "hybrid k=60 d=100"))
fl = [{"method": k, **v} for k, v in d["filtered_latency"].items()]
table(ws, r, "Độ trễ khi lọc theo chuyên mục (gồm cả tách từ)",
      [(lambda x: method(x["method"]), "Phương pháp", None)] + LAT, fl)

# ---------------------------------------------------------------- E-DB5
d = load("edb5_diacritics")
config = {"(a) fold": "(a) bảng gộp dấu", "(b) vi": "(b) giữ dấu", "(c) vi+syl": "(c) giữ dấu + âm tiết",
          "(d) vi-fold": "(d) trường gộp dấu"}
ws = sheet("E-DB5 Dấu", [22, 24] + [11] * 10, 2,
           "Nguồn: src/system/bench/results/edb5_diacritics.json. BM25 trên Manticore; 'kw không dấu' là truy vấn kw "
           "đã bỏ dấu. Báo cáo: Bảng 4.4 (nDCG@10).")
cols = ([("query", "Truy vấn", None), (lambda r: config[r["config"]], "Cấu hình", None)] + METRICS + LAT
        + [("table_bytes", "Bảng (byte)", "#,##0")])
r = table(ws, 1, "E-DB5: Giữ dấu hay gộp dấu", cols, d["rows"], lambda x: x["config"] == "(b) vi",
          mb_from="table_bytes")
ex = [{"tu": k, **v} for k, v in d["examples"].items()]
r = table(ws, r, "Số bài khớp một từ theo cách xử lý dấu (minh họa nhập nhằng)",
          [("tu", "Từ", None), ("vi", "Giữ dấu", "#,##0"), ("fold", "Bảng gộp dấu (non_cjk)", "#,##0"),
           ("vi_fold_field", "Trường gộp dấu", "#,##0")], ex)
e2e = [{"cau_hinh": k, **v} for k, v in d["end_to_end"].items()]
table(ws, r, "Đầu-cuối: 1.000 truy vấn gõ tự do không dấu qua search() của ứng dụng",
      [("cau_hinh", "Cấu hình", None)] + METRICS, e2e)

wb.close()
print("Đã ghi", OUT)
