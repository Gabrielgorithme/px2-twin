"""TRIG-14 figures: the latched pose of each design as solved (nut, sear, trigger placed at the run's latched angles),
with zooms on the nut-sear and sear-trigger contacts, and the nut base outlines (simulator vs CAD NutV2).

    python docs/trigger_v3/nut_pivot_figures.py <runs.jsonl> <out_dir> [mu] [F]

Geometry comes from the same spec the run used (rebuilt by nut_pivot_cases.build); angles and contact points from
the run's latched frame. Frame B, mm. Drawings only.
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

COL = {"nut": "#3b6ea8", "sear": "#b5562b", "trigger": "#3f8f4f", "sear_vs_nut": "#d08a5a"}


def placed(design, row):
    import nut_pivot_cases as C
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.latch_contact.sim import _place_b, _resolve_latch_geometry, _resolve_sear_vs_nut
    d = C.build(design, None, row["mu"], 1.0, **({k: v for k, v in (row.get("kw") or {}).items() if not k.startswith("_")}))
    sp, tp, nr, sr, tr = _resolve_latch_geometry(d, load_snapshot())
    lf = row["latched_frame"]
    out = {"nut": _place_b(d.latch.nut_pivot_B, nr, lf["nut_deg"]), "sear": _place_b(sp, sr, lf["sear_deg"]),
           "trigger": _place_b(tp, tr, lf["trigger_deg"])}
    svn = _resolve_sear_vs_nut(d)
    if svn:
        out["sear_vs_nut"] = [_place_b(sp, r, lf["sear_deg"]) for r in svn]
    return out, {"nut": d.latch.nut_pivot_B, "sear": sp, "trigger": tp}


def draw(ax, geo, piv, lf, box=None, lw=0.8):
    for k in ("trigger", "sear", "nut"):
        p = geo[k]
        ax.fill(p[:, 0], p[:, 1], color=COL[k], alpha=0.18, lw=0)
        ax.plot(np.r_[p[:, 0], p[0, 0]], np.r_[p[:, 1], p[0, 1]], color=COL[k], lw=lw)
    for r in geo.get("sear_vs_nut", []):
        ax.plot(np.r_[r[:, 0], r[0, 0]], np.r_[r[:, 1], r[0, 1]], color=COL["sear_vs_nut"], lw=lw, ls="--")
    for k, c in piv.items():
        ax.plot(*c, "+", color=COL[k], ms=8, mew=1.2)
    for key, fk in (("contact_ns_B", "fn_ns_B"), ("contact_st_B", "fn_st_B")):
        c, n = lf.get(key), lf.get(fk)
        if c:
            ax.plot(*c, "o", color="k", ms=3)
            if n and box:
                s = 0.25 * (box[1] - box[0])
                ax.annotate("", xy=(c[0] + s * n[0], c[1] + s * n[1]), xytext=tuple(c), arrowprops=dict(arrowstyle="->", lw=0.8))
    if box:
        ax.set_xlim(box[0], box[1]); ax.set_ylim(box[2], box[3])
    ax.set_aspect("equal"); ax.grid(lw=0.3, alpha=0.5)


def main(runs, out_dir, mu="0.15", F="517"):
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    rows = [json.loads(l) for l in open(runs)]
    pick = {}
    for r in rows:
        if r.get("error") or r["case"] != "nominal" or r["step_div"] != 1.0 or (r.get("kw") or {}):
            continue
        if abs(r["mu"] - float(mu)) < 1e-9 and abs(r["F_req"] - float(F)) < 1e-9:
            pick[r["design"]] = r
    designs = [d for d in ("asbuilt16", "asbuilt17", "legacy17", "v3a16", "v3b16", "v3c17") if d in pick]
    fig, axes = plt.subplots(len(designs), 3, figsize=(15, 4.6 * len(designs)))
    axes = np.atleast_2d(axes)
    for i, dsg in enumerate(designs):
        r = pick[dsg]
        lf = r["latched_frame"]
        geo, piv = placed(dsg, r)
        draw(axes[i, 0], geo, piv, lf, (-222, -176, -6, 30))
        axes[i, 0].set_title(f"{dsg}: latched, mu {r['mu']}, {r['F_req']:.0f} N, nut pivot B({piv['nut'][0]:.4f}, {piv['nut'][1]:.2f})", fontsize=9)
        for j, (key, lbl) in enumerate((("contact_ns_B", "nut-sear"), ("contact_st_B", "sear-trigger")), start=1):
            c = lf.get(key)
            if c:
                h = 1.6
                draw(axes[i, j], geo, piv, lf, (c[0] - h, c[0] + h, c[1] - h, c[1] + h), lw=1.2)
                al = r.get("at_latch", {}).get("ns" if j == 1 else "st", {})
                axes[i, j].set_title(f"{lbl} contact B({c[0]:.3f}, {c[1]:.3f}); corner distance "
                                     + ", ".join(f"{k} {v:.3f}" for k, v in al.items()) + " mm", fontsize=8)
            else:
                axes[i, j].set_title(f"{lbl}: no contact in the latched frame", fontsize=8)
    fig.tight_layout()
    fig.savefig(out_dir / f"nut_pivot_latched_mu{mu}_{F}.png", dpi=110)
    plt.close(fig)

    # nut base outlines: simulator nut (as drawn, about z 17), the same moved to z 16 (v3a), CAD NutV2 (v3b / v3c base)
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.latch_contact.asbuilt_geometry import load_asbuilt
    sim_rel = np.asarray(load_snapshot().latch.nut_poly_rel, float)
    nut2 = load_asbuilt()["NutV2-1"].section(2.5).outer.points(0.002)
    fig, ax = plt.subplots(figsize=(7, 7))
    for pts, lbl, col, ls in ((sim_rel + [-185.99, 17.0], "simulator nut at its own pivot z 17.0 (legacy presets)", "#888", "-"),
                              (sim_rel + [-185.99, 16.0], "same polygon at z 16.0 (base of the committed v3 nut, v3a)", "#c33", "--"),
                              (nut2, "CAD NutV2-1, face y 3.4 (as built; base of v3b / v3c)", "#3b6ea8", "-")):
        ax.plot(np.r_[pts[:, 0], pts[0, 0]], np.r_[pts[:, 1], pts[0, 1]], ls, color=col, lw=1.1, label=lbl)
    for z, lbl in ((16.0, "CAD bore z 16.0"), (17.0, "simulator pivot z 17.0")):
        ax.plot(-185.9867, z, "+", ms=12, mew=1.5, color="k"); ax.annotate(lbl, (-185.9, z), fontsize=8)
    ax.set_aspect("equal"); ax.grid(lw=0.3, alpha=0.5); ax.legend(fontsize=7, loc="lower left")
    ax.set_title("Nut base outlines, frame B (mm)", fontsize=9)
    fig.tight_layout(); fig.savefig(out_dir / "nut_pivot_nut_bases.png", dpi=110); plt.close(fig)


if __name__ == "__main__":
    main(*sys.argv[1:])
