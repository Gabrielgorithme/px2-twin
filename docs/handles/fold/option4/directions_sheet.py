"""HANDLE-DESIGN-4: today's rear end beside the two directions not taken, small -> pictures/directions.png"""
from PIL import Image, ImageDraw, ImageFont

import shapes as S

O, T = S.HERE / "pictures", S.I.ROOT / "scratch" / "opt4"
cells = [(O / "today_rear34.png", "today"), (O / "rear34_down.png", "Bolster (chosen)"),
         (T / "skeleton" / "rear34_down.png", "Skeleton: all metal"), (T / "axe" / "rear34_down.png", "Tool handle: all wood")]
w, h = 520, 440
im, f = Image.new("RGB", (w * 4, h + 44), (244, 245, 246)), ImageFont.truetype("arial.ttf", 26)
for i, (p, s) in enumerate(cells):
    q = Image.open(p).convert("RGB")
    k = h / q.height
    q = q.resize((round(q.width * k), h), Image.LANCZOS)
    im.paste(q.crop(((q.width - w) // 2, 0, (q.width - w) // 2 + w, h)), (i * w, 0))
    ImageDraw.Draw(im).text((i * w + w / 2, h + 20), s, fill="#222", font=f, anchor="mm")
im.quantize(200).save(O / "directions.png", optimize=True)
