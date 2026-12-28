# -*- coding: utf-8 -*-
"""第二遍：修模块级 t()、插值文案、数据字段按语言切换、加语言切换器。"""
SHELL = r"D:\Doubao\Gitskills\cloudflare\public\shell.html"
s = open(SHELL, encoding="utf-8").read()

MISS = []
def rep(old, new, cnt=None):
    global s
    n = s.count(old)
    if n == 0:
        MISS.append("MISS  " + old[:80].replace("\n", "⏎"))
        return
    if cnt is not None and n != cnt:
        MISS.append("COUNT%d " % n + old[:70].replace("\n", "⏎"))
        return
    s = s.replace(old, new)

# ---- 新词条（追加到 T 末尾） ----
NEW = [
 ("u.cover", "封面", "cover"),
 ("skills.lead", "agentic-awesome-skills 的全量技能索引：每个技能都标了分类、风险等级、许可证，以及能不能直接喂给 Claude 或 Codex。挑一个拷进你的 agent，它就多会一件事。",
  "The full agentic-awesome-skills index. Every skill is tagged with a category, a risk level, a licence and whether it feeds straight into Claude or Codex. Copy one into your agent and it learns one more thing."),
 ("skills.viewAll", "查看全部", "View all"),
 ("skills.loadMore", "再加载", "Load"),
 ("skills.left", "还有", "more left"),
 ("skills.backFull", "回技能库", "Back to skills"),
 ("skill.noDesc", "作者未写描述，打开 SKILL.md 看正文。", "The author wrote no description — open SKILL.md."),
 ("skill.warnCritical", "作者标为高权限：会读写文件、执行命令或操作真实环境，第一次跑先在测试目录里试，确认它要动的东西再放开。",
  "The author marks this high privilege: it reads and writes files, runs commands and touches real environments. Run it in a test directory first."),
 ("skill.warnOffensive", "属于攻防 / 红队用途，只在你自己有授权的目标上使用。",
  "Offensive / red-team use: only run it against targets you are authorised to test."),
 ("skill.install1", "点「在 GitHub 看技能」打开目录，里面核心就是一份 SKILL.md，外加它引用的脚本与素材。",
  "Open the folder on GitHub: the core is a single SKILL.md plus the scripts and assets it references."),
 ("skill.install2", "把整个目录拷进你的 agent 技能目录：Claude Code 放在 ~/.claude/skills/ 下，Codex 按它自己的 skills 路径放。",
  "Copy the whole folder into your agent skills directory: Claude Code uses ~/.claude/skills/, Codex uses its own skills path."),
 ("skill.install3A", "重启会话，用一句话点名试跑：把「用", "Restart the session and name it: ask it to use"),
 ("skill.install3B", "帮我做……」丢给它，看它是否按 SKILL.md 的流程走。", "for a task and see whether it follows SKILL.md."),
 ("skill.check1", "打开 SKILL.md，看它声明要动哪些工具、读写哪些文件。",
  "Open SKILL.md and check which tools it says it uses and which files it reads or writes."),
 ("skill.check2", "看它引用了哪些外部脚本和依赖；需要联网或装包的那部分，单独跑一遍再合进来。",
  "Look at the external scripts and dependencies it references; run the networked or install-heavy part on its own first."),
 ("skill.check3", "第一次在空的测试目录里跑，输出对了再放进正式项目。",
  "Run it once in an empty test directory, and only move it into a real project when the output looks right."),
 ("skill.catCountA", "该分类下共 ", "This category holds "),
 ("skill.catCountB", " 个技能。", " skills."),
 ("skill.alsoA", "回到技能库按", "Back in the library, filter by"),
 ("skill.alsoB", "筛选，还有", "— there are"),
 ("skill.alsoC", " 个同类", " more like it."),
 ("skill.srcRepo", "来源仓库", "Source repo"),
 ("skill.path", "目录", "Path"),
 ("latest.week", "每周一更新 · 本次更新", "Refreshed every Monday · updated"),
 ("latest.descA", "收录", "Covering"),
 ("latest.descB", "这一周（周一至周日）在 GitHub 新建的 skill 项目，按 star 取前",
  "skill repos created on GitHub during the week (Mon–Sun), top"),
 ("latest.descC", "个；下周一会整批换新，旧的一批不再留在这栏。",
  "by stars; the batch is replaced every Monday."),
 ("loading.latest", "正在读取上周新发布的技能…", "Loading last week's new skills…"),
 ("loading.skills", "正在读取 3,978 个技能…", "Loading 3,978 skills…"),
 ("home.bannerTitle", "技能库：随挑随装", "Skills: pick one, drop it in"),
 ("home.loadMore", "再加载", "Load"),
 ("repoWord", "仓库", "Repo"),
 ("detail.transcode", "README 原片转码", "Transcoded from the README"),
 ("detail.first", "取前", "first"),
 ("detail.sec", "秒", "s"),
 ("topics.unit", "个项目", "projects"),
]
tail = '  "sub.t-other": ["其他工具", "Other tools"]\n};'
add = '  "sub.t-other": ["其他工具", "Other tools"],\n'
add += "".join('  %s: %s,\n' % (__import__("json").dumps(k), __import__("json").dumps([z, e], ensure_ascii=False)) for k, z, e in NEW).rstrip(",\n")
add += "\n};"
rep(tail, add, 1)

