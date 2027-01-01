"""today and new, large, his view and from behind, bow's colours -> docs/cards/HANDLE-REAR-LOOK_new.png; the two laid on each other, changed pixels red -> scratch/rear/overlay.png"""
import sys
sys.path.insert(0, "docs/handles/rear")
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import view
from sheet import scene_of

W, H, T = 1180, 1050, 60
F = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 34)
c = Image.new("RGB", (2 * W + 8, 2 * (H + 8) + T), "white")
d = ImageDraw.Draw(c)
im = {}
for i, (n, t) in enumerate((("now", "Today"), ("keep", "New"))):
    o = scene_of(n)
    d.text((i * (W + 8) + 12, 8), t, fill="black", font=F)
    for j, v in enumerate(("his", "mark4")):
        im[n, v] = view.shot(o, v, False, (W, H))
        c.paste(Image.fromarray(im[n, v]), (i * (W + 8), T + j * (H + 8)))
c.save("docs/cards/HANDLE-REAR-LOOK_new.png")
g = []
for v in ("his", "mark4"):
    a, b = im["now", v].astype(int), im["keep", v].astype(int)
    m = np.abs(a - b).max(2) > 24
    q = (a * .5 + 100).clip(0, 255).astype(np.uint8)
    q[m] = (220, 30, 30)
    g.append(q)
    print(v, "changed pixels %", round(100 * m.mean(), 2))
Image.fromarray(np.hstack(g)).save("scratch/rear/overlay.png")
