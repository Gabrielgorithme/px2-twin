"""TENSIONER-FILLET-REJUDGE: the five load rows on the part with Fillet25 against TENSIONER-RESOLVE's (sharp edge),
from the cached solves (per kN, linear) and docs/tens_resolve/loads.json.
    python docs/tens_resolve/fillet/report.py -> results.json, docs/cards/TENSIONER-FILLET-REJUDGE_rows.png"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(HERE), str(REPO)]


def sig3(x):
    return float(f"{x:.3g}")


def main():
    from tools import fe

    from docs.tens_resolve.fillet.cases import case
    old = json.loads((REPO / "docs/tens_resolve/results.json").read_text(encoding="utf-8"))
    out = {"label": "simulated (CalculiX); loads simulated (twin; true-peak rows scaled by DRY-LOADS' ratio); supports "
                    "and knob load model assumed", "cad_sha256": json.loads((HERE / "readback_2026-12-21.json").read_text())["sha256"],
           "per_kN": {}, "rows": []}
    for spot in ("wing", "root"):
        k = fe.case_key(case(spot))
        r = fe.load(k)
        out["per_kN"][spot] = {"key": k, "MPa_per_kN": round(r["peak_vm"], 2), "at_B": [round(v, 2) for v in r["peak_at"]],
                               "converged": r["converged"], "change_pct": round(r["change_pct"], 2),
                               "peaks_by_pass": r.get("peaks_by_pass"), "h_at_peak": r.get("h_at_peak"), "n_nodes": r["n_nodes"],
                               "equilibrium_ok": (r.get("reaction_audit") or {}).get("equilibrium_ok"), "warnings": r.get("warnings"),
                               "mirror_side": {"MPa_per_kN": round(r["unmasked_peak"]["vm"], 1), "at_B": r["unmasked_peak"]["at"]} if spot == "root" else None}
    for case_ in dict.fromkeys(x["case"] for x in old["rows"]):
        o = {x["spot"]: x for x in old["rows"] if x["case"] == case_}
        for spot in ("wing", "root"):
            ts, allow = o[spot]["Ts_N"], o[spot]["allowable"]
            s = out["per_kN"][spot]["MPa_per_kN"] * ts / 1000
            row = dict(case=case_, spot=spot, Ts_N=ts, allowable=allow, MPa=sig3(s), u=sig3(s / allow), margin=sig3(allow / s),
                       converged=out["per_kN"][spot]["converged"], old_MPa=o[spot]["MPa"], old_u=o[spot]["u"],
                       old_converged=o[spot]["converged"])
            if spot == "root":
                m = out["per_kN"]["root"]["mirror_side"]["MPa_per_kN"] * ts / 1000
                row.update(MPa_mirror_side=sig3(m), u_mirror_side=sig3(m / allow))
                row["old_u_0p6mm_off_edge"] = o["root R2 corner"]["u"]
            out["rows"].append(row)
            print(row)
    print(json.dumps(out["per_kN"], indent=1))
    (HERE / "results.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    picture(out)


def picture(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from build_step import ball
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 5.4), dpi=100, gridspec_kw=dict(width_ratios=[1, 1.35]))
    # section of the corner at x -219 (B), +y side: the ball's face against the old sharp corner
    x = -219.0
    Y_END = 12.5 - np.sqrt(4 - (x + 220.822) ** 2)   # the plate's R2 rear corner ends the section here
    pts = []
    for s in np.linspace(0.02, 0.42, 400):
        e, c, t = ball(s)
        u, v = (e - c) / 3.5, (t - c) / 3.5
        w = np.arccos(u @ v)
        k = np.linspace(0, 1, 60)[:, None]
        p = c + 3.5 * (np.sin((1 - k) * w) * u + np.sin(k * w) * v) / np.sin(w)
        i = int(np.argmin(abs(p[:, 0] - 247.4868 - x)))
        if abs(p[i, 0] - 247.4868 - x) < 0.02:
            pts.append((p[i, 2] - 0.05, p[i, 1] + 23.0001))
    pts = np.array(sorted(pts))
    pts = pts[pts[:, 0] <= Y_END]
    zs = 5.9001 + np.sqrt(144 - (x + 215.9868) ** 2)
    a.fill([8.5, 10.5, 10.5, Y_END, Y_END, 8.5], [zs, zs, 17.9, 17.9, 19.4, 19.4], color="#c8ccd2")
    a.fill(list(pts[:, 0]) + [pts[-1, 0], 10.5], list(pts[:, 1]) + [17.9, 17.9], color="#1f77b4", alpha=.75)
    a.plot(10.5, 17.9, "o", color="#d62728", ms=8)
    a.annotate("old sharp corner", (10.5, 17.9), (8.8, 18.7), color="#d62728", arrowprops=dict(arrowstyle="->", color="#d62728"))
    a.annotate("metal your 3.5 mm\nfillet adds", (10.85, 17.72), (11.0, 16.95), color="#1f77b4", arrowprops=dict(arrowstyle="->", color="#1f77b4"))
    a.plot(Y_END, pts[-1, 1], "*", color="#111", ms=13)
    a.annotate("highest stress now:\nlower edge of the\nplate's R2 corner", (Y_END, pts[-1, 1]), (11.75, 18.25), fontsize=9,
               arrowprops=dict(arrowstyle="->", color="#111"))
    a.text(8.7, 18.1, "Tensioner", color="#444")
    a.set_aspect("equal"); a.set_xlim(8.4, 13.2); a.set_ylim(16.8, 19.5)
    a.set_title("Root corner cut across, x = -219 mm", fontsize=10)
    a.set_xlabel("y (mm, frame B)"); a.set_ylabel("z (mm)")
    rows = [r for r in out["rows"] if r["spot"] == "root"]
    lab = ["shot, 190 gr\n(limit 338 MPa)", "dry fire to brace,\nnormal cord", "dry fire to brace,\nstiffest cord",
           "dry fire, true\npeak, normal cord", "dry fire, true\npeak, stiffest cord"]
    i = np.arange(5)
    b.bar(i - .2, [r["old_u"] for r in rows], .38, color="#e4a3a3", label="before: sharp corner (not converged)")
    b.bar(i + .2, [r["u"] for r in rows], .38, color="#1f77b4", label="now: with the 3.5 mm fillet")
    for j, r in enumerate(rows):
        b.text(j - .2, r["old_u"] + .01, f"{r['old_u']:.2f}", ha="center", fontsize=9)
        b.text(j + .2, r["u"] + .01, f"{r['u']:.2f}", ha="center", fontsize=9)
    b.axhline(.85, color="#e69500", ls="--", lw=1.2); b.text(-.45, .86, "target 0.85", color="#a86c00", fontsize=9)
    b.axhline(1, color="#b00", lw=1.2); b.text(-.45, 1.01, "limit 1.0", color="#b00", fontsize=9)
    b.set_xticks(i); b.set_xticklabels(lab, fontsize=8); b.set_ylim(0, 1.25); b.legend(loc="upper left", fontsize=9)
    b.set_ylabel("stress / allowable"); b.set_title("Root stress, before and after (simulated; dry fire limit 460 MPa)", fontsize=10)
    fig.tight_layout()
    fig.savefig(REPO / "docs/cards/TENSIONER-FILLET-REJUDGE_rows.png", facecolor="white")


if __name__ == "__main__":
    main()
