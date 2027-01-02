"""Before / after from shots.py's SolidWorks pictures (argument: their folder) -> docs/cards/TENS-BAR-CAD_before_after.png"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

S, W, H = Path(sys.argv[1]), 595, 420
im = Image.new("RGB", (2 * W + 30, 2 * H + 140), "white")
q = ImageDraw.Draw(im)
f = lambda n, b="": ImageFont.truetype(f"C:/Windows/Fonts/segoeui{b}.ttf", n)  # noqa: E731
for j, (t, name) in enumerate((("before", "Before: 78.7 g"), ("after", "Now in your CAD: 51.5 g"))):
    q.text((10 + j * (W + 10) + W / 2, 30), name, font=f(30, "b"), fill="#1b4f8a", anchor="mm")
    for i, (n, box) in enumerate((("bow", (400, 180, 1110, 681)), ("under", (130, 20, 1190, 760)))):
        a = Image.open(S / f"shot_{t}_{n}.bmp").convert("RGB").crop(box)
        a.thumbnail((W, H), Image.LANCZOS)
        im.paste(a, (10 + j * (W + 10) + (W - a.width) // 2, 60 + i * (H + 10) + (H - a.height) // 2))
q.text((im.width / 2, im.height - 36), "Cable bar: on the bow, and alone from below", font=f(24), fill="#444", anchor="mm")
im.save("docs/cards/TENS-BAR-CAD_before_after.png", optimize=True)
