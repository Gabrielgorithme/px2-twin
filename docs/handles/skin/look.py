"""Pictures per pixel from the exact normals of mesh.py: real colours, reflection stripes, bend map. look.py OUT.png set[,set] view[,view] mode[,mode] [zoom] ; rows = set x mode, columns = views
set: folder under scratch/skin/m; parts missing there come from base. mode: lit, lit2, lit3 (three lights), stripe, stripe2 (stripes the other way), bend. Simulated geometry."""
import pickle
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

M = Path("scratch/skin/m")
# (camera, aim, up, angle). his = docs/cards/HANDLE-REAR-LOOK_final.png row 1, close = row 2 (from behind), wood = its last row
V = {"his": ((-420, 110, -70), (-312, 12, 3), (0, 0, 1), 22), "close": ((-372, 128, -62), (-303, 15, -2), (0, 0, 1), 22), "wood": ((-278, 300, -14), (-297, 0, 3), (0, 0, 1), 6.5),
     "right": ((-372, -128, -62), (-303, -15, -2), (0, 0, 1), 22), "woodR": ((-278, -300, -14), (-297, 0, 3), (0, 0, 1), 6.5), "low": ((-330, 90, -110), (-300, 14, -4), (0, 0, 1), 20),
     "side": ((-290, 420, -50), (-290, 0, -58), (0, 0, 1), 25), "sideR": ((-290, -420, -50), (-290, 0, -58), (0, 0, 1), 25), "rear": ((-620, 90, -60), (-290, 0, -60), (0, 0, 1), 24), "front": ((40, 140, -70), (-280, 0, -55), (0, 0, 1), 24),
     "top": ((-300, 190, 190), (-275, 12, 8), (0, 0, 1), 20), "spot": ((-352, 105, -48), (-300, 16, 0), (0, 0, 1), 13), "frontup": ((-130, 190, 0), (-262, 18, 2), (0, 0, 1), 18)}
WOOD, BLACK, STEEL = ("HandleWood", "HandleCheek"), ("M2.5", "M3", "M4", "M5", "M6", "LoadCable", "HandleSeal"), ("HandlePin", "Dowel")


def colour(n):
    return (.50, .31, .17) if n.startswith(WOOD) else (.13, .14, .15) if n.startswith(BLACK) else (.70, .67, .62) if n.startswith(STEEL) else (.69, .72, .76)


@lru_cache(4)
def scene(name):
    o = {}
    for d in (["base"] if name != "base" else []) + [name]:
        for f in (M / d).glob("*.npz"):
            z = np.load(f)
            o[f.stem] = {k: z[k] for k in z.files}
    for n, (v, f) in pickle.load(open("scratch/rear/m/scene.pkl", "rb")).items():
        if n.split("#")[0] not in o and not n.startswith(("HandleMiddle", "SliderBody_MidPlate2")):
            o[n] = flat(v, f)
    k = pv.read("scratch/rear/m/MidPlate2.stl")
    v, f = np.asarray(k.points), k.regular_faces
    o["SliderBody_MidPlate2#1"], o["SliderBody_MidPlate2#2"] = flat(v, f), flat(v * [1, -1, 1], f[:, ::-1])
    k = pv.read("scratch/rear/keep_soft/HandleSeal.stl")
    o.setdefault("HandleSeal", flat(np.asarray(k.points), k.regular_faces))
    return o


def flat(v, f):
    """plain meshes: smooth within 25 degrees"""
    m = pv.PolyData.from_regular_faces(v, f).clean().compute_normals(split_vertices=True, feature_angle=25, consistent_normals=False, auto_orient_normals=False)
    return dict(X=np.asarray(m.points, float), N=np.asarray(m.point_data["Normals"], float), K=np.zeros(m.n_points), T=m.regular_faces, F=np.zeros(m.n_cells, int))


def buffer(o, v, size):
    """which triangle each pixel sees, then place, normal, bend worked out there"""
    c = V[v] if isinstance(v, str) else v
    names = list(o)
    at = np.cumsum([0] + [len(o[n]["X"]) for n in names])
    X, N, K = (np.concatenate([o[n][k] for n in names]) for k in "XNK")
    T = np.concatenate([o[n]["T"] + a for n, a in zip(names, at)])
    F = np.concatenate([o[n]["F"] + 1000 * i for i, n in enumerate(names)])
    i = np.arange(1, len(T) + 1)
    m = pv.PolyData.from_regular_faces(X - np.array(c[1]), T)
    m.cell_data["id"] = np.c_[i & 255, i >> 8 & 255, i >> 16 & 255].astype(np.uint8)
    p = pv.Plotter(off_screen=True, window_size=size)
    p.set_background("black")
    p.add_mesh(m, scalars="id", rgb=True, lighting=False, interpolate_before_map=False)
    p.camera_position = [tuple(np.subtract(c[0], c[1])), (0, 0, 0), c[2]]
    p.camera.view_angle = c[3]
    p.disable_anti_aliasing()
    im = p.screenshot(return_img=True).astype(int)
    p.close()
    t = im[..., 0] + (im[..., 1] << 8) + (im[..., 2] << 16) - 1
    eye, d = np.array(c[0], float), np.subtract(c[1], c[0]).astype(float)
    d /= np.linalg.norm(d)
    r = np.cross(d, c[2]); r /= np.linalg.norm(r); u = np.cross(r, d)
    W, H = size
    h = np.tan(np.radians(c[3] / 2))
    gx, gy = np.meshgrid((np.arange(W) + .5 - W / 2) / (H / 2) * h, (H / 2 - np.arange(H) - .5) / (H / 2) * h)
    ray = d + gx[..., None] * r + gy[..., None] * u
    hit = (t >= 0) & (t < len(T))
    q, R = T[t[hit]], ray[hit]
    a, e1, e2 = X[q[:, 0]], X[q[:, 1]] - X[q[:, 0]], X[q[:, 2]] - X[q[:, 0]]
    P = np.cross(R, e2); det = (e1 * P).sum(1); det = np.where(abs(det) < 1e-12, 1e-12, det)
    s = eye - a; b1 = (s * P).sum(1) / det; Q = np.cross(s, e1); b2 = (R * Q).sum(1) / det
    w = np.clip(np.c_[1 - b1 - b2, b1, b2], 0, 1); w /= w.sum(1)[:, None]
    n = (N[q] * w[..., None]).sum(1); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    n *= np.where((n * R).sum(1) > 0, -1, 1)[:, None]
    return dict(hit=hit, X=(X[q] * w[..., None]).sum(1), N=n, K=(K[q] * w).sum(1), F=F[t[hit]], R=R / np.linalg.norm(R, axis=1)[:, None], names=names, ax=(r, u, d), size=size)


