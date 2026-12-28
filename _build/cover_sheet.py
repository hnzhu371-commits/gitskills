import os, json, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(ROOT, '..', 'cloudflare', 'public')
P = json.load(open(os.path.join(ROOT, '..', 'cloudflare', 'public', 'data.json'), encoding='utf-8'))['projects']
lo, hi = int(sys.argv[1]), int(sys.argv[2])

CW, CH, GAP, LABW = 200, 126, 8, 176
rows = P[lo:hi]
H = len(rows) * (CH + GAP) + GAP
W = LABW + 4 * (CW + GAP) + GAP
sheet = Image.new('RGB', (W, H), (24, 24, 26))
d = ImageDraw.Draw(sheet)
f = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 15)
fs = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 13)

for r, p in enumerate(rows):
    y = GAP + r * (CH + GAP)
    d.text((GAP, y + 4), '%d  %s' % (lo + r, p['name'][:16]), fill=(240, 240, 245), font=f)
    d.text((GAP, y + 26), p['full'].split('/')[0][:22], fill=(140, 140, 148), font=fs)
    for c, m in enumerate(p['media'][:4]):
        x = LABW + c * (CW + GAP)
        im = Image.open(os.path.join(A, m['file'])).convert('RGB')
        im.thumbnail((CW, CH), Image.LANCZOS)
        sheet.paste(im, (x + (CW - im.width) // 2, y + (CH - im.height) // 2))
        d.rectangle([x, y, x + CW, y + CH], outline=(70, 70, 78))
        d.rectangle([x, y, x + 22, y + 20], fill=(240, 180, 94))
        d.text((x + 6, y + 2), str(c), fill=(20, 16, 8), font=fs)

out = os.path.join(ROOT, 'cover-%d-%d.jpg' % (lo, hi))
sheet.save(out, 'JPEG', quality=88)
print(out, sheet.size, '项目数', len(rows))
