"""PLATE-CORNER-FILLET pictures: the card for Gabriel and the dimensioned sketch for the CAD worker (from results.json, room2d.json).

    python docs/fe/plate_corner_fillet/figures.py
"""
import json, math, sys
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as P

HERE = Path(__file__).resolve().parent; REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
res = json.loads((HERE / "results.json").read_text(encoding="utf-8")); rm = json.loads((HERE / "room2d.json").read_text(encoding="utf-8"))
R = 1.25
METAL, NEW, COAT, BODY, INK = "#c9ced6", "#e07b1a", "#7fb58a", "#9aa6b8", "#222222"


def fillet(r, n=60):
    a = np.linspace(0, math.pi / 2, n)                       # d from the head wall, h above the lane face
    return np.c_[r - r * np.sin(a), r - r * np.cos(a)]


def section(ax, r, trimmed, title):
    """Section across the corner at the string window, folded pose: d = distance from the head wall, h above the lane face."""
    ax.add_patch(P([[-3, -1.9], [4.2, -1.9], [4.2, 0], [0, 0], [0, 4.2], [-3, 4.2]], fc=METAL, ec=INK, lw=1.2))
    f = fillet(r)
    ax.add_patch(P(np.r_[[[0, 0]], f], fc=NEW if trimmed else METAL, ec=INK, lw=1.2))
    g = rm["gaps"]["MidPlateV2"]["r0.5"]["window 0.69"]["gap_mm"]           # head wall to pocket edge
    c = r - math.sqrt(r * r - (r - 0.1) ** 2) + 0.3 if trimmed else g
    ax.add_patch(P([[c, 0.1], [4.2, 0.1], [4.2, 0.6], [c, 0.6]], fc=COAT, ec=INK, lw=0.8))
    ax.add_patch(P([[g, 0.6], [4.2, 0.6], [4.2, 3.2], [g, 3.2]], fc=BODY, ec=INK, lw=0.8))
    ax.text(-1.5, 2.4, "head", ha="center", fontsize=12); ax.text(-2.8, -1.0, "carriage plate,\n1.9 mm thick", ha="left", va="center", fontsize=11)
    ax.text(2.4, 2.0, "body middle plate\n(folded position)", ha="center", va="center", fontsize=11); ax.text(2.75, 0.35, "plastic liner, 0.5 mm", ha="center", va="center", fontsize=10)
    ax.set_xlim(-3, 4.2); ax.set_ylim(-3.1, 4.3); ax.set_aspect("equal"); ax.axis("off"); ax.set_title(title, fontsize=13, loc="left")


def card():
    fig, ax = plt.subplots(1, 3, figsize=(12.5, 5.0), width_ratios=[1, 1, 0.75], facecolor="white")
    section(ax[0], 0.75, False, "Today: corner as the 0.75 mm cutter leaves it")
    section(ax[1], R, True, "Proposed: 1.25 mm round")
    ar = dict(arrowstyle="->", color=INK, lw=1.4)
    ax[0].annotate("highest stress here", (0.45, 0.02), (-1.6, -2.6), arrowprops=ar, fontsize=11)
    ax[1].annotate("1.25 mm round (orange)", (0.3, 0.3), (-2.6, -2.6), arrowprops=ar, fontsize=11)
    ax[1].annotate("liner edge cut back,\nabout 0.7 mm", (1.15, 0.12), (1.3, -2.75), arrowprops=ar, fontsize=11)
    v = [res["rows"]["R_r0.75"]["peak_E37_MPa"], res["rows"][f"R_r{R:g}"]["peak_E37_MPa"]]
    b = ax[2]; b.bar([0, 1], v, width=0.42, color=["#8a93a0", NEW])
    for i, x in enumerate(v):
        b.text(i, x - 22, f"{x:.0f}", ha="center", fontsize=13)
    b.axhline(338, color="#b3261e", lw=1.5); b.text(1.62, 342, "fatigue limit 338", color="#b3261e", ha="right", va="bottom", fontsize=10)
    b.axhline(287.3, color=INK, lw=1.2, ls="--"); b.text(0.5, 291, "target 287", ha="center", va="bottom", fontsize=9, bbox=dict(fc="white", ec="none", pad=0.5))
    b.set_xticks([0, 1], ["today", "proposed"], fontsize=11); b.set_ylim(0, 390); b.set_xlim(-0.6, 1.65); b.set_ylabel("stress at this corner, MPa (simulated)")
    b.set_title("Right plate, cocking", fontsize=13, loc="left")
    for s in ("top", "right"):
        b.spines[s].set_visible(False)
    fig.tight_layout(); (REPO / "docs/cards").mkdir(exist_ok=True)
    fig.savefig(REPO / "docs/cards/PLATE-CORNER-FILLET_corner.png", dpi=100); plt.close(fig)


