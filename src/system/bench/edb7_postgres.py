"""E-DB7: thời gian truy vấn quan hệ — MariaDB 11.8 (InnoDB) so với PostgreSQL 17, cùng dữ liệu và cùng chỉ mục.

PostgreSQL là bản đối chứng (bench/compare/docker-compose.yml), không thuộc hệ thống. Chép nguyên article, category,
item, article_item từ MariaDB. Năm truy vấn lấy từ cách hệ thống dùng dữ liệu:
  Q1 tra bài theo khóa chính       Q2 transaction của một bài     Q3 đếm số bài chứa một từ
  Q4 top từ theo chuyên mục        Q5 bài test trùng bài train theo body_md5
Hai engine chạy xen kẽ trong 3 vòng để nhiễu của máy rơi đều cho cả hai; có so kết quả để chắc hai bên trả lời cùng một câu hỏi.

Chạy: .venv-exp/bin/python src/system/bench/edb7_postgres.py
"""
import hashlib
import os
import time

import numpy as np
import psycopg

from common import lat_stats, save
from config import connect_mariadb

ROUNDS = 3
N_POINT, N_HEAVY = 1000, 3
BATCH = 2000

DDL = """
DROP TABLE IF EXISTS article_item, item, article, category;
CREATE TABLE category (id smallint PRIMARY KEY, code char(2) NOT NULL UNIQUE, name varchar(64) NOT NULL);
CREATE TABLE article (
  id integer PRIMARY KEY, category_id smallint NOT NULL REFERENCES category (id), split text NOT NULL,
  source_file varchar(128) NOT NULL UNIQUE, title varchar(512) NOT NULL, body text NOT NULL, body_md5 bytea,
  body_syl text NOT NULL, body_seg text NOT NULL, n_syl integer NOT NULL, n_word integer NOT NULL);
CREATE TABLE item (
  id integer PRIMARY KEY, token varchar(128) COLLATE "C" NOT NULL UNIQUE, df_train integer NOT NULL, idf real,
  is_stop boolean NOT NULL);
CREATE TABLE article_item (
  article_id integer NOT NULL REFERENCES article (id), item_id integer NOT NULL REFERENCES item (id),
  tf smallint NOT NULL, tfidf real NOT NULL, rnk smallint NOT NULL, PRIMARY KEY (article_id, item_id));
"""
INDEXES = """
CREATE INDEX ix_split_cat ON article (split, category_id);
CREATE INDEX ix_body_md5 ON article (body_md5);
CREATE INDEX ix_item_article ON article_item (item_id, article_id);
"""
TABLES = {
    "category": "id, code, name",
    "article": "id, category_id, split, source_file, title, body, body_md5, body_syl, body_seg, n_syl, n_word",
    "item": "id, token, df_train, idf, is_stop",
    "article_item": "article_id, item_id, tf, tfidf, rnk",
}
Q4 = """SELECT code, token, n_article, rk FROM (
  SELECT c.code, i.token, COUNT(*) AS n_article,
         ROW_NUMBER() OVER (PARTITION BY c.id ORDER BY COUNT(*) DESC, i.token) AS rk
  FROM article a JOIN article_item ai ON ai.article_id = a.id
  JOIN item i ON i.id = ai.item_id JOIN category c ON c.id = a.category_id
  WHERE a.split = 'train' GROUP BY c.id, c.code, i.id, i.token) t WHERE rk <= 20 ORDER BY code, rk"""
Q5 = """SELECT COUNT(DISTINCT te.id) FROM article te JOIN article tr ON tr.body_md5 = te.body_md5
  WHERE te.split = 'test' AND tr.split = 'train'"""
QUERIES = {
    "Q1": ("SELECT title, n_word FROM article WHERE id = %s", "article"),
    "Q2": ("SELECT i.token, ai.rnk FROM article_item ai JOIN item i ON i.id = ai.item_id"
           " WHERE ai.article_id = %s ORDER BY ai.rnk", "article"),
    "Q3": ("SELECT COUNT(*) FROM article_item WHERE item_id = %s", "item"),
    "Q4": (Q4, None),
    "Q5": (Q5, None),
}


def connect_pg():
    # prepare_threshold=None: tắt prepared statement tự động, vì pymysql cũng ghép SQL ở client rồi gửi văn bản.
    return psycopg.connect(host="127.0.0.1", port=55433, user="t2v", dbname="trans2vec", autocommit=True,
                           password=os.getenv("CMP_POSTGRES_PASSWORD", "t2v_pass"), prepare_threshold=None)


def already_loaded(pg, my):
    """Cho phép chạy lại sau lỗi mà không chép lại dữ liệu."""
    try:
        n = pg.execute("SELECT COUNT(*) FROM article_item").fetchone()[0]
        m = pg.execute("SELECT COUNT(*) FROM pg_indexes WHERE indexname = 'ix_item_article'").fetchone()[0]
    except psycopg.errors.UndefinedTable:
        return False
    with my.cursor() as c:
        c.execute("SELECT COUNT(*) FROM article_item")
        return n == c.fetchone()[0] and m == 1


