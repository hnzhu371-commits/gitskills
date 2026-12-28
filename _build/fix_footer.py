# -*- coding: utf-8 -*-
"""以线上版为基线恢复 index.html，只把页脚文案改成「技能库 · agentic-awesome-skills」。"""
import re

LIVE = r"D:\Doubao\Gitskills\_build\live.html"
OUT = r"D:\Doubao\Gitskills\cloudflare\public\index.html"

src = open(LIVE, encoding="utf-8").read()

new_footer = """function Footer({total, checkedAt, kind}) {
  return html`<footer class="ft"><div class="wrap ft-in">
    <div>
      <a href="#/skills" onClick=${e => {e.preventDefault(); go('#/skills');}}>技能库</a> ·
      <a href="https://github.com/sickn33/agentic-awesome-skills" target="_blank" rel="noopener">agentic-awesome-skills</a></div>
  </div></footer>`;
}"""

pat = re.compile(r"function Footer\(\{[^)]*\}\)\{?.*?\n\}", re.S)
m = pat.search(src)
if not m:
    raise SystemExit("没找到 Footer 组件")
old = m.group(0)
print("旧 Footer 字符数", len(old))
src = src.replace(old, new_footer)
open(OUT, "w", encoding="utf-8").write(src)
print("写回", OUT, len(src), "字符")

# 自检
print("含 官方媒体:", "官方媒体" in src, "| 含 像逛 Steam:", "像逛 Steam" in src,
      "| 含 Topics:", "function Topics" in src, "| footer 新文案:", "agentic-awesome-skills</a></div>" in src)
