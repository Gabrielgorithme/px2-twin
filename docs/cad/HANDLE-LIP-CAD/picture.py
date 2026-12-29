"""The hook's lip, old against new, cut through the middle of the saved parts (STEP exports, handle down) -> docs/cards/HANDLE-LIP-CAD_lip.png. True proportions: the round is only 0.04 mm high. The card in docs/cards is the new shape alone, all joints of the outline tangent (0.000 degrees, read from the STEP export).
Run: python docs/cad/HANDLE-LIP-CAD/picture.py <old HandleMiddle STEP> <percent before> <percent now>"""
import sys
from pathlib import Path

import gmsh
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
E = ROOT / "scratch/easy_cad"
MIDDLE = [0, -1, 0.00028, -236.79349, 1, 0, 0, 28.6024, 0, 0.00028, 1, -7.03521]
KEY = [0.97815, 0, 0.20791, -328.39962, 0, 1, 0, 0, -0.20791, 0, 0.97815, -33.70498]      # their places in A. Handles, Down, in the solver's side view
TIMES = 1                                                            # 10 drew a sharp corner that the part does not have (the stretch stops at s = -3.1); Gabriel saw it, 12-29


def section(f, m, y=0.0):
    """outline loops of the solid cut at y, side view"""
    gmsh.initialize(["gmsh", "-nopopup"])
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    e = [q for q in occ.importShapes(str(f)) if q[0] == 3]
    occ.affineTransform(e, m)
    r = occ.addRectangle(-420, -120, 0, 300, 200)
    occ.rotate([(2, r)], 0, 0, 0, 1, 0, 0, np.pi / 2)
    occ.translate([(2, r)], 0, y, 0)
    c = [q for q in occ.intersect([(2, r)], e)[0] if q[0] == 2]
    occ.synchronize()
    out = []
    for q in c:
        for loop in occ.getCurveLoops(q[1])[1]:
            pts = []
            for t in loop:
                a, b = gmsh.model.getParametrizationBounds(1, abs(t))
                p = np.array(gmsh.model.getValue(1, abs(t), np.linspace(a[0], b[0], 60))).reshape(-1, 3)[:, [0, 2]]
                if pts and min(np.linalg.norm(p[-1] - pts[-1][k]) for k in (0, -1)) < min(np.linalg.norm(p[0] - pts[-1][k]) for k in (0, -1)):
                    p = p[::-1]
                if len(pts) == 1 and np.linalg.norm(pts[0][0] - p[0]) < np.linalg.norm(pts[0][-1] - p[0]):
                    pts[0] = pts[0][::-1]
                pts.append(p)
            out.append(np.vstack(pts))
    gmsh.finalize()
    return out


def main():
    old, before, now = sys.argv[1], sys.argv[2], sys.argv[3]
    m = np.array(MIDDLE).reshape(3, 4)
    side = lambda y, z: (m @ [-28.6, y, z, 1])[[0, 2]]
    back, front = side(69.4687, -23.3744), side(66.4098, -24.2515)
    D = (front - back) / np.linalg.norm(front - back)
    N = np.array([-D[1], D[0]])
    key = section(E / "HandleKey.step", KEY)
    fig, ax = plt.subplots(1, 2, figsize=(12, 7.2), dpi=100)
    for a, f, title, num, col in ((ax[0], old, "Before: flat lip", before, "#c0392b"), (ax[1], E / "HandleMiddle.step", "Now: slightly round lip", now, "#2e7d32")):
        for p in section(f, MIDDLE):
            s, h = (p - front) @ D, (p - front) @ N
            if f != old:                                             # 10 times the real drop, (distance from the highest line)^2 / 40, fading out up the neck and down the front
                w = np.where((s > -6) & (s < 0.6), np.clip(np.where(h > 0, 1.3 - h / 4, 1 + h / 2.0), 0, 1), 0)
                p = p - ((TIMES - 1) * (np.maximum(s, -3.1) + 1.2) ** 2 / 40 * w)[:, None] * N
            a.fill(*p.T, fc="#c3c9d1", ec="#444a52", lw=1.8)
        for p in key:
            a.fill(*p.T, fc="#e8c37a", ec="#6b5523", lw=1.8)
        a.set_xlim(front[0] - 9, front[0] + 5.5)
        a.set_ylim(front[1] - 6.5, front[1] + 7.5)
        a.set_aspect("equal")
        a.axis("off")
        a.set_title(title, fontsize=21, fontweight="bold")
        a.text(0.5, -0.04, num + " %", transform=a.transAxes, ha="center", va="top", fontsize=38, fontweight="bold", color=col)
        a.text(front[0] - 2.2, front[1] - 3.2, "hook", ha="center", fontsize=17, color="#22262b")
        a.text(front[0] - 1.6, front[1] + 2.0, "key", ha="center", fontsize=17, color="#3d2f10")
    fig.text(0.5, 0.035, "of what the hook's metal can take in a hard knock (simulated).", ha="center", fontsize=15, color="#333")
    fig.subplots_adjust(left=0.02, right=0.98, top=0.9, bottom=0.2, wspace=0.02)
    fig.savefig(ROOT / "docs/cards/HANDLE-LIP-CAD_lip.png", facecolor="white")


if __name__ == "__main__":
    main()