def load(pg, my):
    pg.execute(DDL)
    t0 = time.time()
    for name, cols in TABLES.items():
        # SSCursor: bảng article 2,4 GB không nạp hết vào RAM của client được.
        with my.cursor(__import__("pymysql").cursors.SSCursor) as src, pg.cursor() as dst:
            src.execute(f"SELECT {cols} FROM {name} ORDER BY 1" + (", 2" if name == "article_item" else ""))
            n = 0
            with dst.copy(f"COPY {name} ({cols}) FROM STDIN") as cp:
                while rows := src.fetchmany(BATCH):
                    for r in rows:
                        cp.write_row(r)
                    n += len(rows)
                    if n % 500000 < BATCH:
                        print(f"  {name}: {n:,} dòng, {time.time() - t0:.0f} s", flush=True)
        print(f"  {name}: xong {n:,} dòng", flush=True)
    load_s = time.time() - t0
    t0 = time.time()
    pg.execute(INDEXES)
    index_s = time.time() - t0
    # VACUUM cập nhật visibility map; thiếu nó PostgreSQL không dùng được index-only scan ở Q3.
    pg.execute("VACUUM ANALYZE")
    return {"load_s": load_s, "index_s": index_s}


def sample_args(my):
    rng = np.random.default_rng(0)
    with my.cursor() as c:
        c.execute("SELECT id FROM article ORDER BY id")
        articles = [r[0] for r in c.fetchall()]
        c.execute("SELECT id FROM item WHERE idf IS NOT NULL ORDER BY id")
        items = [r[0] for r in c.fetchall()]
    pick = lambda xs: [int(x) for x in rng.choice(xs, N_POINT, replace=False)]
    return {"article": pick(articles), "item": pick(items)}


def fingerprint(rows):
    return hashlib.sha1(repr([tuple(str(x) for x in r) for r in rows]).encode()).hexdigest()


def run_once(exec_fn, sql, args):
    """Trả (độ trễ ms, dấu vân tay kết quả). Đo gồm cả lấy hết dòng về client, như ứng dụng thật."""
    lat, prints = [], []
    for a in args:
        t0 = time.perf_counter()
        rows = exec_fn(sql, a)
        lat.append((time.perf_counter() - t0) * 1000)
        prints.append(fingerprint(rows))
    return lat, prints


def sizes(pg, my):
    with my.cursor() as c:
        c.execute("SELECT table_name, data_length + index_length FROM information_schema.tables"
                  " WHERE table_schema = DATABASE() AND table_name IN ('category','article','item','article_item')")
        my_b = {k: int(v) for k, v in c.fetchall()}
    pg_b = {t: pg.execute(f"SELECT pg_total_relation_size('{t}')").fetchone()[0] for t in TABLES}
    return {"mariadb_bytes": my_b, "postgres_bytes": pg_b}


def main():
    my, pg = connect_mariadb(autocommit=True), connect_pg()
    my.cursor().execute("SET SESSION max_statement_time = 0")
    build = {}
    if already_loaded(pg, my):
        print("PostgreSQL đã có dữ liệu, bỏ qua bước chép", flush=True)
    else:
        print("Chép dữ liệu sang PostgreSQL", flush=True)
        build = load(pg, my)
        print(build, flush=True)
    samples = sample_args(my)
    cur = my.cursor()

    def exec_my(sql, a):
        cur.execute(sql, None if a is None else (a,))
        return cur.fetchall()

    def exec_pg(sql, a):
        return pg.execute(sql, None if a is None else (a,)).fetchall()

    engines = {"mariadb": exec_my, "postgres": exec_pg}
    # Mốc khứ hồi: pymysql thuần Python còn psycopg dùng libpq viết bằng C, phần chênh này không phải của engine.
    baseline = {}
    for e, fn in engines.items():
        lat, _ = run_once(fn, "SELECT 1", [None] * 2000)
        baseline[e] = lat_stats(lat)
        print(f"SELECT 1 {e}: p50={baseline[e]['p50_ms']:.3f} ms", flush=True)

    lat = {(e, q): [] for e in engines for q in QUERIES}
    prints = {}
    for q, (sql, src) in QUERIES.items():
        args = samples[src] if src else [None] * N_HEAVY
        for e, fn in engines.items():
            run_once(fn, sql, args[:1 if src is None else 50])  # làm nóng bộ đệm, không tính
        for rnd in range(ROUNDS):
            for e, fn in engines.items():
                l, p = run_once(fn, sql, args)
                lat[e, q] += l
                prints[e, q] = p
                print(f"{q} vòng {rnd + 1} {e}: p50={np.percentile(l, 50):.2f} ms", flush=True)

    rows = []
    for q in QUERIES:
        same = prints["mariadb", q] == prints["postgres", q]
        print(f"{q}: kết quả hai engine {'giống nhau' if same else 'KHÁC NHAU'}", flush=True)
        for e in engines:
            rows.append({"query": q, "engine": e, "n": len(lat[e, q]), "same_result": same, **lat_stats(lat[e, q])})

    plans = {}
    for q, (sql, src) in QUERIES.items():
        a = samples[src][0] if src else None
        plans[q] = {"postgres": [r[0] for r in exec_pg("EXPLAIN " + sql, a)], "mariadb": [str(r) for r in exec_my("EXPLAIN " + sql, a)]}
    versions = {"mariadb": exec_my("SELECT VERSION()", None)[0][0], "postgres": exec_pg("SELECT version()", None)[0][0]}
    save("edb7_postgres", {"rows": rows, "baseline_select1": baseline, "build": build, "sizes": sizes(pg, my),
                           "plans": plans, "versions": versions, "rounds": ROUNDS})
    for r in rows:
        print(f"{r['query']} {r['engine']:<9} n={r['n']:<5} p50={r['p50_ms']:>10.2f} p95={r['p95_ms']:>10.2f} same={r['same_result']}")


if __name__ == "__main__":
    main()
