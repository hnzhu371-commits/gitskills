# -*- coding: utf-8 -*-
"""下载 82 张分类插画 + 拼一张总览图给用户看。"""
import json
import os
import urllib.request

from PIL import Image, ImageDraw, ImageFont

BUILD = r"D:\Doubao\Gitskills\_build"
OUT = os.path.join(BUILD, "catimg")
os.makedirs(OUT, exist_ok=True)

URLS = {
    "document-processing": "https://aka.doubaocdn.com/s/l9lFDDDSbp",
    "video": "https://aka.doubaocdn.com/s/oz4zQWleUW",
    "3d-modeling": "https://aka.doubaocdn.com/s/sjusbmnUuU",
    "code-quality": "https://aka.doubaocdn.com/s/I0jExOyePc",
    "security": "https://aka.doubaocdn.com/s/OjbK2pTB1k",
    "analytics": "https://aka.doubaocdn.com/s/NUKRGPmCEU",
    "accessibility": "https://aka.doubaocdn.com/s/xH76mQLwGs",
    "accounting": "https://aka.doubaocdn.com/s/P4GjXvPMmd",
    "agent-evaluation": "https://aka.doubaocdn.com/s/QrzF5RTIob",
    "agent-orchestration": "https://aka.doubaocdn.com/s/ZcjqUIQ6UQ",
    "agent-tooling": "https://aka.doubaocdn.com/s/2z2Iw2WpIM",
    "ai-agents": "https://aka.doubaocdn.com/s/DlddSjivp1",
    "ai-ml": "https://aka.doubaocdn.com/s/VziVv7HVdN",
    "animation": "https://aka.doubaocdn.com/s/Qmzh3AL2dH",
    "api-integration": "https://aka.doubaocdn.com/s/9G2Gccfo1O",
    "application-security": "https://aka.doubaocdn.com/s/6ZILPmVBu6",
    "architecture": "https://aka.doubaocdn.com/s/vUTvibuNaD",
    "audio": "https://aka.doubaocdn.com/s/WqMX9AZZb6",
    "automation": "https://aka.doubaocdn.com/s/jwpVusBCsz",
    "backend": "https://aka.doubaocdn.com/s/eylVVAeXxS",
    "blockchain": "https://aka.doubaocdn.com/s/JmMTTwdVwk",
    "browser-automation": "https://aka.doubaocdn.com/s/qhA1PwjR0F",
    "business": "https://aka.doubaocdn.com/s/H4j8iUa2jM",
    "career-jobs": "https://aka.doubaocdn.com/s/ugElT3Ub3i",
    "cloud": "https://aka.doubaocdn.com/s/CBDCn3MBkj",
    "communication": "https://aka.doubaocdn.com/s/lLUdQy7AsY",
    "containers": "https://aka.doubaocdn.com/s/d2AVOwhymE",
    "conversion-optimization": "https://aka.doubaocdn.com/s/oAKCoHBkbS",
    "customer-support": "https://aka.doubaocdn.com/s/b4kbFZhi00",
    "data-engineering": "https://aka.doubaocdn.com/s/9us3VTHYlD",
    "data-science": "https://aka.doubaocdn.com/s/KnN1DZqcGc",
    "database": "https://aka.doubaocdn.com/s/ZU4UhCsV08",
    "debugging": "https://aka.doubaocdn.com/s/NPPMAAOlVf",
    "design": "https://aka.doubaocdn.com/s/blYA8YPVgg",
    "desktop": "https://aka.doubaocdn.com/s/ZUqdUOH3G9",
    "developer-tools": "https://aka.doubaocdn.com/s/VwXmN65ejP",
    "development": "https://aka.doubaocdn.com/s/GNjwPeb1GT",
    "devops": "https://aka.doubaocdn.com/s/EGmErwv4xY",
    "documentation": "https://aka.doubaocdn.com/s/8ixk9bVEVf",
    "ecommerce": "https://aka.doubaocdn.com/s/PeVVwcM9LT",
    "education": "https://aka.doubaocdn.com/s/srXXnuuSlH",
    "embedded-systems": "https://aka.doubaocdn.com/s/ECBCaHU5gt",
    "finance": "https://aka.doubaocdn.com/s/DPxYMHIAz2",
    "frontend": "https://aka.doubaocdn.com/s/M74M7i8COW",
    "game-development": "https://aka.doubaocdn.com/s/iyl9V47Wey",
    "geospatial": "https://aka.doubaocdn.com/s/BZ91efr9F4",
    "graphic-design": "https://aka.doubaocdn.com/s/BygCcDCDop",
    "health": "https://aka.doubaocdn.com/s/bH6kk7dJ3X",
    "human-resources": "https://aka.doubaocdn.com/s/4MhJTST5h0",
    "identity-access": "https://aka.doubaocdn.com/s/Vkn2UDvNQD",
    "images": "https://aka.doubaocdn.com/s/tRc939zCg8",
    "knowledge-management": "https://aka.doubaocdn.com/s/XA47p9y9WI",
    "legal": "https://aka.doubaocdn.com/s/cZFDjeFpV8",
    "lifestyle": "https://aka.doubaocdn.com/s/8teUKxvAzd",
    "llm-development": "https://aka.doubaocdn.com/s/QR2ShnYNi5",
    "market-research": "https://aka.doubaocdn.com/s/padZavb6HR",
    "marketing": "https://aka.doubaocdn.com/s/WWPiP6iXrv",
    "mcp": "https://aka.doubaocdn.com/s/Nks5IM9Cjv",
    "memory": "https://aka.doubaocdn.com/s/vmrOnU52OQ",
    "mobile": "https://aka.doubaocdn.com/s/chHWwr4tYw",
    "operations": "https://aka.doubaocdn.com/s/KYJzuRV2j3",
    "presentation-processing": "https://aka.doubaocdn.com/s/PIJPFnn3z6",
    "privacy-compliance": "https://aka.doubaocdn.com/s/nOS0ZX6eWP",
    "product": "https://aka.doubaocdn.com/s/m5GTwTzs9T",
    "productivity": "https://aka.doubaocdn.com/s/B8K3l1iZIj",
    "programming-languages": "https://aka.doubaocdn.com/s/2qMjBOzrSZ",
    "project-management": "https://aka.doubaocdn.com/s/u2rtUFAr8E",
    "reliability": "https://aka.doubaocdn.com/s/ZFOGlYehVt",
    "research": "https://aka.doubaocdn.com/s/a4f9cUPgIx",
    "sales": "https://aka.doubaocdn.com/s/hp5OR88CY7",
    "science": "https://aka.doubaocdn.com/s/zxnTSP1VTr",
    "security-operations": "https://aka.doubaocdn.com/s/llSrbUQUJJ",
    "seo": "https://aka.doubaocdn.com/s/SO5AFJM572",
    "skill-authoring": "https://aka.doubaocdn.com/s/hoOYuqyMRI",
    "social-media": "https://aka.doubaocdn.com/s/IAMjwy8AUE",
    "spreadsheet-processing": "https://aka.doubaocdn.com/s/AhrdvTOsPS",
    "supply-chain": "https://aka.doubaocdn.com/s/2vYgxmLSlU",
    "test-automation": "https://aka.doubaocdn.com/s/Capy7JYnvV",
    "testing": "https://aka.doubaocdn.com/s/MNQS25LGg6",
    "version-control": "https://aka.doubaocdn.com/s/aW1uEMfi9G",
    "web-scraping": "https://aka.doubaocdn.com/s/qq2IK1WX2T",
    "writing": "https://aka.doubaocdn.com/s/DXJK94VF3R",
}


