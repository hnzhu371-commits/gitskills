# -*- coding: utf-8 -*-
"""构建「最新」专栏：上周（周一~周日）GitHub 新发布的 skill 类仓库 -> public/latest.json

流程：GitHub Search 抓取 -> 去重清洗 -> 按 star 取前 N -> OG 封面转 webp -> 中文一句话 -> 写 latest.json
用法：
  python latest_build.py                # 用上一个自然周
  python latest_build.py --week 2026-12-21   # 指定某周的周一
  python latest_build.py --top 30
"""
import argparse
import datetime as dt
import hashlib
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(os.path.dirname(ROOT), "cloudflare", "public")
OG = os.path.join(PUB, "media", "og")
ZHC = os.path.join(ROOT, "latest_zh.json")          # 中文缓存，避免重复翻译
ENC = os.path.join(ROOT, "latest_en.json")          # 英文缓存（原文非英文时才用）
os.makedirs(OG, exist_ok=True)

PROXY = os.environ.get("HTTPS_PROXY") or "http://127.0.0.1:7897"
TOKEN = os.environ.get("GITSKILLS_GH_TOKEN", "")
opener = urllib.request.build_opener(
    urllib.request.ProxyHandler({"https": PROXY, "http": PROXY}))

TRANS = "https://translate.googleapis.com/translate_a/single?client=gtx&sl=auto&tl=%s&dt=t&q="

# 与站点 index.html / worker.js 的 repoCats 保持一致
SCENE = [
    (r"video|剪辑|影片", "AI 视频"), (r"animat|motion|动画", "动画"),
    (r"design|figma|ui kit|theme", "设计"), (r"image|图像|画像", "图像"),
    (r"game|godot|unity|pixel", "游戏"), (r"dataset|data analysis|sql|visuali[sz]", "数据"),
    (r"prompt", "提示词"), (r"mcp|model context", "MCP"), (r"automat|workflow|pipeline", "自动化"),
]
IDENT = [
    (r"claude", "Claude"), (r"codex", "Codex"), (r"llm|rag|embedding", "LLM"),
    (r"agent", "AI Agent"), (r"skill", "Agent 技能"),
]
CAT_MAP = {"AI 视频": "video", "动画": "video", "数据": "data", "自动化": "tool", "MCP": "tool",
           "设计": "skill", "图像": "skill", "提示词": "skill", "Claude": "agent", "Codex": "agent",
           "LLM": "agent", "AI Agent": "agent", "Agent 技能": "agent", "其他": "agent"}


def cats_of(r):
    s = (" ".join(r.get("topics") or []) + " " + (r.get("desc") or "")).lower()
    out = []
    for pat, label in SCENE:
        if re.search(pat, s) and label not in out:
            out.append(label)
        if len(out) >= 2:
            break
    if len(out) < 2:
        for pat, label in IDENT:
            if re.search(pat, s) and label not in out:
                out.append(label)
            if len(out) >= 2:
                break
    if not out:
        out.append("其他")
    return out[:2]


def cat_of(r):
    for t in cats_of(r):
        if t in CAT_MAP:
            return CAT_MAP[t]
    return "agent"


def api(url):
    hdr = {"Accept": "application/vnd.github+json", "User-Agent": "gitskills-latest"}
    if TOKEN:
        hdr["Authorization"] = "Bearer %s" % TOKEN
    with opener.open(urllib.request.Request(url, headers=hdr), timeout=90) as r:
        return json.load(r)


def week_range(mon_str=None):
    today = dt.date.today()
    if mon_str:
        mon = dt.date.fromisoformat(mon_str)
    else:
        mon = today - dt.timedelta(days=today.weekday() + 7)  # 上一个自然周的周一
    sun = mon + dt.timedelta(days=6)
    return mon.isoformat(), sun.isoformat()


def search_all(a, b):
    span = "created:%s..%s" % (a, b)
    queries = [
        "topic:agent-skills " + span,
        "topic:claude-skills " + span,
        "topic:skills " + span,
        "topic:skill " + span,
        "skill in:name " + span,
        "SKILL.md in:readme " + span,
    ]
    seen = {}
    for q in queries:
        page = 1
        while page <= 3:
            u = ("https://api.github.com/search/repositories?per_page=100&page=%d"
                 "&sort=stars&order=desc&q=%s") % (page, urllib.parse.quote(q))
            try:
                r = api(u)
            except Exception as e:
                print("ERR %-42s p%d %s" % (q, page, e))
                break
            items = r.get("items") or []
            for it in items:
                fn = it["full_name"]
                if fn in seen:
                    continue
                seen[fn] = it
            print("%-46s p%d +%3d 累计 %d" % (q, page, len(items), len(seen)))
            if len(items) < 100:
                break
            page += 1
            time.sleep(7)
        time.sleep(7)  # 未登录搜索限流 10 次/分钟
    return seen


