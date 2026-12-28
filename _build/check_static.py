# -*- coding: utf-8 -*-
import re
p = r"D:\Doubao\Gitskills\cloudflare\public\shell.html"
h = open(p, encoding="utf-8").read()
h2 = re.sub(r"<script[\s\S]*?</script>", "", h)
h2 = re.sub(r"<style[\s\S]*?</style>", "", h2)
bad = [l for l in h2.split("\n") if "${" in l]
print("静态 HTML 残留模板语法行:", len(bad))
for b in bad:
    print("  ", b.strip()[:170])
