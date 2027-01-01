"""SCREW-HEADS-CAD: picture_sw.py's pictures, before over after -> docs/cards/SCREW-HEADS-CAD_before_after.png"""
from PIL import Image, ImageDraw, ImageFont

D = "C:/PX2work/sw_jobs/SCREW-HEADS-CAD/pic/"
F = lambda s: ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", s)  # noqa: E731
W, H, G, T = 820, 500, 20, 60
im = Image.new("RGB", (2 * W + 3 * G, 2 * (H + T) + 110), "white")
d = ImageDraw.Draw(im)
for i, (v, box, name) in enumerate((("left", (330, 125, 1150, 625), "Limb holders (left side; the right is the same)"), ("body", (400, 190, 892, 490), "Front of the bow's body"))):
    d.text((G + i * (W + G), 14), name, fill="black", font=F(30))
    for j, (t, label) in enumerate((("old", "Before"), ("new", "After: heads level with the metal"))):
        y = 64 + j * (H + T)
        im.paste(Image.open(D + f"{t}_{v}.bmp").convert("RGB").crop(box).resize((W, H)), (G + i * (W + G), y + 42))
        d.text((G + i * (W + G), y), label, fill=(70, 70, 70), font=F(26))
im.save("docs/cards/SCREW-HEADS-CAD_before_after.png", optimize=True)
