"""HANDLE-LOOK: old against new on the bow, handle down and folded, seen from behind as in Gabriel's picture -> docs/cards/HANDLE-LOOK_soft_edges.png (and scratch/look/pic_*.png).
Bow parts: the twin's CAD meshes; handle: the saved parts, places read in his assembly; new shapes from scratch/look/*_new.stl.  Run: python docs/handles/look/picture.py"""
import json
import sys
from pathlib import Path

import numpy as np
import pyvista as pv
import trimesh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
L = ROOT / "scratch/look"
sys.path[:0] = [str(ROOT / "docs/handles/fold/grip_a"), str(ROOT / "docs/handles/fold")]
PX = json.loads((L / "px2_after.json").read_text())["Preload"]
PLACE = json.loads((L / "places_new.json").read_text())
ALU, DARK, WOOD, STEEL = "#c3c9d1", "#8d949d", "#8a5a36", "#23262b"
SHOW = {"HandleMiddle-1": ("HandleMiddle", ALU), "HandleLeft-1": ("HandleLeft", ALU), "HandleRight-1": ("HandleRight", ALU), "HandleCheekLeft-1": ("HandleCheekLeft", WOOD), "HandleCheekRight-1": ("HandleCheekRight", WOOD), "HandleBowPiece-1": ("HandleBowPiece", ALU),
        "HandleKey-1": ("HandleKey", ALU), "HandleLever-1": ("HandleLever", ALU), "HandleLinkLong-1": ("HandleLinkLong_Left", ALU), "HandleLinkLong-2": ("HandleLinkLong_Right", ALU), "HandleLinkShort-1": ("HandleLinkShort", ALU), "HandleBoneLeft-1": ("HandleBoneLeft", ALU), "HandleBoneRight-1": ("HandleBoneRight", ALU),
        "HandleWoodLeft-1": ("HandleWoodLeft", WOOD), "HandleWoodRight-1": ("HandleWoodRight", WOOD), "HandleWoodMiddle-1": ("HandleWoodMiddle", WOOD), "HandlePinLong-1": ("HandlePinLong", DARK), "HandlePinLong-2": ("HandlePinLong", DARK), "HandlePinShort-1": ("HandlePinShort", DARK), "HandlePinShort-2": ("HandlePinShort", DARK)}
NEWS = {"HandleBowPiece": "bow_new", "HandleLever": "HandleLever_new", "HandleBoneLeft": "HandleBoneLeft_new", "HandleBoneRight": "HandleBoneRight_new", "HandleMiddle": "HandleMiddle_new", "HandleKey": "HandleKey_new"}


LABELS = [((632, 478), (802, 428), "Bow block\n(holds the handle\non the bow)"), ((1124, 392), (1088, 425), "Links\n(let it fold)"), ((1094, 512), (1048, 572), "Handle halves\n(metal of\nthe grip)"),
          ((632, 684), (868, 834), "Inner corner\nby middle bolt:\nnow round")]


def at(t):
    m = np.eye(4)
    m[:3, :3], m[:3, 3] = np.array(t[:9]).reshape(3, 3).T, np.array(t[9:12]) * 1e3
    return m


OUT = {"M6x16#1", "M6x16#2", "M6x16#3", "M4x30#1", "M4x30#3", "M4x30#5"}                        # the twin's screws of the secondary handle that is gone


ASM = at(PX["A. Handles-1"])


def screw(x):
    """M6 socket head on its seat, in the bow piece's axes, along x"""
    c = pv.Cylinder(center=(x + 3, 0, 0), direction=(1, 0, 0), radius=5, height=6, resolution=96).triangulate().clean()
    h = pv.Cylinder(center=(x + 5, 0, 0), direction=(1, 0, 0), radius=2.9, height=5, resolution=6).triangulate().clean()
    return c.boolean_difference(h) if c.n_points else c


def bow():
    import interface as I
    return {n: m for n, m in I.bow().items() if "andle" not in n and n not in OUT}


