# -*- coding: utf-8 -*-
"""并发把英文描述翻成中文一句话，断点续存。

分片: 每个 worker 处理自己的桶，结果写 _build/zh_part_<k>.json，最后 merge 成 _build/zh.json
用法:
  python translate_skills.py            # 全量续跑
  python translate_skills.py --limit 40 # 只跑 40 条试试
"""
import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = r"D:\Doubao\Gitskills"
BUILD = os.path.join(ROOT, "_build")
SRC = os.path.join(BUILD, "aas", "skills_index.json")
OUT = os.path.join(BUILD, "zh.json")
PROXY = "http://127.0.0.1:7897"
API = "https://translate.googleapis.com/translate_a/single?client=gtx&sl=en&tl=zh-CN&dt=t&q="

os.environ["HTTPS_PROXY"] = PROXY
os.environ["HTTP_PROXY"] = PROXY

WORKERS = 8
BATCH = 8
MAXQ = 260
SLEEP = 0.35


def part_path(k):
    return os.path.join(BUILD, f"zh_part_{k}.json")


def jload(p, default):
    if os.path.exists(p):
        try:
            return json.load(open(p, encoding="utf-8"))
        except Exception:
            pass
    return default


def jsave(p, obj):
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, p)


def translate(text):
    url = API + urllib.parse.quote(text)
    for attempt in range(6):
        try:
            raw = urllib.request.urlopen(url, timeout=30).read().decode("utf-8")
            j = json.loads(raw)
            return "".join(seg[0] for seg in j[0] if seg and seg[0])
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503):
                time.sleep(2.0 * (attempt + 1))
                continue
            return None
        except Exception:
            time.sleep(1.2 * (attempt + 1))
    return None


def clean(s):
    s = re.sub(r"\s+", " ", (s or "")).strip()
    s = re.sub(r"^(?:This skill|A skill|Skill)\s*[:—-]?\s*", "", s, flags=re.I)
    return s


def run_worker(k, todo, done, lock_holder):
    part = part_path(k)
    mine = jload(part, {})
    t0 = time.time()
    n_ok = 0
    for n in range(0, len(todo), BATCH):
        chunk = [(i, q) for i, q in todo[n:n + BATCH] if i not in mine]
        if not chunk:
            continue
        joined = "\n".join(q[:MAXQ] for _, q in chunk)
        res = None
        for _ in range(2):
            res = translate(joined)
            if res:
                break
            time.sleep(1.0)
        if not res:
            continue
        lines = [l.strip() for l in res.split("\n") if l.strip()]
        for (sid, _), line in zip(chunk, lines):
            v = line.rstrip("。") + "。"
            mine[sid] = v if len(v) > 3 else ""
        n_ok += len(chunk)
        if (n // BATCH) % 8 == 0:
            jsave(part, mine)
        time.sleep(SLEEP)
    jsave(part, mine)
    print(f"[w{k}] {len(mine)} 条 / {len(todo)} 任务 / {time.time()-t0:.0f}s", flush=True)


def main():
    limit = None
    for i, a in enumerate(sys.argv):
        if a == "--limit":
            limit = int(sys.argv[i + 1])

    items = json.load(open(SRC, encoding="utf-8"))
    done = jload(OUT, {})
    for k in range(WORKERS):
        done.update(jload(part_path(k), {}))

    todo = []
    seen = set()
    for x in items:
        i = x.get("id")
        if not i or i in seen or i in done:
            continue
        seen.add(i)
        q = clean(x.get("description"))
        if len(q) < 12:
            continue
        todo.append((i, q))
    if limit:
        todo = todo[:limit]

    print(f"待翻译 {len(todo)} 条（已完成 {len(done)}）", flush=True)
    buckets = [[] for _ in range(WORKERS)]
    for idx, z in enumerate(todo):
        buckets[idx % WORKERS].append(z)

    ths = [threading.Thread(target=run_worker, args=(k, buckets[k], done, None), daemon=True)
           for k in range(WORKERS)]
    for t in ths:
        t.start()
    for t in ths:
        t.join()

    merged = dict(done)
    for k in range(WORKERS):
        merged.update(jload(part_path(k), {}))
    jsave(OUT, merged)
    print(f"合并完成 {len(merged)} 条 -> {OUT}", flush=True)


if __name__ == "__main__":
    main()
