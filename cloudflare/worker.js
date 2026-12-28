/**
 * Gitskills —— GitHub OAuth 后端（Cloudflare Worker）
 * 路由：/api/auth/login | /api/auth/callback | /api/auth/me | /api/auth/logout
 * 会话：HMAC-SHA256 签名的 HttpOnly cookie，不落库、不保存 access_token
 */

const COOKIE_NAME = 'gs_sess';
const COOKIE_MAX_AGE = 60 * 60 * 24 * 30; // 30 天
const GH_AUTHORIZE = 'https://github.com/login/oauth/authorize';
const GH_TOKEN = 'https://github.com/login/oauth/access_token';
const GH_USER = 'https://api.github.com/user';
const UA = 'Gitskills/1.0';

const enc = new TextEncoder();

/* ---------- base64url ---------- */
function toB64url(bytes) {
  let bin = '';
  for (const b of bytes) bin += String.fromCharCode(b);
  return btoa(bin).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}

function fromB64url(s) {
  const b64 = s.replace(/-/g, '+').replace(/_/g, '/') + '='.repeat((4 - (s.length % 4)) % 4);
  const bin = atob(b64);
  const out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}

/* ---------- 签名 ---------- */
async function hmacKey(secret) {
  return crypto.subtle.importKey('raw', enc.encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
}

async function sign(payload, secret) {
  if (!secret) throw new Error('SESSION_SECRET missing');
  const body = toB64url(enc.encode(JSON.stringify(payload)));
  const key = await hmacKey(secret);
  const sig = new Uint8Array(await crypto.subtle.sign('HMAC', key, enc.encode(body)));
  return body + '.' + toB64url(sig);
}

async function verify(token, secret) {
  if (!token || !secret || token.indexOf('.') < 0) return null;
  const cut = token.lastIndexOf('.');
  const body = token.slice(0, cut);
  const sig = token.slice(cut + 1);
  const key = await hmacKey(secret);
  const expect = toB64url(new Uint8Array(await crypto.subtle.sign('HMAC', key, enc.encode(body))));
  if (expect !== sig) return null;
  try {
    const obj = JSON.parse(new TextDecoder().decode(fromB64url(body)));
    if (obj && obj.exp && Date.now() > obj.exp) return null;
    return obj;
  } catch {
    return null;
  }
}

/* ---------- cookie ---------- */
function readCookie(request, name) {
  const raw = request.headers.get('Cookie') || '';
  for (const part of raw.split(';')) {
    const i = part.indexOf('=');
    if (i < 0) continue;
    if (part.slice(0, i).trim() === name) return part.slice(i + 1).trim();
  }
  return '';
}

function sessionCookie(value, maxAge) {
  return [
    `${COOKIE_NAME}=${value}`,
    'Path=/',
    'HttpOnly',
    'Secure',
    'SameSite=Lax',
    `Max-Age=${maxAge}`,
  ].join('; ');
}

/* ---------- 响应 ---------- */
function json(data, status = 200, extra) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store', ...extra },
  });
}

