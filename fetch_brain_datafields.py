#!/usr/bin/env python3
"""抓取所有 dataset 的 data-fields 详情，缓存到 brain_datafields_cache.json + brain_datafields_vectors.npy。
运行前需设置 ARK_EMB_KEY 环境变量。"""
import json
import os
import socket
import sys
import time
from pathlib import Path

import numpy as np
import requests
from requests.auth import HTTPBasicAuth

# DNS override: 本机 DNS 偶发解析失败，硬编码 fallback IP
_orig_gai = socket.getaddrinfo
_DNS_MAP = {
    "api.worldquantbrain.com": "184.72.100.49",
    "ark.cn-beijing.volces.com": None,  # 火山有 CDN，走系统解析
}


def _patched_gai(host, port, *a, **kw):
    fallback = _DNS_MAP.get(host)
    try:
        return _orig_gai(host, port, *a, **kw)
    except socket.gaierror:
        if fallback:
            return _orig_gai(fallback, port, *a, **kw)
        raise


socket.getaddrinfo = _patched_gai

ROOT = Path(__file__).parent
CRED = Path(__file__).resolve().parent.parent / 'brain_credentials.txt'
CACHE_JSON = ROOT / "brain_datafields_cache.json"
CACHE_VEC = ROOT / "brain_datafields_vectors.npy"
PROGRESS = ROOT / "brain_datafields_progress.json"

API = "https://api.worldquantbrain.com"
ARK_EMB_API = "https://ark.cn-beijing.volces.com/api/v3/embeddings/multimodal"
ARK_EMB_MODEL = "doubao-embedding-vision-251215"
ARK_EMB_KEY = os.environ["ARK_EMB_KEY"]

REGION = "USA"
UNIVERSE = "TOP3000"
DELAY = 1

S = requests.Session()
S.trust_env = False


def login():
    u, p = json.load(open(CRED))
    S.auth = HTTPBasicAuth(u, p)
    r = S.post(f"{API}/authentication", timeout=30)
    r.raise_for_status()
    print(f"login ok status={r.status_code}")


def fetch_datasets():
    r = S.get(f"{API}/data-sets?instrumentType=EQUITY&limit=50&region={REGION}&universe={UNIVERSE}&delay={DELAY}", timeout=30)
    r.raise_for_status()
    j = r.json()
    print(f"datasets total: {j.get('count')}")
    return j["results"]


def fetch_fields_for_dataset(ds_id: str) -> list[dict]:
    out = []
    limit = 50
    offset = 0
    while True:
        url = (
            f"{API}/data-fields?instrumentType=EQUITY"
            f"&limit={limit}&offset={offset}"
            f"&region={REGION}&universe={UNIVERSE}&delay={DELAY}"
            f"&dataset.id={ds_id}"
        )
        got = False
        for attempt in range(6):
            try:
                r = S.get(url, timeout=30)
                if r.status_code == 200:
                    got = True
                    break
                if r.status_code == 429:
                    wait = float(r.headers.get("Retry-After", 5))
                    print(f"  429 {ds_id} offset={offset}, sleep {wait}s")
                    time.sleep(wait)
                    continue
                print(f"  HTTP {r.status_code} {ds_id} offset={offset}: {r.text[:150]}")
                time.sleep(3)
            except (requests.ConnectionError, requests.Timeout) as e:
                print(f"  conn err {ds_id} offset={offset}: {e}")
                time.sleep(3 * (attempt + 1))
        if not got:
            print(f"    ✗ {ds_id} offset={offset} FAILED")
            return out
        j = r.json()
        results = j.get("results", [])
        out.extend(results)
        cnt = j.get("count", 0)
        if len(out) >= cnt or not results:
            break
        offset += limit
        time.sleep(1.5)  # gentle pacing
    return out


def to_chunks(datasets: list[dict], fields_by_ds: dict[str, list[dict]]) -> list[dict]:
    chunks = []
    for ds in datasets:
        ds_id = ds["id"]
        fields = fields_by_ds.get(ds_id, [])
        for f in fields:
            fid = f.get("id", "?")
            desc = f.get("description", "") or ""
            ftype = f.get("type", "")
            subcat = (f.get("subcategory") or {}).get("name", "") if isinstance(f.get("subcategory"), dict) else ""
            coverage = f.get("coverage", "")
            content = (
                f"字段 ID: {fid}\n"
                f"所属数据集: {ds['name']} ({ds_id})\n"
                f"类型: {ftype}\n"
                f"子分类: {subcat}\n"
                f"Coverage: {coverage}\n"
                f"描述: {desc}"
            )
            chunks.append({
                "title": f"[DataField/{ds_id}] {fid}",
                "content": content,
                "source": "brain-official-datafield",
                "source_id": fid,
                "dataset_id": ds_id,
            })
    return chunks


def embed_texts(texts: list[str]) -> np.ndarray:
    # ARK 用独立 session，避免 BRAIN 的 HTTPBasicAuth 干扰 Bearer
    ES = requests.Session()
    ES.trust_env = False
    vectors = []
    for i, t in enumerate(texts):
        for attempt in range(3):
            try:
                r = ES.post(
                    ARK_EMB_API,
                    headers={"Authorization": f"Bearer {ARK_EMB_KEY}", "Content-Type": "application/json"},
                    json={"model": ARK_EMB_MODEL, "input": [{"type": "text", "text": t[:6000]}]},
                    timeout=30,
                )
                r.raise_for_status()
                vectors.append(r.json()["data"]["embedding"])
                break
            except (requests.ConnectionError, requests.Timeout) as e:
                if attempt == 2:
                    print(f"  ✗ embed [{i}] failed after retries: {e}")
                    vectors.append([0.0] * 2048)
                    break
                time.sleep(3 * (attempt + 1))
        if (i + 1) % 50 == 0:
            print(f"  embed {i+1}/{len(texts)}")
            # 每 50 次做一次断点保存
            np.save(str(CACHE_VEC).replace(".npy", ".partial.npy"), np.array(vectors, dtype=np.float32))
        time.sleep(0.3)
    return np.array(vectors, dtype=np.float32)


def main():
    login()
    datasets = fetch_datasets()

    # 先抓完 fields，再统一 embed
    fields_by_ds = {}
    if PROGRESS.exists():
        fields_by_ds = json.loads(PROGRESS.read_text())
        print(f"resumed: {len(fields_by_ds)} datasets already fetched")
    for ds in datasets:
        if ds["id"] in fields_by_ds:
            continue
        print(f"fetching fields for {ds['id']} ({ds['name']}) fieldCount={ds.get('fieldCount')}")
        fields = fetch_fields_for_dataset(ds["id"])
        print(f"  got {len(fields)} fields")
        fields_by_ds[ds["id"]] = fields
        PROGRESS.write_text(json.dumps(fields_by_ds, ensure_ascii=False))
    total = sum(len(v) for v in fields_by_ds.values())
    print(f"total fields fetched: {total}")

    chunks = to_chunks(datasets, fields_by_ds)
    print(f"chunks to embed: {len(chunks)}")
    texts = [f"{c['title']}\n{c['content']}" for c in chunks]
    vecs = embed_texts(texts)
    CACHE_JSON.write_text(json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8")
    np.save(CACHE_VEC, vecs)
    print(f"saved: {CACHE_JSON} ({CACHE_JSON.stat().st_size} bytes)")
    print(f"saved: {CACHE_VEC} {vecs.shape}")


if __name__ == "__main__":
    main()
