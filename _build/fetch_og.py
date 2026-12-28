"""给 repos.json 的每个仓库抓 GitHub 官方 OG 卡片图（opengraph.githubassets.com）
-> public/media/og/<hash>.webp + -sm.webp，写回 img / imgSm 字段"""
import os, sys, json, hashlib, io, threading, time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(os.path.dirname(ROOT), 'cloudflare', 'public')
OG = os.path.join(PUB, 'media', 'og')
os.makedirs(OG, exist_ok=True)
PROXY = os.environ.get('HTTPS_PROXY', '')
opener = urllib.request.build_opener(
    urllib.request.ProxyHandler({'https': PROXY, 'http': PROXY}) if PROXY else urllib.request.ProxyHandler({}))

DATA = os.path.join(PUB, 'repos.json')
lock = threading.Lock()
done = [0]


def fetch_one(r):
    full = r['full']
    h = hashlib.sha256(full.encode()).hexdigest()[:16]
    main = os.path.join(OG, h + '.webp')
    sm = os.path.join(OG, h + '-sm.webp')
    if os.path.exists(main) and os.path.getsize(main) > 2000:
        return {'img': 'media/og/%s.webp' % h, 'imgSm': 'media/og/%s-sm.webp' % h}
    url = 'https://opengraph.githubassets.com/1/%s' % full
    last = ''
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 gitskills'})
            with opener.open(req, timeout=60) as resp:
                raw = resp.read()
            im = Image.open(io.BytesIO(raw)).convert('RGB')
            w, hh = im.size
            tw = min(900, w)
            im2 = im.resize((tw, max(1, round(tw * hh / w))), Image.LANCZOS)
            im2.save(main, 'WEBP', quality=76, method=4)
            rs = min(420, tw)
            im2.resize((rs, max(1, round(rs * im2.size[1] / tw))), Image.LANCZOS).save(sm, 'WEBP', quality=70, method=4)
            return {'img': 'media/og/%s.webp' % h, 'imgSm': 'media/og/%s-sm.webp' % h}
        except Exception as e:
            last = str(e)[:60]
            time.sleep(1.2 + attempt)
    return {'err': last}


def main():
    d = json.load(open(DATA, encoding='utf-8'))
    items = d['items']

    def job(r):
        res = fetch_one(r)
        with lock:
            r.update(res)
            done[0] += 1
            if done[0] % 30 == 0:
                print('  %d/%d' % (done[0], len(items)))
        return res

    with ThreadPoolExecutor(max_workers=6) as ex:
        list(ex.map(job, items))

    ok = [r for r in items if r.get('img')]
    bad = [r for r in items if r.get('err')]
    json.dump(d, open(DATA, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    tot = sum(os.path.getsize(os.path.join(PUB, r['img'])) for r in ok)
    print('成功 %d / 失败 %d；图片合计 %.1f MB；repos.json %.0f KB'
          % (len(ok), len(bad), tot / 1048576, os.path.getsize(DATA) / 1024))
    for r in bad[:10]:
        print('  FAIL', r['full'], r['err'])


if __name__ == '__main__':
    main()
