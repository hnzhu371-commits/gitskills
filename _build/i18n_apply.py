# -*- coding: utf-8 -*-
"""把 shell.html 的中文字面量换成 t('key')，并注入多语言词表。"""
import json, re, io, sys

ROOT = r"D:\Doubao\Gitskills"
SHELL = ROOT + r"\cloudflare\public\shell.html"

W = [
    ("nav.latest", "最新", "Latest"),
    ("nav.home", "热门", "Trending"),
    ("nav.skills", "技能库", "Skills"),
    ("nav.topics", "专题", "Topics"),
    ("nav.feedback", "反馈意见", "Feedback"),
    ("search.skills", "搜索技能、分类、来源", "Search skills, categories, sources"),
    ("search.projects", "搜索项目、玩法", "Search projects, use cases"),
    ("auth.signin", "GitHub 登录", "Sign in with GitHub"),
    ("auth.signinTitle", "使用 GitHub 登录", "Sign in with GitHub"),
    ("u.demos", "项演示", "demos"),
    ("hero.watch", "观看演示", "Watch demo"),
    ("badge.video", "演示视频", "Demo video"),
    ("risk.safe", "安全", "Safe"),
    ("risk.critical", "高权限", "High privilege"),
    ("risk.offensive", "攻防", "Offensive"),
    ("risk.none", "未标注", "Unlabeled"),
    ("risk.unknown", "未知", "Unknown"),
    ("riskline.safe", "作者标为安全：只读或可回滚，可以先小范围跑一遍看效果。",
     "The author marks it safe: read-only or reversible, so try it on a small scale first."),
    ("riskline.critical", "作者标为高权限：会读写文件、执行命令或动真实环境，第一次先放到测试目录里试。",
     "The author marks it high privilege: it reads and writes files, runs commands or touches real environments. Try it in a test directory first."),
    ("riskline.offensive", "属攻防 / 红队用途，只在你自己有授权的目标上使用。",
     "Offensive / red-team use: only run it against targets you are authorised to test."),
    ("riskline.none", "作者没有声明风险等级，跑之前先把 SKILL.md 读一遍。",
     "The author declared no risk level. Read SKILL.md before running it."),
    ("riskline.unknown", "风险信息缺失，跑之前先把 SKILL.md 读一遍。",
     "Risk information is missing. Read SKILL.md before running it."),
    ("none.desc", "暂无描述", "No description"),
    ("none.intro", "暂无介绍", "No description yet"),
    ("none.license", "未标注", "Unlabeled"),
    ("none.pushed", "未知", "Unknown"),
    ("btn.backTrending", "返回热门", "Back to trending"),
    ("btn.backHome", "回首页", "Back home"),
    ("skills.title", "技能库", "Skills"),
    ("skills.unitSkills", "个技能", "skills"),
    ("skills.unitCats", "个分类", "categories"),
    ("skills.msafe", "安全可直接跑", "safe to run"),
    ("skills.cx", "Claude + Codex 兼容", "Claude + Codex ready"),
    ("skills.riskAll", "全部风险", "All risks"),
    ("skills.tgtAll", "全部适配", "All targets"),
    ("skills.sortCat", "按分类", "By category"),
    ("skills.sortNew", "最新收录", "Newest"),
    ("skills.sortName", "名称 A-Z", "Name A-Z"),
    ("skills.match", "个匹配", "matches"),
    ("skills.all", "全部技能", "All skills"),
    ("skills.search", "搜索结果", "Search results"),
    ("skills.empty", "没有匹配的技能，换个关键词，或点「全部」重置筛选。",
     "No matching skills. Try another keyword, or reset the filters."),
    ("skills.catsPanel", "全部分类", "All categories"),
    ("skills.catsNote", "不限分类，按风险、适配、关键词继续筛。",
     "No category limit — keep filtering by risk, target and keyword."),
    ("skills.notFound", "这个技能不存在。", "This skill does not exist."),
    ("fact.cat", "分类", "Category"),
    ("fact.risk", "风险等级", "Risk level"),
    ("fact.license", "许可证", "License"),
    ("fact.target", "适配", "Targets"),
    ("fact.date", "收录日期", "Added"),
    ("fact.source", "来源", "Source"),
    ("skill.ghSkill", "在 GitHub 看技能", "View on GitHub"),
    ("skill.raw", "SKILL.md 原文", "SKILL.md"),
    ("skill.what", "这个技能做什么", "What it does"),
    ("skill.install", "装进你的 agent", "Install into your agent"),
    ("skill.check", "用之前先确认", "Check before you run it"),
    ("skill.same", "同分类技能", "Same category"),
    ("skill.onlyOne", "这一类只有它一个。", "It is the only one in this category."),
    ("latest.title", "最新", "Latest"),
    ("latest.empty", "上一周没抓到新的 skill 项目，下周再来看看。",
     "No new skill repos captured last week — check again next Monday."),
    ("repo.notFound", "仓库不存在。", "Repo not found."),
    ("repo.what", "这个仓库是做什么的", "What this repo does"),
    ("repo.raw", "仓库原文：", "Original:"),
    ("repo.steps", "三步上手", "Three steps"),
    ("repo.step1", "点「在 GitHub 打开」，先看 README 顶部那句一句话说明，确认它真是你要的那件事。",
     "Open it on GitHub and read the one-liner at the top of the README to confirm it is what you need."),
    ("repo.step2", "翻到安装 / 使用一节，看清它支持哪些 agent（Claude Code、Codex、Cursor 等）。",
     "Jump to the install / usage section and note which agents it supports (Claude Code, Codex, Cursor and friends)."),
    ("repo.step3", "只挑你要的那条技能拷进 .claude/skills 或 .agents 目录，别整套搬。",
     "Copy only the skill you need into .claude/skills or .agents — do not take the whole set."),
    ("repo.data", "仓库数据", "Repo data"),
    ("repo.tags", "仓库标签", "Topics"),
    ("repo.open", "在 GitHub 打开", "Open on GitHub"),
    ("repo.ghCard", "GitHub 仓库卡", "GitHub card"),
    ("repo.readmeImg", "README 首图", "README cover"),
    ("repo.same", "同类项目", "Similar projects"),
    ("repo.noDesc", "仓库没有写描述，去 README 里看。", "No description — check the README."),
    ("repo.meta", "点开看 README 与安装说明", "Open the README and install notes"),
    ("repo.archived", "已归档", "Archived"),
    ("pill.pushed", "最近推送", "Last push"),
    ("home.allProjects", "全部项目", "All projects"),
    ("home.browseTopics", "浏览专题 ›", "Browse topics ›"),
    ("sort.shuffle", "随机换一批", "Shuffle"),
    ("sort.stars", "Star 最高", "Most stars"),
    ("sort.new", "最近更新", "Recently updated"),
    ("unit.projects", "个项目", "projects"),
    ("home.empty", "没找到匹配的项目，换个词试试。", "No matching projects — try another keyword."),
    ("home.bannerDesc",
     "agentic-awesome-skills 的全量索引：82 个分类，每个技能都标了风险等级和 Claude / Codex 适配。挑一个拷进你的 agent，它就多会一件事。",
     "The full agentic-awesome-skills index: 82 categories, every skill tagged with a risk level and Claude / Codex support. Copy one into your agent and it picks up one more skill."),
    ("home.bannerCta", "进入技能库 ›", "Open the skills library ›"),
    ("topics.title", "专题", "Topics"),
    ("topics.sub", "按玩法挑，而不是按仓库挑", "Pick by use case, not by repo"),
    ("topics.notFound", "这个专题不存在。", "This topic does not exist."),
    ("topics.all", "全部专题", "All topics"),
    ("topics.cnt", "个项目 ›", "projects ›"),
    ("saved.title", "我的 Star", "My stars"),
    ("saved.sub", "存在这台浏览器里", "Stored in this browser"),
    ("saved.empty", "还没收藏。在项目页点「Star · 收藏」留着以后试。",
     "Nothing saved yet. Use “Star · save” on a project page to keep it for later."),
    ("detail.notFound", "项目不存在。", "Project not found."),
    ("detail.saved", "★ 已收藏", "★ Saved"),
    ("detail.save", "☆ Star · 收藏", "☆ Star · save"),
    ("detail.autoplay", "· 进页自动播放（静音，可点音量收听）", "· autoplays muted, unmute anytime"),
    ("detail.imgs", "这组图在展示什么", "What these images show"),
    ("detail.source", "原片来源 · README 原始地址", "Source · original README asset"),
    ("detail.steps", "三步上手", "Three steps"),
    ("detail.watch", "看的时候盯住", "What to look for"),
    ("detail.learn", "能带走什么", "What you take away"),
    ("loading.gallery", "正在装配画廊…", "Assembling the gallery…"),
    ("loading.lib", "正在读取技能库…", "Loading the skills library…"),
    ("loading.repo", "正在读取仓库信息…", "Loading repo details…"),
    ("err.data", "数据加载失败：", "Failed to load data: "),
    ("fb.title", "反馈意见", "Feedback"),
    ("fb.text", "欢迎告诉我们你想看到的专题，感谢你的建议。",
     "Tell us which topics you would like to see — thanks for the feedback."),
    ("fb.copy", "复制邮箱", "Copy email"),
    ("fb.copied", "已复制", "Copied"),
    ("fb.tab", "反馈", "Feedback"),
    ("fb.subject", "专题建议", "Topic suggestion"),
    ("chips.all", "全部", "All"),
    ("cat.video", "视频创作", "Video creation"),
    ("cat.agent", "Agent 与编码", "Agent & coding"),
    ("cat.skill", "Skill 与设计", "Skill & design"),
    ("cat.data", "数据可视化", "Data visualisation"),
    ("cat.tool", "自动化与工具", "Automation & tools"),
    ("tag.aiVideo", "AI 视频", "AI video"),
    ("tag.anim", "动画", "Animation"),
    ("tag.design", "设计", "Design"),
    ("tag.image", "图像", "Image"),
    ("tag.game", "游戏", "Game"),
    ("tag.data", "数据", "Data"),
    ("tag.prompt", "提示词", "Prompts"),
    ("tag.autom", "自动化", "Automation"),
    ("tag.aiAgent", "AI Agent", "AI Agent"),
    ("tag.agentSkill", "Agent 技能", "Agent Skill"),
    ("tag.other", "其他", "Other"),
    ("sub.v-drama", "短剧/漫剧", "Short drama / comic"),
    ("sub.v-short", "短视频生成", "Short-video generation"),
    ("sub.v-edit", "剪辑/切片", "Editing / clipping"),
    ("sub.v-tool", "视频工具", "Video tools"),
    ("sub.v-other", "其他视频", "Other video"),
    ("sub.a-code", "编码 Agent", "Coding Agent"),
    ("sub.a-platform", "平台/工作流", "Platform / workflow"),
    ("sub.a-browser", "浏览器/Computer Use", "Browser / Computer Use"),
    ("sub.a-memory", "记忆/MCP", "Memory / MCP"),
    ("sub.a-guide", "教程/方法论", "Guides / methodology"),
    ("sub.a-assistant", "助手/CLI", "Assistant / CLI"),
    ("sub.a-other", "其他 Agent", "Other Agent"),
    ("sub.s-design", "设计 Skill", "Design Skill"),
    ("sub.s-image", "图像/提示词", "Image / prompts"),
    ("sub.s-other", "其他 Skill", "Other Skill"),
    ("sub.d-bi", "看板/BI", "Dashboard / BI"),
    ("sub.d-app", "Notebook/数据应用", "Notebook / data app"),
    ("sub.d-other", "其他数据", "Other data"),
    ("sub.t-flow", "工作流自动化", "Workflow automation"),
    ("sub.t-lowcode", "低代码/建站", "Low-code / site builder"),
    ("sub.t-game", "游戏引擎", "Game engine"),
    ("sub.t-api", "API/CLI", "API / CLI"),
    ("sub.t-self", "自托管/本地模型", "Self-hosted / local models"),
    ("sub.t-other", "其他工具", "Other tools"),
]