def fetch(k, url):
    p = os.path.join(OUT, k + ".png")
    if os.path.exists(p) and os.path.getsize(p) > 20000:
        return p
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = urllib.request.urlopen(req, timeout=60).read()
    with open(p, "wb") as f:
        f.write(data)
    return p


def main():
    import sys
    sys.path.insert(0, BUILD)
    from skills_build import CATS
    names = {k: v[0] for k, v in CATS.items()}
    ok, bad = 0, []
    for k, u in URLS.items():
        try:
            fetch(k, u)
            ok += 1
        except Exception as e:
            bad.append((k, str(e)[:60]))
    print("下载", ok, "失败", bad)

    # 拼总览：8 列
    TW, TH, LBL, PAD = 238, 150, 26, 10
    cols = 8
    keys = sorted(URLS)
    rows = (len(keys) + cols - 1) // cols
    W = cols * (TW + PAD) + PAD
    H = rows * (TH + LBL + PAD) + PAD
    sheet = Image.new("RGB", (W, H), (13, 13, 16))
    d = ImageDraw.Draw(sheet)
    try:
        fb = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 15)
        fs = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 20)
    except Exception:
        fb = fs = ImageFont.load_default()
    d.text((PAD + 4, 6), f"AAS 技能库 · {len(keys)} 张分类主题图", font=fs, fill=(255, 255, 255))
    for idx, k in enumerate(keys):
        r, c = divmod(idx, cols)
        x = PAD + c * (TW + PAD)
        y = PAD + 22 + r * (TH + LBL + PAD)
        p = os.path.join(OUT, k + ".png")
        if not os.path.exists(p):
            continue
        im = Image.open(p).convert("RGB").resize((TW, TH), Image.LANCZOS)
        sheet.paste(im, (x, y))
        d.rectangle([x, y + TH, x + TW, y + TH + LBL], fill=(20, 20, 24))
        label = names.get(k, k)
        d.text((x + 8, y + TH + 5), label, font=fb, fill=(240, 240, 245))
    out = os.path.join(BUILD, "cats-sheet.jpg")
    sheet.save(out, quality=88)
    print("总览", out, sheet.size, os.path.getsize(out) // 1024, "KB")


if __name__ == "__main__":
    main()
