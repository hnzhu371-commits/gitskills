# -*- coding: utf-8 -*-
"""把候选池合成为站点数据 data.json（项目视图，对齐 GitSteam catalog 结构）"""
import os, json, hashlib, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
POOL = json.load(open(os.path.join(ROOT, 'pool.json'), encoding='utf-8'))
BY = {r['full']: r for r in POOL}
OUT_DIR = os.path.join(ROOT, '..', 'cloudflare', 'public')
os.makedirs(os.path.join(OUT_DIR, 'media'), exist_ok=True)

# full, 分类, 副标题, 标签, 三步上手, 核心看点, 能学到, 图组说明
P = [
 # ── 视频创作 ──────────────────────────────────────────────
 ("HBAI-Ltd/Toonflow-app", "video", "短剧、漫剧从剧本到出片一条流水线",
  ["短剧","分镜"],
  ["装好后新建一部短剧，先写 3 段的剧本", "用智能分镜把剧本拆成镜头表", "生成角色与场景资产，再逐镜出图出片"],
  "角色形象在多个镜头里是否稳定", "一套可复用的 AI 短剧生产流程"),
 ("harry0703/MoneyPrinterTurbo", "video", "给一个主题，自动产出一条高清短视频",
  ["短视频","一键生成"],
  ["填入主题关键词，选好画面来源与配音", "点生成，等它把文案、素材、字幕拼起来", "出片后只在剪辑软件里补开头结尾"],
  "文案和画面是否对得上", "批量做口播短片的流水线思路"),
 ("ATH-MaaS/Pixelle-Video", "video", "输入一句话，全自动跑完整条短视频",
  ["短视频","自动化"],
  ["本地起 WebUI，先跑通一条最短的示例", "调好模型与素材源，换成自己的主题", "把生成结果接到定时任务里日更"],
  "全自动链路里哪一步最容易崩", "把生成流程工程化的做法"),
 ("zhouxiaoka/autoclip", "video", "长视频自动切成能爆的片段",
  ["切片","长转短"],
  ["导入一段长视频或直播回放", "让它按语义挑出高光片段", "导出竖屏切片，加字幕直接发"],
  "切片边界切在哪一句上", "长转短的选题与节奏判断"),
 ("Vincentwei1021/video-shotcraft", "video", "把文案变成电影感的分镜 Skill",
  ["分镜","视频 Skill"],
  ["在 Claude Code 里装上这个 Skill", "丢进去一段口播文案", "按它输出的镜头表逐镜生成画面"],
  "景别、机位、运镜的写法", "文案到分镜的转译方法"),
 ("OpenMontageInc/OpenMontage", "video", "用 Agent 完成找素材、剪、配、出片",
  ["剪辑","Agent"],
  ["装好依赖后导入一段原始素材", "用自然语言描述要剪成什么样", "看它自己切镜头、加字幕、配音"],
  "Agent 理解剪辑意图的颗粒度", "AI 做粗剪的正确预期"),
 ("heygen-com/hyperframes", "video", "开源的 AI 视频编辑器，能改能生成",
  ["视频编辑","开源"],
  ["本地跑起来，导入一段素材试剪", "用 AI 生成补拍镜头或改写台词", "导出成片，接管后续精修"],
  "素材改写后口型与画面的衔接", "AI 原生编辑器的交互设计"),
 ("lemomo-ai/lemo-opuscar", "video", "99 种电影风格，全部用代码写出来",
  ["电影风格","提示词库"],
  ["装上 Skill，挑一个风格读它的说明", "拿自己的素材按风格参数重绘", "对比同一素材在不同风格下的差别"],
  "每种风格的色温、颗粒、光比", "风格参数的拆解与复用"),
 # ── Agent 与编码 ─────────────────────────────────────────
 ("langgenius/dify", "agent", "把 AI 工作流画成流程图就能上线",
  ["Agent 平台","可视化编排"],
  ["docker 起一个本地版，注册进控制台", "拖节点搭一条知识库问答", "用现成 API 接到网站或微信"],
  "工作流画布的连线逻辑与知识库命中", "RAG 与 Agent 编排的基本骨架"),
 ("lobehub/lobehub", "agent", "把一堆 AI 助手组建成你的团队",
  ["AI 助手","自部署"],
  ["按文档起服务，登录进工作台", "挑几个助手，给它们分好角色", "把团队挂到常用渠道上日常用"],
  "多助手的编排与工具调用", "一个成熟 AI 工作台的信息架构"),
 ("iOfficeAI/AionUi", "agent", "24 小时不间断的 AI 同事",
  ["桌面助手","多 Agent"],
  ["装好客户端，接上你的模型与工具", "建一个常驻任务让它后台跑", "看它自己排期、汇报、交付"],
  "任务在中途失败时它怎么补救", "长时任务的调度设计"),
 ("ccch1mneyyy/dsh-Go", "agent", "给各家 Agent 换上 DeepSeek 内核",
  ["Agent","国产模型"],
  ["装上后选一个客户端接入", "填自己的 API Key 与模型", "在同一界面里对比不同模型表现"],
  "同一任务下各家模型的差异", "模型接入层的抽象做法"),
 ("1jehuang/jcode", "agent", "用 Rust 写的高性能编码 Agent",
  ["编码 Agent","Rust"],
  ["编译装好后在项目里启动", "让它先做一次代码库导读", "再让它改一个小需求看流程"],
  "它读文件的策略与工具调用", "高性能 Agent 的工程结构"),
 ("QwenLM/qwen-code", "agent", "终端里的开源编码 Agent",
  ["编码 Agent","Qwen"],
  ["npm 装好后在仓库里启动", "用自然语言描述要改的功能", "逐条确认它的改动再提交"],
  "它如何定位到正确文件", "终端 Agent 的交互节奏"),
 ("codewhale-hq/Codewhale", "agent", "终端、网页、桌面都能用的开源 Agent",
  ["Agent","跨端"],
  ["按文档装好并登录", "从终端里跑一个实际任务", "再在网页端接上同一个会话"],
  "跨端之间上下文怎么保持", "一个 Agent 产品的完整体验"),
 ("walidboulanouar/freefall", "agent", "动嘴就能操作命令行",
  ["语音","CLI"],
  ["装好后授予麦克风权限", "说一句要它做的事，比如查日志", "看它把话翻成命令并执行"],
  "语音意图到命令的容错", "语音交互的确认机制"),
 ("agentscope-ai/QwenPaw", "agent", "装在自己电脑上的个人 AI 助理",
  ["个人助理","开源"],
  ["本地部署，配好模型和工具", "接上文件、日程、消息这些权限", "让它每天替你处理固定几件事"],
  "它怎么规划多步任务", "个人助理的权限边界设计"),
 ("browser-use/browser-use", "agent", "让 AI 真的会用浏览器",
  ["浏览器自动化","Agent"],
  ["装好后写十行代码跑一个任务", "给它登录态，让它操作真实页面", "把常用流程封成可复用任务"],
  "它在页面上找元素的方式", "网页自动化的稳定性技巧"),
 ("citrolabs/ego-lite", "agent", "专门给 Agent 用的极速浏览器",
  ["浏览器","自动化"],
  ["起服务，接上你的 Agent", "跑一个需要多步点击的流程", "看它如何处理弹窗与验证"],
  "页面对 Agent 暴露哪些接口", "为 Agent 优化的浏览器设计"),
 ("trycua/cua", "agent", "给 Agent 一台能自己操控的电脑",
  ["Computer Use","沙箱"],
  ["装好后起一个虚拟机沙箱", "让 Agent 在里面装软件、点界面", "回放它的操作录像排查问题"],
  "跨系统操作的一致性", "Computer Use 的沙箱隔离"),
 ("jackwener/OpenCLI", "agent", "把任何网站变成一条命令",
  ["CLI","自动化"],
  ["给它一个站点，自动生成命令集", "复用登录态跑一次查询", "把命令串成脚本做日常任务"],
  "它怎么把页面抽象成命令", "网站自动化的另一条路"),
 ("TencentCloud/TencentDB-Agent-Memory", "agent", "给团队 Agent 一个共享的记忆库",
  ["记忆","团队协作"],
  ["部署后接上你的 Agent", "让它在对话里写入关键结论", "换一个会话验证记忆是否还在"],
  "什么该记、什么该忘", "长期记忆的存储与检索"),
 ("DeusData/codebase-memory-mcp", "agent", "让 AI 记住你整个代码库",
  ["MCP","代码理解"],
  ["接上 MCP 服务并索引仓库", "问一个跨文件的架构问题", "让它定位一处改动的影响面"],
  "索引后回答的准确度提升", "代码库记忆的构建方式"),
 ("titanwings/distilly", "agent", "把高手的思路蒸馏成可复用 Skill",
  ["Skill 蒸馏","方法论"],
  ["喂进一批高手的输出样本", "让它提炼判断标准与步骤", "把产物装回 Agent 直接复用"],
  "提炼出的规则是否真的可执行", "经验到 Skill 的转化路径"),
 ("shanraisshan/claude-code-best-practice", "agent", "从 vibe coding 走到工程化",
  ["最佳实践","Claude Code"],
  ["先读它的分层实践清单", "挑一条落到自己的仓库里", "把上下文与规则文件整理好"],
  "哪些做法能立刻见效", "AI 编码的工程化纪律"),
 ("walkinglabs/learn-harness-engineering", "agent", "从 0 到 1 学 harness 工程",
  ["教程","Agent 工程"],
  ["按章节从最小 harness 抄起", "跑通后再加工具与记忆", "最后接上自己的业务任务"],
  "每一步为什么要这么设计", "Agent 外壳的整体结构"),
 ("simstudioai/sim", "agent", "把公司流程翻译成后台 Agent",
  ["工作流","集成"],
  ["连上第一个 SaaS 账号", "拖节点搭一条审批或通知流", "挂上触发器让它自己跑"],
  "280+ 集成里哪些真常用", "流程到 Agent 的映射"),
 # ── Skill 与设计 ─────────────────────────────────────────
 ("cathrynlavery/diagram-design", "skill", "给编码 Agent 装一个编辑级图表审美",
  ["设计 Skill","图表"],
  ["在客户端里装上这个 Skill", "让它画一张你的系统架构图", "对照它的间距与配色规则微调"],
  "同一个结构画出来的信息密度差别", "排版与配色的可迁移规则"),
 ("tt-a1i/archify", "skill", "想法、计划、代码库变成可交互架构图",
  ["架构图","可视化"],
  ["喂进一份需求文档或仓库地址", "看它生成的交互式结构图", "点开节点逐层追到具体模块"],
  "层级划分是否合理", "把抽象结构画清楚的方法"),
 ("alchaincyf/huashu-design", "skill", "一句话拿回能交付的设计稿",
  ["设计","Agent"],
  ["装好 Skill，说清楚要什么页面", "拿回原型后只改文案与配色", "导出关键帧做成物料"],
  "它给出的版式是否真的能用", "自然语言到设计稿的转译"),
 ("freestylefly/awesome-gpt-image-2", "skill", "530+ 个图像提示词案例库",
  ["提示词","图像生成"],
  ["按场景找一条最接近的案例", "复制提示词替换主体与风格", "对比改一个词带来的变化"],
  "提示词里哪些词在起作用", "案例库式的提示词积累法"),
 ("goabstract/Awesome-Design-Tools", "skill", "设计工具和插件的一站式清单",
  ["设计工具","清单"],
  ["按你要做的事先定位分类", "挑 2–3 个免费可商用工具", "做成自己的常用工具清单"],
  "同类工具的真实差别", "如何快速选工具而不是全试"),
 # ── 数据可视化 ───────────────────────────────────────────
 ("apache/superset", "data", "会写 SQL 就能出可交互看板",
  ["数据看板","BI"],
  ["docker 起服务，连一个数据库", "用 SQL Lab 先跑通一条查询", "存成图表拼成看板并分享"],
  "看板的筛选项怎么设计", "从查询到看板的完整链路"),
 ("marimo-team/marimo", "data", "会自己重算的 Python 笔记本",
  ["Notebook","Python"],
  ["装好后新建一个 notebook", "写一段读数据的代码看自动重算", "把变量做成控件再分享链接"],
  "依赖关系自动重算的边界", "可复现的数据分析习惯"),
 ("streamlit/streamlit", "data", "几十行 Python 变成数据应用",
  ["数据应用","Python"],
  ["装好后写一个滑块加一张图", "换成自己的数据源", "部署到云端分享链接"],
  "状态刷新与缓存怎么写", "脚本到应用的转化思维"),
 ("plotly/dash", "data", "不写 JS 的 Python 数据应用",
  ["数据应用","Dash"],
  ["跑通官方最小示例", "把回调接到自己的图表上", "加多页与筛选做成交互面板"],
  "回调函数的触发关系", "交互式看板的架构"),
 ("gradio-app/gradio", "data", "几行代码把模型变成网页",
  ["Demo","机器学习"],
  ["装好后包一个函数成界面", "换成自己的模型或 API", "开分享链接发给别人试"],
  "输入输出组件的组合方式", "最快做出可试用 Demo"),
 ("ZhuLinsen/daily_stock_analysis", "data", "多市场行情加新闻，自动出分析",
  ["行情分析","自动化"],
  ["配好数据源与模型 Key", "跑一次看它生成的决策看板", "挂定时任务每天推送"],
  "数据源可靠性与口径", "LLM 做分析的落地方式"),
 # ── 自动化与工具 ─────────────────────────────────────────
 ("activepieces/activepieces", "tool", "400 个 MCP 拼出的自动化积木",
  ["自动化","MCP"],
  ["起服务，连上第一个邮箱或表格", "拖一条「收到邮件→写表→发通知」", "加上 AI 节点做内容判断"],
  "触发器与动作的配对", "低代码自动化的边界在哪"),
 ("Budibase/budibase", "tool", "内部工具和 Agent 一起搭",
  ["低代码","内部工具"],
  ["连一个数据库自动生成页面", "改字段与权限做成内部系统", "挂上 Agent 做自动填单"],
  "权限与数据模型的设计", "低代码平台的取舍"),
 ("4ian/GDevelop", "tool", "不写代码也能做 2D/3D 游戏",
  ["游戏引擎","可视化"],
  ["装好后用官方示例跑起来", "改事件表做一个自己的小玩法", "导出一版发到网页上试玩"],
  "事件表如何替代代码", "从玩法原型到可玩版本"),
 ("usebruno/bruno", "tool", "轻量、离线可用的 API 调试台",
  ["API 调试","离线"],
  ["装好建一个集合", "把接口和变量存成文件进版本库", "用脚本做断言与串联"],
  "集合文件如何跟仓库一起管理", "接口调试的规范化"),
 ("httpie/cli", "tool", "比 curl 好读的命令行 HTTP 工具",
  ["HTTP","命令行"],
  ["装好用一条命令请求接口", "换上自己的鉴权头与 JSON 体", "把常用请求写成脚本"],
  "输出格式与语法糖", "命令行调接口的舒适写法"),
 ("siyuan-note/siyuan", "tool", "隐私优先、可自托管的知识库",
  ["笔记","自托管"],
  ["装好后建库并导入旧笔记", "用双链把概念连起来", "开同步或自托管在服务器"],
  "块级引用与双链怎么写", "知识库的长期维护方式"),
 ("mudler/LocalAI", "tool", "在自己硬件上跑任何模型",
  ["本地模型","OpenAI 兼容"],
  ["docker 起服务，拉一个小模型", "用 OpenAI 兼容端点调它", "换成更大的模型看显存占用"],
  "同规模模型的质量与速度取舍", "本地推理的部署形态"),
]

