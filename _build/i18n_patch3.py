# -*- coding: utf-8 -*-
"""worker.js：首页 SSR 双语（读 cookie / ?lang=）。"""
W = r"D:\Doubao\Gitskills\cloudflare\worker.js"
s = open(W, encoding="utf-8").read()
MISS = []
def rep(old, new, cnt=None):
    global s
    n = s.count(old)
    if n == 0:
        MISS.append("MISS " + old[:80].replace("\n", "⏎")); return
    if cnt is not None and n != cnt:
        MISS.append("COUNT%d " % n + old[:70].replace("\n", "⏎")); return
    s = s.replace(old, new)

# 1) 分类标签双语
rep("""const CAT_LABEL = {
  video: '视频创作', agent: 'Agent 与编码', skill: 'Skill 与设计',
  data: '数据可视化', tool: '自动化与工具',
};""",
"""const CAT_LABEL = {
  video: ['视频创作', 'Video creation'], agent: ['Agent 与编码', 'Agent & coding'],
  skill: ['Skill 与设计', 'Skill & design'], data: ['数据可视化', 'Data visualisation'],
  tool: ['自动化与工具', 'Automation & tools'],
};
const catLabel = (c, en) => (CAT_LABEL[c] ? CAT_LABEL[c][en ? 1 : 0] : '');
/* 细类标签英文名（与 shell.html 的 sub.* 词表一致） */
const SUB_EN = {
  'v-drama': 'Short drama / comic', 'v-short': 'Short-video generation', 'v-edit': 'Editing / clipping',
  'v-tool': 'Video tools', 'v-other': 'Other video', 'a-code': 'Coding Agent', 'a-platform': 'Platform / workflow',
  'a-browser': 'Browser / Computer Use', 'a-memory': 'Memory / MCP', 'a-guide': 'Guides / methodology',
  'a-assistant': 'Assistant / CLI', 'a-other': 'Other Agent', 's-design': 'Design Skill', 's-image': 'Image / prompts',
  's-other': 'Other Skill', 'd-bi': 'Dashboard/BI', 'd-app': 'Notebook / data app', 'd-other': 'Other data',
  't-flow': 'Workflow automation', 't-lowcode': 'Low-code / site builder', 't-game': 'Game engine',
  't-api': 'API / CLI', 't-self': 'Self-hosted / local models', 't-other': 'Other tools',
};
/* 仓库中文标签的英文名 */
const TAG_EN = {'AI 视频': 'AI video', '动画': 'Animation', '设计': 'Design', '图像': 'Image', '游戏': 'Game',
  '数据': 'Data', '提示词': 'Prompts', '自动化': 'Automation', 'Agent 技能': 'Agent Skill', '其他': 'Other'};
const tagName = (t, en) => (en && TAG_EN[t] ? TAG_EN[t] : t);""", 1)

# 2) cardHTML 双语
rep("""function cardHTML(p) {
  const shot = p.media && p.media[0] ? p.media[0] : { sm: '' };
  const tags = (p.tags || []).map(t => `<span class="tag">${esc(t)}</span>`).join('');""",
"""function cardHTML(p, en) {
  const shot = p.media && p.media[0] ? p.media[0] : { sm: '' };
  const tg = (en && p.en && p.en.tags) ? p.en.tags : (p.tags || []);
  const tags = tg.map(t => `<span class="tag">${esc(t)}</span>`).join('');""", 1)
rep("""    : `<img src="${esc(shot.sm)}" alt="${esc(p.name + ' 官方展示')}" loading="lazy"/>`;""",
    """    : `<img src="${esc(shot.sm)}" alt="${esc(p.name)}" loading="lazy"/>`;""", 1)
rep("""    + `<div class="badge mn">▦ ${(p.media || []).length} 项演示</div>`
    + (p.video ? `<div class="badge vd">▶ 演示视频</div>` : '')""",
"""    + `<div class="badge mn">▦ ${(p.media || []).length} ${en ? 'demos' : '项演示'}</div>`
    + (p.video ? `<div class="badge vd">▶ ${en ? 'Demo video' : '演示视频'}</div>` : '')""", 1)
