# Gitskills

**一个给「想动手试」的人看的 GitHub 项目画廊 + agent 技能索引。**

不做「awesome 清单」那种只给链接的目录，也不做替你打包好的技能商店：项目卡片直接放作者官方的演示原片和界面截图，进详情页就能看它到底长什么样、跑起来是什么效果；技能库把 3,978 个 `SKILL.md` 按分类、风险等级、Claude / Codex 适配度摊开，挑一个装进自己的 agent。

- 线上站：<https://gitskills.hnzhu371.workers.dev/>
- 英文版：同一个地址加 `?lang=en`，或点右上角 `EN`
- 技术形态：Cloudflare Worker（SSR 首页 + GitHub OAuth）＋ 静态资源（单页 React），无数据库

## 演示

四段动图走的正是主要路径：首屏 → 发现 → 详情 → 技能库。

<p align="center">
  <img src="docs/gifs/01-hero.gif" width="330" alt="首屏：Hero 轮播、三步上手与项目卡">
  <img src="docs/gifs/02-projects.gif" width="330" alt="发现页：318 张项目卡与分类筛选">
</p>
<p align="center">
  <img src="docs/gifs/03-detail.gif" width="330" alt="项目详情：三步上手、作者官方演示与相似项目">
  <img src="docs/gifs/04-skills.gif" width="330" alt="技能库：横板词条、分类与风险筛选">
</p>

完整演示视频（58 秒 1080p，含切到英文版）：[docs/tour.mp4](docs/tour.mp4)

### 截图

<p align="center">
  <img src="docs/screens/01-home.webp" width="700" alt="首屏：Hero 与全部项目">
</p>
<p align="center">
  <img src="docs/screens/02-projects.webp" width="336" alt="发现页：项目卡网格">
  <img src="docs/screens/03-detail.webp" width="336" alt="项目详情页">
</p>
<p align="center">
  <img src="docs/screens/04-skills.webp" width="336" alt="技能库全量词条">
  <img src="docs/screens/05-skills-filter.webp" width="336" alt="技能库按风险筛选">
</p>
<p align="center">
  <img src="docs/screens/06-latest.webp" width="336" alt="本期新增页">
  <img src="docs/screens/07-home-en.webp" width="336" alt="英文版首页">
</p>

## 它解决什么问题

看 GitHub 项目时最费劲的一段是「这玩意儿到底能干什么」——README 里一堆 badge 和安装步骤，真正的效果图/演示视频往往埋在很后面，或者是作者用 AI 生成的示意图。反过来，找 agent 技能时最费劲的是「我该装哪个」——几千个 `SKILL.md` 混在一起，不知道哪个安全、哪个能直接喂给自己的工具。

Gitskills 就做两件事：

1. **把项目摊开给你看**：44 个精选项目的卡片首图直接用 README 里的真实演示（能抓到视频就放视频，抓不到就放真实界面截图），并标注演示数量、Star、语言、分类；点进详情页可以看到全部演示素材和上手要点。
2. **把技能摊开给你挑**：3,978 个技能，每个都标了分类、风险等级（安全 / 高权限 / 攻防 / 未标注）、许可证、能不能直接给 Claude 或 Codex 用，中英双语说明。

## 功能

| 页面 | 路由 | 做什么 |
| --- | --- | --- |
| 热门 | `#/` | 服务端直出的首屏：Hero 轮播精选项目、全部项目网格、分类 chips、随机 / Star 最高 / 最近更新三种排序 |
| 最新 | `#/latest` | 上周（周一–周日）新发布的 skill 类仓库，按 Star 取前 40，每周一更新 |
| 技能库 | `#/skills` | 3,978 个技能的全量索引，可按分类、风险等级、Claude / Codex 适配、收录时间、名称排序与筛选 |
| 专题 | `#/topics` | 8 个按玩法串起来的合集（例如「一句话生成短视频」「本地跑模型」），每个专题给一条使用路径而不是一堆链接 |
| Star | `#/saved` | 你收藏的项目，存在这台浏览器里（localStorage），不需要登录 |
| 详情 | `#/p/<id>`、`#/r/<owner__repo>`、`#/s/<skill-id>` | 项目详情（演示素材 + 上手要点）、仓库详情（中文简介 + 官方封面）、技能详情 |

站内还有中英双语切换（`?lang=` 或 `gs_lang` cookie）、全局搜索、随机换一批（每次刷新换一种排版，但首屏与前端接管后顺序一致）。

## 数据规模

