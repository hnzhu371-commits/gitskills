"""下载 README 原片 -> 图像体检 -> 生成 webp 预览与缩略图 -> 输出 pool.json"""
import os, io, re, json, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageOps

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'assets')
os.makedirs(OUT, exist_ok=True)

SKIP_WORD = re.compile(
    r'logo|icon|wordmark|avatar|favicon|badge|sprite|emoji|spinner|placeholder|'
    r'partners?/|sponsor|hero-(?:light|dark)\.png$|/brand/', re.I)
MAX_PER = 4
W_MAIN, W_SM = 900, 420


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'gitskills-collect'})
    with urllib.request.urlopen(req, timeout=50) as r:
        return r.read()


def slug(full):
    return full.replace('/', '__')


def build(item):
    full = item['full']
    base = slug(full)
    keep = []
    for i, m in enumerate(item['media'][:MAX_PER]):
        url = m['url']
        if m['kind'] == 'video':
            continue
        if SKIP_WORD.search(url):
            continue
        try:
            data = fetch(url)
        except Exception:
            continue
        try:
            im = Image.open(io.BytesIO(data))
            im = ImageOps.exif_transpose(im)
            im.seek(0)
            im = im.convert('RGB')
        except Exception:
            continue
        w, h = im.size
        if w < 480 or h < 240:
            continue
        if w / h > 3.2 or w / h < 0.55:
            continue
        name = '%s-%d' % (base, i)
        main = os.path.join(OUT, name + '.webp')
        sm = os.path.join(OUT, name + '-sm.webp')
        rw = min(W_MAIN, w)
        im.resize((rw, max(1, round(rw * h / w))), Image.LANCZOS).save(
            main, 'WEBP', quality=74, method=4)
        rs = min(W_SM, w)
        im.resize((rs, max(1, round(rs * h / w))), Image.LANCZOS).save(
            sm, 'WEBP', quality=70, method=4)
        keep.append({'url': url, 'kind': m['kind'], 'w': w, 'h': h,
                     'file': name + '.webp', 'sm': name + '-sm.webp'})
    return keep


def main():
    rows = json.load(open(os.path.join(ROOT, 'candidates.json'), encoding='utf-8'))
    rows = [r for r in rows if r['n'] >= 2]
    print('处理 %d 个项目 ...' % len(rows))
    out = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        for r, keep in zip(rows, ex.map(build, rows)):
            if keep:
                out.append({**{k: r[k] for k in ('full', 'name', 'owner', 'desc', 'stars',
                                                  'lang', 'topics', 'license', 'homepage',
                                                  'pushed', 'branch')}, 'media': keep})
    out.sort(key=lambda r: (-len(r['media']), -r['stars']))
    json.dump(out, open(os.path.join(ROOT, 'pool.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    ok2 = [r for r in out if len(r['media']) >= 2]
    print('有可用截图的：%d 个（其中 >=2 张：%d）' % (len(out), len(ok2)))
    total = len(os.listdir(OUT))
    size = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT))
    print('产出文件 %d 个，合计 %.1f MB' % (total, size / 1048576))


if __name__ == '__main__':
    main()