rep("""    + `<p>${esc(p.subtitle)}</p><div class="tags">${tags}</div></div></a>`;""",
"""    + `<p>${esc((en && p.en && p.en.subtitle) ? p.en.subtitle : p.subtitle)}</p><div class="tags">${tags}</div></div></a>`;""", 1)

# 3) repoCardHTML 双语
rep("""function repoCardHTML(r) {
  const tags = repoCats(r).map(t => `<span class="tag">${esc(t)}</span>`).join('');""",
"""function repoCardHTML(r, en) {
  const tags = repoCats(r).map(t => `<span class="tag">${esc(tagName(t, en))}</span>`).join('');
  const one = en ? String(r.desc || '').replace(/\\s+/g, ' ').trim() : (r.zh || r.desc || '暂无介绍');
  const line = en ? (one.length > 150 ? one.slice(0, 148) + '…' : one) : one;""", 1)
rep("""    ? `<img class="${r.src === 'og' ? 'og' : ''}" src="${esc(r.imgSm)}" alt="${esc(r.full + ' 封面')}" loading="lazy"/>`""",
    """    ? `<img class="${r.src === 'og' ? 'og' : ''}" src="${esc(r.imgSm)}" alt="${esc(r.full)}" loading="lazy"/>`""", 1)
rep("""    + `<div class="badge mn">↻ ${esc(r.pushed || '未知')}</div>`""",
    """    + `<div class="badge mn">↻ ${esc(r.pushed || (en ? 'Unknown' : '未知'))}</div>`""", 1)
rep("""    + `<p>${esc(r.zh || r.desc || '暂无介绍')}</p><div class="tags">${tags}</div></div></a>`;""",
    """    + `<p>${esc(line)}</p><div class="tags">${tags}</div></div></a>`;""", 1)

# 4) ssrHome 双语
rep("function ssrHome(data, repos, seed) {", "function ssrHome(data, repos, seed, en) {", 1)
rep("""  const cats = [{ key: 'all', label: '全部', n: allCount }].concat(
    R_SUB.map(s => ({ key: s[0], label: s[2],""",
"""  const cats = [{ key: 'all', label: en ? 'All' : '全部', n: allCount }].concat(
    R_SUB.map(s => ({ key: s[0], label: en ? (SUB_EN[s[0]] || s[2]) : s[2],""", 1)
rep("""    .map(x => (x.t === 'r' ? repoCardHTML(x.v) : cardHTML(x.v))).join('');""",
    """    .map(x => (x.t === 'r' ? repoCardHTML(x.v, en) : cardHTML(x.v, en))).join('');""", 1)
rep("""  <nav class="nav"><a href="#/latest">最新</a><a class="on" href="#/">热门</a><a href="#/skills">技能库</a><a href="#/topics">专题</a><a href="#/saved">Star</a><a href="javascript:void(0)">反馈意见</a></nav>
  <div class="search"><span>⌕</span><input placeholder="搜索项目、玩法"/></div>
  <div class="auth"><a class="btn btn-p" href="/api/auth/login"><span class="gh">&lt;/&gt;</span><span class="gh-txt">GitHub 登录</span></a></div>""",
"""  <nav class="nav"><a href="#/latest">${en ? 'Latest' : '最新'}</a><a class="on" href="#/">${en ? 'Trending' : '热门'}</a><a href="#/skills">${en ? 'Skills' : '技能库'}</a><a href="#/topics">${en ? 'Topics' : '专题'}</a><a href="#/saved">Star</a><a href="javascript:void(0)">${en ? 'Feedback' : '反馈意见'}</a></nav>
  <div class="search"><span>⌕</span><input placeholder="${en ? 'Search projects, use cases' : '搜索项目、玩法'}"/></div>
  <div class="auth"><a class="btn btn-p" href="/api/auth/login"><span class="gh">&lt;/&gt;</span><span class="gh-txt">${en ? 'Sign in with GitHub' : 'GitHub 登录'}</span></a></div>""", 1)
