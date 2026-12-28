# -*- coding: utf-8 -*-
"""修 REPO_CAT / SCENE_RULES 的对象键被误替换问题，并把标签显示改成按语言映射。"""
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

# 1) 标签英文映射 + tagName
rep("const catLabel = k => t('cat.' + (k || 'agent'));",
"""const catLabel = k => t('cat.' + (k || 'agent'));
/* 仓库标签的英文名（内部仍用中文当 key，展示时按语言取） */
const TAG_EN = {'AI 视频': 'AI video', '动画': 'Animation', '设计': 'Design', '图像': 'Image', '游戏': 'Game',
  '数据': 'Data', '提示词': 'Prompts', 'MCP': 'MCP', '自动化': 'Automation', 'Claude': 'Claude', 'Codex': 'Codex',
  'LLM': 'LLM', 'AI Agent': 'AI Agent', 'Agent 技能': 'Agent Skill', '其他': 'Other'};
const tagName = x => (en() && TAG_EN[x]) ? TAG_EN[x] : x;""", 1)

# 2) 规则表恢复中文 key
rep("""const SCENE_RULES = [
  [/video|剪辑|影片/, t('tag.aiVideo')], [/animat|motion|动画/, t('tag.anim')],
  [/design|figma|ui kit|theme/, t('tag.design')], [/image|图像|画像/, t('tag.image')],
  [/game|godot|unity|pixel/, t('tag.game')], [/dataset|data analysis|sql|visuali[sz]/, t('tag.data')],
  [/prompt/, t('tag.prompt')], [/mcp|model context/, 'MCP'], [/automat|workflow|pipeline/, t('tag.autom')],
];
const IDENT_RULES = [
  [/claude/, 'Claude'], [/codex/, 'Codex'], [/llm|rag|embedding/, 'LLM'],
  [/agent/, t('tag.aiAgent')], [/skill/, t('tag.agentSkill')],
];""",
"""const SCENE_RULES = [
  [/video|剪辑|影片/, 'AI 视频'], [/animat|motion|动画/, '动画'],
  [/design|figma|ui kit|theme/, '设计'], [/image|图像|画像/, '图像'],
  [/game|godot|unity|pixel/, '游戏'], [/dataset|data analysis|sql|visuali[sz]/, '数据'],
  [/prompt/, '提示词'], [/mcp|model context/, 'MCP'], [/automat|workflow|pipeline/, '自动化'],
];
const IDENT_RULES = [
  [/claude/, 'Claude'], [/codex/, 'Codex'], [/llm|rag|embedding/, 'LLM'],
  [/agent/, 'AI Agent'], [/skill/, 'Agent 技能'],
];""", 1)
rep("if (!out.length) add(t('tag.other'));", "if (!out.length) add('其他');", 1)
rep("""const REPO_CAT = {t('tag.aiVideo'): 'video', t('tag.anim'): 'video', t('tag.data'): 'data', t('tag.autom'): 'tool', 'MCP': 'tool',
  t('tag.design'): 'skill', t('tag.image'): 'skill', t('tag.prompt'): 'skill', 'Claude': 'agent', 'Codex': 'agent',
  'LLM': 'agent', t('tag.aiAgent'): 'agent', t('tag.agentSkill'): 'agent', t('tag.other'): 'agent'};""",
"""const REPO_CAT = {'AI 视频': 'video', '动画': 'video', '数据': 'data', '自动化': 'tool', 'MCP': 'tool',
  '设计': 'skill', '图像': 'skill', '提示词': 'skill', 'Claude': 'agent', 'Codex': 'agent',
  'LLM': 'agent', 'AI Agent': 'agent', 'Agent 技能': 'agent', '其他': 'agent'};""", 1)

open(SHELL, "w", encoding="utf-8").write(s)
print("== 未命中 %d ==" % len(MISS))
for m in MISS: print(m)
