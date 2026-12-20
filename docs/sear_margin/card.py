"""SEAR-MARGIN card picture: the backer bar section old -> new in the slider plate (x-z, frame B) and the three margins
old -> new against their targets.  python docs/sear_margin/card.py -> docs/cards/SEAR-MARGIN_backer.png"""
import json, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE / "fe"), str(ROOT / "docs/trigger_hw")]
import trimesh  # noqa: E402
from shapely.geometry import Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402
import hss_geom as G  # noqa: E402

fe = json.loads((HERE / "fe/hss_fe.json").read_text()) if (HERE / "fe/hss_fe.json").exists() else {"cases": {}}
blk = json.loads((HERE / "block_b20.json").read_text())["rows"]

fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 5.6), dpi=100, gridspec_kw={"width_ratios": [1.05, 1]})
for path, col, lab in ((ROOT / "scratch/fp/geom/midplateV2_chunk_plus.stl", "#bbbbbb", "slider plate today (cut at its 2 mm wall)"),
                       (G.CHUNK_STL["plus"], None, None)):
    m = trimesh.load(path)
    s = m.section(plane_origin=[0, 6.5, 0], plane_normal=[0, 1, 0])
    if s is None:
        continue
    for e in s.discrete:
        e = np.asarray(e)
        if col:
            ax.fill(e[:, 0], e[:, 2], color="#e6e6e6", zorder=0)
            ax.plot(e[:, 0], e[:, 2], color="#999999", lw=0.8, zorder=1)
        else:
            ax.plot(e[:, 0], e[:, 2], color="black", lw=1.2, zorder=3)
old = np.vstack([G.OLD_CAD, G.OLD_CAD[:1]])
ax.fill(old[:, 0], old[:, 1], color="#f4a582", alpha=0.6, zorder=2, label="today: 7075 bar 2.5 mm (8-sided)")
new = np.array(G.bar_rect() + [G.bar_rect()[0]])
ax.fill(new[:, 0], new[:, 1], color="#2166ac", alpha=0.75, zorder=4, label="new: stock hardened HSS flat 2 x 4 mm")
ax.plot([], [], color="black", lw=1.2, label="new slot (black), r 0.75 corner reliefs")
c = np.array(G.xz(G.U0 + G.H / 2, G.P_BACK + G.T + 1.2))
ax.annotate("", xy=c + 1.2 * np.array([-0.766, -0.643]), xytext=c + 3.2 * np.array([-0.766, -0.643]) * -0.2 + np.array([0.9, 0.75]),
            arrowprops=dict(arrowstyle="-|>", color="#b2182b", lw=2))
ax.text(c[0] + 1.0, c[1] + 0.9, "98A block pushes here", color="#b2182b", fontsize=9)
ax.set_xlim(-210.5, -198.5); ax.set_ylim(8.0, 16.5); ax.set_aspect("equal")
ax.set_xlabel("x (mm, frame B)"); ax.set_ylabel("z (mm)")
ax.set_title("Backer bar behind the sear's rubber stop (section through a slider plate)", fontsize=10)
ax.legend(loc="lower left", fontsize=8, framealpha=0.9)

c600 = fe["cases"].get("secant200_600"); c408 = fe["cases"].get("secant200_408")
u_new = None
if c600:
    s600 = c600["peak_vm_MPa"]
    s408 = c408["peak_vm_MPa"] if c408 else s600 * 866.1 / 1140.9
    u_new = max(s600 / 1300.0, s408 / 743.0)
rows = [("backer bar load / limit\n(stiffest 98A; lower is better)", 1.50, u_new, 0.85, "<="),
        ("stop: softest 98A it still\ncatches with x1.25 (MPa; lower is better)", 40.3, blk["hss2x4_b2.45"]["E_c_floor_for_1.25_MPa"], 35.0, "<="),
        ("sear spring cocking margin\n(worst tolerance corner; higher is better)", 1.48, 1.48, 1.5, ">=")]
bx.axis("off")
bx.set_title("Old -> new (simulated / estimate)", fontsize=11)
y = 0.86
for lab, a, b, t, sense in rows:
    bx.text(0.0, y, lab, fontsize=9.5, va="center")
    bs = "pending FE" if b is None else f"{b:.2f}" if b < 10 else f"{b:.1f}"
    ok = b is not None and ((b <= t) if sense == "<=" else (b >= t))
    bx.text(0.62, y, f"{a:g}  ->  {bs}", fontsize=12, va="center", weight="bold", color=("#1a7f37" if ok else "#b2182b"))
    bx.text(0.62, y - 0.075, f"target {sense} {t:g}", fontsize=8.5, va="center", color="#555555")
    y -= 0.3
fig.tight_layout()
out = ROOT / "docs/cards/SEAR-MARGIN_backer.png"
fig.savefig(out, facecolor="white")
print(out)