function failPage(message) {
  return new Response(
    `<!doctype html><meta charset="utf-8"><title>登录失败 · Gitskills</title>
<body style="margin:0;background:#0d1117;color:#c9d1d9;font:16px/1.7 -apple-system,'Segoe UI',system-ui,sans-serif;display:grid;place-items:center;min-height:100vh">
<div style="max-width:520px;padding:32px">
  <h1 style="color:#f0f6fc;font-size:22px;margin:0 0 12px">登录没走通</h1>
  <p style="margin:0 0 20px">${message}</p>
  <a href="/" style="display:inline-block;background:#238636;color:#fff;text-decoration:none;padding:10px 18px;border-radius:8px">回到 Gitskills</a>
</div></body>`,
    { status: 200, headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' } }
  );
}

/* ---------- 首页服务端直出 ---------- */
const CAT_LABEL = {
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
const tagName = (t, en) => (en && TAG_EN[t] ? TAG_EN[t] : t);

const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g,
  c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

function fmtN(n) {
  n = Number(n) || 0;
  return n >= 1000 ? (n / 1000).toFixed(1).replace(/\.0$/, '') + 'k' : String(n);
}

function cardHTML(p, en) {
  const shot = p.media && p.media[0] ? p.media[0] : { sm: '' };
  const tg = (en && p.en && p.en.tags) ? p.en.tags : (p.tags || []);
  const tags = tg.map(t => `<span class="tag">${esc(t)}</span>`).join('');
  const shotHTML = p.video
    ? `<video src="${esc(p.video.file)}" poster="${esc(p.video.posterSm)}" muted loop playsinline preload="none"></video>`
    : `<img src="${esc(shot.sm)}" alt="${esc(p.name)}" loading="lazy"/>`;
  return `<a class="card" href="#/p/${esc(p.id)}" style="color:inherit;text-decoration:none">`
    + `<div class="card-shot">${shotHTML}`
    + `<div class="badge st">☆ ${fmtN(p.stars)}</div>`
    + `<div class="badge mn">▦ ${(p.media || []).length} ${en ? 'demos' : '项演示'}</div>`
    + (p.video ? `<div class="badge vd">▶ ${en ? 'Demo video' : '演示视频'}</div>` : '')
    + `</div>`
    + `<div class="card-bd"><div class="card-t"><h3>${esc(p.name)}</h3>`
    + `<span class="star">${esc(p.lang || '')}</span></div>`
    + `<p>${esc((en && p.en && p.en.subtitle) ? p.en.subtitle : p.subtitle)}</p><div class="tags">${tags}</div></div></a>`;
}

/* 仓库 → 热门页 5 大分类（与 index.html 的 repoCat 保持一致） */
var R_SCENE = [
  [/video|剪辑|影片/, 'AI 视频'], [/animat|motion|动画/, '动画'],
  [/design|figma|ui kit|theme/, '设计'], [/image|图像|画像/, '图像'],
  [/game|godot|unity|pixel/, '游戏'], [/dataset|data analysis|sql|visuali[sz]/, '数据'],
  [/prompt/, '提示词'], [/mcp|model context/, 'MCP'], [/automat|workflow|pipeline/, '自动化']
];
var R_IDENT = [
  [/claude/, 'Claude'], [/codex/, 'Codex'], [/llm|rag|embedding/, 'LLM'],
  [/agent/, 'AI Agent'], [/skill/, 'Agent 技能']
];
var R_CAT = {'AI 视频': 'video', '动画': 'video', '数据': 'data', '自动化': 'tool', 'MCP': 'tool',
  '设计': 'skill', '图像': 'skill', '提示词': 'skill', 'Claude': 'agent', 'Codex': 'agent',
  'LLM': 'agent', 'AI Agent': 'agent', 'Agent 技能': 'agent', '其他': 'agent'};

function repoCats(r) {
  const s = (((r.topics || []).join(' ')) + ' ' + (r.desc || '')).toLowerCase();
  const out = [];
  const add = t => { if (out.indexOf(t) < 0) out.push(t); };
  for (const p of R_SCENE) { if (p[0].test(s)) add(p[1]); if (out.length >= 2) break; }
  if (out.length < 2) for (const p of R_IDENT) { if (p[0].test(s)) add(p[1]); if (out.length >= 2) break; }
  if (!out.length) add('其他');
  return out.slice(0, 2);
}
function repoCat(r) {
  const c = repoCats(r);
  for (const t of c) if (R_CAT[t]) return R_CAT[t];
  return 'agent';
}

/* 首页平铺细类（与 index.html 的 SUBCATS 保持一致） */
var R_SUB = [
  ['v-drama', 'video', '短剧/漫剧', /短剧|漫剧|分镜|剧本|storyboard|drama|comic|anime|动画/],
  ['v-short', 'video', '短视频生成', /短视频|一键|short.?video|tts|avatar|lip|text-to-video|video generator|数字人/],
  ['v-edit', 'video', '剪辑/切片', /剪辑|切片|长转短|edit|clip|cut|montage|video editor|remix|裁切/],
  ['v-tool', 'video', '视频工具', /video|影片|视频|film|电影风格|提示词库/],
  ['v-other', 'video', '其他视频', null],
  ['a-code', 'agent', '编码 Agent', /coding agent|code review|claude code|codex|编码|编程|developer|programming|codebase|refactor|test-automation| engineer/],
  ['a-platform', 'agent', '平台/工作流', /workflow|framework|agent platform|dify|agentic|orchestrat|multi-agent|assistant platform|团队|工作台/],
  ['a-browser', 'agent', '浏览器/Computer Use', /browser|computer use|cua|gui automation|web automation|desktop control|极速浏览器/],
  ['a-memory', 'agent', '记忆/MCP', /memory|mcp|model context|rag|embedding|knowledge graph|context engineering|记忆/],
  ['a-guide', 'agent', '教程/方法论', /best practice|guide|tutorial|methodology|brainstorm|skill author|anti-slop|writing guideline|humaniz|蒸馏|方法论|教程|最佳实践/],
  ['a-assistant', 'agent', '助手/CLI', /assistant|cli|desktop|terminal|proxy|harness|switch|助理|桌面/],
  ['a-other', 'agent', '其他 Agent', null],
  ['s-design', 'skill', '设计 Skill', /design|ui|figma|diagram|architecture|theme|artifact|设计|架构图|图表/],
  ['s-image', 'skill', '图像/提示词', /image|prompt|图像|画像|avatar|generative image|提示词/],
  ['s-other', 'skill', '其他 Skill', null],
  ['d-bi', 'data', '看板/BI', /dashboard|bi\b|superset|stock|analytic|visualization|chart|看板|行情|数据看板/],
  ['d-app', 'data', 'Notebook/数据应用', /notebook|streamlit|dash|gradio|marimo|python app|demo|应用/],
  ['d-other', 'data', '其他数据', null],
  ['t-flow', 'tool', '工作流自动化', /automat|workflow|pipeline|integration|zapier|n8n|自动化|集成/],
  ['t-lowcode', 'tool', '低代码/建站', /low-code|internal tool|budibase|nocode|no-code|app builder|低代码|内部工具|建站/],
  ['t-game', 'tool', '游戏引擎', /game|godot|unity|pixel|gdevelop|游戏/],
  ['t-api', 'tool', 'API/CLI', /api|http|cli|bruno|rest|http client|terminal|命令行|调试/],
  ['t-self', 'tool', '自托管/本地模型', /localai|self-host|note|siyuan|local model|openai compatible|self hosted|自托管|本地模型|笔记/],
  ['t-other', 'tool', '其他工具', null],
];
var R_SUB_OTHER = {video: 'v-other', agent: 'a-other', skill: 's-other', data: 'd-other', tool: 't-other'};
function rSub(big, text) {
  const s = String(text || '').toLowerCase();
  for (const p of R_SUB) { if (p[1] === big && p[3] && p[3].test(s)) return p[0]; }
  return R_SUB_OTHER[big];
}
function projText(p) { return [p.name, p.subtitle, (p.tags || []).join(' '), p.learn].join(' '); }
function repoText(r) { return [r.full, r.desc, (r.topics || []).join(' ')].join(' '); }

function repoCardHTML(r, en) {
  const tags = repoCats(r).map(t => `<span class="tag">${esc(tagName(t, en))}</span>`).join('');
  const one = en ? String(r.en || r.desc || '').replace(/\s+/g, ' ').trim() : (r.zh || r.desc || '暂无介绍');
  const line = en ? (one.length > 150 ? one.slice(0, 148) + '…' : one) : one;
  const shot = r.imgSm
    ? `<img class="${r.src === 'og' ? 'og' : ''}" src="${esc(r.imgSm)}" alt="${esc(r.full)}" loading="lazy"/>`
    : `<div class="card-noshot">${esc(r.full)}</div>`;
  const href = '#/r/' + encodeURIComponent(r.full.replace('/', '__'));
  return `<a class="card" href="${esc(href)}" style="color:inherit;text-decoration:none">`
    + `<div class="card-shot">${shot}`
    + `<div class="badge st">☆ ${fmtN(r.stars)}</div>`
    + `<div class="badge mn">↻ ${esc(r.pushed || (en ? 'Unknown' : '未知'))}</div>`
    + `</div><div class="card-bd"><div class="card-t"><h3>${esc(r.name)}</h3>`
    + `<span class="star">${esc(r.lang || '')}</span></div>`
    + `<p>${esc(line)}</p><div class="tags">${tags}</div></div></a>`;
}

function featuredList(data) {
  const byId = {};
  (data.projects || []).forEach(p => { byId[p.id] = p; });
  return (data.featuredIds || []).map(id => byId[id]).filter(Boolean);
}

/* 热门页随机排版：与 index.html 的 rand / shuffleBy 完全一致，首屏 SSR 与前端接管后同一顺序 */
function rand(a) {
  return () => {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}
function shuffleBy(arr, seed) {
  const r = rand(seed), a = arr.slice();
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(r() * (i + 1));
    const t = a[i]; a[i] = a[j]; a[j] = t;
  }
  return a;
}

function ssrHome(data, repos, seed, en) {
  const featured = featuredList(data);
  const hero = featured[0] || (data.projects || [])[0];
  const items = ((repos && repos.items) || []).slice();
  const allCount = (data.projects || []).length + items.length;
  const projArr = data.projects || [];
  const cats = [{ key: 'all', label: en ? 'All' : '全部', n: allCount }].concat(
    R_SUB.map(s => ({ key: s[0], label: en ? (SUB_EN[s[0]] || s[2]) : s[2],
      n: projArr.filter(p => rSub(p.cat, projText(p)) === s[0]).length
        + items.filter(r => rSub(repoCat(r), repoText(r)) === s[0]).length }))
      .filter(c => c.n > 0));
  const chips = cats.map(c =>
    `<button class="chip${c.key === 'all' ? ' on' : ''}">${esc(c.label)} <b>${c.n}</b></button>`).join('');
  const nodes = projArr.map(p => ({ t: 'p', v: p })).concat(items.map(r => ({ t: 'r', v: r })));
  const grid = shuffleBy(nodes, seed).slice(0, 60)
    .map(x => (x.t === 'r' ? repoCardHTML(x.v, en) : cardHTML(x.v, en))).join('');
  const shot = hero && hero.media && hero.media[0] ? hero.media[0] : null;
  /* 指定了 heroStill 就用静态图当首屏主视觉，否则仍按视频/首图 */
  const heroVid = hero && hero.heroStill ? null : (hero && hero.video);
  const heroImg = hero && (hero.heroStill || (shot && shot.file));

  return `<header class="hd"><div class="hd-in">
  <a class="logo" href="#/"><i>▶</i>Gitskills</a>
  <nav class="nav"><a href="#/latest">${en ? 'Latest' : '最新'}</a><a class="on" href="#/">${en ? 'Trending' : '热门'}</a><a href="#/skills">${en ? 'Skills' : '技能库'}</a><a href="#/topics">${en ? 'Topics' : '专题'}</a><a href="#/saved">Star</a><a href="javascript:void(0)">${en ? 'Feedback' : '反馈意见'}</a></nav>
  <div class="search"><span>⌕</span><input placeholder="${en ? 'Search projects, use cases' : '搜索项目、玩法'}"/></div>
  <div class="lang"><a class="lg${en ? '' : ' on'}" href="?lang=zh">简中</a><a class="lg${en ? ' on' : ''}" href="?lang=en">EN</a></div>
  <div class="auth"><a class="btn btn-p" href="/api/auth/login"><span class="gh">&lt;/&gt;</span><span class="gh-txt">${en ? 'Sign in with GitHub' : 'GitHub 登录'}</span></a></div>
</div></header>` + (hero && shot ? `<section class="hero${hero.heroBanner ? ' banner-mode' : ''}">
  <div class="hero-bg">${heroVid
    ? `<video src="${esc(heroVid.file)}" poster="${esc(heroVid.poster)}" muted loop playsinline autoplay preload="none"></video>`
    : `<img src="${esc(heroImg)}" alt=""/>`}</div>
  <div class="hero-main">${heroVid
    ? `<video src="${esc(heroVid.file)}" poster="${esc(heroVid.poster)}" muted loop playsinline autoplay></video>`
    : (hero.heroBanner
      ? `<a class="hero-link" href="#/p/${esc(hero.id)}"><img src="${esc(heroImg)}" alt="${esc(hero.name)}"/></a>`
      : `<img src="${esc(heroImg)}" alt="${esc(hero.name)}"/>`)}</div>
  <div class="hero-grad"></div>
  ${hero.heroBanner ? '' : `<div class="hero-body"><div class="wrap"><div class="hero-row"><div class="hero-txt">
    <h1>${esc(hero.name)}</h1>
    <div class="hero-meta"><span>${esc(catLabel(hero.cat, en))}</span><span class="dot">·</span><span>${(hero.media || []).length} ${en ? 'demos' : '项演示'}</span><span class="dot">·</span><span class="mono">★ ${fmtN(hero.stars)}</span></div>
    <p>${esc((en && hero.en && hero.en.subtitle) ? hero.en.subtitle : hero.subtitle)}</p>
    <div class="hero-acts"><a class="btn btn-p" href="#/p/${esc(hero.id)}">▷ ${en ? 'Watch demo' : '观看演示'}</a><a class="btn btn-g" href="${esc(hero.repo)}" target="_blank" rel="noopener">☆ Star</a></div>
  </div></div></div></div>`}
</section>` : '') + `<div class="wrap">
  <section class="sec">
    <div class="sec-hd"><h2>${en ? 'All projects' : '全部项目'} · ${allCount}</h2><a class="more" href="#/topics">☰ ${en ? 'Browse topics ›' : '浏览专题 ›'}</a></div>
    <div class="chips-wrap"><div class="chips">${chips}</div></div>
    <div class="filters"><button class="fchip on">${en ? 'Shuffle' : '随机换一批'}</button><button class="fchip">${en ? 'Most stars' : 'Star 最高'}</button>`
    + `<button class="fchip">${en ? 'Recently updated' : '最近更新'}</button><span class="sk-count">${allCount} ${en ? 'projects' : '个项目'}</span></div>
    <div class="grid">${grid}</div>
  </section>
</div>`;
}

function preloadLinks(data) {
  const featured = featuredList(data);
  const hero = featured[0] || (data.projects || [])[0];
  const first = (data.projects || [])[0];
  let out = '';
  if (hero && hero.media && hero.media[0]) {
    const href = hero.video ? hero.video.poster : hero.media[0].file;
    out += `<link rel="preload" as="image" href="${esc(href)}" fetchpriority="high">\n`;
  }
  if (first && first.media && first.media[0]) {
    const href = first.video ? first.video.posterSm : first.media[0].sm;
    out += `<link rel="preload" as="image" href="${esc(href)}" fetchpriority="auto">\n`;
  }
  return out;
}

async function renderHome(request, env) {
  const url = new URL(request.url);
  /* 前端外壳用 shell.html：assets 里同名 index.html 会被历史缓存咬住，换独立路径才能保证更新 */
  /* 前端外壳与数据都带实时版本号：assets 同路径会被缓存咬住，固定参数会让 SSR 一直读旧数据 */
  const v = String(Date.now());
  const asset = p => env.ASSETS.fetch(new Request(url.origin + p + '?v=' + v));

  const [htmlRes, dataRes, reposRes] = await Promise.all([asset('/shell.html'), asset('/data.json'), asset('/repos.json')]);
  if (!htmlRes.ok) return htmlRes;

  let html = await htmlRes.text();
  let data = null;
  try { data = await dataRes.json(); } catch { data = null; }
  if (!data || !data.projects) return new Response(html, htmlRes);
  let repos = null;
  try { repos = await reposRes.json(); } catch { repos = null; }

  /* 语言：?lang= 优先，其次 cookie gs_lang，默认中文 */
  const ql = url.searchParams.get('lang');
  const ck = (request.headers.get('Cookie') || '').match(/gs_lang=(zh|en)/);
  const lang = (ql === 'en' || ql === 'zh') ? ql : (ck ? ck[1] : 'zh');
  const en = lang === 'en';
  const seed = (Date.now() % 2147483647) + 1;
  const body = ssrHome(data, repos, seed, en);
  const boot = `<script>window.__LANG__=${JSON.stringify(lang)};` + `window.__BOOT__=${JSON.stringify({ data }).replace(/</g, '\\u003c')};`
    + `window.__SEED__=${seed};</script>`
    + `<script>try{if(location.hash&&location.hash!=='#/'&&location.hash!=='#'){`
    + `document.getElementById('root').style.visibility='hidden'}}catch(e){}</script>`;
  const pre = preloadLinks(data);

  html = html
    .replace('<div id="root"><div class="sk">正在装配画廊…</div></div>', '<div id="root">' + body + '</div>')
    .replace('<script src="app-runtime.js"></script>', boot + '<script src="app-runtime.js"></script>')
    .replace('<html lang="zh-CN">', '<html lang="' + (en ? 'en' : 'zh-CN') + '">')
    .replace(/<title>[^<]*<\/title>/, en
      ? '<title>Gitskills \u00b7 3,978 agent skills + GitHub projects with real demo footage</title>'
      : '<title>Gitskills \u00b7 3,978 个 agent 技能 + 带演示原片的 GitHub 项目</title>')
    .replace('</head>', pre + '</head>');

  const headers = new Headers();
  headers.set('Content-Type', 'text/html; charset=utf-8');
  /* 每次刷新换一批排版，因此首页不再给边缘缓存 */
  headers.set('Cache-Control', 'no-store');
  headers.set('Vary', 'Cookie');
  /* 记住这次的语言，后面刷新/换页沿用 */
  headers.append('Set-Cookie', 'gs_lang=' + lang + '; Path=/; Max-Age=31536000; SameSite=Lax');
  return new Response(html, { status: 200, headers });
}

/* ---------- 主入口 ---------- */
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const path = url.pathname;

    if (path === '/api/auth/login') return handleLogin(url, env);
    if (path === '/api/auth/callback') return handleCallback(request, url, env);
    if (path === '/api/auth/me') return handleMe(request, env);
    if (path === '/api/auth/logout') return handleLogout(url);
    if (path.startsWith('/api/')) return json({ error: 'not_found' }, 404);

    if (request.method === 'GET' && (path === '/' || path === '/index.html')) {
      try { return await renderHome(request, env); } catch { /* 回落静态 */ }
    }

    return env.ASSETS.fetch(request);
  },
};