def sketch():
    import room as Rm
    from room2d import d_of
    ch = Rm.chain(0.05); W = np.array([c[1] for c in ch]); N = np.array([c[2] for c in ch]); w = np.array([Rm.width(p, n) for _, p, n in ch])
    M = json.loads((REPO / "docs/fe/cocking/geom_meta.json").read_text())["carriage"]; Rc, t = np.array(M["R_c2b"]), np.array(M["t_c2b"])
    C = lambda q: (np.asarray(q) - t) @ Rc
    fig, ax = plt.subplots(figsize=(10, 9), facecolor="white")
    foot = W + np.minimum(R, w)[:, None] * N
    ax.add_patch(P(C(np.r_[W, foot[::-1]]), fc="#f4c48f", ec="none", label=f"round r {R:g}, both plates"))
    ax.plot(*C(W).T, color=INK, lw=2.5, label="head wall meets lane face (sharp in CAD)")
    ax.plot(*C(foot).T, color=NEW, lw=1.5)
    ol = C([[6.2157, 16.6227], [9.7561, 11.5467], [10.3213, 9.5028]]); ax.plot(*ol.T, color="#5b6573", lw=1.5, label="plate outline")
    ww = C([[3.6171, 10.3752], [4.3317, 9.3498]]); ax.plot(*ww.T, color="#5b6573", lw=1.5)
    k = int(np.argmax(w[::-1] >= R)); i = len(w) - 1 - k                         # last point with the full floor width
    ar = dict(arrowstyle="->", color=INK)
    ax.annotate("window wall: the round ends\nflush with this face", C(W[0] + 0.7 * N[0]), (9.9, 20.2), arrowprops=ar)
    ax.annotate(f"floor narrower than {R:g} from here:\ntrim the round by the outline face\n('Keep surface'), no roll-over", C(foot[i]), (9.3, 27.2), arrowprops=ar)
    ax.annotate("round runs out to nothing where\nthe head wall becomes the outline", C(W[-1]), (3.4, 25.0), arrowprops=ar)
    for q, s, off in ((C((np.array(Rm.P0) + Rm.P1) / 2), "0.69", (-0.55, 0)), (C((np.array(Rm.P1) + Rm.P2) / 2), "2.88", (-0.6, -0.1)), (C(Rm.arc_centre() + 3 * np.array([math.cos(-0.05), math.sin(-0.05)])), "R3, arc 3.93", (-1.5, -0.7))):
        ax.text(q[0] + off[0], q[1] + off[1], s)
    ax.set_aspect("equal"); ax.set_xlim(3, 13.6); ax.set_ylim(19.4, 28.2)
    ax.set_xlabel("carriage x (forward), mm, from the rear pin"); ax.set_ylabel("carriage z (up), mm"); ax.legend(loc="lower left", frameon=False)
    ax.set_title(f"Fillet R{R:g} on the 3 lane-to-head edges, PlateSliderV3 (its mirror _M follows). Lane face |y| 8.10, head to 3.90", fontsize=10, loc="left")
    fig.tight_layout(); fig.savefig(HERE / "fillet_sketch.png", dpi=110); plt.close(fig)
    print("full width up to", C(W[i]).round(2), "last clipped arc length", round(3.93 * (len(w) - 1 - i) / 49, 2))


if __name__ == "__main__":
    card(); sketch()