TOPICS = [
 ("ai-short-video", "一句话生成短视频", "从主题直接出片的全自动链路：文案、素材、配音、字幕一次跑完。",
  ["harry0703/MoneyPrinterTurbo", "ATH-MaaS/Pixelle-Video", "OpenMontageInc/OpenMontage",
   "heygen-com/hyperframes", "zhouxiaoka/autoclip"]),
 ("drama-pipeline", "短剧与漫剧流水线", "剧本、分镜、角色、逐镜出片——把一部短剧拆成能排产的工位。",
  ["Vincentwei1021/video-shotcraft", "HBAI-Ltd/Toonflow-app", "lemomo-ai/lemo-opuscar"]),
 ("agent-stack", "给编码 Agent 装技能", "Superpowers 式的 Skill 生态：蒸馏经验、沉淀规则、让 Agent 越用越懂你。",
  ["titanwings/distilly", "shanraisshan/claude-code-best-practice",
   "walkinglabs/learn-harness-engineering", "cathrynlavery/diagram-design"]),
 ("design-engine", "设计感制造机", "让 Agent 会排版、会配色、会画架构图的几把好刀。",
  ["cathrynlavery/diagram-design", "tt-a1i/archify", "alchaincyf/huashu-design",
   "freestylefly/awesome-gpt-image-2", "goabstract/Awesome-Design-Tools"]),
 ("dashboard", "数据看板不求人", "会写 SQL 或 Python 就能做出能点的看板。",
  ["apache/superset", "streamlit/streamlit", "plotly/dash", "marimo-team/marimo",
   "gradio-app/gradio", "ZhuLinsen/daily_stock_analysis"]),
 ("local-first", "本地优先", "模型、笔记、API 调试——能装在自己机器上就别租。",
  ["mudler/LocalAI", "siyuan-note/siyuan", "usebruno/bruno", "httpie/cli"]),
 ("agent-computer", "给 Agent 一台电脑", "浏览器、虚拟机、命令行——让 Agent 真的能动手。",
  ["browser-use/browser-use", "citrolabs/ego-lite", "trycua/cua", "jackwener/OpenCLI"]),
 ("make-a-game", "从零做一个游戏", "可视化事件表、低代码后台，先做出能玩的那一版。",
  ["4ian/GDevelop", "Budibase/budibase", "activepieces/activepieces"]),
]

