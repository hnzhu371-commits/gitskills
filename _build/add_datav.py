# -*- coding: utf-8 -*-
p = r"D:\Doubao\Gitskills\cloudflare\public\shell.html"
s = open(p, encoding="utf-8").read()
pairs = [
    ("fetch('data.json')", "fetch('data.json?v=' + DATA_V)"),
    ("fetch('skills.json')", "fetch('skills.json?v=' + DATA_V)"),
    ("fetch('repos.json')", "fetch('repos.json?v=' + DATA_V)"),
    ("fetch('latest.json?v=' + new Date().toISOString().slice(0, 10))", "fetch('latest.json?v=' + DATA_V)"),
]
for a, b in pairs:
    assert s.count(a) == 1, (a, s.count(a))
    s = s.replace(a, b)
anchor = "const LANG_KEY = 'gs_lang';"
assert s.count(anchor) == 1
s = s.replace(anchor, "/* 数据版本号：改了任何一个 json 就换一下，免得浏览器吃旧缓存 */\nconst DATA_V = '2026-12-28-3';\n" + anchor, 1)
open(p, "w", encoding="utf-8").write(s)
print("ok")