# ---- setLangUI ----
rep("""  document.documentElement.setAttribute('lang', v === 'en' ? 'en' : 'zh-CN');
};""",
"""  document.documentElement.setAttribute('lang', v === 'en' ? 'en' : 'zh-CN');
};
const setLangUI = v => {setLang(v); window.dispatchEvent(new Event('gs:lang'));};""", 1)

# ---- 模块级 t() 改成函数 ----
rep("const CAT_LABEL = {video: t('cat.video'), agent: t('cat.agent'), skill: t('cat.skill'), data: t('cat.data'), tool: t('cat.tool')};",
    "const catLabel = k => t('cat.' + (k || 'agent'));", 1)
rep("const RISK_N = {safe: t('risk.safe'), critical: t('risk.critical'), offensive: t('risk.offensive'), none: t('risk.none'), unknown: t('risk.unknown')};",
"""const RISK_KEYS = {safe: 'risk.safe', critical: 'risk.critical', offensive: 'risk.offensive', none: 'risk.none'};
const riskName = r => t(RISK_KEYS[r] || 'risk.unknown');""", 1)
rep("""const RISK_LINE = {
  safe: t('riskline.safe'),
  critical: t('riskline.critical'),
  offensive: t('riskline.offensive'),
  none: t('riskline.none'),
  unknown: t('riskline.unknown')
};""",
"const riskLine = r => t('riskline.' + (RISK_KEYS[r] || 'unknown'));", 1)

# ---- 引用 ----
rep("@@PLACEHOLDER@@", "@@PLACEHOLDER@@") if False else None
s = s.replace("RISK_LINE[s.r] || RISK_LINE.unknown", "riskLine(s.r)")
s = s.replace("RISK_N[s.r] || t('risk.unknown')", "riskName(s.r)")
s = s.replace("RISK_N[r]}</button>", "riskName(r)}</button>")
s = s.replace("RISK_N[x.r] || ''", "riskName(x.r)")
s = s.replace("CAT_LABEL[cur.cat]", "catLabel(cur.cat)")
s = s.replace("CAT_LABEL[p.cat]", "catLabel(p.cat)")

# ---- SUBCATS label 存 key ----
import re
s2 = re.sub(r"label: t\('sub\.([a-z-]+)'\)", r"label: '\1'", s)
assert s2 != s
s = s2

# ---- TabBar 变量名 t 冲突 ----
rep("""  const t = [['#/latest', t('nav.latest'), '✦', 'latest'], ['#/', t('nav.home'), '◎', 'home'], ['#/skills', t('nav.skills'), '❖', 'skills'],
             ['#/topics', t('nav.topics'), '◫', 'topics'], ['#/saved', 'Star', '☆', 'saved']];
  return html`<nav class="tb"><div class="tb-in">${t.map(([h, l, i, k]) => html`<a key=${k} href=${h}""",
"""  const tabs = [['#/latest', t('nav.latest'), '✦', 'latest'], ['#/', t('nav.home'), '◎', 'home'], ['#/skills', t('nav.skills'), '❖', 'skills'],
             ['#/topics', t('nav.topics'), '◫', 'topics'], ['#/saved', 'Star', '☆', 'saved']];
  return html`<nav class="tb"><div class="tb-in">${tabs.map(([h, l, i, k]) => html`<a key=${k} href=${h}""", 1)