rep("""    : `<img src="${esc(shot.file)}" alt="${esc(hero.name + ' 官方展示')}"/>`}</div>""",
    """    : `<img src="${esc(shot.file)}" alt="${esc(hero.name)}"/>`}</div>""", 1)
rep("""    <div class="hero-meta"><span>${esc(CAT_LABEL[hero.cat] || '')}</span><span class="dot">·</span><span>${(hero.media || []).length} 项演示</span><span class="dot">·</span><span class="mono">★ ${fmtN(hero.stars)}</span></div>
    <p>${esc(hero.subtitle)}</p>
    <div class="hero-acts"><a class="btn btn-p" href="#/p/${esc(hero.id)}">▷ 观看演示</a>""",
"""    <div class="hero-meta"><span>${esc(catLabel(hero.cat, en))}</span><span class="dot">·</span><span>${(hero.media || []).length} ${en ? 'demos' : '项演示'}</span><span class="dot">·</span><span class="mono">★ ${fmtN(hero.stars)}</span></div>
    <p>${esc((en && hero.en && hero.en.subtitle) ? hero.en.subtitle : hero.subtitle)}</p>
    <div class="hero-acts"><a class="btn btn-p" href="#/p/${esc(hero.id)}">▷ ${en ? 'Watch demo' : '观看演示'}</a>""", 1)
rep("""    <div class="sec-hd"><h2>全部项目 · ${allCount}</h2><a class="more" href="#/topics">☰ 浏览专题 ›</a></div>
    <div class="chips-wrap"><div class="chips">${chips}</div></div>
    <div class="filters"><button class="fchip on">随机换一批</button><button class="fchip">Star 最高</button>`
    + `<button class="fchip">最近更新</button><span class="sk-count">${allCount} 个项目</span></div>""",
"""    <div class="sec-hd"><h2>${en ? 'All projects' : '全部项目'} · ${allCount}</h2><a class="more" href="#/topics">☰ ${en ? 'Browse topics ›' : '浏览专题 ›'}</a></div>
    <div class="chips-wrap"><div class="chips">${chips}</div></div>
    <div class="filters"><button class="fchip on">${en ? 'Shuffle' : '随机换一批'}</button><button class="fchip">${en ? 'Most stars' : 'Star 最高'}</button>`
    + `<button class="fchip">${en ? 'Recently updated' : '最近更新'}</button><span class="sk-count">${allCount} ${en ? 'projects' : '个项目'}</span></div>""", 1)

# 5) renderHome：读语言、替换 head
rep("""  const seed = (Date.now() % 2147483647) + 1;
  const body = ssrHome(data, repos, seed);""",
"""  /* 语言：?lang= 优先，其次 cookie gs_lang，默认中文 */
  const ql = url.searchParams.get('lang');
  const ck = (request.headers.get('Cookie') || '').match(/gs_lang=(zh|en)/);
  const lang = (ql === 'en' || ql === 'zh') ? ql : (ck ? ck[1] : 'zh');
  const en = lang === 'en';
  const seed = (Date.now() % 2147483647) + 1;
  const body = ssrHome(data, repos, seed, en);""", 1)
rep("""  const boot = `<script>window.__BOOT__=""",
"""  const boot = `<script>window.__LANG__=${JSON.stringify(lang)};` + `window.__BOOT__=""", 1)
rep("""    .replace('<script src="app-runtime.js"></script>', boot + '<script src="app-runtime.js"></script>')
    .replace('</head>', pre + '</head>');""",
"""    .replace('<script src="app-runtime.js"></script>', boot + '<script src="app-runtime.js"></script>')
    .replace('<html lang="zh-CN">', '<html lang="' + (en ? 'en' : 'zh-CN') + '">')
    .replace(/<title>[^<]*<\\/title>/, en
      ? '<title>Gitskills \\u00b7 3,978 agent skills + GitHub projects with real demo footage</title>'
      : '<title>Gitskills \\u00b7 3,978 个 agent 技能 + 带演示原片的 GitHub 项目</title>')
    .replace('</head>', pre + '</head>');""", 1)

open(W, "w", encoding="utf-8").write(s)
print("== worker 未命中 %d ==" % len(MISS))
for m in MISS: print(m)
