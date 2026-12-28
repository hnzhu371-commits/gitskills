import os, json
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(ROOT, '..', 'cloudflare', 'public')
P = json.load(open(os.path.join(PUB, 'data.json'), encoding='utf-8'))['projects']

CW, CH, PAD, COLS = 232, 140, 26, 8
rows = (len(P) + COLS - 1) // COLS
sheet = Image.new('RGB', (COLS * (CW + PAD), rows * (CH + PAD)), (18, 18, 20))
d = ImageDraw.Draw(sheet)
f = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 13)

for i, p in enumerate(P):
    x = (i % COLS) * (CW + PAD) + 8
    y = (i // COLS) * (CH + PAD) + 8
    im = Image.open(os.path.join(PUB, p['media'][0]['file'])).convert('RGB')
    im.thumbnail((CW, CH), Image.LANCZOS)
    sheet.paste(im, (x + (CW - im.width) // 2, y + (CH - im.height) // 2))
    d.rectangle([x - 1, y - 1, x + CW, y + CH], outline=(58, 58, 66))
    d.text((x, y + CH + 3), '%d %s' % (i + 1, p['name'][:18]), fill=(170, 170, 180), font=f)

out = os.path.join(ROOT, 'covers-final.jpg')
sheet.save(out, 'JPEG', quality=88)
print(out, sheet.size, len(P))
