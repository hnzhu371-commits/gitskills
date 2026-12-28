"""补抓 MoneyPrinterTurbo 的示例视频（README 里是播放器页，真实文件在 mpt-assets releases）"""
import os, sys, json, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import convert_videos as cv

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.abspath(__file__))
FULL = 'harry0703/MoneyPrinterTurbo'
NAME = 'MoneyPrinterTurbo'
BASE = 'https://github.com/harry0703/mpt-assets/releases/download/assets/'
FILES = ['03-zh-portrait-city-morning.mp4', '05-zh-portrait-clean-energy.mp4']

out = []
for i, f in enumerate(FILES):
    url = BASE + f
    out.append(cv.one((FULL, NAME, url, i)))
    print(out[-1])

vi_path = os.path.join(ROOT, 'video_index.json')
vi = json.load(open(vi_path, encoding='utf-8'))
vi = [r for r in vi if not r.get('err')]
vi = [r for r in vi if not (r.get('full') == FULL)]
for r in out:
    if 'file' in r:
        vi.append(r)
json.dump(vi, open(vi_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('video_index 现有 %d 条，合计 %.2f MB' % (len(vi), sum(r['mp4KB'] for r in vi) / 1024))
