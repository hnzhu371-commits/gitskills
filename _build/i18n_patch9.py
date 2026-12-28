# -*- coding: utf-8 -*-
"""详情页媒体标题/注释英文化。"""
P = r"D:\Doubao\Gitskills\cloudflare\public\shell.html"
s = open(P, encoding="utf-8").read()
MISS = []
def rep(old, new):
    global s
    n = s.count(old)
    if n != 1:
        MISS.append("count%d %s" % (n, old[:70].replace("\n", "⏎"))); return
    s = s.replace(old, new)

# 1) 词表新增 detail.note
rep('  "detail.transcode": ["README 原片转码", "Transcoded from the README"],',
    '  "detail.transcode": ["README 原片转码", "Transcoded from the README"],\n'
    '  "detail.note": ["README 原片 · 已转存", "README original · self-hosted"],')

# 2) helper：插在 function t(k) 之前
rep("function t(k) {",
"""/* 媒体图的标题 / 注释：数据里是中文，英文页按映射翻 */
const MT_EN = {'官方主视觉': 'Official key visual', '实机界面': 'Live interface', '使用效果': 'Result', '细节 / 对比': 'Detail / comparison'};
function mTitle(x) {return en() ? (MT_EN[x.title] || x.title) : x.title;}
function mNote(x) {return en() ? (x.w + '×' + x.h + ' · ' + t('detail.note')) : x.note;}
function t(k) {""")

# 3) 渲染处改用 helper
rep('alt=${p.name + \' \' + shot.title}/>', 'alt=${p.name + \' \' + mTitle(shot)}/>')
rep('<div class="cap"><span>${shot.title}</span><span>${shot.note}</span></div>',
    '<div class="cap"><span>${mTitle(shot)}</span><span>${mNote(shot)}</span></div>')
rep('<img src=${x.sm} alt=${x.title} loading="lazy"/>', '<img src=${x.sm} alt=${mTitle(x)} loading="lazy"/>')
open(P, "w", encoding="utf-8").write(s)
print("未命中:", MISS)
