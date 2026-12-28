"""下载 README 里的演示视频 -> 转码成小体积 mp4 + 抽帧做 poster webp -> 写入 video_index.json"""
import os, json, sys, subprocess, hashlib, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(os.path.dirname(ROOT), 'cloudflare', 'public')
VD = os.path.join(PUB, 'media', 'v')
TMP = os.path.join(ROOT, 'tmpvid')
os.makedirs(VD, exist_ok=True)
os.makedirs(TMP, exist_ok=True)

FF = r'C:\Users\21716\Tools\ffmpeg\bin\ffmpeg.exe'
PROXY = os.environ.get('HTTPS_PROXY', '')
opener = urllib.request.build_opener(
    urllib.request.ProxyHandler({'https': PROXY, 'http': PROXY}) if PROXY else urllib.request.ProxyHandler({}))

MAX_DL = 60 * 1048576      # 单条最大下载 60MB
MAX_PER = 2                # 每个项目最多 2 条
DUR = 15                   # 成片最长 15 秒
W = 900


def download(u, dst):
    req = urllib.request.Request(u, headers={'User-Agent': 'gitskills-vid'})
    with opener.open(req, timeout=180) as r, open(dst, 'wb') as f:
        total = 0
        while True:
            buf = r.read(262144)
            if not buf:
                break
            total += len(buf)
            if total > MAX_DL:
                raise RuntimeError('too large')
            f.write(buf)
    return total


def convert(src, base):
    mp4 = os.path.join(VD, base + '.mp4')
    cmd = [FF, '-y', '-hide_banner', '-loglevel', 'error', '-i', src,
           '-t', str(DUR), '-an',
           '-vf', "scale='min(%d,iw)':-2" % W,
           '-c:v', 'libx264', '-profile:v', 'main', '-crf', '30', '-preset', 'veryfast',
           '-pix_fmt', 'yuv420p', '-movflags', '+faststart', mp4]
    subprocess.run(cmd, check=True, timeout=600)
    # 抽帧
    png = os.path.join(TMP, base + '.png')
    ok = False
    for ss in ('2', '0'):
        r = subprocess.run([FF, '-y', '-hide_banner', '-loglevel', 'error', '-ss', ss,
                            '-i', mp4, '-frames:v', '1', '-vf', 'scale=%d:-2' % W, png],
                           timeout=120)
        if r.returncode == 0 and os.path.exists(png) and os.path.getsize(png) > 1000:
            ok = True
            break
    if not ok:
        raise RuntimeError('poster fail')
    im = Image.open(png).convert('RGB')
    w, h = im.size
    im.save(os.path.join(VD, base + '.webp'), 'WEBP', quality=74, method=4)
    rs = min(420, w)
    im.resize((rs, max(1, round(rs * h / w))), Image.LANCZOS).save(
        os.path.join(VD, base + '-sm.webp'), 'WEBP', quality=70, method=4)
    return mp4, w, h


def one(job):
    full, name, url, idx = job
    tmp = os.path.join(TMP, '%s_%d.src' % (hashlib.md5(full.encode()).hexdigest()[:10], idx))
    try:
        size = download(url, tmp)
        h = hashlib.sha256(open(tmp, 'rb').read()).hexdigest()[:20]
        base = h
        if not os.path.exists(os.path.join(VD, base + '.mp4')):
            mp4, w, hh = convert(tmp, base)
        else:
            mp4 = os.path.join(VD, base + '.mp4')
            im = Image.open(os.path.join(VD, base + '.webp'))
            w, hh = im.size
        return {'full': full, 'name': name, 'idx': idx, 'url': url,
                'file': 'media/v/%s.mp4' % base, 'poster': 'media/v/%s.webp' % base,
                'posterSm': 'media/v/%s-sm.webp' % base,
                'w': w, 'h': hh,
                'mp4KB': round(os.path.getsize(mp4) / 1024),
                'srcMB': round(size / 1048576, 1)}
    except Exception as e:
        return {'full': full, 'name': name, 'idx': idx, 'url': url, 'err': str(e)[:60]}
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def main():
    probe = json.load(open(os.path.join(ROOT, 'video_probe.json'), encoding='utf-8'))
    scan = {r['full']: r for r in json.load(open(os.path.join(ROOT, 'videos_scan.json'), encoding='utf-8'))}
    order = {}
    for full, r in scan.items():
        seq = []
        for u in r['files'] + r['assets']:
            if u not in seq:
                seq.append(u)
        order[full] = {u: i for i, u in enumerate(seq)}

    pick = {}
    for r in probe:
        u = r['url']
        if not (r['type'].startswith('video/') or u.lower().endswith('.mp4')):
            continue
        if r['size'] > MAX_DL:
            continue
        pick.setdefault(r['full'], []).append((order.get(r['full'], {}).get(u, 99), u, r['size']))
    jobs = []
    for full, lst in pick.items():
        lst.sort()
        for i, (_, u, _s) in enumerate(lst[:MAX_PER]):
            jobs.append((full, full.split('/')[-1], u, i))
    print('计划处理 %d 条（%d 个项目）' % (len(jobs), len(pick)))

    with ThreadPoolExecutor(max_workers=3) as ex:
        out = list(ex.map(one, jobs))
    ok = [r for r in out if 'file' in r]
    bad = [r for r in out if 'err' in r]
    json.dump(out, open(os.path.join(ROOT, 'video_index.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('成功 %d 条，失败 %d 条' % (len(ok), len(bad)))
    tot = sum(r['mp4KB'] for r in ok) / 1024
    print('成片合计 %.2f MB' % tot)
    for r in ok:
        print('  %-34s #%d  %5dKB  %dx%d  <- %.1fMB' % (r['full'][:34], r['idx'], r['mp4KB'], r['w'], r['h'], r['srcMB']))
    for r in bad:
        print('  FAIL %-30s %s' % (r['full'][:30], r['err']))


if __name__ == '__main__':
    main()
