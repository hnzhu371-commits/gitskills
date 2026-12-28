# -*- coding: utf-8 -*-
"""skills_index.json + zh.json + catimg/*.png -> public/skills.json + public/media/cats/*.webp"""
import json
import os
import sys

from PIL import Image

BUILD = r"D:\Doubao\Gitskills\_build"
PUB = r"D:\Doubao\Gitskills\cloudflare\public"
sys.path.insert(0, BUILD)
from skills_build import CATS, RISKS, pretty, src_label  # noqa: E402

SRC = os.path.join(BUILD, "aas", "skills_index.json")
ZH = os.path.join(BUILD, "zh.json")
CATIMG = os.path.join(BUILD, "catimg")
OUT = os.path.join(PUB, "skills.json")
CATOUT = os.path.join(PUB, "media", "cats")


def make_webps():
    os.makedirs(CATOUT, exist_ok=True)
    made = []
    for f in os.listdir(CATIMG):
        if not f.endswith(".png"):
            continue
        k = f[:-4]
        im = Image.open(os.path.join(CATIMG, f)).convert("RGB")
        w, h = im.size
        tw = 560
        im = im.resize((tw, int(tw * h / w)), Image.LANCZOS)
        dst = os.path.join(CATOUT, k + ".webp")
        im.save(dst, "WEBP", quality=74, method=6)
        made.append((k, os.path.getsize(dst)))
    print(f"webp {len(made)} 张，共 {sum(s for _, s in made)/1024:.0f} KB")


def main():
    make_webps()
    raw = json.load(open(SRC, encoding="utf-8"))
    zh = json.load(open(ZH, encoding="utf-8"))
    avail = {f[:-5] for f in os.listdir(CATOUT) if f.endswith(".webp")}

    cats = {}
    items = []
    seen = set()
    miss_zh = 0
    for x in raw:
        i = x.get("id") or ""
        if not i or i in seen:
            continue
        seen.add(i)
        c = x.get("category") or ""
        if c not in CATS:
            CATS[c] = (c.replace("-", " ").title(), "")
        cats[c] = cats.get(c, 0) + 1
        targets = [k for k, v in ((x.get("plugin") or {}).get("targets") or {}).items() if v == "supported"]
        q = (x.get("description") or "").strip()
        line = zh.get(i, "").strip()
        if not line:
            miss_zh += 1
            line = q[:110].rstrip(". ") + "."
        items.append({
            "i": i,
            "p": pretty(x.get("name") or i),
            "f": x.get("path") or ("skills/" + i),
            "c": c,
            "r": x.get("risk") or "unknown",
            "l": "" if (x.get("license") or "NOASSERTION") in ("NOASSERTION", "") else (x.get("license") or "")[:28],
            "t": "".join({"claude": "C", "codex": "X"}.get(k, "") for k in targets),
            "s": src_label(x.get("source")),
            "d": x.get("date_added") or "",
            "q": q,
            "z": line,
        })

    order = sorted(cats, key=lambda k: -cats[k])
    cat_list = []
    for idx, k in enumerate(order):
        n, d = CATS[k]
        cat_list.append({"k": k, "n": n, "d": d, "c": cats[k],
                         "hue": round((idx * 137.508) % 360),
                         "img": f"media/cats/{k}.webp" if k in avail else ""})

    items.sort(key=lambda z: (z["c"], z["i"]))
    data = {
        "total": len(items),
        "source": "sickn33/agentic-awesome-skills",
        "cats": cat_list,
        "risks": {k: {"n": v[0], "d": v[1]} for k, v in RISKS.items()},
        "items": items,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print(f"items {len(items)} | cats {len(cat_list)} | 有图分类 {sum(1 for c in cat_list if c['img'])} | 无中文 {miss_zh} | {os.path.getsize(OUT)/1e6:.2f} MB")
    print("样例:", json.dumps(items[:2], ensure_ascii=False)[:400])


if __name__ == "__main__":
    main()
