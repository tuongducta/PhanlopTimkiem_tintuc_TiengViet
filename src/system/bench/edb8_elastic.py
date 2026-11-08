"""E-DB8: thời gian truy vấn — Manticore 29.9 so với Elasticsearch 8.19, toàn văn BM25 và vector HNSW.

Giao thức như E-DB1, E-DB2: 1.000 truy vấn kw/doc trên cột body_seg (cả hai giữ dấu và '_', k1=1,2, b=0,75);
33.759 vector JOI 128 chiều, M=16, so với top-10 vét cạn. Elasticsearch chỉ có HTTP nên cả hai đều gọi qua HTTP;
Manticore đo thêm qua cổng SQL mà hệ thống đang dùng. Bảng đo tên cmp_* và bị xóa sau khi đo, không đụng bảng `news`.

Chạy: .venv-exp/bin/python src/system/bench/edb8_elastic.py
"""
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pymysql
import requests

from common import Protocol, lat_stats, save, timed
from config import connect_manticore, connect_mariadb
from edb1_fulltext import MANTICORE_BM25
from edb2_vector import load_vectors

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
from sync_manticore import VI_CHARSET  # noqa: E402

ES, MC_HTTP = "http://127.0.0.1:59201", "http://127.0.0.1:9308/sql?mode=raw"
THREADS, M, EFS = 4, 16, [10, 40, 100, 200, 400]
BATCH = 1000


def es(session, method, path, **kw):
    r = session.request(method, ES + path, timeout=900, **kw)
    r.raise_for_status()
    return r.json()


def es_exists(s, name):
    return s.head(f"{ES}/{name}").status_code == 200


def es_finish(s, name, t0):
    """Gộp về 1 segment, tương ứng OPTIMIZE cutoff=1 bên Manticore."""
    es(s, "POST", f"/{name}/_refresh")
    es(s, "POST", f"/{name}/_forcemerge?max_num_segments=1")
    es(s, "POST", f"/{name}/_refresh")
    build_s = time.time() - t0
    st = es(s, "GET", f"/{name}/_stats/store,docs")["indices"][name]["primaries"]
    return {"build_s": build_s, "index_bytes": st["store"]["size_in_bytes"], "docs": st["docs"]["count"]}


def es_bulk(s, name, docs):
    body = "".join(json.dumps({"index": {"_id": i}}) + "\n" + json.dumps(d, ensure_ascii=False) + "\n" for i, d in docs)
    res = es(s, "POST", f"/{name}/_bulk", data=body.encode(), headers={"Content-Type": "application/x-ndjson"})
    if res["errors"]:
        raise RuntimeError(next(x for x in res["items"] if x["index"].get("error")))


def build_text(db, mc, s):
    """Cùng cột, cùng 84.132 bài như E-DB1 để idf hai bên tính trên cùng một kho."""
    with db.cursor(pymysql.cursors.SSCursor) as c, mc.cursor() as m:
        m.execute("DROP TABLE IF EXISTS cmp_ft")
        m.execute(f"CREATE TABLE cmp_ft (body_seg text indexed, split string attribute) charset_table='{VI_CHARSET}' min_word_len='1'")
        t0 = time.time()
        c.execute("SELECT id, body_seg, split FROM article ORDER BY id")
        while rows := c.fetchmany(BATCH):
            m.execute("INSERT INTO cmp_ft (id, body_seg, split) VALUES " + ",".join(m.mogrify("(%s,%s,%s)", r) for r in rows))
        m.execute("FLUSH RAMCHUNK cmp_ft")
        m.execute("OPTIMIZE TABLE cmp_ft OPTION sync=1, cutoff=1")
        mc_s = time.time() - t0
        m.execute("SHOW TABLE cmp_ft STATUS")
        st = dict(m.fetchall())
        mc_b = {"build_s": mc_s, "index_bytes": int(st["disk_bytes"]), "ram_bytes": int(st["ram_bytes"])}

    if es_exists(s, "cmp_ft"):
        es(s, "DELETE", "/cmp_ft")
    # Tách theo khoảng trắng để giữ '_' và dấu; _source tắt vì bảng Manticore cũng không lưu lại văn bản.
    es(s, "PUT", "/cmp_ft", json={
        "settings": {"number_of_shards": 1, "number_of_replicas": 0, "refresh_interval": "-1",
                     "analysis": {"analyzer": {"vi": {"type": "custom", "tokenizer": "whitespace", "filter": ["lowercase"]}}},
                     "similarity": {"bm25": {"type": "BM25", "k1": 1.2, "b": 0.75}}},
        "mappings": {"_source": {"enabled": False}, "properties": {
            "body_seg": {"type": "text", "analyzer": "vi", "similarity": "bm25"}, "split": {"type": "keyword"}}}})
    with db.cursor(pymysql.cursors.SSCursor) as c:
        t0 = time.time()
        c.execute("SELECT id, body_seg, split FROM article ORDER BY id")
        while rows := c.fetchmany(BATCH):
            es_bulk(s, "cmp_ft", [(i, {"body_seg": b, "split": sp}) for i, b, sp in rows])
    return mc_b, es_finish(s, "cmp_ft", t0)