# ---- TopicPage：t 是 topic，改名 tp ----
rep("""function TopicPage({data, slug, onOpen}) {
  const t = data.topics.find(x => x.slug === slug);
  if (!t) return html`<div class="wrap"><div class="empty">${t('topics.notFound')}</div></div>`;
  const list = t.ids.map(id => data.projects.find(p => p.id === id)).filter(Boolean);
  return html`<div class="wrap"><section class="sec">
    <a class="back" href="#/topics" onClick=${e => {e.preventDefault(); go('#/topics');}}>‹ 全部专题</a>
    <div class="sec-hd"><h2>${t.title}</h2><span class="more">${list.length} 个项目</span></div>
    <p class="topic-lead">${t.desc}</p>""",
"""function TopicPage({data, slug, onOpen}) {
  const tp = data.topics.find(x => x.slug === slug);
  if (!tp) return html`<div class="wrap"><div class="empty">${t('topics.notFound')}</div></div>`;
  const list = tp.ids.map(id => data.projects.find(p => p.id === id)).filter(Boolean);
  return html`<div class="wrap"><section class="sec">
    <a class="back" href="#/topics" onClick=${e => {e.preventDefault(); go('#/topics');}}>› ${t('topics.all')}</a>
    <div class="sec-hd"><h2>${tp.title}</h2><span class="more">${list.length} ${t('topics.unit')}</span></div>
    <p class="topic-lead">${tp.desc}</p>""", 1)

# ---- Topics：map 参数改名 ----
rep("""    <div class="topics">${data.topics.map(t => {
      const first = data.projects.find(p => p.id === t.ids[0]);
      return html`<div class="topic" key=${t.slug} onClick=${() => go('#/t/' + t.slug)}>
        ${first && html`<img src=${first.media[0].file} alt="" loading="lazy"/>`}
        <div class="tg"><h3>${t.title}</h3><p>${t.desc}</p>
          <div class="cnt">${t.ids.length} 个项目 ›</div></div>""",
"""    <div class="topics">${data.topics.map(tp => {
      const first = data.projects.find(p => p.id === tp.ids[0]);
      return html`<div class="topic" key=${tp.slug} onClick=${() => go('#/t/' + tp.slug)}>
        ${first && html`<img src=${first.media[0].file} alt="" loading="lazy"/>`}
        <div class="tg"><h3>${tp.title}</h3><p>${tp.desc}</p>
          <div class="cnt">${tp.ids.length} ${t('topics.unit')} ›</div></div>""", 1)

# ---- 属性缺 ${} ----
rep("title=t('auth.signinTitle')", "title=${t('auth.signinTitle')}", 1)

# ---- Hero ----
rep("<span>${cur.media.length} 项演示</span>", "<span>${cur.media.length} ${t('u.demos')}</span>", 1)
rep("<p>${cur.subtitle}</p>", "<p>${pSub(cur)}</p>", 1)
rep("onOpen(cur.id);}}>▷ 观看演示</a>", "onOpen(cur.id);}}>▷ ${t('hero.watch')}</a>", 1)
s = s.replace("alt=${cur.name + ' 官方展示'}", "alt=${cur.name}")

# ---- Card ----
s = s.replace("alt=${p.name + ' 官方展示'}", "alt=${p.name}")
rep("<div class=\"badge mn\">▦ ${p.media.length} 项演示</div>", "<div class=\"badge mn\">▦ ${p.media.length} ${t('u.demos')}</div>", 1)
rep("<div class=\"badge vd\">▶ 演示视频</div>", "<div class=\"badge vd\">▶ ${t('badge.video')}</div>", 1)
rep("<p>${p.subtitle}</p>", "<p>${pSub(p)}</p>", 1)
rep("<div class=\"tags\">${p.tags.map(t => html`<span class=\"tag\" key=${t}>${t}</span>`)}</div>",
    "<div class=\"tags\">${pTags(p).map((x, k) => html`<span class=\"tag\" key=${k}>${x}</span>`)}</div>", 1)

