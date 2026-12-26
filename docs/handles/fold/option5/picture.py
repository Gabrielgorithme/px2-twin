"""HANDLE-DESIGN-5: Gabriel's one picture, the handle down and folded on the bow; beside it, for the design page, a close-up of the finish (his knurl and the faded one).

Run after bodies.py and "knurl.py draw": C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/option5/picture.py [--draw]
-> docs/cards/HANDLE-DESIGN-5_handle.png, finish.png here
"""
import sys

from PIL import Image, ImageDraw, ImageFont

import bodies as S
from links import I

sys.path.insert(0, str(I.ROOT / "docs" / "handles" / "fold"))
import render as V  # noqa: E402

OUT = S.W / "pic"
g = I.g(70, 18)
V.CAMS["o5"] = {"target": [-330, 6, -45], "dir": [-0.62, 0.70, 0.35], "dist": 640, "fov": 25}
V.CAMS["o5_near"] = {"target": [g[0], 13, g[1]], "dir": [-0.42, 0.88, 0.22], "dist": 260, "fov": 17}
V.SHOTS.update({"o5_all": ("o5", 0, False), "o5_near": ("o5_near", 0, False)})


def font(n):
    return ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", n)


def main():
    if "--draw" in sys.argv:
        for style, tag, shots in (("faded", "down", ["o5_all", "o5_near"]), ("faded", "folded", ["o5_all"]), ("his", "down", ["o5_near"])):
            V.render(S.W / style / f"{tag}.json", OUT / f"{style}_{tag}", only=shots, gif=False)
    im = lambda a, n: Image.open(OUT / a / f"{n}.png").convert("RGB")
    bg = (244, 245, 246)
    c = Image.new("RGB", (1600, 1290), bg)
    d = ImageDraw.Draw(c)
    ink = (34, 38, 44)
    d.text((40, 22), "Your wood handle on two metal bones", font=font(46), fill=ink)
    for x, a, t in ((0, "faded_down", "Down"), (800, "faded_folded", "Folded")):
        c.paste(im(a, "o5_all").crop((330, 100, 1330, 1000)).resize((800, 720), Image.LANCZOS), (x, 100))
        d.text((x + 40, 640), t, font=font(44), fill=ink)
    for x, a, t in ((0, "his_down", "Your ball-mill finish"), (800, "faded_down", "The same, fading out (shown above)")):
        c.paste(im(a, "o5_near").crop((200, 330, 1400, 870)).resize((790, 356), Image.LANCZOS), (x + 5, 920))
        d.text((x + 40, 850), t, font=font(38), fill=ink)
    c = c.resize((1280, 1032), Image.LANCZOS)
    split(c)


def split(c):
    from links import HERE
    for f, a in ((I.ROOT / "docs" / "cards" / "HANDLE-DESIGN-5_handle.png", (0, 0, 1280, 672)), (HERE / "finish.png", (0, 672, 1280, 1032))):
        c.crop(a).quantize(220, method=Image.Quantize.MEDIANCUT).save(f, optimize=True)
        print(f, f.stat().st_size // 1000, "kB")


if __name__ == "__main__":
    main()
