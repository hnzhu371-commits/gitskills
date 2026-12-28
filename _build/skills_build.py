# -*- coding: utf-8 -*-
"""把 sickn33/agentic-awesome-skills 的 data/skills_index.json 清洗成站点技能库数据。

输出 cloudflare/public/skills.json：
  { total, cats:[{k,n,d,c,hue}], risks:{}, items:[{i,p,c,r,l,t,s,d,q}] }
"""
import json
import os
import re

ROOT = r"D:\Doubao\Gitskills"
SRC = os.path.join(ROOT, "_build", "aas", "skills_index.json")
OUT = os.path.join(ROOT, "cloudflare", "public", "skills.json")

# 82 个分类：key -> (中文名, 一句中文说明)
CATS = {
    "3d-modeling": ("3D 建模", "让 agent 建模型、绑骨骼、出可渲染的 3D 场景。"),
    "accessibility": ("无障碍", "按 WCAG 审界面、修对比度与键盘可达性。"),
    "accounting": ("会计", "记账、对账、报表口径与财务合规检查。"),
    "agent-evaluation": ("智能体评测", "给 agent 建评测集、跑回归、出可信度报告。"),
    "agent-orchestration": ("智能体编排", "多 agent 分工、交接、路由与流水线编排。"),
    "agent-tooling": ("智能体工具链", "给 agent 配工具、权限、沙箱与调用协议。"),
    "ai-agents": ("AI 智能体", "从零搭一个能干活的 agent，含记忆与规划。"),
    "ai-ml": ("AI 与机器学习", "训练、微调、评测、部署模型的完整环节。"),
    "analytics": ("数据分析", "取数、建模、出图表与可复用的分析结论。"),
    "animation": ("动效动画", "页面与视频的动效节奏、缓动曲线与转场。"),
    "api-integration": ("API 集成", "对接第三方接口、处理鉴权、限流与重试。"),
    "application-security": ("应用安全", "查注入、越权、密钥泄漏等应用层漏洞。"),
    "architecture": ("架构设计", "系统分层、边界划分与技术选型论证。"),
    "audio": ("音频", "语音合成、降噪、字幕对齐与音频处理。"),
    "automation": ("自动化", "把重复流程串成一键跑完的自动化管线。"),
    "backend": ("后端", "服务端接口、任务队列、鉴权与数据一致性。"),
    "blockchain": ("区块链", "合约编写、审计与链上数据读取。"),
    "browser-automation": ("浏览器自动化", "让 agent 开浏览器点页面、抓状态、填表单。"),
    "business": ("商业", "商业模式、定价、增长与经营分析。"),
    "career-jobs": ("求职与职业", "简历、面试、职业路径与岗位匹配。"),
    "cloud": ("云服务", "云资源编排、成本优化与部署上线。"),
    "code-quality": ("代码质量", "重构、静态检查、命名与可维护性治理。"),
    "communication": ("沟通", "把技术内容讲给不同对象听的表达套路。"),
    "containers": ("容器", "镜像构建、compose/k8s 编排与体积瘦身。"),
    "conversion-optimization": ("转化优化", "落地页、漏斗与文案的转化率实验。"),
    "customer-support": ("客户支持", "工单分流、话术库与自助答疑知识库。"),
    "data-engineering": ("数据工程", "采集、清洗、调度与数据管道可靠性。"),
    "data-science": ("数据科学", "统计推断、特征工程与实验设计。"),
    "database": ("数据库", "建模、索引、查询优化与迁移方案。"),
    "debugging": ("调试排错", "从现象定位根因，给出可验证的修复路径。"),
    "design": ("设计", "界面系统、版式、配色与组件规范。"),
    "desktop": ("桌面端", "桌面应用打包、窗口管理与跨平台适配。"),
    "developer-tools": ("开发者工具", "CLI、IDE 插件与本地开发工作流提效。"),
    "development": ("开发流程", "需求到上线的工程流程与协作规范。"),
    "devops": ("DevOps", "CI/CD、环境管理与发布回滚。"),
    "document-processing": ("文档处理", "解析、抽取、批量改写各类文档。"),
    "documentation": ("文档撰写", "README、API 文档与知识库的结构化写作。"),
    "ecommerce": ("电商", "选品、详情页、投放与订单履约。"),
    "education": ("教育", "课程设计、讲解拆解与练习生成。"),
    "embedded-systems": ("嵌入式", "单片机、固件与硬件联调。"),
    "finance": ("金融", "行情分析、估值建模与风控口径。"),
    "frontend": ("前端", "组件、状态、性能与交互实现。"),
    "game-development": ("游戏开发", "玩法原型、引擎脚本与关卡设计。"),
    "geospatial": ("地理空间", "地图数据、坐标系与空间查询。"),
    "graphic-design": ("平面设计", "海报、封面与视觉物料的生产流程。"),
    "health": ("健康", "健康数据、运动与饮食方案的整理建议。"),
    "human-resources": ("人力资源", "招聘、绩效与组织流程的标准化。"),
    "identity-access": ("身份与权限", "登录、OAuth、RBAC 与最小权限设计。"),
    "images": ("图像", "生成、编辑、抠图与批量处理的图像任务。"),
    "knowledge-management": ("知识管理", "笔记、检索与个人知识库的组织方式。"),
    "legal": ("法律", "合同审阅、条款风险与合规文本。"),
    "lifestyle": ("生活方式", "日常规划、习惯与生活类助手任务。"),
    "llm-development": ("大模型开发", "提示词、上下文、微调与推理优化。"),
    "market-research": ("市场调研", "竞品拆解、规模测算与调研报告。"),
    "marketing": ("营销", "内容、渠道与活动策划的落地打法。"),
    "mcp": ("MCP", "写 MCP 服务器，把能力暴露给 agent 调用。"),
    "memory": ("记忆系统", "给 agent 建长期记忆、检索与遗忘策略。"),
    "mobile": ("移动端", "iOS/Android 界面、打包与上架。"),
    "operations": ("运营", "日常运营流程、指标看板与复盘。"),
    "presentation-processing": ("演示文稿处理", "生成、改写与拆解 PPT 页面。"),
    "privacy-compliance": ("隐私合规", "数据留存、告知同意与跨境合规检查。"),
    "product": ("产品", "需求判断、路线图与功能取舍。"),
    "productivity": ("效率工具", "把琐事流程化，省下重复操作的时间。"),
    "programming-languages": ("编程语言", "具体语言的惯用法、类型与工具链。"),
    "project-management": ("项目管理", "拆任务、排期、跟踪与风险同步。"),
    "reliability": ("可靠性", "监控、告警、容错与故障演练。"),
    "research": ("研究检索", "文献检索、证据分级与综述写作。"),
    "sales": ("销售", "线索判断、话术与成交推进。"),
    "science": ("科学", "实验设计、计算与结果解读。"),
    "security": ("安全", "漏洞挖掘、渗透测试与安全加固。"),
    "security-operations": ("安全运营", "告警研判、事件响应与溯源。"),
    "seo": ("SEO", "关键词、结构化数据与搜索排名优化。"),
    "skill-authoring": ("技能编写", "按规范写 SKILL.md，把经验固化成技能。"),
    "social-media": ("社交媒体", "选题、文案与多平台分发节奏。"),
    "spreadsheet-processing": ("表格处理", "生成、清洗与分析表格数据。"),
    "supply-chain": ("供应链", "采购、库存与履约链路优化。"),
    "test-automation": ("测试自动化", "端到端脚本、稳定性与失败重跑。"),
    "testing": ("测试", "用例设计、覆盖度与质量门禁。"),
    "version-control": ("版本控制", "Git 分支策略、冲突处理与提交规范。"),
    "video": ("视频", "脚本、剪辑、字幕与成片交付。"),
    "web-scraping": ("网页抓取", "结构化抓取、反爬应对与数据落库。"),
    "writing": ("写作", "长文、文案与改稿的结构化方法。"),
}

