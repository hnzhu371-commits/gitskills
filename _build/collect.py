"""Gitskills 项目数据采集：搜索候选 -> 解析 README 原片 -> 落 candidates.json"""
import os, re, json, base64, sys, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding='utf-8')
TOKEN = os.environ.get('GITSKILLS_GH_TOKEN', '')
UA = 'gitskills-collect'
ROOT = os.path.dirname(os.path.abspath(__file__))

QUERIES = [
    'topic:ai-agent stars:>800',
    'topic:claude-code stars:>300',
    'topic:mcp stars:>500',
    'topic:llm-app stars:>200',
    'topic:ai-video stars:>150',
    'topic:text-to-video stars:>150',
    'topic:image-generation stars:>500',
    'topic:game-development stars:>3000',
    'topic:game-engine stars:>2000',
    'topic:ui-design stars:>300',
    'topic:web-design stars:>400',
    'topic:workflow-automation stars:>500',
    'topic:data-visualization stars:>1000',
    'topic:developer-tools stars:>3000',
]

BADGE = re.compile(
    r'shields\.io|badgen\.net|badge\.fury|travis-ci|codecov|coveralls|gitter\.im|'
    r'discord(app)?\.com/api|opencollective|img\.shields|visitor-badge|hits\.sh|'
    r'star-history|contrib\.rocks|snyk\.io|/workflows/|nodei\.co|packagephobia|'
    r'bundlephobia|deepsource|codefactor|/badge\.svg|awesome-badge|telegram',
    re.I,
)
MEDIA_RE = re.compile(
    r'!\[[^\]]*\]\(\s*([^)\s]+)|<img[^>]+src=["\']([^"\']+)["\']|'
    r'<(?:video|source)[^>]+src=["\']([^"\']+)["\']',
    re.I,
)
OK_EXT = re.compile(r'\.(png|jpe?g|webp|gif|avif|mp4|webm)(\?|$)', re.I)


def api(url):
    req = urllib.request.Request(url, headers={
        'Authorization': 'Bearer ' + TOKEN,
        'Accept': 'application/vnd.github+json',
        'User-Agent': UA,
    })
    with urllib.request.urlopen(req, timeout=45) as r:
        return json.loads(r.read().decode('utf-8'))


def do_search(q):
    url = ('https://api.github.com/search/repositories?q=' + urllib.parse.quote(q)
           + '&sort=stars&order=desc&per_page=40')
    try:
        return api(url).get('items', [])
    except Exception as e:
        print('  search fail:', q, e)
        return []


def get_readme(full):
    try:
        d = api('https://api.github.com/repos/%s/readme' % full)
        txt = base64.b64decode(d.get('content', '')).decode('utf-8', 'ignore')
        return txt
    except Exception:
        return ''


def normalize(u, full, branch):
    u = u.strip().split(' ')[0].strip('"\'')
    if not u or u.startswith('data:'):
        return None
    if BADGE.search(u):
        return None
    if u.startswith('//'):
        u = 'https:' + u
    if not u.startswith('http'):
        path = u.lstrip('./')
        return 'https://raw.githubusercontent.com/%s/%s/%s' % (full, branch, path)
    m = re.match(r'https://github\.com/([^/]+)/([^/]+)/(?:blob|raw)/([^/]+)/(.+)$', u)
    if m:
        return 'https://raw.githubusercontent.com/%s/%s/%s/%s' % (
            m.group(1), m.group(2), m.group(3), m.group(4))
    return u


def kind_of(u):
    low = u.lower()
    if re.search(r'\.(mp4|webm)(\?|$)', low):
        return 'video'
    if low.endswith('.gif') or '.gif?' in low:
        return 'gif'
    return 'image'


def scan_one(item):
    full = item['full_name']
    branch = item.get('default_branch') or 'main'
    md = get_readme(full)
    media, seen = [], set()
    for m in MEDIA_RE.finditer(md):
        raw = m.group(1) or m.group(2) or m.group(3)
        u = normalize(raw, full, branch)
        if not u or not OK_EXT.search(u) or u in seen:
            continue
        seen.add(u)
        media.append({'url': u, 'kind': kind_of(u)})
        if len(media) >= 8:
            break
    return {
        'full': full,
        'name': item['name'],
        'owner': item['owner']['login'],
        'desc': (item.get('description') or '').strip(),
        'stars': item.get('stargazers_count', 0),
        'lang': item.get('language'),
        'topics': item.get('topics', [])[:6],
        'license': (item.get('license') or {}).get('spdx_id'),
        'homepage': item.get('homepage') or '',
        'pushed': item.get('pushed_at', '')[:10],
        'branch': branch,
        'media': media,
        'n': len(media),
    }


def main():
    print('== 1/2 搜索候选 ==')
    items, seen = [], set()
    for q in QUERIES:
        got = do_search(q)
        new = 0
        for it in got:
            f = it['full_name']
            if f in seen:
                continue
            seen.add(f)
            items.append(it)
            new += 1
        print('  %-38s +%d (total %d)' % (q, new, len(items)))

    items.sort(key=lambda x: x.get('stargazers_count', 0), reverse=True)
    items = items[:180]
    print('== 2/2 解析 README（%d 个）==' % len(items))

    rows = []
    with ThreadPoolExecutor(max_workers=10) as ex:
        for i, row in enumerate(ex.map(scan_one, items), 1):
            rows.append(row)
            if i % 20 == 0:
                print('  %d/%d ...' % (i, len(items)))

    rows.sort(key=lambda r: (-r['n'], -r['stars']))
    with open(os.path.join(ROOT, 'candidates.json'), 'w', encoding='utf-8') as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)

    rich = [r for r in rows if r['n'] >= 2]
    print('\n候选 %d，其中 README 含 >=2 张原片：%d' % (len(rows), len(rich)))
    for r in rich[:40]:
        print('  %-42s %5d★  media=%d  %s' % (r['full'], r['stars'], r['n'], r['lang'] or ''))


if __name__ == '__main__':
    main()
