"""HSS-FATIGUE card picture: the MidPlateV2 slot as today (corner reliefs) and the T-bone candidate, the HSS flat in it,
the end wall it pushes on, with the FE numbers from slot_table.json against 460 MPa.

    python docs/hss_fatigue/card_slot.py  -> docs/cards/HSS-FATIGUE_slot.png
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "docs/sear_margin/fe"))
import hss_geom as G  # noqa: E402
import slot_geom as SG  # noqa: E402


def to_up(poly):
    xy = np.asarray(poly.exterior.coords)
    return xy @ G.U, xy @ G.P


def main():
    T = json.loads((HERE / "slot_table.json").read_text(encoding="utf-8"))["cases"]
    fig, axs = plt.subplots(1, 2, figsize=(12, 5.6), dpi=100)
    bar_u = [G.U0, G.U0 + G.H, G.U0 + G.H, G.U0, G.U0]
    bar_p = [G.P_BACK, G.P_BACK, G.P_BACK + G.T, G.P_BACK + G.T, G.P_BACK]
    for ax, var, slot, title in ((axs[0], "dog", "s600_h080", "Today: corner reliefs"),
                                 (axs[1], "tb", "tb600_h080", "Fix: same cutter, reliefs moved (T-bone)")):
        u, p = to_up(SG.SLOT[var]())
        ax.fill(u, p, color="#dfe7f0", ec="#33475b", lw=1.5, label="slot in the 7075 plate")
        ax.fill(bar_u, bar_p, color="#9aa3ab", ec="#222", lw=1.0, alpha=0.9, label="HSS flat 2 x 4")
        p0, p1 = G.P_BACK, G.P_BACK + G.T + G.FIT
        e0, e1 = (p0 + G.R_DOG, p1 - G.R_DOG) if var == "dog" else (p0, p1)
        ax.plot([G.U0 + G.H] * 2, [e0, e1], color="#c0392b", lw=5, solid_capstyle="butt",
                label=f"end wall the flat pushes on: {e1 - e0:.2f} mm")
        ax.annotate("", xy=(G.U0 + G.H, (p0 + p1) / 2), xytext=(G.U0 + G.H - 1.4, (p0 + p1) / 2),
                    arrowprops=dict(arrowstyle="->", lw=2, color="#c0392b"))
        c = T.get(slot)
        if c:
            m = c["sides"]["minus"]
            x, _, z = m["vm_at_B"]
            pu, pp = float(np.dot([x, z], G.U)), float(np.dot([x, z], G.P))
            ax.plot(pu, pp, marker="X", ms=14, color="#e67e22", mec="black", zorder=5, label="highest stress spot")
            txt = (f"worse plate side, 600 N shot (simulated):\n"
                   f"edge peak {m['vm_MPa']:.0f} MPa (local crush)\n"
                   f"average push on the end wall {m['avg_bearing_nominal_MPa']['end']:.0f} MPa\n"
                   f"limit 460 MPa (7075-T6 static)")
        else:
            txt = "not solved"
        ax.text(0.02, 0.02, txt, transform=ax.transAxes, fontsize=10, va="bottom",
                bbox=dict(fc="white", ec="#999"))
        ax.set_title(title, fontsize=13)
        ax.set_aspect("equal")
        ax.set_xlim(G.U0 - 1.2, G.U0 + G.H + 1.2)
        ax.set_ylim(G.P_BACK - 2.4, G.P_BACK + G.T + 1.0)
        ax.set_xlabel("along the slot (mm)")
        ax.legend(loc="upper left", fontsize=8.5)
    fig.suptitle("MidPlateV2 slot where the HSS backer flat bears", fontsize=14)
    fig.tight_layout()
    out = REPO / "docs/cards/HSS-FATIGUE_slot.png"
    fig.savefig(out, facecolor="white")
    print(out)


if __name__ == "__main__":
    main()
