"""按 img 实际路径纠正 repos.json 的 src 字段（media/repo/ 为 readme，media/og/ 为 og）"""
import os, json, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(os.path.dirname(ROOT), 'cloudflare', 'public')
P = os.path.join(PUB, 'repos.json')
data = json.load(open(P, encoding='utf-8'))
c = {'readme': 0, 'og': 0, 'none': 0}
for r in data['items']:
    img = r.get('img') or ''
    if img.startswith('media/repo/'):
        r['src'] = 'readme'; c['readme'] += 1
    elif img.startswith('media/og/'):
        r['src'] = 'og'; c['og'] += 1
    else:
        r['src'] = 'none'; c['none'] += 1
    if not r.get('coverUrl'):
        r['coverUrl'] = ''
json.dump(data, open(P, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(c, os.path.getsize(P))
