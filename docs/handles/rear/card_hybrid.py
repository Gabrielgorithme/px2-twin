"""today, A and the hybrid in the bow's own colours, from his view and from behind, and a large close-up across the seam -> docs/cards/HANDLE-REAR-LOOK_hybrid.png"""
import sys
sys.path.insert(0, "docs/handles/rear")
from PIL import Image, ImageDraw, ImageFont
import view
from sheet import scene_of

W, H, T = 620, 540, 54
F = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 30)
BIG = 3 * W - 6, 1150
c = Image.new("RGB", (3 * W, 2 * (H + 6) + 2 * T + BIG[1]), "white")
d = ImageDraw.Draw(c)
plain = view.color
for i, (n, t) in enumerate((("now", "Today"), ("flow", "A"), ("hybrid", "Hybrid"))):
    view.color = (lambda q, code: "#222222" if q.startswith("HandleSeal") else plain(q, code)) if n == "flow" else plain      # A as it was shown
    o = scene_of(n)
    for j, v in enumerate(("his", "mark4")):
        c.paste(Image.fromarray(view.shot(o, v, False, (W - 6, H))), (i * W, T + j * (H + 6)))
    d.text((i * W + 12, 8), t, fill="black", font=F)
y = T + 2 * (H + 6)
d.text((12, y + 6), "Hybrid, close, across the seam", fill="black", font=F)
c.paste(Image.fromarray(view.shot(o, ((-372, 128, -62), (-303, 13, -3), (0, 0, 1), 17), False, BIG)), (0, y + T))
c.save("docs/cards/HANDLE-REAR-LOOK_hybrid.png")
