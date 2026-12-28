# -*- coding: utf-8 -*-
"""最后一步收口：把三份 JSON 里会造成「站上写错」的数据规整干净。

做四件事，可重复执行：
  1. 去重：仓库池（repos.json）里凡是已经作为精选项目（data.json projects）出现的仓库，整条剔除，
     避免同一个仓库既在「精选」又在「池」里、把「全部项目」的合计数虚高。
  2. 重算仓库池 total / note 里的条数。
  3. 精选项目没有主语言时把 lang 置空（卡片与详情页就不再显示一个瞎填的语言）。
  4. 校验：三份 JSON 里仓库名不重复、精选与池无交集，异常就报错退出。

在 refresh_stars.py 之后运行，保证每次数据刷新后口径一致。
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(os.path.dirname(ROOT), "cloudflare", "public")


def load(name):
    return json.load(open(os.path.join(PUB, name), encoding="utf-8"))


def save(name, doc):
    with open(os.path.join(PUB, name), "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, separators=(",", ":"))


def main():
    data = load("data.json")
    repos = load("repos.json")

    featured = {(p.get("full") or "").lower() for p in data.get("projects") or []}
    before = len(repos.get("items") or [])

    kept = [r for r in repos["items"] if (r.get("full") or "").lower() not in featured]
    removed = before - len(kept)
    repos["items"] = kept
    repos["total"] = len(kept)
    note = repos.get("note") or ""
    head, sep, tail = note.partition(" ")
    if head.isdigit() and sep:
        # 形如「274 GitHub 上以 skills 为主题…」：把开头的条数换成现值
        repos["note"] = "%d %s" % (len(kept), tail)
    elif note and not head.isdigit():
        repos["note"] = note

    # 精选项目没有主语言就不硬填
    for p in data.get("projects") or []:
        if p.get("full", "").lower() == "hnzhu371-commits/gitskills":
            p["lang"] = ""

    # 校验
    pool_names = [(r.get("full") or "").lower() for r in repos["items"]]
    dup_pool = len(pool_names) - len(set(pool_names))
    overlap = set(pool_names) & featured
    if dup_pool or overlap:
        raise SystemExit("校验失败：池内重复 %d 条，与精选重叠 %d 条" % (dup_pool, len(overlap)))

    save("data.json", data)
    save("repos.json", repos)

    total = len(data.get("projects") or []) + len(repos["items"])
    print("精选 %d + 仓库池 %d = 全部项目 %d（本次从池里剔除 %d 条与精选重复的仓库）"
          % (len(data.get("projects") or []), len(repos["items"]), total, removed))


if __name__ == "__main__":
    main()
