# -*- coding: utf-8 -*-
"""1) 分类 slug 缩写大写；2) 8 个专题补英文。"""
import json
SHELL = r"D:\Doubao\Gitskills\cloudflare\public\shell.html"
DATA = r"D:\Doubao\Gitskills\cloudflare\public\data.json"

# ---- 前端：slugTitle 白名单大写 ----
s = open(SHELL, encoding="utf-8").read()
old = """const slugTitle = v => String(v || '').split('-').map(w => /^\\d/.test(w) ? w.toUpperCase()
  : (w ? w.charAt(0).toUpperCase() + w.slice(1) : '')).join(' ');"""
new = """const SLUG_UP = {seo: 1, api: 1, cli: 1, ui: 1, ux: 1, mcp: 1, sql: 1, bi: 1, llm: 1, iac: 1, '3d': 1,
  css: 1, html: 1, dom: 1, sdk: 1, ocr: 1, tts: 1, rag: 1, ci: 1, cd: 1, aws: 1, gcp: 1, k8s: 1,
  jwt: 1, pdf: 1, git: 1, a11y: 1, seo2: 0};
const slugTitle = v => String(v || '').split('-').map(w => SLUG_UP[w] ? w.toUpperCase()
  : (/^\\d/.test(w) ? w : (w ? w.charAt(0).toUpperCase() + w.slice(1) : ''))).join(' ');"""
assert old in s
s = s.replace(old, new, 1)

# 专题文案按语言取
anchor = "const rSub = r => (en() ? oneLine(r.desc) : (r.zh || r.desc || t('none.intro')));"
assert anchor in s
s = s.replace(anchor, anchor + """
const tpTitle = tp => (en() && tp.en ? tp.en.title : tp.title);
const tpDesc = tp => (en() && tp.en ? tp.en.desc : tp.desc);""", 1)

s = s.replace("<h3>${tp.title}</h3><p>${tp.desc}</p>", "<h3>${tpTitle(tp)}</h3><p>${tpDesc(tp)}</p>", 1)
s = s.replace("<h2>${tp.title}</h2>", "<h2>${tpTitle(tp)}</h2>", 1)
s = s.replace('<p class="topic-lead">${tp.desc}</p>', '<p class="topic-lead">${tpDesc(tp)}</p>', 1)
open(SHELL, "w", encoding="utf-8").write(s)

# ---- data.json：topics[].en ----
EN = {
 "ai-short-video": ("One-sentence short video",
   "A fully automated pipeline from topic to finished cut: script, assets, voice-over and subtitles in one pass."),
 "drama-pipeline": ("Short drama and comic pipeline",
   "Script, storyboard, characters, shot-by-shot rendering — a short drama broken into production stations."),
 "agent-stack": ("Skills for your coding agent",
   "A Superpowers-style skill ecosystem: distil experience, codify rules, and let the agent learn your taste."),
 "design-engine": ("Design-feel machine",
   "The tools that teach an agent layout, colour and architecture diagrams."),
 "dashboard": ("Dashboards without help",
   "Interactive dashboards if you can write SQL or Python."),
 "local-first": ("Local first",
   "Models, notes and API debugging — run it on your own machine instead of renting."),
 "agent-computer": ("Give the agent a computer",
   "Browsers, VMs and shells so the agent can actually act."),
 "make-a-game": ("Build a game from scratch",
   "Event sheets and low-code backends — ship the playable version first."),
}
d = json.load(open(DATA, encoding="utf-8"))
n = 0
for t in d.get("topics", []):
    e = EN.get(t.get("slug"))
    if e:
        t["en"] = {"title": e[0], "desc": e[1]}
        n += 1
json.dump(d, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("topics 写入英文:", n, "/", len(d.get("topics", [])))
print("data.json 大小:", len(open(DATA, encoding="utf-8").read()))
