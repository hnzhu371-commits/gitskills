# -*- coding: utf-8 -*-
import re, subprocess, sys
p = r"D:\Doubao\Gitskills\cloudflare\public\shell.html"
h = open(p, encoding="utf-8").read()
m = re.findall(r"<script>([\s\S]*?)</script>", h)
print("inline scripts:", len(m), [len(x) for x in m])
body = m[-1]
open(r"D:\Doubao\Gitskills\_build\_check.js", "w", encoding="utf-8").write(body)
r = subprocess.run(["node", "--check", r"D:\Doubao\Gitskills\_build\_check.js"],
                   capture_output=True, text=True)
print("rc:", r.returncode)
print(r.stdout[-3000:])
print(r.stderr[-3000:])
