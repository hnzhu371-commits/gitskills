"""把 video_index.json 合并进 data.json：项目级 video（封面视频）+ videos（详情页列表）"""
import os, json, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(os.path.dirname(ROOT), 'cloudflare', 'public')

vi = [r for r in json.load(open(os.path.join(ROOT, 'video_index.json'), encoding='utf-8')) if 'file' in r]
byp = {}
for r in vi:
    byp.setdefault(r['full'], []).append(r)
for lst in byp.values():
    lst.sort(key=lambda x: x['idx'])

dp = os.path.join(PUB, 'data.json')
data = json.load(open(dp, encoding='utf-8'))
n = 0
for p in data['projects']:
    vs = byp.get(p['full'])
    if not vs:
        continue
    vids = [{'file': v['file'], 'poster': v['poster'], 'posterSm': v['posterSm'],
             'w': v['w'], 'h': v['h'], 'dur': 15, 'sourceUrl': v['url']} for v in vs]
    p['video'] = vids[0]
    p['videos'] = vids
    n += 1
json.dump(data, open(dp, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
size = os.path.getsize(dp)
print('写入 video 的项目 %d 个；data.json %.0f KB' % (n, size / 1024))
for p in data['projects']:
    if 'video' in p:
        print('  %-36s %d 条视频  封面 %s' % (p['full'], len(p['videos']), p['video']['file']))
