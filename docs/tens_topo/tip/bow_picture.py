"""From the repo, with PYTHONPATH=. : python docs/tens_topo/tip/bow_picture.py [swell]   (swell: the drawn tip beside Fusion's B, -> docs/cards/TENS-TOPO_tip_clean.png)
The arm tips on the whole bow (twin meshes of 1 January), knob and cable on. Rows: cut corners, clean kite, A, B, C."""
import json
import sys, numpy as np, pyvista as pv, trimesh, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import Polygon
from docs.tens_topo import fit as F
from docs.dryfire.knob_look import picture as Q
from tools.fe.twin import part_mesh
SETS = "px2_2027-01-01"
F.J.SHAPES.setdefault("facet", "docs/tens_topo/result/Tensioner_facet.step")
U = np.array([0.7533, 0.6577, 0]); W = np.array([-0.6577, 0.7533, 0]); AX = np.array([-190.487, 38.5, 0]); M = np.array([1, -1, 1])
tie, _ = F.surface("tie"); cut, _ = F.surface("facet")
def mirror(t): 
    q = t.copy(); q.vertices = q.vertices * M; q.invert(); return q
def kite():
    """Quick solid, for the look only: Fusion's outline with straight sides, flat below, one smooth ramp up to the arm."""
    o = Polygon([(-21.6, -9.9), (-8, -13.6), (-3, -13.4), (11, -3.2), (11, 3.2), (-3, 13.4), (-8, 13.6), (-21.6, 4.6)]).buffer(-3).buffer(3, quad_segs=24)
    ring = lambda q, z: np.c_[np.array(q.exterior.coords), np.full(len(q.exterior.coords), z)]
    s = trimesh.convex.convex_hull(np.vstack([ring(o.buffer(-.8), 9), ring(o, 9.8), ring(o, 22.9), ring(o.buffer(-.8), 23.7)]))
    s = s.slice_plane([-21.0, 0, 0], [1, 0, 0], cap=True)
    a = np.linspace(0, 2 * np.pi, 180, endpoint=False); disc = lambda r, z: np.c_[r * np.cos(a), r * np.sin(a), 0 * a + z]
    hull = lambda *p: trimesh.convex.convex_hull(np.vstack(p))
    for c in (hull(disc(15, 19), disc(21.5, 24.0)), hull(disc(6.5, 13.4), disc(6.5, 20)), hull(disc(3.2, 8), disc(3.2, 14)), hull(disc(7.8, 8), disc(3.2, 12.6))): s = s.difference(c, engine="manifold")
    v = s.vertices; s.vertices = AX + v[:, :1] * U + v[:, 1:2] * W + v[:, 2:] * np.array([0, 0, 1]); s.fix_normals(); return s
mid = pv.wrap(tie)
for n in (U, U * M): mid = mid.clip(normal=tuple(n), origin=tuple(AX * np.where(n == U, 1, 1) * (1 if n[1] > 0 else M) - 21.02 * n))
mid = mid.extract_surface()
def tip(t, smooth=True):
    return [(pv.wrap(x).smooth_taubin(n_iter=12, pass_band=.08) if smooth else pv.wrap(x), Q.BAR) for x in (t, mirror(t))]
def load(f):
    t = trimesh.load(str(F.J.REPO / f"docs/tens_topo/tip/fusion/tip_{f}.stl")); t.merge_vertices(); return t
S = [("Cut corners", "your last pick", [(pv.wrap(cut), Q.BAR)]), ("Kite, clean", "quick sketch of A and B\nwith simple faces", [(mid, Q.BAR)] + tip(kite(), False)), ("A", "free shape,\ncan't be milled as is", [(mid, Q.BAR)] + tip(load("01_unrestricted_7075_it18"))),
     ("B", "for your mill, curved", [(mid, Q.BAR)] + tip(load("02_3axis_7075_it18"))), ("C", "for your mill, flat steps", [(mid, Q.BAR)] + tip(load("03_25axis_7075_it40")))]
OUT, FOOT = "TENS-TOPO_tips_on_bow.png", "Shapes only. Strength is checked after you pick."
if "swell" in sys.argv:
    F.J.SHAPES.setdefault("swell", "docs/tens_topo/result/Tensioner_swell.step")
    S = [("B", "as Fusion\nleft it", S[3][2]), ("B, clean", "redrawn with\nsmooth curves", [(pv.wrap(F.surface("swell", 0.4)[0]), Q.BAR)])]
    OUT, FOOT = "TENS-TOPO_tip_clean.png", "Shape only. Strength is checked after your yes."
names = [p["node"] for p in json.load(open(Q.M.G.REPO / f"data/meshes/{SETS}/parts.json", encoding="utf-8"))["parts"]]
base = [(part_mesh(n, SETS), Q.ALU if n.startswith("CableKnob") else Q.tint(n)) for n in names if not n.startswith(("Tensioner#", "LoadCable"))]
base += [q for s in (1, -1) for q in Q.cable(s, 16.6, 21.0, 23.5)]
V = [((-20., 190., 250.), (-188., 8., 12.), 1.35), ((-60., 120., 130.), (-193., 30., 14.), 2.3), ((-110., 190., -170.), (-195., 24., 12.), 1.9)]
if __name__ == "__main__":
    n = len(S)
    H = 410 * n + 110
    fig = plt.figure(figsize=(17, H / 100), facecolor=Q.BG)
    for j, h in enumerate(("On the bow", "Close", "From below")):
        fig.text(.15 + .283 * (j + .5), 1 - 32 / H, h, ha="center", va="center", fontsize=25, weight="bold", color=Q.INK)
    for i, (name, sub, own) in enumerate(S):
        y = 1 - (65 + 410 * (i + 1)) / H
        fig.text(.075, y + 248 / H, name, ha="center", va="center", fontsize=25, weight="bold", color=Q.INK)
        fig.text(.075, y + 190 / H, sub, ha="center", va="top", fontsize=15, color=Q.INK)
        for j, (c, a, z) in enumerate(V):
            ax = fig.add_axes([.15 + .283 * j, y + 4 / H, .28, 402 / H])
            ax.axis("off")
            ax.imshow(Q.shot(base + own, [c, a, (0, 0, 1)], (900, 760), z), aspect="auto")
    fig.text(.5, 20 / H, FOOT, ha="center", fontsize=16, color=Q.INK)
    fig.savefig(F.J.REPO / "docs/cards" / OUT, dpi=100, facecolor=Q.BG)
    print("ok")