# 刷星农场/盗版插件的签名：topics 里塞 alternative-to-x / x-review / x-tutorial，零 fork、Rust、体积雷同
SPAM = re.compile(
    r"alternative-to-|-review\b|-tutorial\b|plugin.?alliance|brainworx|\bwaves\b|ampeg|vertigo|"
    r"\bvst3?\b|keygen|crack|audio.?plugin|license.?key|"
    r"flasher|firmware|刷机|固件|双系统", re.I)
SKILL_TOPICS = {"skill", "skills", "agent-skills", "claude-skills", "claude-skill",
                "agent-skill", "agent-skills-", "codex-skill", "skills-library"}


def clean(seen):
    rows = []
    for fn, it in seen.items():
        if it.get("fork") or it.get("archived"):
            continue
        desc = (it.get("description") or "").strip()
        if len(desc) < 8:
            continue
        name = it["name"]
        stars = it.get("stargazers_count") or 0
        forks = it.get("forks_count") or 0
        topics = [t.lower() for t in (it.get("topics") or [])]
        blob = (name + " " + desc + " " + " ".join(topics)).lower()
        # 质量闸门
        if SPAM.search(blob):
            continue
        if stars >= 50 and forks < 5:          # 零 fork 的高星仓库 = 刷星农场
            continue
        if re.match(r"what (is|are) ", desc.lower()):   # SEO 套模板的引流仓库
            continue
        if re.search(r"[\u3040-\u30ff]", desc):          # 日文简介，中文站读不了
            continue
        if not (SKILL_TOPICS & set(topics) or "skill" in name.lower() or "skill" in desc.lower()):
            continue
        rows.append({
            "full": fn,
            "name": name,
            "stars": stars,
            "forks": forks,
            "desc": desc,
            "lang": it.get("language") or "",
            "license": ((it.get("license") or {}).get("spdx_id") or ""),
            "topics": (it.get("topics") or [])[:8],
            "created": (it.get("created_at") or "")[:10],
            "pushed": (it.get("pushed_at") or "")[:10],
            "url": it.get("html_url") or ("https://github.com/" + fn),
            "archived": bool(it.get("archived")),
            "fork": bool(it.get("fork")),
        })
    rows.sort(key=lambda x: (-x["stars"], x["created"]))
    return rows


def og_image(r):
    fn = r["full"]
    h = hashlib.sha256(fn.encode()).hexdigest()[:16]
    main = os.path.join(OG, h + ".webp")
    sm = os.path.join(OG, h + "-sm.webp")
    if os.path.exists(main) and os.path.getsize(main) > 2000 and os.path.exists(sm):
        return {"img": "media/og/%s.webp" % h, "imgSm": "media/og/%s-sm.webp" % h}
    url = "https://opengraph.githubassets.com/1/%s" % fn
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 gitskills"})
            with opener.open(req, timeout=60) as resp:
                raw = resp.read()
            im = Image.open(io.BytesIO(raw)).convert("RGB")
            w, hh = im.size
            tw = min(900, w)
            im2 = im.resize((tw, max(1, round(tw * hh / w))), Image.LANCZOS)
            im2.save(main, "WEBP", quality=76, method=4)
            rs = min(420, tw)
            im2.resize((rs, max(1, round(rs * im2.size[1] / tw))), Image.LANCZOS).save(
                sm, "WEBP", quality=70, method=4)
            return {"img": "media/og/%s.webp" % h, "imgSm": "media/og/%s-sm.webp" % h}
        except Exception as e:
            last = str(e)[:60]
            time.sleep(1.2 + attempt)
    print("  封面失败", fn, last)
    return {"img": "", "imgSm": ""}


