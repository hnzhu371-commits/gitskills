# -*- coding: utf-8 -*-
"""修仓库卡标签：本地 key → tagName 显示。"""
SHELL = r"D:\Doubao\Gitskills\cloudflare\public\shell.html"
s = open(SHELL, encoding="utf-8").read()
n1 = s.count('${cats.map(t => html`<span class="tag" key=${t}>${t}</span>`)}')
s = s.replace('${cats.map(t => html`<span class="tag" key=${t}>${t}</span>`)}',
              '${cats.map((x, k) => html`<span class="tag" key=${k}>${tagName(x)}</span>`)}')
n2 = s.count('<span class="tag">${cats[0]}</span>')
s = s.replace('<span class="tag">${cats[0]}</span>', '<span class="tag">${tagName(cats[0])}</span>')
n3 = s.count('${cats.map(t => html`<a class="tag" key=${t}>${t}</a>`)}')
s = s.replace('${cats.map(t => html`<a class="tag" key=${t}>${t}</a>`)}',
              '${cats.map((x, k) => html`<a class="tag" key=${k}>${tagName(x)}</a>`)}')
open(SHELL, "w", encoding="utf-8").write(s)
print("tag map:", n1, "cats[0]:", n2, "a.tag:", n3)
import re
for m in re.finditer(r"cats\[?\w*\]?\.map\(t =>", s):
    print("still:", s[m.start()-40:m.start()+60].replace("\n", " "))
