"""The picture for Gabriel: today | new, his two views in the bow's colours, the worst spot, and the reflection stripes of both -> docs/cards/HANDLE-SKIN_clean.png. card.py SET"""
import sys
sys.path.insert(0, "docs/handles/skin")
S = sys.argv[1]
sys.argv = ["x"]
from PIL import Image, ImageDraw, ImageFont
from look import V, shot

F = lambda s, b=False: ImageFont.truetype("C:/Windows/Fonts/segoeui" + ("b" if b else "") + ".ttf", s)
ROWS = (("his", "lit2", 400, "On the bow, from behind"), ("close", "lit2", 400, "Closer"), ("spot", "lit2", 400, "The worst spot, under the crease"), ("spot", "stripe", 400, "Same spot with striped light: waves in the stripes are waves in the skin"))
W, P = 590, 10
H = 130 + sum(h + 44 for _, _, h, _ in ROWS) + 10
c = Image.new("RGB", (2 * W + 3 * P, H), "white")
d = ImageDraw.Draw(c)
d.text((P + 4, 8), "The handle's skin under the bow, drawn again from clean lines", fill="black", font=F(34, True))
for i, n in enumerate(("Today", "New")):
    d.text((P + i * (W + P) + 4, 66), n, fill=("#555555", "#0a6b2d")[i], font=F(40, True))
y = 126
for v, m, h, t in ROWS:
    d.text((P + 4, y), t, fill="#222222", font=F(25))
    for i, n in enumerate(("base", S)):
        c.paste(shot(n, v, [m], (W, h), 3)[0], (P + i * (W + P), y + 38))
    y += h + 44
c.save("docs/cards/HANDLE-SKIN_clean.png")