/* 302 到 GitHub 授权页；state 里带回调目的地并签名 */
async function handleLogin(url, env) {
  if (!env.GITHUB_CLIENT_ID || !env.SESSION_SECRET) {
    return failPage('后端缺少 GITHUB_CLIENT_ID 或 SESSION_SECRET 环境变量。');
  }
  const nextRaw = url.searchParams.get('next') || '/';
  const next = nextRaw.startsWith('/') && !nextRaw.startsWith('//') ? nextRaw : '/';

  const state = await sign({ n: next, exp: Date.now() + 10 * 60 * 1000 }, env.SESSION_SECRET);
  const authUrl = new URL(GH_AUTHORIZE);
  authUrl.searchParams.set('client_id', env.GITHUB_CLIENT_ID);
  authUrl.searchParams.set('redirect_uri', url.origin + '/api/auth/callback');
  authUrl.searchParams.set('scope', 'read:user');
  authUrl.searchParams.set('state', state);

  return new Response(null, {
    status: 302,
    headers: { Location: authUrl.toString(), 'Cache-Control': 'no-store' },
  });
}

/* 用 code 换 token，取用户身份，写签名 cookie，再跳回原页面 */
async function handleCallback(request, url, env) {
  const code = url.searchParams.get('code');
  const state = url.searchParams.get('state');
  const st = await verify(state, env.SESSION_SECRET);

  if (!code) return failPage('GitHub 没有带回授权码，可能你点了「取消」。');
  if (!st) return failPage('授权链接已失效（超过 10 分钟）或缺少 state，请回站点重新点一次登录。');

  const redirectUri = url.origin + '/api/auth/callback';

  let tokenRes;
  try {
    tokenRes = await fetch(GH_TOKEN, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json', 'User-Agent': UA },
      body: JSON.stringify({
        client_id: env.GITHUB_CLIENT_ID,
        client_secret: env.GITHUB_CLIENT_SECRET,
        code,
        redirect_uri: redirectUri,
      }),
    });
  } catch {
    return failPage('连不上 GitHub 的 token 接口，稍后再试。');
  }

  const tokenBody = await tokenRes.json().catch(() => ({}));
  if (!tokenBody || !tokenBody.access_token) {
    const why = tokenBody.error_description || tokenBody.error || ('HTTP ' + tokenRes.status);
    return failPage('GitHub 拒绝了这次授权：' + why);
  }

  let profile;
  try {
    const r = await fetch(GH_USER, {
      headers: {
        Authorization: 'Bearer ' + tokenBody.access_token,
        Accept: 'application/vnd.github+json',
        'User-Agent': UA,
      },
    });
    if (!r.ok) return failPage('拿到授权了，但读不到 GitHub 账号资料（HTTP ' + r.status + '）。');
    profile = await r.json();
  } catch {
    return failPage('连不上 GitHub 的用户接口，稍后再试。');
  }

  const payload = {
    login: profile.login,
    name: profile.name || null,
    avatar_url: profile.avatar_url,
    id: profile.id,
    exp: Date.now() + COOKIE_MAX_AGE * 1000,
  };
  const cookie = await sign(payload, env.SESSION_SECRET);
  const dest = st.n && st.n.startsWith('/') ? st.n : '/';

  return new Response(null, {
    status: 302,
    headers: {
      Location: dest,
      'Set-Cookie': sessionCookie(cookie, COOKIE_MAX_AGE),
      'Cache-Control': 'no-store',
    },
  });
}

/* 当前登录身份 */
async function handleMe(request, env) {
  const p = await verify(readCookie(request, COOKIE_NAME), env.SESSION_SECRET);
  if (!p) return json({ error: 'unauthorized' }, 401);
  return json({ login: p.login, name: p.name, avatar_url: p.avatar_url, id: p.id });
}

/* 清 cookie 回首页 */
function handleLogout(url) {
  const nextRaw = url.searchParams.get('next') || '/';
  const next = nextRaw.startsWith('/') && !nextRaw.startsWith('//') ? nextRaw : '/';
  return new Response(null, {
    status: 302,
    headers: { Location: next, 'Set-Cookie': sessionCookie('', 0), 'Cache-Control': 'no-store' },
  });
}
