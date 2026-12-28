# -*- coding: utf-8 -*-
"""把 47 条中文自述仓库的英文一句话写进 repos.json / latest.json 的 en 字段。"""
import json, re
cjk = re.compile(r"[\u4e00-\u9fa5]")
B = r"D:\Doubao\Gitskills\cloudflare\public" + "\\"
EN = json.load(open(r"D:\Doubao\Gitskills\_build\en_repodesc.json", encoding="utf-8"))
for f in ["repos.json", "latest.json"]:
    d = json.load(open(B + f, encoding="utf-8"))
    hit = 0
    miss = []
    for i in d["items"]:
        if cjk.search(i.get("desc") or ""):
            v = EN.get(i["full"])
            if v:
                i["en"] = v
                hit += 1
            else:
                miss.append(i["full"])
    json.dump(d, open(B + f, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f, "写入", hit, "缺", len(miss), miss[:5])
