# -*- coding: utf-8 -*-
"""只刷新三份静态 JSON 里仓库的 star 数与最近更新时间，不动图片、描述、分类、专题归属。

刷新范围：
  - public/data.json    精选项目（projects[].stars / pushed）
  - public/repos.json   仓库池（items[].stars / pushed，按 star 降序重排）
  - public/latest.json  最新专栏（items[].stars / pushed；week/created 不动）

认证：环境变量 GITSKILLS_GH_TOKEN（未配置时走匿名限流 60/小时，仅够少量仓库）。
云端（GitHub Actions）直连 GitHub；本机测试如需代理，设 HTTPS_PROXY / HTTP_PROXY。
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(os.path.dirname(ROOT), "cloudflare", "public")
TOKEN = os.environ.get("GITSKILLS_GH_TOKEN", "")
PROXY = os.environ.get("HTTPS_PROXY", "")

opener = urllib.request.build_opener(
    urllib.request.ProxyHandler({"https": PROXY, "http": PROXY}) if PROXY else urllib.request.ProxyHandler({}))


def api(url):
    hdr = {"Accept": "application/vnd.github+json", "User-Agent": "gitskills-refresh-stars"}
    if TOKEN:
        hdr["Authorization"] = "Bearer %s" % TOKEN
    for attempt in range(4):
        try:
            with opener.open(urllib.request.Request(url, headers=hdr), timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503):
                time.sleep(1.5 * (attempt + 1))
                continue
            raise
        except Exception:
            time.sleep(1.2 * (attempt + 1))
    return None


def full_from_url(repo_url):
    """https://github.com/owner/repo/... -> owner/repo；已是 owner/repo 则原样返回。"""
    if not repo_url:
        return ""
    m = re.search(r"github\.com/([^/]+/[^/]+)", repo_url)
    return m.group(1).rstrip("/") if m else repo_url.strip("/")


def fetch_repo(full):
    """返回 (stars, pushed)；失败返回 (None, None)。"""
    data = api("https://api.github.com/repos/%s" % urllib.parse.quote(full))
    if not data:
        return None, None
    return data.get("stargazers_count") or 0, (data.get("pushed_at") or "")[:10]


def refresh_file(path, items_key, full_key, refs):
    if not os.path.exists(path):
        print("跳过（不存在）：%s" % path)
        return 0
    doc = json.load(open(path, encoding="utf-8"))
    items = doc.get(items_key) or []
    n = 0
    for it in items:
        full = it.get(full_key) or full_from_url(it.get("repo", ""))
        if not full:
            continue
        refs.setdefault(full, []).append(it)
        n += 1
    print("  %s：%d 条" % (os.path.basename(path), n))
    return len(items)


def main():
    refs = {}

    # 汇总三份 JSON 里出现过的仓库（去重，同一仓库只请求一次）
    data_path = os.path.join(PUB, "data.json")
    repos_path = os.path.join(PUB, "repos.json")
    latest_path = os.path.join(PUB, "latest.json")

    refresh_file(data_path, "projects", "full", refs)
    refresh_file(repos_path, "items", "full", refs)
    refresh_file(latest_path, "items", "full", refs)

    fulls = sorted(refs.keys())
    print("共 %d 个仓库待刷新" % len(fulls))

    results = {}
    with ThreadPoolExecutor(max_workers=6) as ex:
        for full, (stars, pushed) in zip(fulls, ex.map(fetch_repo, fulls)):
            results[full] = (stars, pushed)

    updated, failed = 0, []
    for full, records in refs.items():
        stars, pushed = results.get(full, (None, None))
        if stars is None:
            failed.append(full)
            continue
        for rec in records:
            rec["stars"] = stars
            if pushed:
                rec["pushed"] = pushed
        updated += 1

    today = time.strftime("%Y-%m-%d")

    # data.json：只更新快照日期，精选收录与专题归属不动
    data = json.load(open(data_path, encoding="utf-8"))
    data["checkedAt"] = today
    json.dump(data, open(data_path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

    # repos.json：按 star 降序重排
    repos = json.load(open(repos_path, encoding="utf-8"))
    repos["items"].sort(key=lambda x: -(x.get("stars") or 0))
    repos["checkedAt"] = today
    json.dump(repos, open(repos_path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

    # latest.json：week / created 不动，只更新 updatedAt 与 star/pushed
    latest = json.load(open(latest_path, encoding="utf-8"))
    latest["updatedAt"] = today
    json.dump(latest, open(latest_path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

    print("刷新成功 %d 个，失败 %d 个" % (updated, len(failed)))
    if failed:
        print("失败清单：")
        for f in failed:
            print("  - %s" % f)
    # 抽查 star 前三
    top = sorted(repos["items"], key=lambda x: -(x.get("stars") or 0))[:5]
    for r in top:
        print("   %-40s ★%-6d %s" % (r["full"], r["stars"], r.get("pushed", "")))

    # 收口：去重（池与精选）、重算总数、清掉瞎填的语言
    import finalize
    finalize.main()


if __name__ == "__main__":
    main()