CATS = [("all", "全部"), ("video", "视频创作"), ("agent", "Agent 与编码"),
        ("skill", "Skill 与设计"), ("data", "数据可视化"), ("tool", "自动化与工具")]

FEATURED = ["langgenius/dify", "OpenMontageInc/OpenMontage", "heygen-com/hyperframes",
            "lemomo-ai/lemo-opuscar", "4ian/GDevelop", "apache/superset"]

MEDIA_TITLE = ["官方主视觉", "实机界面", "使用效果", "细节 / 对比"]

# 封面文件名映射（人工逐图挑选后固化，见 cover-map.json）
COVER_FILE = json.load(open(os.path.join(ROOT, 'cover-map.json'), encoding='utf-8'))



def build():
    projects, missing = [], []
    for full, cat, sub, tags, steps, watch, learn in P:
        r = BY.get(full)
        if not r:
            missing.append(full)
            continue
        media = list(r['media'])
        # 封面：优先用人工指定的那张；否则退回体积最大的一张
        pick = None
        want = COVER_FILE.get(full)
        if want:
            pick = next((m for m in media if os.path.basename(m['file']) == want), None)
        if pick is None:
            pick = max(media, key=lambda m: os.path.getsize(os.path.join(ROOT, 'assets', m['file'])))
        media = [pick] + [m for m in media if m is not pick]
        pid = hashlib.sha1(full.encode()).hexdigest()[:10]
        projects.append({
            "id": pid, "name": r['name'], "full": full,
            "subtitle": sub, "tags": tags, "steps": steps, "watch": watch, "learn": learn,
            "cat": cat, "repo": "https://github.com/" + full,
            "stars": r['stars'], "lang": r['lang'] or "—",
            "license": (r['license'] or "未标注").replace('_', ' '),
            "pushed": (r['pushed'] or "")[:10],
            "mediaIntro": "%s 的 README 原片，共 %d 张，点开大图看细节。" % (r['name'], len(media)),
            "media": [{"id": "%s-%d" % (pid, i), "file": "media/" + m['file'],
                       "sm": "media/" + m['sm'], "w": m['w'], "h": m['h'],
                       "title": MEDIA_TITLE[i] if i < len(MEDIA_TITLE) else "补充图 %d" % (i + 1),
                       "note": "%d×%d · README 原片 · 已转存" % (m['w'], m['h']),
                       "sourceUrl": m['url']} for i, m in enumerate(media)],
        })
    # 复制图片到部署目录
    import shutil
    copied = 0
    for p in projects:
        for m in p['media']:
            for src in (m['file'], m['sm']):
                dst = os.path.join(OUT_DIR, src)
                if not os.path.exists(dst):
                    shutil.copyfile(os.path.join(ROOT, 'assets', os.path.basename(src)), dst)
                    copied += 1

    ids = {p['full']: p['id'] for p in projects}
    topics = [{"slug": s, "title": t, "desc": d,
               "ids": [ids[f] for f in fl if f in ids]} for s, t, d, fl in TOPICS]
    # 置顶：pin.json 里那一条（本站自己）永远排在项目和推荐位的第一位
    feats = [ids[f] for f in FEATURED if f in ids]
    pin_path = os.path.join(ROOT, 'pin.json')
    if os.path.exists(pin_path):
        pin = json.load(open(pin_path, encoding='utf-8'))
        projects = [p for p in projects if p.get('full') != pin['full']]
        projects.insert(0, pin)
        feats = [pin['id']] + [x for x in feats if x != pin['id']]
        ids = {p['full']: p['id'] for p in projects}
        topics = [{"slug": s, "title": t, "desc": d,
                   "ids": [ids[f] for f in fl if f in ids]} for s, t, d, fl in TOPICS]
    data = {
        "projects": projects,
        "topics": topics,
        "cats": [{"key": k, "label": v} for k, v in CATS],
        "featuredIds": feats,
        "checkedAt": datetime.date.today().isoformat(),
        "catalogVersion": "2.0.0",
    }
    with open(os.path.join(OUT_DIR, 'data.json'), 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
    print("项目 %d，缺失 %s，图片复制 %d 张，data.json %.0f KB" % (
        len(projects), missing, copied,
        os.path.getsize(os.path.join(OUT_DIR, 'data.json')) / 1024))
    print("图片总数:", len(os.listdir(os.path.join(OUT_DIR, 'media'))))


if __name__ == '__main__':
    build()