# ---- RepoCard / Latest 共用 ----
s = s.replace("alt=${r.full + ' 封面'}", "alt=${r.full}")
s = s.replace("<p>${r.zh || r.desc || t('none.intro')}</p>", "<p>${rSub(r)}</p>")
s = s.replace("title=${'在 GitHub 打开 ' + r.full}", "title=${t('repo.open') + ' ' + r.full}")

# ---- Latest ----
rep("if (!lat) return html`<div class=\"sk\">正在读取上周新发布的技能…</div>`;",
    "if (!lat) return html`<div class=\"sk\">${t('loading.latest')}</div>`;", 1)
rep("<span class=\"more\">每周一更新 · 本次更新 ${lat.updatedAt || ''}</span></div>",
    "<span class=\"more\">${t('latest.week')} ${lat.updatedAt || ''}</span></div>", 1)
rep("""    <p class="lsub">收录 ${short} 这一周（周一至周日）在 GitHub 新建的 skill 项目，
      按 star 取前 ${items.length} 个；下周一会整批换新，旧的一批不再留在这栏。</p>""",
"""    <p class="lsub">${t('latest.descA')} ${short} ${t('latest.descB')} ${items.length} ${t('latest.descC')}</p>""", 1)

# ---- RepoDetail ----
rep("<a href=\"#/\" onClick=${e => {e.preventDefault(); go('#/');}}>回热门 ›</a>",
    "<a href=\"#/\" onClick=${e => {e.preventDefault(); go('#/');}}>${t('btn.backTrending')} ›</a>", 1)
s = s.replace(">‹ 返回热门</a>", ">‹ ${t('btn.backTrending')}</a>")
rep("<p class=\"dt-sub\">${r.zh || r.desc || t('none.intro')}</p>", "<p class=\"dt-sub\">${rSub(r)}</p>", 1)
rep("<span class=\"pill\">最近推送 ${r.pushed || t('risk.unknown')}</span>",
    "<span class=\"pill\">${t('pill.pushed')} ${r.pushed || t('risk.unknown')}</span>", 1)
rep("<span class=\"pill\">已归档</span>", "<span class=\"pill\">${t('repo.archived')}</span>", 1)
rep("${r.src === 'og' ? 'GitHub 仓库卡' : 'README 首图'}", "${r.src === 'og' ? t('repo.ghCard') : t('repo.readmeImg')}", 1)
rep("<h3>这个仓库是做什么的</h3>", "<h3>${t('repo.what')}</h3>", 1)
rep("<div class=\"kv\"><div class=\"v\">${r.zh || r.desc || '仓库没有写描述，去 README 里看。'}</div></div>",
    "<div class=\"kv\"><div class=\"v\">${rSub(r)}</div></div>", 1)
rep("仓库原文：${r.desc}", "${t('repo.raw')} ${r.desc}", 1)
rep("<h3>三步上手</h3>", "<h3>${t('repo.steps')}</h3>", 1)
rep("<li>点「在 GitHub 打开」，先看 README 顶部那句一句话说明，确认它真是你要的那件事。</li>",
    "<li>${t('repo.step1')}</li>", 1)
rep("<li>翻到安装 / 使用一节，看清它支持哪些 agent（Claude Code、Codex、Cursor 等）。</li>",
    "<li>${t('repo.step2')}</li>", 1)
rep("<li>只挑你要的那条技能拷进 <b>.claude/skills</b> 或 <b>.agents</b> 目录，别整套搬。</li>",
    "<li>${t('repo.step3')}</li>", 1)
rep("<h3>仓库数据</h3>", "<h3>${t('repo.data')}</h3>", 1)
rep("<h3>仓库标签</h3>", "<h3>${t('repo.tags')}</h3>", 1)
rep("<div class=\"sec-hd\"><h2>同类项目</h2></div>", "<div class=\"sec-hd\"><h2>${t('repo.same')}</h2></div>", 1)
rep("★ ${fmt(r.stars)} · 最近推送 ${r.pushed || t('risk.unknown')}",
    "★ ${fmt(r.stars)} · ${t('pill.pushed')} ${r.pushed || t('risk.unknown')}", 1)
rep("<span>⌥</span><div>仓库 · <b>${r.full}</b><br/>${t('repo.meta')}</div>",
    "<span>⌥</span><div>${t('repoWord')} · <b>${r.full}</b><br/>${t('repo.meta')}</div>", 1)