src = open(SHELL, encoding="utf-8").read()
orig = src

# 1) 注入基础设施 + 词表
I18N = """/* ---------- 多语言：简体中文 / English ---------- */
const LANG_KEY = 'gs_lang';
const pickLang = () => {
  try {const q = new URLSearchParams(location.search).get('lang'); if (q === 'en' || q === 'zh') return q;} catch (e) {}
  try {const c = (document.cookie.match(/(?:^|;\\s*)gs_lang=(zh|en)/) || [])[1]; if (c) return c;} catch (e) {}
  try {const s = localStorage.getItem(LANG_KEY); if (s === 'en' || s === 'zh') return s;} catch (e) {}
  return document.documentElement.getAttribute('lang') === 'en' ? 'en' : 'zh';
};
const LANG = {v: pickLang()};
const en = () => LANG.v === 'en';
const T = {
__WORDS__
};
const t = k => {const v = T[k]; return v ? (en() ? v[1] : v[0]) : k;};
const setLang = v => {
  LANG.v = v;
  try {localStorage.setItem(LANG_KEY, v);} catch (e) {}
  try {document.cookie = 'gs_lang=' + v + '; path=/; max-age=31536000; SameSite=Lax';} catch (e) {}
  document.documentElement.setAttribute('lang', v === 'en' ? 'en' : 'zh-CN');
};
/* 数据文案按语言取 */
const pSub = p => (en() && p.en ? p.en.subtitle : p.subtitle);
const pTags = p => (en() && p.en ? p.en.tags : p.tags);
const pLearn = p => (en() && p.en ? p.en.learn : p.learn);
const pWatch = p => (en() && p.en ? p.en.watch : p.watch);
const pSteps = p => (en() && p.en ? p.en.steps : p.steps);
const pIntro = p => (en() && p.en ? p.en.mediaIntro : p.mediaIntro);
const oneLine = s => {
  const x = String(s || '').replace(/\\s+/g, ' ').trim();
  return x.length > 150 ? x.slice(0, 148) + '…' : x;
};
const rSub = r => (en() ? oneLine(r.desc) : (r.zh || r.desc || t('none.intro')));
const sDesc = s => (en() ? (s.q || '') : (s.z || s.q || ''));

"""
words = "".join("  %s: %s,\n" % (json.dumps(k), json.dumps([zh, e], ensure_ascii=False))
                for k, zh, e in W)