def translate(text, tl="zh-CN"):
    """返回 (译文, 源语言)；失败返回 (None, None)"""
    url = TRANS % tl + urllib.parse.quote(text)
    for attempt in range(4):
        try:
            raw = opener.open(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}),
                              timeout=30).read().decode("utf-8")
            j = json.loads(raw)
            out = "".join(seg[0] for seg in j[0] if seg and seg[0])
            return out, (j[2] if len(j) > 2 else "")
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503):
                time.sleep(2.0 * (attempt + 1))
                continue
            return None, None
        except Exception:
            time.sleep(1.2 * (attempt + 1))
    return None, None


def zh_of(r, cache):
    fn = r["full"]
    if fn in cache and cache[fn]:
        return cache[fn]
    desc = re.sub(r"\s+", " ", r["desc"]).strip()
    cjk = len(re.findall(r"[\u4e00-\u9fff]", desc))
    if cjk >= max(6, len(desc) * 0.25):     # 本来就是中文，直接用
        v = desc.rstrip("。！？. ") + "。"
        cache[fn] = v
        return v
    res, _ = translate(desc[:260])
    if not res:
        return ""
    v = re.sub(r"\s+", " ", res).strip().rstrip("。") + "。"
    cache[fn] = v
    return v


def en_of(r, cache):
    """英文版一句话：原文本来就是英文就留空（站点回落到 desc），否则翻成英文"""
    fn = r["full"]
    if fn in cache:
        return cache[fn]
    desc = re.sub(r"\s+", " ", r["desc"]).strip()
    res, src = translate(desc[:260], "en")
    if res is None:
        return ""
    if src == "en":                     # 原文就是英文，站点直接用 desc
        cache[fn] = ""
        return ""
    v = re.sub(r"\s+", " ", res).strip()
    if len(v) > 150:
        v = v[:148] + "…"
    cache[fn] = v
    return v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--week", default=None, help="这一周的周一，如 2026-12-21；默认上一个自然周")
    ap.add_argument("--top", type=int, default=40)
    ap.add_argument("--no-zh", action="store_true")
    ap.add_argument("--dump", default=None, help="复用已缓存的搜索结果 json，不重新请求 API")
    args = ap.parse_args()

    a, b = week_range(args.week)
    print("时间窗 %s ~ %s（UTC 日期口径）" % (a, b))

    if args.dump:
        seen = json.load(open(args.dump, encoding="utf-8"))
        print("复用缓存 %s  %d 条" % (args.dump, len(seen)))
    else:
        seen = search_all(a, b)
    rows = clean(seen)
    print("清洗后 %d 条；取前 %d" % (len(rows), args.top))
    rows = rows[:args.top]

    cache = {}
    if os.path.exists(ZHC):
        try:
            cache = json.load(open(ZHC, encoding="utf-8"))
        except Exception:
            cache = {}
    ecache = {}
    if os.path.exists(ENC):
        try:
            ecache = json.load(open(ENC, encoding="utf-8"))
        except Exception:
            ecache = {}

    if not args.no_zh:
        for i, r in enumerate(rows, 1):
            r["zh"] = zh_of(r, cache)
            r["en"] = en_of(r, ecache)
            print("  [%2d/%d] %-42s zh=%s | en=%s" % (i, len(rows), r["full"],
                  r["zh"][:24], (r["en"] or "(原文英文)")[:24]))
            time.sleep(0.4)
        json.dump(cache, open(ZHC, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        json.dump(ecache, open(ENC, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    else:
        for r in rows:
            r["zh"] = cache.get(r["full"], "")
            r["en"] = ecache.get(r["full"], "")

    with ThreadPoolExecutor(max_workers=6) as ex:
        for r, cov in zip(rows, ex.map(og_image, rows)):
            r.update(cov)
            r["src"] = "og"

    for r in rows:
        r["cats"] = cats_of(r)
        r["cat"] = cat_of(r)

    out = {
        "week": "%s ~ %s" % (a, b),
        "weekMon": a,
        "updatedAt": dt.date.today().isoformat(),
        "total": len(rows),
        "note": "上周新建的 skill 类 GitHub 仓库，按 star 降序取前 %d，每周一更新" % args.top,
        "items": rows,
    }
    p = os.path.join(PUB, "latest.json")
    json.dump(out, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("写入 %s  %d 条  %.0f KB" % (p, len(rows), os.path.getsize(p) / 1024))
    for r in rows[:5]:
        print("   %-40s ★%-6d %s" % (r["full"], r["stars"], r["created"]))


if __name__ == "__main__":
    main()
