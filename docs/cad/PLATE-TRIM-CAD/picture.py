"""The middle plate's rear corner, before against after, from Gabriel's two views -> docs/cards/PLATE-TRIM-CAD_before_after.png.
Shapes: SolidWorks' own triangles of the CAD files (scratch/tess), at the places read in PX2.SLDASM (scratch/pic_T.json)."""
import json
import sys
from pathlib import Path

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
S = ROOT / "scratch"
T = json.loads((S / "pic_T.json").read_text())
F = json.loads((S / "tess/idx.json").read_text())
ALU, WOOD, DARK = "#c3c9d1", "#8a5a36", "#5d646d"


def mesh(f):
    a = np.load(f).astype(float)
    return pv.PolyData(a, np.hstack([np.full((len(a) // 3, 1), 3), np.arange(len(a)).reshape(-1, 3)]).ravel()).clean(tolerance=1e-4, absolute=True)


def scene(plate):
    out = []
    for n, v in T.items():
        if n.startswith(("A. Strings", "A. Riser", "A. Slider-1/A")) or "Arm" in n or "Midarm" in n or v["path"] not in F:  # the riser and arms stand in front
            continue
        m = np.eye(4)
        m[:3, :3], m[:3, 3] = np.array(v["T"][:9]).reshape(3, 3).T, np.array(v["T"][9:12]) * 1e3
        b = n.split("/")[-1]
        col = WOOD if "Wood" in b or "Cheek" in b else DARK if b[0] in "M0123456789" and not b.startswith("Mirror") or "Pin" in b else ALU
        g = mesh(plate if "SliderBody_MidPlate2-" in b else F[v["path"]])
        out.append((g.transform(m, inplace=False), "#e8a33d" if "--mark" in sys.argv and "SliderBody_MidPlate2-" in b else col))
    return out


def shot(parts, pos, foc, up, scale, size):
    p = pv.Plotter(off_screen=True, window_size=size)
    try:
        p.set_background("white")
        for m, c in parts:
            p.add_mesh(m, color=c, smooth_shading=True, split_sharp_edges=True, feature_angle=25, specular=.3)
        p.enable_parallel_projection()
        p.camera_position = [pos, foc, up]
        p.camera.parallel_scale = scale
        p.camera.clipping_range = (1, 3000)
        p.enable_anti_aliasing("ssaa")
        return Image.fromarray(p.screenshot(return_img=True))
    finally:
        p.close()


if __name__ == "__main__":
    W, H = 690, 560
    im = Image.new("RGB", (1400, 1275), "white")
    q = ImageDraw.Draw(im)
    big, mid = (ImageFont.truetype("C:/Windows/Fonts/segoeui%s.ttf" % b, s) for b, s in (("b", 38), ("", 26)))
    q.text((20, 14), "Middle plate (flat plate inside the handle): corner trimmed", font=big, fill="#111")
    for i, (t, pl, c) in enumerate((("Before", S / "tess/plate_old.npy", "#b03a2e"), ("After", next(f for p, f in F.items() if p.endswith("SliderBody_MidPlate2.SLDPRT")), "#1e7d45"))):
        sc = scene(pl)
        im.paste(shot(sc, (-300, 900, 0), (-300, 0, 0), (0, 0, 1), 26, (W, H)), (5 + i * 700, 120))
        im.paste(shot(sc, (-620, 560, 300), (-306, 8, 2), (0, 0, 1), 26, (W, H)), (5 + i * 700, 665))
        q.text((20 + i * 700, 72), t, font=big, fill=c)
    q.text((160, 84), "from the side", font=mid, fill="#555")
    q.text((20, 1228), "Lower row: from behind and above. Bow frame and arms hidden.", font=mid, fill="#555")
    for x0, y0, x1, y1 in ((250, 615, 440, 455), (150, 1130, 285, 1035)):       # the corner that stuck out
        a = np.array([x1 - x0, y1 - y0]) / np.hypot(x1 - x0, y1 - y0)
        n = np.array([-a[1], a[0]])
        e = np.array([x1, y1])
        q.line((x0, y0, *(e - 20 * a)), fill="#d62718", width=9)
        q.polygon([tuple(e), tuple(e - 32 * a + 17 * n), tuple(e - 32 * a - 17 * n)], fill="#d62718")
    im.save(ROOT / "docs/cards/PLATE-TRIM-CAD_before_after.png", optimize=True)