I18N = I18N.replace("__WORDS__", words.rstrip(",\n"))
# 2) 字面量替换（必须在插入词表之前，否则词表本身会被替换污染）
report = []
for key, zh, e in W:
    call = "t('%s')" % key
    n1 = n2 = n3 = 0
    for pat in ("'%s'", '"%s"'):
        q = pat[0]
        old = q + zh + q
        while old in src:
            src = src.replace(old, call, 1); n3 += 1
    old = ">" + zh
    while old in src:
        src = src.replace(old, ">${" + call + "}", 1); n1 += 1
    total = n1 + n3
    report.append((key, zh, total))

# 3) 替换完成后才插入词表与基础设施
anchor = "const go = h => { location.hash = h; window.scrollTo({ top: 0, behavior: 'instant' }); };\n"
assert anchor in src, "anchor missing"
src = src.replace(anchor, anchor + I18N, 1)

open(SHELL, "w", encoding="utf-8").write(src)
print("注入完成，字节 %d → %d" % (len(orig), len(src)))
missing = [(k, zh) for k, zh, n in report if n == 0]
print("未命中的词条 (%d):" % len(missing))
for k, zh in missing:
    print("   ", k, zh)
left = [i + 1 for i, ln in enumerate(src.split("\n"))
        if re.search(r"[\u4e00-\u9fa5]", ln)]
print("仍含中文的行数:", len(left))
print(left[:80])
