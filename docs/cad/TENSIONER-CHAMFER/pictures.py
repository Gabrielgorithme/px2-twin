"""Pictures for Gabriel, in the renderer and light of the handle pictures (C:/PX2work/scratch/handle_pics/s12.py), from the saved part:
    python docs/cad/TENSIONER-CHAMFER/pictures.py Tensioner_saved.step      -> cad_old_new.png, cad_whole_bow.png"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEP = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(HERE.parent / "DRYFIRE-PARTS-CAD"))
from compare import surface  # noqa: E402

PICS = Path("C:/PX2work/scratch/handle_pics")
os.chdir(PICS)
sys.path.insert(0, str(PICS))
import s12 as S  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

np, trimesh = S.np, S.trimesh
TURN = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)          # part frame -> frame B
SHIFT = np.array([-247.4868, -0.05, 23.0])


def in_b(m):
    v = m.vertices @ TURN.T + SHIFT
    m = trimesh.Trimesh(v, m.faces)
    m.merge_vertices()
    return m


def put(r, name, m, mat):
    q = S.smooth_shade(m, angle=0.35)
    r.add(name, q.vertices, q.faces, q.vertex_normals, "aluminium", "Tensioner", mat=mat, angle=20, col=None, edges=True)


def label(img, texts, w):
    im = Image.fromarray((np.clip(img, 0, 1) * 255 + .5).astype(np.uint8))
    d, f = ImageDraw.Draw(im), ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 44)
    for i, t in enumerate(texts):
        d.text((i * w + 30, 20), t, fill=(40, 46, 54), font=f)
    return im


new = in_b(surface(STEP, h=1.0, curv=72))
his = in_b(trimesh.load("C:/PX2work/main/data/cad_exports/2026-12-07_p2/meshes/Tensioner__Default.stl"))
today = in_b(surface(HERE.parent / "MOUNT-TAKEUP/Tensioner_hole.step", h=1.0, curv=72))
row = next(c for c in S.CAD if c["name"] == "Tensioner#1")
off = np.abs(np.r_[today.vertices.min(0), today.vertices.max(0)] - np.r_[row["v"].min(0), row["v"].max(0)]).max()
assert off < 0.12, off                                              # the same place as the bow's own Tensioner
AT = [-213.0, 0.0, 16.0]
with S.lock(), S.Rend() as r:
    for n, m in (("p0:", his), ("p1:", today), ("p2:", new)):
        put(r, n + "t", m, S.AL)
    W, H, rows = 900, 640, []
    for az, el, at, span in ((35, 38, AT, 122), (145, 38, AT, 122), (35, -38, AT, 122), (62, 40, [-196.0, 36.0, 19.0], 52)):
        L = {**S.LOOK, "at": at, "half": 60}
        rows.append(np.concatenate([S.comp(r.shot(W, H, S.cam(az, el, at, span, W, H, dist=500), f"^p{k}:", n=24, **L), S.ground(W, H)) for k in range(3)], 1))
    label(np.concatenate(rows, 0), ("Yours, 7 December", "Before", "Now in your CAD"), W).save(HERE / "cad_old_new.png")
    rest = [c for c in S.CAD if c is not row]
    S.CAD[:] = rest
    S.load(r, (0,))
    put(r, "b:Tensioner_new", new, None)
    put(r, "x:Tensioner_before", today, None)
    W, H, show = 1100, 1100, "^(b:|a:|h0:)"
    a = []
    c = S.fit(r, 150, 36, W, H, show, dist=800, roll=20)
    for s in ("^(b:(?!Tensioner_new)|x:|h0:)", "^(b:|h0:)"):
        a.append(S.comp(r.shot(W, H, c, s, n=32, **S.LOOK), S.ground(W, H)))
    label(np.concatenate(a, 1), ("Before", "Now"), W).save(HERE / "cad_whole_bow.png")