| 数据 | 数量 | 来源与说明 |
| --- | --- | --- |
| 精选项目 | 44 | 人工挑选的创意/实用项目，卡片素材取 README 原片 |
| 仓库池 | 274 | GitHub 上 `topic:skills` 一类、Star > 5,000 的仓库，按 Star 降序 |
| 合计项目 | 318 | 上面两者合并后的「全部项目」 |
| agent 技能 | 3,978 | 来自 [`sickn33/agentic-awesome-skills`](https://github.com/sickn33/agentic-awesome-skills) 的技能索引 |
| 技能分类 | 82 | SEO、安全、3D 建模、设计、视频、编程语言…… |
| 专题 | 8 | 按玩法组织 |
| 每周新作 | 40 | 上周新建的 skill 类仓库 |
| 媒体文件 | 1,432 个 / 33.8 MB | webp 预览与缩略图、mp4 演示片，全部按内容哈希命名 |

数据快照：`data.json` 的 `checkedAt` 为 `2026-12-28`，catalog 版本 `2.0.0`。

## 技术栈与架构

```
浏览器
  │  GET /
  ▼
Cloudflare Worker (worker.js)
  ├─ /             → 取 shell.html，把服务端渲染好的首屏卡片塞进 #root，再注入 window.__BOOT__
  ├─ /api/auth/*   → GitHub OAuth（HMAC 签名 cookie，无数据库）
  └─ 其它           → env.ASSETS（public/ 静态资源，直接由边缘返回）
        public/
          ├─ shell.html      单页外壳（React + htm 内联运行时、全部样式与词表）
          ├─ app-runtime.js  React / ReactDOM / htm 打包产物
          ├─ data.json       44 个精选项目 + 8 个专题 + 分类表
          ├─ repos.json      274 个仓库池
          ├─ skills.json     3,978 个技能 + 82 个分类 + 5 档风险
          ├─ latest.json     每周新作 40 条
          └─ media/          webp 预览（含 -sm 缩略图）、v/ 下的 mp4 演示片
```

没有框架、没有打包步骤跑在请求链路上：`shell.html` 里内联了 React + htm，`app-runtime.js` 是事先打好的 vendor 包，Worker 只做「拼首屏 + 转发静态资源 + 四个 OAuth 路由」。

## 几个实现上值得说的点

- **首屏是直出的，而且顺序和前端一致**：Worker 在服务端用与前端完全相同的 `shuffleBy` 实现、同一个 seed 打乱卡片，并把 seed 通过 `window.__SEED__` 交给前端。这样 SSR 出来的顺序和 React 接管后完全一致，不会「闪一下重排」。
- **静态资源换了个入口名**：外壳文件叫 `shell.html` 而不是 `index.html`，每次 SSR 用 `?v=<时间戳>` 取，避开边缘缓存把旧版本咬住的问题。
- **双语在三个层次上**：服务端按 `?lang=` / `gs_lang` cookie 决定 SSR 语言和 `<html lang>`；前端词表按 key 取中英两列；数据字段（项目副标题、专题标题、技能描述）在 JSON 里各带中英一份。
- **登录只解决「你是谁」**：OAuth 用 `read:user` 最小权限，拿到 profile 后用 HMAC-SHA256 签名一个 `HttpOnly; Secure; SameSite=Lax` 的 cookie（30 天），**不落库、不保存 access_token**。收藏本身走 localStorage，不联网。
- **媒体是「内容哈希 + 双尺寸」**：图片统一转 webp 并按内容哈希命名（改图就换名，天然免缓存问题），每张再生成一张 `-sm` 缩略图给卡片用；演示视频转成小体积 mp4，抽一帧做 poster。

## 本地跑起来

```bash
# 需要 Node 18+ 和 Cloudflare 账号（只在部署时）
cd cloudflare
npx wrangler dev            # 本地起在 http://localhost:8787
npx wrangler deploy         # 部署到 workers.dev
```

OAuth 需要三个变量：

```bash
npx wrangler secret put GITHUB_CLIENT_SECRET   # OAuth App 的 client secret
npx wrangler secret put SESSION_SECRET         # 随便一串长随机字符串，用来签 cookie
# GITHUB_CLIENT_ID 写在 wrangler.toml 的 [vars] 里（客户端 ID 本身是公开的）
```

在 GitHub 上新建一个 OAuth App，回调地址填 `https://<你的域名>/api/auth/callback`，scope 只需要 `read:user`。三个变量缺任意一个，`/api/auth/login` 会直接返回一张说明页，不会 500。

## 数据是这么来的

`_build/` 下是一条 Python 流水线，按顺序跑：

| 脚本 | 干什么 | 产物 |
| --- | --- | --- |
| `collect.py` | 搜索候选项目、解析 README 里的原片线索 | `candidates.json` |
| `fetch_images.py` | 下载 README 图、体检、转 webp + 缩略图 | `pool.json` + `media/*.webp` |
| `scan_videos.py` / `probe_videos.py` | 扫 README 里的视频线索、探测体积与类型 | `videos_scan.json` / `video_probe.json` |
| `convert_videos.py` | 下载演示片、压成小 mp4、抽帧做 poster | `video_index.json` + `media/v/*` |
| `curate.py` | 合成站点数据（对齐 GitSteam 的 catalog 结构） | `public/data.json` |
| `fetch_repos.py` | 抓 skills 类仓库（Star > 5,000） | `public/repos.json` |
| `fetch_og.py` / `fetch_cover_repo.py` / `fix_src.py` | 给仓库池补官方 OG 卡或 README 真图 | `media/og/`、`media/repo/` |
| `skills_build.py` / `skills_v2.py` | 清洗 AAS 技能索引、生成分类与风险字段 | `public/skills.json` + `media/cats/` |
| `translate_skills.py` | 并发把英文描述翻成中文一句话（分片、断点续跑） | `zh_part_*.json` → `zh.json` |
| `latest_build.py` | 抓上周新建的 skill 类仓库，取前 40 | `public/latest.json` |
| `i18n_apply.py`、`i18n_patch*.py` | 把外壳与 Worker 的中文字面量抽成词表、补双语 | 改 `shell.html` / `worker.js` |
| `hash_rename.py` | 媒体文件按内容哈希重命名并同步 JSON | `media/*` |

日常更新项目卡片大致是：`collect → fetch_images → scan_videos → convert_videos → curate → hash_rename`；技能库更新是 `skills_v2 → translate_skills`；每周新作单独跑 `latest_build.py`。

> 抓 GitHub 的脚本会读环境变量 `GITSKILLS_GH_TOKEN`（未登录时会被限流）。这些脚本只在你本机跑，站点运行时不依赖它们。

## 目录结构

```
gitskills/
├─ cloudflare/
│  ├─ worker.js          Worker 入口：SSR 首页、OAuth 四个路由、静态资源转发
│  ├─ wrangler.toml      绑定 ASSETS，run_worker_first = ["/", "/index.html", "/api/*"]
│  └─ public/            站点静态资源（见上面的架构图）
├─ _build/               数据采集 / 清洗 / 翻译 / 构建脚本（Python 3.10+，需要 requests 之外的常见库）
├─ docs/screens/         README 用的截图（待补）
├─ LICENSE
├─ README.md             中文
└─ README.en.md          English
```

`_build/` 里的 JSON 中间产物（候选池、分片翻译等，约 200 MB）不进仓库，只保留脚本。

## 想改成自己的

- **换数据源**：`data.json` / `repos.json` / `skills.json` / `latest.json` 是四份纯 JSON，字段在 `_build/curate.py` 和 `skills_build.py` 里有完整定义；直接替换其中一份，前端只要字段对上就能跑。
- **加分类**：`data.json` 的 `cats` 与 Worker 里的 `CAT_LABEL` / `R_SUB` 是同一套口径，改的时候两边一起改，否则 SSR 与前端会算出不同的分类数量。
- **加语言**：`shell.html` 里的 `LANG` 词表是 `key: [中文, 英文]`，扩成三列即可；Worker 侧的 `?lang=` 分支和 `SUB_EN` / `TAG_EN` 需要同步加一份。
- **换视觉**：样式全部在 `shell.html` 的 `<style>` 里，变量集中在 `:root`（暗色底 + 一个暖金色强调色），没有外部 CSS 依赖。

## 已知限制

- 卡片里的截图、演示片版权归各项目作者，本仓库只做索引与展示，使用时请回到原仓库核对许可。
- Star 数、仓库描述都是抓取时刻的快照，不是实时的。
- 分类靠关键词规则推断（`R_SUB` / `R_SCENE`），会有误判；worker 与前端各有一份同样的规则，改一处必须改两处。
- 登录只用于显示身份，不做云端收藏、不做多设备同步。

## 致谢

这个项目是「站在别人的肩膀上」做出来的，形态、数据、工具三块都要点名：

- **[GitSteam](https://gitsteam.51winwin.com/zh/)** — 本站最直接的参照。它的「用作者官方演示原片当项目卡片、按玩法分专题、多语言共用同一批项目」的思路，是 Gitskills 整套信息架构的起点；`data.json` 的 catalog 结构也是对齐它来设计的。
- **[agentic-awesome-skills](https://github.com/sickn33/agentic-awesome-skills)（AAS）** — 技能库的全部数据来自这个仓库的技能索引（3,978 个 `SKILL.md`、82 个分类）。没有它的机器可读目录，这一半功能不成立。
- 仓库池的封面取自各项目 README 与 GitHub 官方 OG 图；OG 卡来自 `opengraph.githubassets.com`。
- 前端内联的运行时是 [React](https://react.dev/) + [htm](https://github.com/developit/htm)（MIT）；站点与 OAuth 跑在 [Cloudflare Workers](https://workers.cloudflare.com/)；数据来自 [GitHub REST API](https://docs.github.com/rest)。
- 以及被收录的 300 多个项目的作者们——每个卡片背后都是别人真做出来的东西。

## 许可与免责

- 本仓库的代码（Worker、外壳、构建脚本）以 MIT 许可发布，见 [LICENSE](LICENSE)。
- 被索引的项目、截图、演示视频版权归各自作者，本项目不重新分发它们的代码，只展示官方素材并回链原仓库。
- 站点对 Star、更新时间等数据不作准确性承诺；技能的风险等级是按作者声明与关键词推断的参考值，不等于安全审计结论——装进 agent 之前请自己看一眼它要动什么。

---

<sub>Built with Cloudflare Workers · React · Python. 数据快照 2026-12-28。</sub>