s = s.replace("rel=\"noopener\">在 GitHub 打开</a>", "rel=\"noopener\">${t('repo.open')}</a>")

# ---- Skills 页 ----
rep("""      <p>agentic-awesome-skills 的全量技能索引：每个技能都标了分类、风险等级、许可证，以及能不能直接喂给 Claude 或 Codex。
        挑一个拷进你的 agent，它就多会一件事。</p>""",
"      <p>${t('skills.lead')}</p>", 1)
rep("<div><b>${sk.items.filter(x => x.r === 'safe').length.toLocaleString()}</b>${t('risk.safe')}可直接跑</div>",
    "<div><b>${sk.items.filter(x => x.r === 'safe').length.toLocaleString()}</b> ${t('skills.msafe')}</div>", 1)
rep("""        <button class="btn-allcat" onClick=${() => setPick(true)}>
          查看全部 ${sk.cats.length} 个分类 <span>▾</span></button>""",
"""        <button class="btn-allcat" onClick=${() => setPick(true)}>
          ${t('skills.viewAll')} ${sk.cats.length} ${t('skills.unitCats')} <span>▾</span></button>""", 1)
rep("<span class=\"sk-count\">${rows.length.toLocaleString()} 个匹配</span>",
    "<span class=\"sk-count\">${rows.length.toLocaleString()} ${t('skills.match')}</span>", 1)
rep("""        再加载 96 个 · 还有 ${rows.length - limit}</button></div>`}""",
"        ${t('skills.loadMore')} 96 · ${t('skills.left')} ${rows.length - limit}</button></div>`}", 1)
rep("<span>${sk.cats.length} 个分类 · ${sk.total.toLocaleString()} 个技能</span>",
    "<span>${sk.cats.length} ${t('skills.unitCats')} · ${sk.total.toLocaleString()} ${t('skills.unitSkills')}</span>", 1)
rep("<span class=\"subn\">${cur && cur.d ? cur.d : ''}</span>",
    "<span class=\"subn\">${!en() && cur && cur.d ? cur.d : ''}</span>", 1)
rep("<span class=\"cd\">${c.d || c.k}</span>", "<span class=\"cd\">${en() ? '' : (c.d || c.k)}</span>", 1)

# ---- SkillDetail ----
rep("<a href=\"#/skills\" onClick=${e => {e.preventDefault(); go('#/skills');}}>回技能库 ›</a>",
    "<a href=\"#/skills\" onClick=${e => {e.preventDefault(); go('#/skills');}}>${t('skills.backFull')} ›</a>", 1)
rep(">‹ 技能库</a>", ">‹ ${t('nav.skills')}</a>", 1)
rep("""          ${s.z && html`<p class="desc-zh">${s.z}</p>`}
          <p class="desc-en">${s.q || '作者未写描述，打开 SKILL.md 看正文。'}</p>""",
"          <p class=\"desc-en\">${sDesc(s) || t('skill.noDesc')}</p>", 1)
rep("""            <span>⚠</span><div>作者标为<b>${t('risk.critical')}</b>：会读写文件、执行命令或操作真实环境。
            第一次跑先在测试目录里试，确认它要动的东西再放开。</div></div>`}""",
"""            <span>⚠</span><div>${t('skill.warnCritical')}</div></div>`}""", 1)
rep("""            <span>⚠</span><div>属于<b>${t('risk.offensive')} / 红队</b>用途，只在你自己有授权的目标上使用。</div></div>`}""",
"""            <span>⚠</span><div>${t('skill.warnOffensive')}</div></div>`}""", 1)
rep("""            <li>点「在 GitHub 看技能」打开目录，里面核心就是一份 <b>SKILL.md</b>（外加它引用的脚本/素材）。</li>
            <li>把<b>整个目录</b>拷进你的 agent 技能目录——Claude Code 放在 <b>~/.claude/skills/</b> 下，Codex 按它自己的 skills 路径放。</li>
            <li>重启会话，用一句话点名试跑：把「用 ${s.p} 帮我做……」丢给它，看它是否按 SKILL.md 的流程走。</li>""",
"""            <li>${t('skill.install1')}</li>
            <li>${t('skill.install2')}</li>
            <li>${t('skill.install3A')} ${s.p} ${t('skill.install3B')}</li>""", 1)