def scene(p, new, pose, B):
    for m in B:
        p.add_mesh(m, color=ALU, smooth_shading=True, split_sharp_edges=True, feature_angle=25, specular=.25)
    for k, (f, c) in SHOW.items():
        g = NEWS.get(f)
        g = L / f"{g}.stl" if new and g and (L / f"{g}.stl").exists() else L / f"{f}.view.stl"
        m = pv.wrap(trimesh.load(g)).clean()
        m = m.transform(ASM @ at(PLACE[pose][k]), inplace=False)
        p.add_mesh(m, color=c, smooth_shading=True, split_sharp_edges=True, feature_angle=20, specular=.3)
        p.add_mesh(m.extract_feature_edges(28, boundary_edges=False, manifold_edges=False, non_manifold_edges=False), color="#2a2d31", line_width=1.4)
    T = ASM @ at(PLACE[pose]["HandleBowPiece-1"])
    for y in (0, 15, -15):
        s = screw(10.0 if not new or not y else 9.15).translate((0, y, 0), inplace=False).transform(T, inplace=False)
        p.add_mesh(s, color=STEEL, smooth_shading=True, split_sharp_edges=True, specular=.4)


def shot(new, pose, B, cam, zoom, size):
    p = pv.Plotter(off_screen=True, window_size=size)
    p.set_background("white")
    scene(p, new, pose, B)
    p.enable_anti_aliasing("ssaa")
    p.camera_position = cam
    p.camera.view_angle = 24
    p.camera.zoom(zoom)
    return p.screenshot(return_img=True)


def main():
    from PIL import Image, ImageDraw, ImageFont
    B = [pv.wrap(m) for m in bow().values()]
    c = (ASM @ at(PLACE["Down"]["HandleBowPiece-1"]) @ [12, 0, -6, 1])[:3]
    views = {"Down": ((-150, 48, 92), 1.0), "Folded": ((-150, 48, 92), 1.0)}
    im = {}
    for pose, (d, z) in views.items():
        for new in (False, True):
            im[pose, new] = Image.fromarray(shot(new, pose, B, [tuple(c + np.array(d, float)), tuple(c), (0, 0, 1)], z, (900, 760)))
            im[pose, new].save(L / f"pic_{pose}_{'new' if new else 'old'}.png")
    W, H, TOP, ROW = 620, 523, 96, 40
    card = Image.new("RGB", (2 * W, TOP + 2 * (H + ROW)), "white")
    d = ImageDraw.Draw(card)
    f = lambda z, b=False: ImageFont.truetype("C:/Windows/Fonts/" + ("segoeuib.ttf" if b else "segoeui.ttf"), z)
    d.text((W, 30), "Folding handle: edges are now soft", font=f(38, True), fill="#1b1e22", anchor="mm")
    for i, t in enumerate(("OLD", "NEW")):
        d.text((W * i + W // 2, 74), t, font=f(28, True), fill=("#8a8f96", "#1d6fb8")[i], anchor="mm")
    for r, pose in enumerate(("Down", "Folded")):
        for i in (0, 1):
            card.paste(im[pose, bool(i)].resize((W, H), Image.LANCZOS), (W * i, TOP + r * (H + ROW)))
        d.text((W, TOP + r * (H + ROW) + H + 16), ("Handle down", "Handle folded")[r], font=f(24), fill="#1b1e22", anchor="mm")
    for (x, y), (u, v), t in LABELS:
        w = d.multiline_textbbox((x, y), t, font=f(21), spacing=2, anchor=None)
        d.line([(min(max(u, w[0]), w[2]), w[3] + 4 if v > y else w[1] - 4), (u, v)], fill="#c0392b", width=3)
        d.ellipse([u - 5, v - 5, u + 5, v + 5], fill="#c0392b")
        d.rounded_rectangle([w[0] - 7, w[1] - 5, w[2] + 7, w[3] + 6], 6, fill="white", outline="#c0392b", width=2)
        d.multiline_text((x, y), t, font=f(21), fill="#1b1e22", spacing=2)
    for r in (0, 1):
        d.line([(W, TOP + r * (H + ROW)), (W, TOP + r * (H + ROW) + H)], fill="#d4d8dd", width=2)
    card.save(ROOT / "docs/cards/HANDLE-LOOK_soft_edges.png", optimize=True)


if __name__ == "__main__":
    main()
