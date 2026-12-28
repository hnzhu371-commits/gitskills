"""给 repos.json 的每个仓库找一张能当封面的官方图：
   优先 README 里的真实界面图，找不到就保留已抓的 GitHub OG 卡（标记 src=og，前端靠左裁切）"""
import os, sys, json, re, io, base64, hashlib, threading, time, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(os.path.dirname(ROOT), 'cloudflare', 'public')
OUT = os.path.join(PUB, 'media', 'repo')
os.makedirs(OUT, exist_ok=True)
DATA = os.path.join(PUB, 'repos.json')
TOKEN = os.environ.get('GITSKILLS_GH_TOKEN', '')
PROXY = os.environ.get('HTTPS_PROXY', '')
opener = urllib.request.build_opener(
    urllib.request.ProxyHandler({'https': PROXY, 'http': PROXY}) if PROXY else urllib.request.ProxyHandler({}))

IMG_RE = re.compile(r'!\[[^\]]*\]\(\s*<?([^)\s>]+)|<img[^>]+src=["\']([^"\']+)', re.I)
BADGE = re.compile(r'badge|shields\.io|travis|codecov|coveralls|snyk|circleci|github\.com/.*/workflows/.*badge'
                   r'|buymeacoffee|ko-fi\.com|paypal|opencollective|contrib\.rocks|saythanks|awesome-badge'
                   r'|visitor|hitcount|profile-?count|wakatime|star-history'
                   r'|qrcode|qr-code|qr_code|二维码|公众号|gongzhonghao|wechat', re.I)
SKIP = re.compile(r'logo|icon|wordmark|avatar|favicon|badge|sprite|emoji|spinner|placeholder|sponsor'
                  r'|header-light|header-dark|brand|screenshot-?only-none', re.I)
lock = threading.Lock()
stat = {'readme': 0, 'og': 0, 'done': 0}


def gh(path):
    req = urllib.request.Request('https://api.github.com' + path, headers={
        'Accept': 'application/vnd.github+json', 'Authorization': 'Bearer %s' % TOKEN,
        'User-Agent': 'gitskills-cover'})
    with opener.open(req, timeout=60) as r:
        return json.load(r)


def get(url, timeout=60):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 gitskills'})
    with opener.open(req, timeout=timeout) as r:
        return r.read()


def made(main, sm, raw):
    im = Image.open(io.BytesIO(raw)).convert('RGB')
    w, h = im.size
    if w < 480 or h < 240:
        return None
    a = w / h
    if a < 0.55 or a > 3.2:
        return None
    tw = min(900, w)
    im2 = im.resize((tw, max(1, round(tw * h / w))), Image.LANCZOS)
    im2.save(main, 'WEBP', quality=76, method=4)
    rs = min(420, tw)
    im2.resize((rs, max(1, round(rs * im2.size[1] / tw))), Image.LANCZOS).save(sm, 'WEBP', quality=70, method=4)
    return im2.size


def job(r):
    full = r['full']
    h = hashlib.sha256(full.encode()).hexdigest()[:16]
    main = os.path.join(OUT, h + '.webp')
    sm = os.path.join(OUT, h + '-sm.webp')
    used = None
    if not (os.path.exists(main) and os.path.getsize(main) > 3000):
        try:
            rd = gh('/repos/%s/readme' % full)
            text = base64.b64decode(rd.get('content', '')).decode('utf-8', 'ignore')
            dl = rd.get('download_url') or ''
            parts = dl.split('/')
            branch = parts[5] if len(parts) > 6 else 'main'
            base = 'https://raw.githubusercontent.com/%s/%s/' % (full, branch)
            cands = []
            for m in IMG_RE.finditer(text):
                u = (m.group(1) or m.group(2) or '').strip()
                if not u or u.startswith('data:'):
                    continue
                if BADGE.search(u) or SKIP.search(u):
                    continue
                if u.startswith('http'):
                    cands.append(u)
                else:
                    cands.append(urllib.parse.urljoin(base, u))
                if len(cands) >= 8:
                    break
            for u in cands:
                try:
                    raw = get(u, timeout=45)
                    size = made(main, sm, raw)
                    if size:
                        used = u
                        break
                except Exception:
                    continue
        except Exception:
            pass
    with lock:
        if used:
            r['img'] = 'media/repo/%s.webp' % h
            r['imgSm'] = 'media/repo/%s-sm.webp' % h
            r['src'] = 'readme'
            r['coverUrl'] = used
            stat['readme'] += 1
        elif os.path.exists(os.path.join(PUB, r.get('img', ''))):
            r['src'] = 'og'
            stat['og'] += 1
        elif os.path.exists(os.path.join(PUB, 'media', 'og', h + '.webp')):
            r['img'] = 'media/og/%s.webp' % h
            r['imgSm'] = 'media/og/%s-sm.webp' % h
            r['src'] = 'og'
            stat['og'] += 1
        stat['done'] += 1
        if stat['done'] % 25 == 0:
            print('  %d/%d  readme=%d og=%d' % (stat['done'], len(ITEMS), stat['readme'], stat['og']))


ITEMS = []

if __name__ == '__main__':
    d = json.load(open(DATA, encoding='utf-8'))
    ITEMS = d['items']
    with ThreadPoolExecutor(max_workers=6) as ex:
        list(ex.map(job, ITEMS))
    json.dump(d, open(DATA, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    tot = sum(os.path.getsize(os.path.join(PUB, r['img'])) for r in ITEMS if r.get('img') and os.path.exists(os.path.join(PUB, r['img'])))
    print('完成：README 图 %d，回退 OG %d；图集合计 %.1f MB；repos.json %.0f KB'
          % (stat['readme'], stat['og'], tot / 1048576, os.path.getsize(DATA) / 1024))