rep("""            <li>打开 SKILL.md，看它声明要动哪些工具、读写哪些文件。</li>
            <li>看它引用了哪些外部脚本和依赖；需要联网或装包的那部分，单独跑一遍再合进来。</li>
            <li>第一次在空的测试目录里跑，输出对了再放进正式项目。</li>""",
"""            <li>${t('skill.check1')}</li>
            <li>${t('skill.check2')}</li>
            <li>${t('skill.check3')}</li>""", 1)
rep("<div class=\"kv\"><div class=\"v\">${cat.d || '该分类下共 ' + cat.c + ' 个技能。'}</div></div>",
    "<div class=\"kv\"><div class=\"v\">${en() ? t('skill.catCountA') + cat.c + t('skill.catCountB') : (cat.d || t('skill.catCountA') + cat.c + t('skill.catCountB'))}</div></div>", 1)
rep("<span>☰</span><div>回到技能库按「<b>${cat.n}</b>」筛选，还有 ${cat.c - 1} 个同类</div></a>`}",
    "<span>☰</span><div>${t('skill.alsoA')} <b>${cat.n}</b> ${t('skill.alsoB')} ${cat.c - 1}${t('skill.alsoC')}</div></a>`}", 1)
rep("""          <span>⌥</span><div>${t('fact.source')}仓库 · <b>sickn33/agentic-awesome-skills</b><br/>
            目录 ${s.f}</div></a>""",
"""          <span>⌥</span><div>${t('skill.srcRepo')} · <b>sickn33/agentic-awesome-skills</b><br/>
            ${t('skill.path')} ${s.f}</div></a>""", 1)

# ---- Home ----
rep("""          <h3>${t('nav.skills')} · ${sk.total ? sk.total.toLocaleString() + ' 个 ' : ''}agent 技能，随挑随装</h3>
          <p>agentic-awesome-skills 的全量索引：82 个分类，每个技能都标了风险等级和 Claude / Codex 适配。
            挑一个拷进你的 agent，它就多会一件事。</p>""",
"""          <h3>${t('home.bannerTitle')}${sk.total ? ' · ' + sk.total.toLocaleString() + ' ' + t('skills.unitSkills') : ''}</h3>
          <p>${t('home.bannerDesc')}</p>""", 1)
rep("<div class=\"subn\">${t('skills.unitSkills')} · ${sk.cats.length} 分类</div>",
    "<div class=\"subn\">${sk.cats.length} ${t('skills.unitCats')}</div>", 1)
rep("<h2>${k ? '搜索结果 · ' + list.length : '全部项目 · ' + all.length}</h2>",
    "<h2>${k ? t('skills.search') : t('home.allProjects')} · ${k ? list.length : all.length}</h2>", 1)
rep(">☰ 浏览专题 ›</a>", ">☰ ${t('home.browseTopics')}</a>", 1)
rep("<span class=\"sk-count\">${list.length.toLocaleString()} 个项目</span>",
    "<span class=\"sk-count\">${list.length.toLocaleString()} ${t('unit.projects')}</span>", 1)
rep(">再加载 60 个 · 还有 ${list.length - limit}</button>",
    ">${t('home.loadMore')} 60 · ${t('skills.left')} ${list.length - limit}</button>", 1)
rep(".concat(SUBCATS.map(s => ({key: s.k, label: s.label, n: all.filter(x => x.sub === s.k).length}))",
    ".concat(SUBCATS.map(s => ({key: s.k, label: t('sub.' + s.k), n: all.filter(x => x.sub === s.k).length}))", 1)

# ---- Detail ----
rep("<p class=\"dt-sub\">${p.subtitle}</p>", "<p class=\"dt-sub\">${pSub(p)}</p>", 1)
rep("${p.tags.map(t => html`<span class=\"pill\" key=${t}>#${t}</span>`)}",
    "${pTags(p).map((x, k) => html`<span class=\"pill\" key=${k}>#${x}</span>`)}", 1)
rep("""<span>▶ 演示视频 ${k + 1}${k === 0 ? ' · 进页自动播放（静音，可点音量收听）' : ''}</span><span>README 原片转码 · ${v.w}×${v.h} · 取前 ${v.dur || 15} 秒</span>""",
    """<span>▶ ${t('badge.video')} ${k + 1}${k === 0 ? ' ' + t('detail.autoplay') : ''}</span><span>${t('detail.transcode')} · ${v.w}×${v.h} · ${t('detail.first')} ${v.dur || 15} ${t('detail.sec')}</span>""", 1)
