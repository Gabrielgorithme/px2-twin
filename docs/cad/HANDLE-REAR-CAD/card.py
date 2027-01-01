"""the before / after picture from SolidWorks' own images; last row: corner.py, from the exports -> docs/cards/HANDLE-REAR-CAD_before_after.png"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

R = Path(__file__).resolve().parents[3]
W, H, T = 1000, 545, 50
F = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 30)
rows = (("his", "handle down"), ("close", "close, from behind"), ("front", "from the front"), ("corner_close", "block behind the bow, low inner corner"))
c = Image.new("RGB", (2 * W + 8, 4 * (H + T)), "white")
d = ImageDraw.Draw(c)
for i, (n, t) in enumerate((("old", "Before"), ("new", "Now"))):
    for j, (v, k) in enumerate(rows):
        m = Image.open(next((R / "scratch/cad/pic").glob(f"{n}_{v}.*"))).convert("RGB")
        k2 = max(W / m.width, H / m.height)
        m = m.resize((round(m.width * k2), round(m.height * k2)), Image.LANCZOS)
        x, y = (m.width - W) // 2, (m.height - H) // 2
        d.text((i * (W + 8) + 12, j * (H + T) + 5), f"{t}, {k}" + (": R2" if (n, v) == ("new", "corner_close") else ""), fill="black", font=F)
        c.paste(m.crop((x, y, x + W, y + H)), (i * (W + 8), j * (H + T) + T))
c.save(R / "docs/cards/HANDLE-REAR-CAD_before_after.png", optimize=True)
