"""抓 GitHub 上 skills 类仓库（star>1000）-> public/repos.json（发现页第二数据源）"""
import os, sys, json, time, urllib.request, urllib.parse

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(os.path.dirname(ROOT), 'cloudflare', 'public')
TOKEN = os.environ.get('GITSKILLS_GH_TOKEN', '')
PROXY = os.environ.get('HTTPS_PROXY', '')

opener = urllib.request.build_opener(
    urllib.request.ProxyHandler({'https': PROXY, 'http': PROXY}) if PROXY else urllib.request.ProxyHandler({}))

QUERIES = [
    'topic:skills stars:>1000',
    'topic:skill stars:>1000',
    'topic:claude-skills stars:>1000',
    'topic:agent-skills stars:>1000',
    'skills in:name stars:>1000',
]


def api(url):
    req = urllib.request.Request(url, headers={
        'Accept': 'application/vnd.github+json',
        'Authorization': 'Bearer %s' % TOKEN,
        'User-Agent': 'gitskills-repos'})
    with opener.open(req, timeout=120) as r:
        return json.load(r)


def main():
    seen = {}
    for q in QUERIES:
        page = 1
        while page <= 6:
            u = 'https://api.github.com/search/repositories?per_page=100&page=%d&q=%s' % (
                page, urllib.parse.quote(q))
            try:
                r = api(u)
            except Exception as e:
                print('ERR %s p%d %s' % (q, page, e))
                break
            items = r.get('items') or []
            if not items:
                break
            for it in items:
                fn = it['full_name']
                if fn in seen:
                    continue
                seen[fn] = {
                    'full': fn,
                    'name': it['name'],
                    'stars': it['stargazers_count'],
                    'desc': (it.get('description') or '').strip(),
                    'lang': it.get('language') or '',
                    'license': ((it.get('license') or {}).get('spdx_id') or ''),
                    'topics': (it.get('topics') or [])[:8],
                    'pushed': (it.get('pushed_at') or '')[:10],
                    'url': it['html_url'],
                    'archived': bool(it.get('archived')),
                    'fork': bool(it.get('fork')),
                }
            print('%-32s p%-2d +%3d  累计 %d' % (q, page, len(items), len(seen)))
            if len(items) < 100:
                break
            page += 1
            time.sleep(0.6)

    rows = sorted(seen.values(), key=lambda x: -x['stars'])
    out = {
        'total': len(rows),
        'note': 'GitHub 上以 skills 为主题（topic:skills / skill / claude-skills / agent-skills，或仓库名含 skills）且 star>1000 的仓库，按 star 降序',
        'checkedAt': time.strftime('%Y-%m-%d'),
        'items': rows,
    }
    p = os.path.join(PUB, 'repos.json')
    json.dump(out, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('写入 %s  %d 条  %.0f KB' % (p, len(rows), os.path.getsize(p) / 1024))

    from collections import Counter
    print('语言 top8:', Counter(r['lang'] for r in rows if r['lang']).most_common(8))
    tc = Counter()
    for r in rows:
        for t in r['topics'][:3]:
            tc[t] += 1
    print('topic top20:', tc.most_common(20))


if __name__ == '__main__':
    main()
