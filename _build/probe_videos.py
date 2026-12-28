"""探测候选视频：HEAD 拿 content-type / 体积"""
import os, json, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.abspath(__file__))
PROXY = os.environ.get('HTTPS_PROXY', '')
opener = urllib.request.build_opener(
    urllib.request.ProxyHandler({'https': PROXY, 'http': PROXY}) if PROXY else urllib.request.ProxyHandler({}))


def head(u):
    try:
        req = urllib.request.Request(u, method='HEAD', headers={'User-Agent': 'gitskills-probe'})
        with opener.open(req, timeout=30) as r:
            return {'url': u, 'status': r.status,
                    'type': r.headers.get('Content-Type', '').lower(),
                    'size': int(r.headers.get('Content-Length') or 0)}
    except Exception as e:
        return {'url': u, 'status': 0, 'type': '', 'size': 0, 'err': str(e)[:80]}


def main():
    scan = json.load(open(os.path.join(ROOT, 'videos_scan.json'), encoding='utf-8'))
    jobs = []
    for r in scan:
        for u in r['files']:
            jobs.append((r['full'], 'file', u))
        for u in r['assets']:
            jobs.append((r['full'], 'asset', u))
    uniq = {}
    for full, kind, u in jobs:
        uniq.setdefault(u, (full, kind))
    print('去重后候选 %d 条（原始 %d）' % (len(uniq), len(jobs)))
    urls = list(uniq)
    with ThreadPoolExecutor(max_workers=10) as ex:
        res = list(ex.map(head, urls))
    out = []
    for r in res:
        full, kind = uniq[r['url']]
        r['full'], r['kind'] = full, kind
        out.append(r)
    json.dump(out, open(os.path.join(ROOT, 'video_probe.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    vids = [r for r in out if r['type'].startswith('video/') or r['url'].lower().endswith(('.mp4', '.webm', '.mov'))]
    print('判定为视频 %d 条：' % len(vids))
    byp = {}
    for r in vids:
        byp.setdefault(r['full'], []).append(r)
    for full, lst in byp.items():
        tot = sum(x['size'] for x in lst) / 1048576
        print('  %-38s %d 条  %.1f MB' % (full, len(lst), tot))


if __name__ == '__main__':
    main()
