"""today and the three shapes in the bow's own colours, from his view and from behind -> docs/cards/HANDLE-REAR-LOOK_shapes.png"""
import sys
sys.path.insert(0, "docs/handles/rear")
from PIL import Image, ImageDraw, ImageFont
from sheet import scene_of
from view import shot

W, H, T = 620, 540, 54
F = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 30)
c = Image.new("RGB", (4 * W, 2 * (H + 6) + T), "white")
d = ImageDraw.Draw(c)
for i, (n, t) in enumerate((("now", "Today"), ("flow", "A: one round line"), ("wedge", "B: straight line"), ("slim", "C: round ends, metal band"))):
    o = scene_of(n)
    for j, v in enumerate(("his", "mark4")):
        c.paste(Image.fromarray(shot(o, v, False, (W - 6, H))), (i * W, T + j * (H + 6)))
    d.text((i * W + 12, 8), t, fill="black", font=F)
c.save("docs/cards/HANDLE-REAR-LOOK_shapes.png")