def build_vec(mc, s, ids, Z):
    with mc.cursor() as m:
        m.execute("DROP TABLE IF EXISTS cmp_vec")
        m.execute(f"CREATE TABLE cmp_vec (vec float_vector knn_type='hnsw' knn_dims='128' hnsw_similarity='COSINE'"
                  f" hnsw_m='{M}' hnsw_ef_construction='200')")
        t0 = time.time()
        for i in range(0, len(ids), 500):
            m.execute("INSERT INTO cmp_vec (id, vec) VALUES " + ",".join(
                f"({a},(" + ",".join(f"{x:.6g}" for x in z) + "))" for a, z in zip(ids[i:i + 500], Z[i:i + 500])))
        m.execute("FLUSH RAMCHUNK cmp_vec")
        m.execute("OPTIMIZE TABLE cmp_vec OPTION sync=1, cutoff=1")
        mc_s = time.time() - t0
        m.execute("SHOW TABLE cmp_vec STATUS")
        st = dict(m.fetchall())
        mc_b = {"build_s": mc_s, "index_bytes": int(st["disk_bytes"]), "ram_bytes": int(st["ram_bytes"])}

    if es_exists(s, "cmp_vec"):
        es(s, "DELETE", "/cmp_vec")
    # Ghi rõ type=hnsw: mặc định của 8.x là int8_hnsw (lượng tử hóa), sẽ không còn so cùng thuật toán với Manticore.
    es(s, "PUT", "/cmp_vec", json={
        "settings": {"number_of_shards": 1, "number_of_replicas": 0, "refresh_interval": "-1"},
        "mappings": {"_source": {"enabled": False}, "properties": {"vec": {
            "type": "dense_vector", "dims": 128, "index": True, "similarity": "cosine",
            "index_options": {"type": "hnsw", "m": M, "ef_construction": 200}}}}})
    t0 = time.time()
    for i in range(0, len(ids), 500):
        es_bulk(s, "cmp_vec", [(a, {"vec": [float(f"{x:.6g}") for x in z]}) for a, z in zip(ids[i:i + 500], Z[i:i + 500])])
    return mc_b, es_finish(s, "cmp_vec", t0)


def es_text(s, terms):
    # track_total_hits=False: không đếm tổng để Elasticsearch được cắt tỉa top-k, là cách dùng đúng cho tìm kiếm.
    r = s.post(f"{ES}/cmp_ft/_search", json={
        "size": 100, "track_total_hits": False, "_source": False,
        "query": {"bool": {"must": {"match": {"body_seg": " ".join(terms)}}, "filter": {"term": {"split": "train"}}}}})
    r.raise_for_status()
    return [int(h["_id"]) for h in r.json()["hits"]["hits"]]


def mc_text_sql(terms):
    expr = ("@body_seg (" + " | ".join(terms) + ")").replace("\\", "\\\\").replace("'", "\\'")
    return f"SELECT id FROM cmp_ft WHERE MATCH('{expr}') AND split = 'train' LIMIT 100 {MANTICORE_BM25}"


def mc_http(s, sql):
    r = s.post(MC_HTTP, data={"query": sql})
    r.raise_for_status()
    res = r.json()[0]
    if res.get("error"):
        raise RuntimeError(res["error"])
    return [int(x["id"]) for x in res["data"]]


def es_knn(s, z, ef):
    r = s.post(f"{ES}/cmp_vec/_search", json={
        "size": 10, "_source": False,
        "knn": {"field": "vec", "query_vector": [float(f"{x:.6g}") for x in z], "k": 10, "num_candidates": max(ef, 10)}})
    r.raise_for_status()
    return [int(h["_id"]) for h in r.json()["hits"]["hits"]]


