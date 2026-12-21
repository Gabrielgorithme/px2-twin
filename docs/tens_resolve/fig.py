"""TENSIONER-RESOLVE picture: where the spots are on his Tensioner (plan, frame B) and u of each row against the 0.85
target and the 1.0 line.   python docs/tens_resolve/fig.py -> docs/cards/TENSIONER-RESOLVE_rows.png"""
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
sys.path.insert(0, str(REPO))


def main():
    from tools.fe.twin import part_mesh
    R = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    m = part_mesh("Tensioner#1")
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 5.6), dpi=100, gridspec_kw=dict(width_ratios=[1, 1.25]))
    for z, col in ((20.5, "#c8ccd2"), (14.0, "#9aa3ad")):
        for e in m.section([0, 0, 1], [0, 0, z]).discrete:
            p = np.asarray(e)
            a.fill(p[:, 0], p[:, 1], color=col, alpha=0.55, lw=0)
            a.plot(p[:, 0], p[:, 1], color="#555", lw=0.6)
    a.plot(-190.5, 38.5, "o", ms=9, mfc="none", mec="#333")
    a.annotate("cable knob (b)", (-190.5, 38.5), (-186, 47), fontsize=9, arrowprops=dict(arrowstyle="-", color="#333"))
    sp = R["per_kN"]
    for k, c, t in (("wing", "#1f77b4", "wing spot"), ("root", "#d62728", "root: sharp CAD edge\n(block side meets plate underside)")):
        x, y = sp[k]["at_B"][:2]
        a.plot(x, y, "*", ms=16, color=c)
        a.annotate(t, (x, y), (x + (6 if k == "wing" else -28), y + (6 if k == "wing" else 14)), fontsize=9, color=c,
                   arrowprops=dict(arrowstyle="->", color=c))
    a.set_aspect("equal"); a.set_xlim(-255, -175); a.set_ylim(-5, 52)
    a.set_title("Tensioner, his CAD (19 773 mm3), seen from above (+y half)", fontsize=10)
    a.set_xlabel("x (mm, frame B)"); a.set_ylabel("y (mm)")
    rows = [r for r in R["rows"] if r["spot"] in ("wing", "root R2 corner", "root")]
    lab, u, cols = [], [], []
    short = {"shot 190 gr": "shot 190 gr\n(fatigue 338)", "dry fire EA 222.5, twin": "dry EA 222.5\ntwin",
             "dry fire EA 272, twin": "dry EA 272\ntwin", "dry fire EA 222.5, true": "dry EA 222.5\ntrue peak",
             "dry fire EA 272, true": "dry EA 272\ntrue peak"}
    cases = list(dict.fromkeys(r["case"] for r in rows))
    spots = ["wing", "root R2 corner", "root"]
    colors = {"wing": "#1f77b4", "root R2 corner": "#ff9896", "root": "#d62728"}
    w = 0.26
    for i, sp_ in enumerate(spots):
        vals = [next((r["u"] for r in rows if r["case"] == c and r["spot"] == sp_), np.nan) for c in cases]
        b.bar(np.arange(len(cases)) + (i - 1) * w, vals, w, color=colors[sp_], label={"wing": "wing (converged)", "root R2 corner": "root, 0.6 mm from the edge (converged)", "root": "root edge as drawn (sharp: not converged)"}[sp_])
    b.axhline(0.85, color="#e69500", ls="--", lw=1.2); b.text(len(cases) - 0.5, 0.86, "target 0.85", ha="right", fontsize=9, color="#e69500")
    b.axhline(1.0, color="#b00", lw=1.2); b.text(len(cases) - 0.5, 1.01, "yield / fatigue line 1.0", ha="right", fontsize=9, color="#b00")
    b.set_xticks(range(len(cases)))
    b.set_xticklabels([next(v for k, v in short.items() if c.startswith(k)) for c in cases], fontsize=8.5)
    b.set_ylabel("utilisation u = stress / allowable"); b.set_ylim(0, 1.15); b.legend(fontsize=9, loc="upper left")
    b.set_title("u per row (simulated; dry fire judged on 460 MPa, shot on 338)", fontsize=10)
    fig.tight_layout()
    fig.savefig(REPO / "docs" / "cards" / "TENSIONER-RESOLVE_rows.png", facecolor="white")


if __name__ == "__main__":
    main()
