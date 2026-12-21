"""SEAR-EDGE s2 card: plan of the +y half with the 28 rounded step edges, and a cut across the nose arm at B z 16.26
(through the step by the nose-dowel hole, ledge 0.0-1.1 mm) before / after the R0.75 rounds.
    python docs/cad/SEAR-EDGE/s2/card.py  -> docs/cards/SEAR-EDGE.png     Labels: measured (CAD STEPs)."""
import json, math, sys
import gmsh, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, ".")
from docs.fe.sear_1219 import geom as G0
def cut(step, z):
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    vols = [d for d in occ.importShapes(step) if d[0] == 3]
    c, s = math.cos(math.radians(G0.FIT_DEG)), math.sin(math.radians(G0.FIT_DEG)); T = G0.FIT_T
    occ.affineTransform(vols, [-c, -s, 0.0, T[0], 0.0, 0.0, -1.0, T[1], s, -c, 0.0, T[2]]); occ.synchronize()
    sq = occ.addRectangle(-200, -8, z, 12, 16)
    r, _ = occ.intersect([(2, sq)], vols, removeObject=True, removeTool=False); occ.synchronize()
    segs = []
    for dim, t in r:
        for e in gmsh.model.getBoundary([(dim, t)], oriented=False):
            lo, hi = gmsh.model.getParametrizationBounds(1, abs(e[1]))
            P = np.array(gmsh.model.getValue(1, abs(e[1]), list(np.linspace(lo[0], hi[0], 80)))).reshape(-1, 3)
            segs.append(P[:, :2])
    gmsh.finalize(); return segs
Z = 16.26
before = cut("docs/fe/inputs/Sear_2026-12-20.step", Z); after = cut("docs/fe/inputs/Sear_2026-12-21.step", Z)
S = json.load(open("scratch/se/sect2.json")); E = json.load(open("docs/cad/SEAR-EDGE/s2/ledges_s2.json"))
fig, ax = plt.subplots(1, 2, figsize=(15, 7.2), gridspec_kw=dict(width_ratios=[1, 1.25]))
for k, c, lab in (("1.75", "#e07b00", "centre layer"), ("4.4", "#1f5fbf", "cheek layer")):
    for i, sg in enumerate(S[k]):
        ax[0].plot(*np.array(sg).T, c, lw=1.2, label=lab if i == 0 else None)
for e in E:
    if e["half"] == "+y":
        ax[0].plot(*e["B"], "o", ms=7, mfc="none", mec="#c00000", mew=1.5)
ax[0].plot([], [], "o", mfc="none", mec="#c00000", label="step edge, now rounded R0.75 (18 on this half)")
ax[0].axhline(Z, color="k", ls="--", lw=.8); ax[0].text(-204.5, Z + .3, "cut shown right", fontsize=9)
ax[0].set_aspect("equal"); ax[0].set_xlim(-205, -187); ax[0].set_ylim(-2, 21); ax[0].grid(alpha=.3)
ax[0].set_xlabel("x (mm, frame B)"); ax[0].set_ylabel("z (mm)"); ax[0].legend(loc="lower right", fontsize=9)
ax[0].set_title("Sear, +y half seen along the cutter")
for sg in before: ax[1].plot(sg[:, 0], sg[:, 1], color="0.6", lw=3, solid_capstyle="round")
for sg in after: ax[1].plot(sg[:, 0], sg[:, 1], color="#c00000", lw=1.3)
ax[1].plot([], [], color="0.6", lw=3, label="before: sharp steps"); ax[1].plot([], [], color="#c00000", label="after: R0.75 rounds")
ax[1].set_xlim(-194.3, -191.6); ax[1].set_ylim(-5.6, 5.6); ax[1].set_aspect("equal"); ax[1].grid(alpha=.3)
ax[1].set_xlabel("x (mm)"); ax[1].set_ylabel("y (mm, across the thickness)")
ax[1].text(-194.25, 0, "centre\nlayer", fontsize=10, va="center"); ax[1].text(-193.0, 4.4, "cheek", fontsize=10); ax[1].text(-193.0, -4.6, "cheek", fontsize=10)
ax[1].text(-192.95, 0, "nut slot\n(open)", fontsize=9, va="center", color="0.3")
ax[1].set_title(f"Cut across the nose arm at z {Z}: the round fills the corner\nand runs out on the narrow ledge with no thin edge", fontsize=11)
ax[1].legend(loc="upper left", fontsize=9)
fig.suptitle("Sear layer steps: all 28 rounded with his r0.75 bull-nose (in his CAD, measured from the saved file)", fontsize=13)
plt.tight_layout(); plt.savefig("docs/cards/SEAR-EDGE.png", dpi=80)