def mc_knn_sql(z, ef):
    return "SELECT id FROM cmp_vec WHERE knn(vec, 10, (" + ",".join(f"{x:.6g}" for x in z) + f"), {{ef={max(ef, 10)}}}) LIMIT 10"


def qps(make_fn, queries):
    """Mỗi luồng một session/kết nối riêng, như E-DB1."""
    def worker(chunk):
        fn = make_fn()
        for q in chunk:
            fn(q)

    t0 = time.perf_counter()
    with ThreadPoolExecutor(THREADS) as ex:
        list(ex.map(worker, [queries[i::THREADS] for i in range(THREADS)]))
    return len(queries) / (time.perf_counter() - t0)


def measure(fn, make_fn, queries):
    timed(fn, queries)  # làm nóng: JVM và bộ đệm trang, không tính
    res, lat = timed(fn, queries)
    return res, {**lat_stats(lat), "qps_4thread": qps(make_fn, queries)}


def main():
    db, mc, s = connect_mariadb(autocommit=True), connect_manticore(), requests.Session()
    print("Elasticsearch", es(s, "GET", "/")["version"]["number"], flush=True)
    P = Protocol(db)
    with db.cursor() as c:
        c.execute("SELECT MAX(id) FROM model_run WHERE kind = 'trans2vec-joi'")
        run = c.fetchone()[0]
        Ztr, Zq = load_vectors(c, run, P.train_ids), load_vectors(c, run, P.qids)
    tr = np.array(P.train_ids)
    truth = [set(e) for e in tr[np.argsort(-(Zq @ Ztr.T), axis=1)[:, :10]]]

    print("Dựng chỉ mục toàn văn", flush=True)
    mc_ft, es_ft = build_text(db, mc, s)
    print(" manticore", mc_ft, "\n elastic", es_ft, flush=True)
    print("Dựng chỉ mục vector", flush=True)
    mc_v, es_v = build_vec(mc, s, P.train_ids, Ztr)
    print(" manticore", mc_v, "\n elastic", es_v, flush=True)

    def sql_fn(make_sql):
        def make():
            con = connect_manticore()
            cur = con.cursor()

            def f(q):
                cur.execute(make_sql(q))
                return [r[0] for r in cur.fetchall()]
            return f
        return make

    def http_fn(call):
        def make():
            sess = requests.Session()
            return lambda q: call(sess, q)
        return make

    text_rows = []
    for kind in ["kw", "doc"]:
        queries = P.queries(kind)
        cfgs = {"manticore-http": http_fn(lambda ss, q: mc_http(ss, mc_text_sql(q))),
                "elastic-http": http_fn(es_text),
                "manticore-sql": sql_fn(mc_text_sql)}
        for name, make in cfgs.items():
            res, st = measure(make(), make, queries)
            m_ = P.metrics(res)
            text_rows.append({"engine": name, "query": kind, **m_, **st})
            print(f"{name:<15} {kind:<4} nDCG@10={m_['ndcg@10']:.4f} p50={st['p50_ms']:.2f} p95={st['p95_ms']:.2f} "
                  f"QPS={st['qps_4thread']:.0f}", flush=True)

    vec_rows = []
    zs = list(Zq)
    for ef in EFS:
        cfgs = {"manticore-http": http_fn(lambda ss, z, ef=ef: mc_http(ss, mc_knn_sql(z, ef))),
                "elastic-http": http_fn(lambda ss, z, ef=ef: es_knn(ss, z, ef))}
        for name, make in cfgs.items():
            res, st = measure(make(), make, zs)
            rec = float(np.mean([len(t & set(x)) / 10 for t, x in zip(truth, res)]))
            vec_rows.append({"engine": name, "ef": ef, "recall@10": rec, **st})
            print(f"{name:<15} ef={ef:<4} recall@10={rec:.4f} p50={st['p50_ms']:.2f} p95={st['p95_ms']:.2f}", flush=True)

    save("edb8_elastic", {"text": text_rows, "vector": vec_rows,
                          "build": {"manticore_text": mc_ft, "elastic_text": es_ft, "manticore_vec": mc_v, "elastic_vec": es_v},
                          "es_version": es(s, "GET", "/")["version"]["number"], "es_heap": "2g", "M": M,
                          "n_train": len(tr), "n_queries": len(Zq)})
    with mc.cursor() as m:
        m.execute("DROP TABLE IF EXISTS cmp_ft")
        m.execute("DROP TABLE IF EXISTS cmp_vec")


if __name__ == "__main__":
    main()
