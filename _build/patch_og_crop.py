"""把回退用的 GitHub OG 卡裁成 16:10（左对齐，保左侧仓库名文字、切掉右侧 avatar 与底部 chips 行）"""
import os, sys, json, hashlib
from PIL import Image

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(os.path.dirname(ROOT), 'cloudflare', 'public')
OG = os.path.join(PUB, 'media', 'og')

data = json.load(open(os.path.join(PUB, 'repos.json'), encoding='utf-8'))
n = 0
for r in data['items']:
    if r.get('src') != 'og':
        continue
    h = hashlib.sha256(r['full'].encode()).hexdigest()[:16]
    p = os.path.join(OG, h + '.webp')
    if not os.path.exists(p):
        continue
    im = Image.open(p).convert('RGB')
    w, hh = im.size
    # 先切掉底部 13% 的 owner/star/fork/license 小 chips 行
    im = im.crop((0, 0, w, round(hh * 0.87)))
    w, hh = im.size
    tw = round(hh * 1.6)
    if tw < w:
        im = im.crop((0, 0, tw, hh))
    im.save(p, 'WEBP', quality=76, method=4)
    rs = min(420, im.size[0])
    im.resize((rs, max(1, round(rs * im.size[1] / im.size[0]))), Image.LANCZOS).save(
        os.path.join(OG, h + '-sm.webp'), 'WEBP', quality=70, method=4)
    n += 1
print('裁切 OG 封面 %d 张' % n)
