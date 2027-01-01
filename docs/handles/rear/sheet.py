"""pictures of the shapes: sheet.py OUT view[,view] name[,name] [code]   ("now" = today)"""
import sys
sys.path.insert(0, "docs/handles/rear")
from view import *  # noqa: F403
from PIL import Image, ImageDraw


def scene_of(n):
    o = load(None if n == "now" else f"scratch/rear/{n}")
    for k in [k for k in o if k.startswith("_plate")]:
        m = o.pop(k)
        o["SliderBody_MidPlate2_a#1"] = m
        r = m.copy(); r.points[:, 1] = -0.1 - r.points[:, 1]; o["SliderBody_MidPlate2_a#2"] = r.flip_faces()
    return o


if __name__ == "__main__":
    vs, ns, code = sys.argv[2].split(","), sys.argv[3].split(","), "code" in sys.argv
    W, H = (720, 640)
    c = Image.new("RGB", (W * len(vs), H * len(ns)), "white")
    for j, n in enumerate(ns):
        o = scene_of(n)
        for i, v in enumerate(vs):
            c.paste(Image.fromarray(shot(o, v, code, (W, H))), (i * W, j * H))
        ImageDraw.Draw(c).text((10, j * H + 8), n, fill="black", font_size=30)
    c.save(sys.argv[1])
