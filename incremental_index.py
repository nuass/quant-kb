#!/usr/bin/env python3
"""增量向 kb_index.json / kb_vectors.npy 追加新 chunk，避免全量 rebuild。"""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import requests

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))
from kb_server import load_chunks, INDEX_PATH, VECTORS_PATH, ARK_EMB_API, ARK_EMB_MODEL

ARK_EMB_KEY = os.environ["ARK_EMB_KEY"]

S = requests.Session()
S.trust_env = False


def embed(text: str) -> list[float]:
    for attempt in range(3):
        try:
            r = S.post(
                ARK_EMB_API,
                headers={"Authorization": f"Bearer {ARK_EMB_KEY}", "Content-Type": "application/json"},
                json={"model": ARK_EMB_MODEL, "input": [{"type": "text", "text": text}]},
                timeout=30,
            )
            r.raise_for_status()
            return r.json()["data"]["embedding"]
        except (requests.ConnectionError, requests.Timeout) as e:
            if attempt == 2:
                raise
            time.sleep(3 * (attempt + 1))


def main():
    fresh_chunks = load_chunks()
    print(f"load_chunks -> {len(fresh_chunks)} chunks")

    old_chunks = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    old_vecs = np.load(VECTORS_PATH)
    print(f"existing index: {len(old_chunks)} chunks, vecs {old_vecs.shape}")

    old_keys = {(c["title"], c["content"]) for c in old_chunks}
    new_chunks = [c for c in fresh_chunks if (c["title"], c["content"]) not in old_keys]
    print(f"new chunks to embed: {len(new_chunks)}")
    for c in new_chunks:
        print(f"  + {c['title'][:80]}")

    if not new_chunks:
        print("nothing to do")
        return

    new_vecs = []
    for i, c in enumerate(new_chunks):
        text = f"{c['title']}\n{c['content']}"
        v = embed(text)
        new_vecs.append(v)
        print(f"  [{i+1}/{len(new_chunks)}] embedded {c['title'][:60]}")
        time.sleep(0.4)
    new_vecs_np = np.array(new_vecs, dtype=np.float32)

    merged_chunks = old_chunks + new_chunks
    merged_vecs = np.vstack([old_vecs, new_vecs_np])
    INDEX_PATH.write_text(json.dumps(merged_chunks, ensure_ascii=False, indent=2), encoding="utf-8")
    np.save(VECTORS_PATH, merged_vecs)
    print(f"saved: {len(merged_chunks)} chunks, vecs {merged_vecs.shape}")


if __name__ == "__main__":
    main()
