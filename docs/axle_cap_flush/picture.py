"""AXLE-CAP-FLUSH: today and the two flush ways to hold the axle, side by side, in the look of C:/PX2work/scratch/handle_pics/caps.py
(same view, same light; that folder's renderer and CAD export are used read only). The clamps are the one-piece ones in every panel, the solids as solved.
    python docs/axle_cap_flush/picture.py [full]      -> scratch/axle_cap_flush/try.png, or docs/cards/AXLE-CAP-FLUSH_options.png"""
import json
import sys
from pathlib import Path

import gmsh
import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
full = len(sys.argv) > 1
sys.argv = sys.argv[:1]
sys.path.insert(0, "C:/PX2work/scratch/handle_pics")
from s12 import BOLT, CAD, LOOK, MOVES, SCREW, Image, Rend, cam, comp, ground, lock, look, ready, trimesh  # noqa: E402
from trimesh.graph import smooth_shade  # noqa: E402

REF = json.loads((REPO / "data/cad_sync/reference.json").read_text(encoding="utf-8"))["parts"]
T = np.array(REF["LimbClamp"]["instances"][0]["transform"], float)
R, O, ZM = T[:9].reshape(3, 3), T[9:12], 23.4
N = 48 if full else 10
TITLES = (("Today", "The screws bend if you\nshoot without a bolt"), ("A   No cap, no screws", "One solid piece:\nholds, and the lightest"),
          ("B   Deeper cap", "Same screw size, held better,\nheads level with the face"))


def tess(f):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.occ.importShapes(str(f))
    gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", 1.0)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 60)
    gmsh.model.mesh.generate(2)
    tags, xyz, _ = gmsh.model.mesh.getNodes()
    tri = gmsh.model.mesh.getElementsByType(2)[1].reshape(-1, 3)
    gmsh.finalize()
    m = dict(zip(tags.astype(int), range(len(tags))))
    t = trimesh.Trimesh(xyz.reshape(-1, 3), [[m[int(a)] for a in q] for q in tri])
    trimesh.repair.fix_normals(t)
    return t


def heads():
    """two M3 socket heads 5.5 x 3 with their 2.5 hexagon, 0.05 under the cap's face (part frame)"""
    out = []
    for x in (3.493, 16.507):
        h = trimesh.creation.cylinder(2.75, 3.0, sections=72)
        k = trimesh.creation.cylinder(2.5 / 3**.5, 3.0, sections=6)
        k.apply_translation([0, 0, -1.6])
        h = trimesh.boolean.difference([h, k], engine="manifold")
        h.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))       # its open end to -y
        h.apply_translation([x, -7.6 - 7.55 + 0.05 + 1.5, -13.3])
        out.append(h)
    return out


def main():
    near = lambda c: c["v"][:, 1].min() > 0 and (c["asm"] == "A. Cam")  # noqa: E731
    gone = {c["name"] for c in CAD if near(c) and c["product"].startswith(("LimbClamp", "M4"))}
    cap = {c["name"] for c in CAD if near(c) and c["product"].startswith(("ExtLimbClamp", "M3x8"))}
    clamp = tess(REPO / "docs/limb_press/clamp_open.step")
    sets = {"t": [(clamp, None)], "c": [(tess(HERE / "closed.step"), None)], "s": [(tess(HERE / "sunk_clamp.step"), None), (tess(HERE / "sunk_cap.step"), None)] + [(h, SCREW) for h in heads()]}
    W = H = 900 if full else 450
    with lock(), Rend() as r:
        for c in CAD:
            if c["name"] in MOVES or c["name"].startswith(BOLT) or c["name"] in gone:
                continue
            v, f, n, ang = ready(c)
            r.add(("o:" if c["name"] in cap else "b:") + c["name"], v, f, n, c["cls"], c["product"], mat=SCREW if "M3x8" in c["name"] and c["name"] in cap else look(c), angle=ang, col=None, edges=True)
        for k, L in sets.items():
            for i, (m, mt) in enumerate(L):
                for up in (True, False):
                    q = m.copy()
                    q.vertices = q.vertices @ R + O
                    if not up:
                        q.vertices = q.vertices * [1, 1, -1] + [0, 0, 2 * ZM]
                        q.faces = q.faces[:, ::-1]
                    q = smooth_shade(q, angle=.45)
                    r.add(f"{k}:{i}{up}", q.vertices, q.faces, q.vertex_normals, "aluminium" if mt is None else "steel", f"{k}{i}", mat=mt, angle=28, col=None, edges=True)
        c = cam(35, 25, (-65, 86, 22), 92, W, H, dist=420)
        ims = [comp(r.shot(W, H, c, s, n=N, **{**LOOK, "at": [-65, 88, 23], "half": 60}), ground(W, H)) for s in ("^(b:|o:|t:)", "^(b:|c:)", "^(b:|s:)")]
    from PIL import ImageDraw, ImageFont
    top = int(W * .24)
    im = Image.new("RGB", (3 * W, H + top), "white")
    im.paste(Image.fromarray((np.clip(np.concatenate(ims, 1), 0, 1) * 255 + .5).astype(np.uint8)), (0, top))
    d = ImageDraw.Draw(im)
    big, small = (ImageFont.truetype(f"C:/Windows/Fonts/{f}.ttf", int(W * k)) for f, k in (("segoeuib", .062), ("segoeui", .047)))
    for i, (t, q) in enumerate(TITLES):
        d.text((i * W + W * .035, W * .012), t, font=big, fill=(28, 32, 42))
        d.multiline_text((i * W + W * .035, W * .098), q, font=small, fill=(60, 66, 78), spacing=W * .004)
        if i:
            d.line([(i * W, 0), (i * W, H + top)], fill="white", width=max(2, W // 150))
    out = REPO / ("docs/cards/AXLE-CAP-FLUSH_options.png" if full else "scratch/axle_cap_flush/try.png")
    im.save(out)
    print(out)


main()
