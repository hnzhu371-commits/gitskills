# -*- coding: utf-8 -*-
"""把「本站自己」固定成推荐位第一张：生成 pin.json，注入 data.json，并让数据重建脚本也认这份置顶。"""
import hashlib, json
from pathlib import Path

ROOT = Path(r"D:\Doubao\Gitskills")
DATA = ROOT / "cloudflare" / "public" / "data.json"
PIN_FILE = ROOT / "_build" / "pin.json"

FULL = "hnzhu371-commits/gitskills"
PID = hashlib.sha1(FULL.encode()).hexdigest()[:10]

SHOTS = [
    ("media/df108817681ecd86c14f.webp", "media/df108817681ecd86c14f-sm.webp", "首屏", "01-home.webp"),
    ("media/6d9eaded54ca9e784315.webp", "media/6d9eaded54ca9e784315-sm.webp", "发现页", "02-projects.webp"),
    ("media/f08217aa6c33635b975c.webp", "media/f08217aa6c33635b975c-sm.webp", "项目详情", "03-detail.webp"),
    ("media/a2e87b9c2a3d8b2e3e02.webp", "media/a2e87b9c2a3d8b2e3e02-sm.webp", "技能库", "04-skills.webp"),
]

PIN = {
    "id": PID,
    "name": "gitskills",
    "full": FULL,
    "subtitle": "把 GitHub 项目的官方演示原片摊开来看的画廊，外加 3,978 个 agent 技能索引",
    "tags": ["项目发现", "技能索引"],
    "steps": [
        "打开首页往下，全部项目卡都在一处，按分类或热度挑一个",
        "点卡进详情，先看作者自己的演示原片，再看三步上手",
        "想装 Skill 就切到技能库，按分类和风险筛，右上角可换英文",
    ],
    "watch": "封面用的是不是作者自己的原片，详情页的演示能不能直接播",
    "learn": "一套「给项目配真实演示」的信息组织方式",
    "cat": "tool",
    "repo": "https://github.com/" + FULL,
    "stars": 1,
    "lang": "HTML",
    "license": "MIT",
    "pushed": "2026-12-28",
    "mediaIntro": "本站自带截图，共 4 张，点开大图看细节。",
    "media": [{
        "id": "%s-%d" % (PID, i),
        "file": f, "sm": s, "w": 1600, "h": 1000,
        "title": title,
        "note": "1600×1000 · 本站截图",
        "sourceUrl": "https://github.com/hnzhu371-commits/gitskills/blob/main/docs/screens/" + src,
    } for i, (f, s, title, src) in enumerate(SHOTS)],
    "video": {"file": "media/gitskills-demo.mp4", "poster": "media/gitskills-demo-poster.webp"},
    "en": {
        "subtitle": "A gallery that shows GitHub projects through the authors' own demo footage, plus an index of 3,978 agent skills",
        "tags": ["Discovery", "Skill index"],
        "learn": "A way of organising a project list around real demos instead of link dumps",
        "watch": "Whether the cover is the author's own footage and whether the detail page plays it directly",
        "steps": [
            "Open the home page and scroll: every project card is in one grid, filter by category or popularity",
            "Open a card to see the author's own demo first, then the three-step setup",
            "Switch to the skills tab to pick a SKILL.md by category and risk; the EN toggle is top right",
        ],
        "mediaIntro": "Screenshots of this site itself, 4 in total.",
    },
}

PIN_FILE.write_text(json.dumps(PIN, ensure_ascii=False, indent=1), encoding="utf-8")

d = json.loads(DATA.read_text(encoding="utf-8"))
projects = [p for p in d["projects"] if p.get("full") != FULL]
projects.insert(0, PIN)
d["projects"] = projects
feats = [x for x in (d.get("featuredIds") or []) if x != PID]
d["featuredIds"] = [PID] + feats
DATA.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print("pin id", PID, "projects", len(projects), "featured", d["featuredIds"])