SKIN = ("HandleBone", "HandleWood", "HandleCheek", "HandleLeft", "HandleRight", "HandleBowPiece")


def paint(g, mode):
    r, u, d = g["ax"]
    col = np.array([colour(n) for n in g["names"]])[g["F"] // 1000]
    sk = np.array([n.startswith(SKIN) for n in g["names"]])[g["F"] // 1000]
    wood = np.array([n.startswith(WOOD) for n in g["names"]])[g["F"] // 1000]
    n, R = g["N"], g["R"]
    m = R - 2 * (R * n).sum(1)[:, None] * n
    head = .25 + .75 * np.clip(-(n * d).sum(1), 0, 1)
    if mode.startswith("lit"):
        L = {"lit": (.5, .8), "lit2": (-.9, .25), "lit3": (.2, -.9)}[mode]
        l = -d * .75 + r * L[0] + u * L[1]; l /= np.linalg.norm(l)
        s = np.clip(.5 * head + .62 * np.clip((n * l).sum(1), 0, 1), 0, 1.2)
        g2 = np.clip((m * l).sum(1), 0, 1)
        out = np.clip(col * s[:, None] + (.16 * g2 ** 14 + .16 * g2 ** 60)[:, None], 0, 1)
    elif mode.startswith("stripe"):
        y = u if mode == "stripe" else r
        x = r if mode == "stripe" else u
        a = np.arctan2(m @ y, np.hypot(m @ d, m @ x))
        z = 1 / (1 + np.exp(-9 * np.sin(a * 22)))
        lo = np.where(wood[:, None], (.20, .10, .04), (.12, .14, .17)); hi = np.where(wood[:, None], (.93, .74, .54), (.96, .97, .98))
        out = np.where(sk[:, None], lo + (hi - lo) * z[:, None], (.78 * head)[:, None] * np.ones(3))
    else:
        t = np.clip(g["K"] / .15, -1, 1)[:, None]                    # blue hollow, red bulge, +- 0.15 1/mm
        c = np.where(t > 0, (1 - t) * .93 + t * np.array((.80, .10, .08)), (1 + t) * .93 - t * np.array((.08, .25, .75)))
        out = np.where(sk[:, None], c * (.6 + .4 * head)[:, None], (.78 * head)[:, None] * np.ones(3))
    im = np.full((*g["hit"].shape, 3), (.914, .922, .937))
    im[g["hit"]] = out
    F = np.full(g["hit"].shape, -1); F[g["hit"]] = g["F"] // 1000    # thin dark line where one part ends
    e = np.zeros(F.shape, bool)
    e[:, 1:] |= F[:, 1:] != F[:, :-1]; e[1:] |= F[1:] != F[:-1]
    im[e] *= .45
    return im


def shot(name, v, modes, size=(900, 780), ss=2, only=None):
    o = scene(name)
    if only:
        o = {k: q for k, q in o.items() if k.startswith(only)}
    g = buffer(o, v, (size[0] * ss, size[1] * ss))
    W, H = size
    return [Image.fromarray((paint(g, m).reshape(H, ss, W, ss, 3).mean((1, 3)) * 255).astype(np.uint8)) for m in modes]


if __name__ == "__main__":
    out, sets, vs, modes = sys.argv[1], *[a.split(",") for a in sys.argv[2:5]]
    W, H = (900, 780)
    c = Image.new("RGB", (W * len(vs), H * len(sets) * len(modes)))
    d = ImageDraw.Draw(c); f = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26)
    for i, v in enumerate(vs):
        for j, s in enumerate(sets):
            for k, im in enumerate(shot(s, v, modes)):
                y = H * (k * len(sets) + j)
                c.paste(im, (W * i, y)); d.text((W * i + 10, y + 6), f"{s} {modes[k]} {v}", fill="black", font=f)
    c.save(out)
