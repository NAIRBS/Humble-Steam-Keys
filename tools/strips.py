"""Combine each game's cover and up to 3 screenshots into one image strip: site/s/<appid>.jpg.

Input: the raw images fetch.py saves in site/img/ (not committed).
Layout: cover 560x262 on top, then each screenshot at 560x315. The page relies on these sizes.
Needs Pillow: pip install pillow
"""
import sys
from pathlib import Path
from PIL import Image

W, H0, HS = 560, 262, 315
root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
img, out = root / "site/img", root / "site/s"
out.mkdir(parents=True, exist_ok=True)
n = 0
for h in img.glob("*.jpg"):
    if "_" in h.stem:
        continue
    parts = [Image.open(h).convert("RGB").resize((W, H0), Image.LANCZOS)]
    for i in (1, 2, 3):
        f = img / f"{h.stem}_{i}.jpg"
        if f.exists():
            parts.append(Image.open(f).convert("RGB").resize((W, HS), Image.LANCZOS))
    strip = Image.new("RGB", (W, H0 + HS * (len(parts) - 1)))
    y = 0
    for p in parts:
        strip.paste(p, (0, y))
        y += p.height
    strip.save(out / f"{h.stem}.jpg", "JPEG", quality=70, optimize=True, progressive=True)
    n += 1
print(n, "strips written")
