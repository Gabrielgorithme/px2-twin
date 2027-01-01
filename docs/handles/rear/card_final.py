"""today and final (smoothed wood, soft strip), bow's colours, his view, from behind, folded; below, the strip in its seat with the handle above taken off -> docs/cards/HANDLE-REAR-LOOK_final.png. Simulated geometry."""
import sys
sys.path.insert(0, "docs/handles/rear")
from PIL import Image, ImageDraw, ImageFont
import view
from kin import kind, where
from sheet import scene_of

W, H, T = 1000, 780, 56
F = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 32)
c = Image.new("RGB", (2 * W + 8, 4 * (H + T)), "white")
d = ImageDraw.Draw(c)
rows = (("handle down", "his", False), ("close, from behind", "close", False), ("folded", "his", True))
for i, (n, t) in enumerate((("now", "Today"), ("keep_soft", "New"))):
    o = view.fine(scene_of(n)) if n != "now" else view.fine(scene_of(n), ("now",))
    for j, (k, v, up) in enumerate(rows):
        M = {a: where(kind(a), 1.0) for a in o} if up else None
        d.text((i * (W + 8) + 12, j * (H + T) + 6), f"{t}, {k}", fill="black", font=F)
        c.paste(Image.fromarray(view.shot(o, v, False, (W, H), M)), (i * (W + 8), j * (H + T) + T))
b = {k: q for k, q in o.items() if kind(k) == "handle"}
y = 3 * (H + T)
d.text((12, y + 6), "The soft strip in its seat (upper part hidden)", fill="black", font=F)
d.text((W + 20, y + 6), "The same, wood off too", fill="black", font=F)
for i, s in enumerate((b, {k: q for k, q in b.items() if "Wood" not in k})):
    c.paste(Image.fromarray(view.shot(s, ((-345, 95, 45), (-298, 6, -4), (0, 0, 1), 15), False, (W, H))), (i * (W + 8), y + T))
c.save("docs/cards/HANDLE-REAR-LOOK_final.png")
