# -*- coding: utf-8 -*-
"""SSR 头部的语言切换器 + 写入 cookie；前端切换链接去掉下划线。"""
W = r"D:\Doubao\Gitskills\cloudflare\worker.js"
SH = r"D:\Doubao\Gitskills\cloudflare\public\shell.html"
s = open(W, encoding="utf-8").read()
MISS = []
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n == 0 or (cnt is not None and n != cnt):
        MISS.append("MISS/COUNT%d " % n + old[:80].replace("\n", "⏎")); return
    s = s.replace(old, new)

rep("""  <div class="auth"><a class="btn btn-p" href="/api/auth/login"><span class="gh">&lt;/&gt;</span><span class="gh-txt">${en ? 'Sign in with GitHub' : 'GitHub 登录'}</span></a></div>""",
"""  <div class="lang"><a class="lg${en ? '' : ' on'}" href="?lang=zh">简中</a><a class="lg${en ? ' on' : ''}" href="?lang=en">EN</a></div>
  <div class="auth"><a class="btn btn-p" href="/api/auth/login"><span class="gh">&lt;/&gt;</span><span class="gh-txt">${en ? 'Sign in with GitHub' : 'GitHub 登录'}</span></a></div>""")
rep("""  headers.set('Vary', 'Cookie');""",
"""  headers.set('Vary', 'Cookie');
  /* 记住这次的语言，后面刷新/换页沿用 */
  headers.append('Set-Cookie', 'gs_lang=' + lang + '; Path=/; Max-Age=31536000; SameSite=Lax');""")
open(W, "w", encoding="utf-8").write(s)

h = open(SH, encoding="utf-8").read()
o = ".hd .lang .lg {border: 0;"
assert o in h
h = h.replace(o, ".hd .lang .lg {text-decoration: none; border: 0;", 1)
open(SH, "w", encoding="utf-8").write(h)
print("worker 未命中:", MISS)