RISKS = {
    "safe": ("安全", "只读或可回滚的操作"),
    "critical": ("高权限", "会写文件/执行命令/动生产，需人工确认"),
    "offensive": ("攻防", "红队与攻击性用途，仅限授权环境"),
    "none": ("未标注", "作者未声明风险等级"),
    "unknown": ("未知", "风险信息缺失"),
}

ACR = {"ai", "ml", "api", "seo", "mcp", "llm", "ui", "ux", "3d", "2d", "ci", "cd",
       "pdf", "csv", "sql", "css", "html", "json", "yaml", "aws", "gcp", "ios",
       "sdk", "cli", "ide", "db", "seo", "nlp", "svg", "git", "pr", "qa", "qa.",
       "mcp.", "gpu", "cpu", "saas", "b2b", "b2c", "roi", "kpi", "etl", "rag"}


def pretty(slug):
    parts = [p for p in re.split(r"[-_]+", slug) if p and not p.isdigit()]
    out = []
    for p in parts:
        q = p.lower()
        if q in ACR:
            out.append(p.upper() if len(p) <= 4 else p.upper())
        elif len(p) <= 3 and p.isupper():
            out.append(p.upper())
        else:
            out.append(p[:1].upper() + p[1:])
    s = " ".join(out) if out else slug
    return s[:46]


