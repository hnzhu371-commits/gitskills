"""扫描 44 个项目 README 里的视频演示线索：文件型 mp4/webm/mov、GitHub 附件、外链平台"""
import os, re, json, base64, sys, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.abspath(__file__))
TOKEN = os.environ.get('GITSKILLS_GH_TOKEN', '')
PROXY = os.environ.get('HTTPS_PROXY', '')
DATA = os.path.join(os.path.dirname(ROOT), 'cloudflare', 'public', 'data.json')

opener = urllib.request.build_opener(
    urllib.request.ProxyHandler({'https': PROXY, 'http': PROXY}) if PROXY else urllib.request.ProxyHandler({}))

FILE_VID = re.compile(r'https?://[^\s"\'<>)\]]+\.(?:mp4|webm|mov|m4v)(?:\?[^\s"\'<>)\]]*)?', re.I)
GH_ASSET = re.compile(r'https?://github\.com/user-attachments/assets/[0-9a-f-]{20,}', re.I)
VIDEO_TAG = re.compile(r'<(?:video|source)[^>]*src=["\']([^"\']+)["\']', re.I)
EMBED = re.compile(r'https?://(?:www\.)?(?:youtube\.com|youtu\.be|bilibili\.com|player\.bilibili\.com|vimeo\.com|[a-z0-9-]+\.asciinema\.org)/[^\s"\'<>)\]]*', re.I)


def api(path):
    req = urllib.request.Request('https://api.github.com' + path, headers={
        'Authorization': 'Bearer ' + TOKEN,
        'Accept': 'application/vnd.github+json',
        'User-Agent': 'gitskills-scan',
    })
    with opener.open(req, timeout=45) as r:
        return json.loads(r.read().decode('utf-8'))


def readme(full, branch):
    try:
        d = api('/repos/%s/readme' % full)
        return base64.b64decode(d.get('content', '')).decode('utf-8', 'ignore')
    except Exception as e:
        return ''


def norm(u, full, branch):
    u = u.strip()
    if u.startswith('//'):
        u = 'https:' + u
    if u.startswith('http'):
        return u
    return 'https://raw.githubusercontent.com/%s/%s/%s' % (full, branch, u.lstrip('./'))


def scan(p):
    md = readme(p['full'], 'main')
    out = {'full': p['full'], 'name': p['name'], 'files': [], 'assets': [], 'embeds': []}
    for u in FILE_VID.findall(md):
        out['files'].append(u)
    for u in VIDEO_TAG.findall(md):
        u = norm(u, p['full'], 'main')
        if re.search(r'\.(mp4|webm|mov|m4v)(\?|$)', u, re.I) and u not in out['files']:
            out['files'].append(u)
    for u in GH_ASSET.findall(md):
        if u not in out['assets']:
            out['assets'].append(u)
    for u in EMBED.findall(md):
        out['embeds'].append(u)
    return out


def main():
    data = json.load(open(DATA, encoding='utf-8'))
    rows = data['projects']
    with ThreadPoolExecutor(max_workers=8) as ex:
        res = list(ex.map(scan, rows))
    json.dump(res, open(os.path.join(ROOT, 'videos_scan.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    nf = [r for r in res if r['files']]
    na = [r for r in res if r['assets']]
    ne = [r for r in res if r['embeds']]
    print('项目 %d：有文件型视频 %d，有 GitHub 附件 %d，有外链平台 %d'
          % (len(res), len(nf), len(na), len(ne)))
    for r in res:
        if r['files'] or r['assets'] or r['embeds']:
            print('  %-38s files=%d assets=%d embeds=%d'
                  % (r['full'], len(r['files']), len(r['assets']), len(r['embeds'])))


if __name__ == '__main__':
    main()
