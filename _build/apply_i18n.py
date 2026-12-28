import json, re, sys, shutil

ROOT = r"D:\Doubao\Gitskills"
DATA = ROOT + r"\cloudflare\public\data.json"
EN_P = ROOT + r"\_build\en_projects.json"
EN_T = ROOT + r"\_build\en_tags.json"

d = json.load(open(DATA, encoding="utf-8"))
en_p = json.load(open(EN_P, encoding="utf-8"))
en_t = json.load(open(EN_T, encoding="utf-8"))

pat = re.compile(r"^(.+?) 的 README 原片，共 (\d+) 张，点开大图看细节。$")

missing, bad_tags, missing_tags = [], [], set()
for p in d["projects"]:
    e = en_p.get(p["id"])
    if not e:
        missing.append(p["id"]); continue
    tags = []
    for t in p["tags"]:
        if t not in en_t:
            missing_tags.add(t)
            tags.append(t)
        else:
            tags.append(en_t[t])
    if len(e["steps"]) != len(p["steps"]):
        bad_tags.append((p["name"], len(e["steps"]), len(p["steps"])))
    m = pat.match(p["mediaIntro"])
    n = m.group(2) if m else str(len(p["media"]))
    p["en"] = {
        "subtitle": e["subtitle"],
        "tags": tags,
        "learn": e["learn"],
        "watch": e["watch"],
        "steps": e["steps"],
        "mediaIntro": "Original frames from %s README — %s images, click any to open it full size." % (p["name"], n),
    }

print("缺译文:", missing)
print("steps 数不匹配:", bad_tags)
print("未覆盖的标签:", sorted(missing_tags))
print("已写入 en 的项目:", sum(1 for p in d["projects"] if "en" in p), "/", len(d["projects"]))

if not missing and not bad_tags and not missing_tags:
    shutil.copyfile(DATA, ROOT + r"\_build\data.before-i18n.json")
    json.dump(d, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("data.json 已更新, 大小:", len(open(DATA, "rb").read()))
else:
    print("有缺失，未写入")