def src_label(s):
    if s == "community":
        return "社区投稿"
    if s == "self":
        return "仓库自研"
    m = re.search(r"github\.com/([^/\s]+)/([^/\s#?]+)", s or "")
    if m:
        return f"{m.group(1)}/{m.group(2)}"
    return (s or "")[:36] or "未知"


def main():
    raw = json.load(open(SRC, encoding="utf-8"))
    cats = {}
    items = []
    seen = set()
    for x in raw:
        i = x.get("id") or ""
        if not i or i in seen:
            continue
        seen.add(i)
        c = x.get("category") or ""
        if c not in CATS:
            CATS[c] = (c.replace("-", " ").title(), "")
        cats[c] = cats.get(c, 0) + 1
        targets = [k for k, v in ((x.get("plugin") or {}).get("targets") or {}).items() if v == "supported"]
        items.append({
            "i": i,
            "p": pretty(x.get("name") or i),
            "f": x.get("path") or ("skills/" + i),
            "c": c,
            "r": x.get("risk") or "unknown",
            "l": "" if (x.get("license") or "NOASSERTION") in ("NOASSERTION", "") else (x.get("license") or "")[:28],
            "t": "".join({"claude": "C", "codex": "X"}.get(k, "") for k in targets),
            "s": src_label(x.get("source")),
            "d": x.get("date_added") or "",
            "q": (x.get("description") or "").strip(),
        })

    order = sorted(cats, key=lambda k: -cats[k])
    cat_list = []
    for idx, k in enumerate(order):
        n, d = CATS[k]
        cat_list.append({"k": k, "n": n, "d": d, "c": cats[k], "hue": round((idx * 137.508) % 360)})

    items.sort(key=lambda z: (z["c"], z["i"]))
    data = {
        "total": len(items),
        "source": "sickn33/agentic-awesome-skills",
        "cats": cat_list,
        "risks": {k: {"n": v[0], "d": v[1]} for k, v in RISKS.items()},
        "items": items,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print(f"items {len(items)} | cats {len(cat_list)} | {os.path.getsize(OUT)/1e6:.2f} MB")
    miss = [k for k in cats if k not in CATS]
    print("未映射分类:", miss)
    print("样例:", json.dumps(items[:2], ensure_ascii=False))
    print("最长描述:", max(len(z["q"]) for z in items))


if __name__ == "__main__":
    main()
