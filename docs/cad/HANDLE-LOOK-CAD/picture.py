"""The handle's soft edges, old against new, from the saved CAD (STEP exports; places read in A. Handles) -> docs/cards/HANDLE-LOOK-CAD_soft_edges.png. Whole handle down, the middle screw's opening, the slot's mouth."""
import json
import sys
from pathlib import Path

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
from against import surface  # noqa: E402

C, E = ROOT / "scratch/cad", ROOT / "scratch/easy_cad"
P = json.loads((C / "places_after.json").read_text())["A. Handles|Down"]
ALU, WOOD, DARK = "#c3c9d1", "#8a5a36", "#6d747d"
EDITED = ("HandleBowPiece", "HandleBoneLeft", "HandleBoneRight", "HandleKey", "HandleLever")
REST = {"HandleMiddle-1": "HandleMiddle", "HandleLeft-1": "HandleLeft", "HandleRight-1": "HandleRight", "HandleLinkLong-1": "HandleLinkLong_Left", "HandleLinkLong-2": "HandleLinkLong_Right", "HandleLinkShort-1": "HandleLinkShort", "HandleWoodLeft-1": "HandleWoodLeft", "HandleWoodRight-1": "HandleWoodRight",
        "HandleWoodMiddle-1": "HandleWoodMiddle", "HandleCheekLeft-1": "HandleCheekLeft", "HandleCheekRight-1": "HandleCheekRight", "HandlePinLong-1": "HandlePinLong", "HandlePinLong-2": "HandlePinLong", "HandlePinShort-1": "HandlePinShort", "HandlePinShort-2": "HandlePinShort"}


def mesh(f):
    v = C / f"pic_{f.parent.name}_{f.stem}.vtp"
    if not v.exists():
        pv.wrap(surface(f)[0]).save(v)
    return pv.read(v)


def at(t):
    m = np.eye(4)
    m[:3, :3], m[:3, 3] = np.array(t[:9]).reshape(3, 3).T, np.array(t[9:12]) * 1e3
    return m


def shot(parts, pos, foc, up, scale, size):
    p = pv.Plotter(off_screen=True, window_size=size)
    p.set_background("white")
    for m, c in parts:
        p.add_mesh(m, color=c, smooth_shading=True, split_sharp_edges=True, feature_angle=18, specular=.35)
    p.enable_parallel_projection()
    p.camera_position = [pos, foc, up]
    p.camera.parallel_scale = scale
    p.camera.clipping_range = (1, 2000)
    p.enable_anti_aliasing("ssaa")
    im = Image.fromarray(p.screenshot(return_img=True))
    p.close()
    return im


def screw(x, y):                                                   # M6 socket head on its seat
    return pv.Cylinder(center=(x + 3, y, 0), direction=(1, 0, 0), radius=5, height=6, resolution=96)


rows = []
for tag in ("_old", "_his"):
    w = [(mesh(C / f"{n}{tag}.step").transform(at(P[n + "-1"]), inplace=False), ALU) for n in EDITED] + [(mesh(E / f"{f}.step").transform(at(P[k]), inplace=False), WOOD if "Wood" in f or "Cheek" in f else DARK if "Pin" in f else ALU) for k, f in REST.items()]
    b = mesh(C / f"HandleBowPiece{tag}.step")
    s = [(screw(10 if tag == "_old" else 9.15, y).transform(at(P["HandleBowPiece-1"]), inplace=False), DARK) for y in (15, -15)]
    c = np.array(at(P["HandleBowPiece-1"]) @ [18, 0, -8, 1])[:3]
    rows.append([shot(w + s, (400, 260, 170), (68, 0, -62), (0, 0, 1), 95, (760, 860)), shot([(b, ALU)], (170, 75, 190), (20, 0, 0), (0, 0, 1), 11, (600, 420)), shot([(b, ALU)], (300, 90, 120), (37, 0, -13), (0, 0, 1), 11, (600, 420))])
f = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", n)
F = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 40)
im = Image.new("RGB", (1400, 1960), "white")
q = ImageDraw.Draw(im)
q.text((30, 18), "Folding handle: sharp edges are now soft (saved in the CAD)", font=F, fill="#111")
for i, (r, n) in enumerate(zip(rows, ("Old", "New"))):
    y = 90 + i * 930
    im.paste(r[0], (0, y))
    im.paste(r[1], (780, y + 30))
    im.paste(r[2], (780, y + 480))
    q.text((30, y + 6), n, font=F, fill="#b03a2e" if i == 0 else "#1e7d45")
    q.text((790, y), "Bow block (holds handle on bow): middle screw's opening", font=f(22), fill="#333")
    q.text((790, y + 450), "Bow block: mouth of the slot, from behind", font=f(22), fill="#333")
q.line((20, 1012, 1380, 1012), fill="#bbb", width=2)
im.save(ROOT / "docs/cards/HANDLE-LOOK-CAD_soft_edges.png", optimize=True)
