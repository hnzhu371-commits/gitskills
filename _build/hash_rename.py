"""把 media/ 下的封面改为内容哈希命名（<sha20>.webp / <sha20>-sm.webp），并同步 data.json"""
import os, json, hashlib, sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(os.path.dirname(ROOT), 'cloudflare', 'public')
MD = os.path.join(PUB, 'media')


def h20(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:20]


mains = sorted(f for f in os.listdir(MD) if f.endswith('.webp') and not f.endswith('-sm.webp'))
print('主图 %d 张' % len(mains))

mapping, seen_hashes, dup, miss = {}, {}, 0, 0
for f in mains:
    sm = f[:-5] + '-sm.webp'
    h = h20(os.path.join(MD, f))
    new, new_sm = h + '.webp', h + '-sm.webp'
    mapping['media/' + f] = 'media/' + new
    if sm in set(os.listdir(MD)) or os.path.exists(os.path.join(MD, sm)):
        mapping['media/' + sm] = 'media/' + new_sm
    if h in seen_hashes:
        dup += 1
        os.remove(os.path.join(MD, f))
        if os.path.exists(os.path.join(MD, sm)):
            os.remove(os.path.join(MD, sm))
    else:
        seen_hashes[h] = True
        os.replace(os.path.join(MD, f), os.path.join(MD, new))
        if os.path.exists(os.path.join(MD, sm)):
            os.replace(os.path.join(MD, sm), os.path.join(MD, new_sm))
        else:
            miss += 1

print('去重合并 %d 张，缺缩略 %d 张，实际文件 %d 个' % (dup, miss, len(seen_hashes) * 2))

dp = os.path.join(PUB, 'data.json')
data = json.load(open(dp, encoding='utf-8'))
bad = 0
for p in data['projects']:
    for m in p['media']:
        m['file'] = mapping.get(m['file'], m['file'])
        m['sm'] = mapping.get(m['sm'], m['sm'])
        for k in ('file', 'sm'):
            if not os.path.exists(os.path.join(PUB, m[k])):
                bad += 1
                print('  缺失:', m[k])
json.dump(data, open(dp, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('data.json 已更新，缺失引用 %d 条' % bad)
