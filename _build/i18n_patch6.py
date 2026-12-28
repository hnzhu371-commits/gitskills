# -*- coding: utf-8 -*-
"""修 riskLine、技能分类名（英文用 slug）、来源字段。"""
SHELL = r"D:\Doubao\Gitskills\cloudflare\public\shell.html"
s = open(SHELL, encoding="utf-8").read()
MISS = []
def rep(old, new, cnt=None):
    global s
    n = s.count(old)
    if n == 0:
        MISS.append("MISS " + old[:80].replace("\n", "⏎")); return
    if cnt is not None and n != cnt:
        MISS.append("COUNT%d " % n + old[:70].replace("\n", "⏎")); return
    s = s.replace(old, new)

rep("const riskLine = r => t('riskline.' + (RISK_KEYS[r] || 'unknown'));",
    "const riskLine = r => t('riskline.' + (RISK_KEYS[r] ? r : 'unknown'));", 1)

rep("const tagName = x => (en() && TAG_EN[x]) ? TAG_EN[x] : x;",
"""const tagName = x => (en() && TAG_EN[x]) ? TAG_EN[x] : x;
/* 技能分类名：英文用 slug 转 Title Case，中文用作者写的中文名 */
const slugTitle = v => String(v || '').split('-').map(w => /^\\d/.test(w) ? w.toUpperCase()
  : (w ? w.charAt(0).toUpperCase() + w.slice(1) : '')).join(' ');
const catName = c => (!c ? '' : (en() ? (slugTitle(c.k) || c.n) : c.n));
/* 技能来源字段 */
const srcName = v => {
  const x = String(v || '');
  if (!en()) return x;
  if (/自研|官方|official/i.test(x)) return 'Official repo';
  if (/社区|community/i.test(x)) return 'Community';
  return /[\\u4e00-\\u9fa5]/.test(x) ? 'Official repo' : (x || '—');
};""", 1)

rep("<span class=\"skc cat\">${cat ? cat.n : s.c}</span>",
    "<span class=\"skc cat\">${cat ? catName(cat) : s.c}</span>", 1)
rep("${fact(t('fact.cat'), cat.n)}", "${fact(t('fact.cat'), catName(cat))}", 1)
rep("<h3>${t('fact.cat')} · ${cat.n}</h3>", "<h3>${t('fact.cat')} · ${catName(cat)}</h3>", 1)
rep("${t('skill.alsoA')} <b>${cat.n}</b>", "${t('skill.alsoA')} <b>${catName(cat)}</b>", 1)
rep("${fact(t('fact.source'), s.s, true)}", "${fact(t('fact.source'), srcName(s.s), true)}", 1)
rep(".concat(sk.cats.map(c => ({key: c.k, label: c.n, n: c.c})))",
    ".concat(sk.cats.map(c => ({key: c.k, label: catName(c), n: c.c})))", 1)
rep("<span class=\"cn\">${c.n} <em>${c.c}</em></span>",
    "<span class=\"cn\">${catName(c)} <em>${c.c}</em></span>", 1)
rep("<span class=\"subn\">${!en() && cur && cur.d ? cur.d : ''}</span>",
    "<span class=\"subn\">${!en() && cur && cur.d ? cur.d : ''}</span>", None)
rep("${cur ? cur.n : (q.trim() ? t('skills.search') : t('skills.all'))}",
    "${cur ? catName(cur) : (q.trim() ? t('skills.search') : t('skills.all'))}", 1)

open(SHELL, "w", encoding="utf-8").write(s)
print("== 未命中 %d ==" % len(MISS))
for m in MISS: print(m)
