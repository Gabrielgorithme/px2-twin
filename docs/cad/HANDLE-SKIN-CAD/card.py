"""The before / after picture, rows 1 to 4 SolidWorks' own images (picture_sw.py, stripes_sw.py), row 5 from the exact surfaces of its exports (docs/handles/skin/look.py, sets base and drawn) -> docs/cards/HANDLE-SKIN-CAD_before_after.png"""
import sys
sys.path.insert(0, "docs/handles/skin")
from look import shot
from PIL import Image, ImageDraw, ImageFont
F = lambda s, b=False: ImageFont.truetype("C:/Windows/Fonts/segoeui" + ("b" if b else "") + ".ttf", s)
ROWS = (("his", "On the bow, from behind"), ("close", "Closer"), ("spot", "The worst spot, under the crease"), ("spot_zebra", "Striped light in SolidWorks: waves in the stripes are waves in the skin. Small jags: its coarse display"), ("exact", "Same stripes worked out on the exact surface"))
W, H, P = 590, 380, 10
c = Image.new("RGB", (2 * W + 3 * P, 126 + 5 * (H + 44)), "white")
d = ImageDraw.Draw(c)
d.text((P + 4, 8), "The handle's clean skin, now in SolidWorks", fill="black", font=F(34, True))
for i, t in enumerate(("Before", "Now")):
    d.text((P + i * (W + P) + 4, 62), t, fill=("#555555", "#0a6b2d")[i], font=F(38, True))
for j, (v, t) in enumerate(ROWS):
    y = 122 + j * (H + 44)
    d.text((P + 4, y), t, fill="#222222", font=F(23))
    for i, n in enumerate(("old", "new")):
        m = shot(("base", "drawn")[i], "spot", ["stripe"], (W, H), 3)[0] if v == "exact" else Image.open(f"scratch/cad/pic/{n}_{v}.bmp").convert("RGB")
        k = H / m.height
        m = m.resize((round(m.width * k), H), Image.LANCZOS)
        x = (m.width - W) // 2
        if m.width < W:
            raise SystemExit("too narrow")
        c.paste(m.crop((x, 0, x + W, H)), (P + i * (W + P), y + 36))
c.save("docs/cards/HANDLE-SKIN-CAD_before_after.png", optimize=True)