rep("<div class=\"kv\"><div class=\"v\">${p.mediaIntro}</div></div>",
    "<div class=\"kv\"><div class=\"v\">${pIntro(p)}</div></div>", 1)
rep("<span>🖼</span><div>原片来源 · <b>README 原始地址</b><br/>${shot.sourceUrl.slice(0, 72)}…</div></a>",
    "<span>🖼</span><div>${t('detail.source')}<br/>${shot.sourceUrl.slice(0, 72)}…</div></a>", 1)
rep("<ol class=\"steps\">${p.steps.map((s, k) => html`<li key=${k}>${s}</li>`)}</ol>",
    "<ol class=\"steps\">${pSteps(p).map((x, k) => html`<li key=${k}>${x}</li>`)}</ol>", 1)
rep("<div class=\"kv\"><div class=\"v\">${p.watch}</div></div>", "<div class=\"kv\"><div class=\"v\">${pWatch(p)}</div></div>", 1)
rep("<div class=\"kv\"><div class=\"v\">${p.learn}</div></div>", "<div class=\"kv\"><div class=\"v\">${pLearn(p)}</div></div>", 1)
rep("<span>⌥</span><div>仓库 · <b>${p.full}</b><br/>${t('repo.meta')}</div></a>",
    "<span>⌥</span><div>${t('repoWord')} · <b>${p.full}</b><br/>${t('repo.meta')}</div></a>", 1)

# ---- 加载文案 ----
rep(": html`<div class=\"sk\">正在读取 3978 个技能…</div>`)}",
    ": html`<div class=\"sk\">${t('loading.skills')}</div>`)}", 1)

# ---- Head 加语言切换器 ----
rep("""    <div class="auth">
      ${me""",
"""    <div class="lang">
      <button className=${'lg' + (en() ? '' : ' on')} onClick=${() => setLangUI('zh')}>简中</button>
      <button className=${'lg' + (en() ? ' on' : '')} onClick=${() => setLangUI('en')}>EN</button>
    </div>
    <div class="auth">
      ${me""", 1)

# ---- CSS ----
rep("/* 顶栏 */",
"""/* 语言切换 */
.hd .lang {display: flex; gap: 2px; background: #14141a; border: 1px solid #26262e; border-radius: 999px; padding: 2px; margin-right: 8px;}
.hd .lang .lg {border: 0; background: transparent; color: #8b8b95; font: inherit; font-size: 12px; font-weight: 700; letter-spacing: .02em; padding: 5px 9px; border-radius: 999px; cursor: pointer;}
.hd .lang .lg:hover {color: #e8e8ec;}
.hd .lang .lg.on {background: #f0b45e; color: #14100a;}
@media (max-width: 720px) {.hd .lang .lg {padding: 4px 7px; font-size: 11px}}
/* 顶栏 */""", 1)

# ---- App：语言状态 ----
rep("""  const [fb, setFb] = useState(false);
""",
"""  const [fb, setFb] = useState(false);
  const [lg, setLg] = useState(LANG.v);
  useEffect(() => {
    const h = () => setLg(LANG.v);
    window.addEventListener('gs:lang', h);
    return () => window.removeEventListener('gs:lang', h);
  }, []);
  useEffect(() => {
    document.title = lg === 'en'
      ? 'Gitskills · 3,978 agent skills + GitHub projects with real demo footage'
      : 'Gitskills · 3,978 个 agent 技能 + 带演示原片的 GitHub 项目';
    document.documentElement.setAttribute('lang', lg === 'en' ? 'en' : 'zh-CN');
  }, [lg]);
""", 1)

open(SHELL, "w", encoding="utf-8").write(s)
print("== 未命中 %d ==" % len(MISS))
for m in MISS:
    print(m)
left = [(i + 1, ln.strip()[:120]) for i, ln in enumerate(s.split("\n")) if re.search(r"[\u4e00-\u9fa5]", ln)]
print("OK 字节:", len(s))
print("剩余含中文行:", len(left))
for i, ln in left:
    print(i, ln)
