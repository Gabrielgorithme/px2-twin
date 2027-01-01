"""The three bars side by side from shots.py's SolidWorks pictures (argument: their folder) -> docs/cards/TENS-TIP-CONFIG_three.png"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

S, W, H = Path(sys.argv[1]), 470, 560
im = Image.new("RGB", (3 * W + 40, H + 150), "white")
q = ImageDraw.Draw(im)
f = lambda n, b="": ImageFont.truetype(f"C:/Windows/Fonts/segoeui{b}.ttf", n)  # noqa: E731
q.text((im.width / 2, 34), "Cable bar: three tips to swap in SolidWorks", font=f(36, "b"), fill="#111", anchor="mm")
for i, (n, t) in enumerate((("today", "Default (today)"), ("clean", "Tip B clean"), ("fusion", "Tip B Fusion"))):
    a = Image.open(S / f"{n}.bmp").convert("RGB")
    k = H / 980                                                   # the last rows are the window's frame
    a = a.crop((350, 0, 350 + round(W / k), 980)).resize((W, H), Image.LANCZOS)
    im.paste(a, (10 + i * (W + 10), 105))
    q.text((10 + i * (W + 10) + W / 2, 82), t, font=f(28, "b"), fill="#1b4f8a", anchor="mm")
q.text((im.width / 2, H + 128), "Shape only. Strength of the two new ones is not checked.", font=f(23), fill="#444", anchor="mm")
im.save("docs/cards/TENS-TIP-CONFIG_three.png", optimize=True)
