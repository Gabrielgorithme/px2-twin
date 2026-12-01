"""Figures and tables of docs/trigger_v3/asbuilt_geometry.md (TRIG-16). Geometry only.

    python docs/trigger_v3/make_asbuilt_geometry.py        (from the repository root)

Writes docs/trigger_v3/asbuilt_overlay_{nut,sear,trigger}.png and asbuilt_geometry_tables.json.
Reads the CAD-02 snapshot through px2_twin.sims.latch_contact.asbuilt_geometry and the simulator's
present polygons through the presets (sim._resolve_latch_geometry, read only). Nothing is solved,
no rule is evaluated, no pass or fail is written.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker  # noqa: E402
import numpy as np  # noqa: E402

from px2_twin.core.cad_import import load_snapshot  # noqa: E402
from px2_twin.core.engine import load_preset  # noqa: E402
from px2_twin.sims.latch_contact import asbuilt_geometry as g  # noqa: E402
from px2_twin.sims.latch_contact import sim  # noqa: E402

OUT = Path(__file__).resolve().parent
INK, GREY = "#222222", "#8a8a8a"
SIM_STYLE = {"legacy": ("#257de0", "--"), "v3": ("#f47230", "-.")}
# presets that carry each simulator polygon set (verified equal below)
SIM_SETS = {"legacy": ["frozen_2026_11_29", "cad_baseline", "asbuilt_2026_11_30", "frozen_cad_nut_z16"],
            "v3": ["trigger_v3_candidate"]}


def sim_polygons() -> dict:
    cad = load_snapshot()
    out = {}
    for set_name, presets in SIM_SETS.items():
        out[set_name] = {}
        for pr in presets:
            d = load_preset(pr)
            sp, tp, n, s, t = sim._resolve_latch_geometry(d, cad)
            rec = {"nut": (tuple(d.latch.nut_pivot_B), np.array(n)), "sear": (tuple(sp), np.array(s)),
                   "trigger": (tuple(tp), np.array(t))}
            for part, (piv, poly) in rec.items():
                out[set_name].setdefault(part, {"poly_rel_B": poly, "pivots": {}})
                assert np.array_equal(out[set_name][part]["poly_rel_B"], poly), (pr, part)
                out[set_name][part]["pivots"].setdefault(piv, []).append(pr)
    return out


def main() -> None:
    snap = g.load_snapshot_json()
    parts = g.load_asbuilt()
    tables: dict = {"snapshot": str(g.SNAPSHOT.relative_to(g.REPO)), "provenance": "derived from CAD geometry; simulator outlines as the presets give them"}

    # ---- areas
    tables["areas"] = [{k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()} for r in g.area_table(parts)]

    # ---- bands
    tables["bands"] = {n: [{"y": [b.y_lo, b.y_hi], "width": round(b.width, 4), "outline_key": b.key,
                            "outline_area_mm2": round(b.outer.area(), 4), "lowest_z_B": round(b.outer.zmin(), 4),
                            "holes": len(b.holes), "removed": [r.key for r in b.removed],
                            "features": [f.kind for f in b.features], "note": b.note} for b in P.bands]
                       for n, P in parts.items()}

    # ---- pair y overlaps (geometry in the saved pose)
    ns = snap["nut_sear_contact"]
    a = g.y_intervals_at(parts["NutV2-1"], ns["nut_point_B"])
    b = g.y_intervals_at(parts["Sear-1"], ns["sear_point_B"])
    pairs = [{"pair": "nut-sear", "where": "nut_sear_contact.nut_point_B / sear_point_B",
              "gap_mm": ns["min_gap_mm_in_saved_pose"], "point_B": ns["nut_point_B"],
              "bands_a": a, "bands_b": b, "overlap": g.intersect_intervals(a, b)}]
    sear_poly = parts["Sear-1"].section(0.0).polygon()
    best = None
    for tn in ("TriggerLeft-1", "TriggerRight-1"):
        T = parts[tn]
        for bd in T.bands:
            pa, pb, d = g.closest_points(sear_poly, T.section(0.5 * (bd.y_lo + bd.y_hi)).polygon())
            if best is None or d < best[2] - 1e-9:
                best = (pa, pb, d)
    pa, pb, d = best
    tb = g.y_intervals_at(parts["TriggerLeft-1"], pb) + g.y_intervals_at(parts["TriggerRight-1"], pb)
    tb = sorted(tb)
    merged = []
    for iv in tb:
        if merged and abs(merged[-1][1] - iv[0]) < 1e-9:
            merged[-1] = (merged[-1][0], iv[1])
        else:
            merged.append(iv)
    sb = g.y_intervals_at(parts["Sear-1"], pa)
    pairs.append({"pair": "sear-trigger", "where": "closest approach of the sear and trigger outlines in the saved pose (derived here; the snapshot gives no sear-trigger contact)",
                  "gap_mm": round(d, 4), "point_B": [round(pa[0], 4), round(pa[1], 4)], "trigger_point_B": [round(pb[0], 4), round(pb[1], 4)],
                  "bands_a": sb, "bands_b": merged, "overlap": g.intersect_intervals(sb, merged)})
    pairs.append({"pair": "nut-closer", "where": "the closer bushing is not in latch_polygons; the snapshot has the closer rod axis only (full_draw_pose.pins_B.closer_rod) and a text on the bushing (full_draw_pose.closer_bushing_warning)",
                  "bands_a": [(parts["NutV2-1"].y_range[0], parts["NutV2-1"].y_range[1])], "bands_b": None, "overlap": None,
                  "closer_rod_full_draw_B": snap["full_draw_pose"]["pins_B"]["closer_rod"]})
    for p in pairs:
        p["common_width_mm"] = None if p["overlap"] is None else round(sum(h - l for l, h in p["overlap"]), 4)
    tables["pairs"] = pairs

    # ---- simulator outlines against the CAD outlines
    sims = sim_polygons()
    cad_of = {"nut": ("NutV2-1", [(parts["NutV2-1"].faces[0].outer, "+-3.4 face (flat)")]),
              "sear": ("Sear-1", [(parts["Sear-1"].faces[0].outer, "+-5.25 face")]),
              "trigger": ("TriggerLeft-1", [(parts["TriggerLeft-1"].face(0.0).outer, "y 0 face (whole part, notch)"),
                                            (parts["TriggerLeft-1"].face(5.25).outer, "|y| 5.25 face (upper lobe)")])}
    dist = []
    for part, (cname, cads) in cad_of.items():
        P = parts[cname]
        fig, ax = plt.subplots(figsize=(8.5, 7.5) if part == "trigger" else (7, 6))
        for k, (loop, label) in enumerate(cads):
            q = np.vstack([loop.points(0.005), loop.points(0.005)[:1]])
            ax.plot(q[:, 0], q[:, 1], color=INK if k == 0 else GREY, lw=1.6 if k == 0 else 1.2,
                    ls="-" if k == 0 else ":", label=f"CAD {cname} {label}")
        if part == "trigger":
            fl = P.face(3.75).outer.points(0.005)
            fl = np.vstack([fl, fl[:1]])
            ax.plot(fl[:, 0], fl[:, 1], color=GREY, lw=0.8, ls="-", label="CAD blade flat |y| 3.75 (fillets inside it)")
        if part == "nut":
            sl = P.faces[1].outer.points(0.005)
            sl = np.vstack([sl, sl[:1]])
            ax.plot(sl[:, 0], sl[:, 1], color=GREY, lw=1.0, ls=":", label="CAD slot wall face |y| 1.5 (removed for |y| < 1.5)")
        ax.plot(*P.pivot_B, marker="+", color=INK, ms=14, mew=1.6, ls="none", label=f"CAD pivot B({P.pivot_B[0]}, {P.pivot_B[1]})")
        for set_name, rec in sims.items():
            col, ls = SIM_STYLE[set_name]
            poly = rec[part]["poly_rel_B"]
            for piv, prs in rec[part]["pivots"].items():
                placed = poly + np.array(piv)
                at_cad = poly + np.array(P.pivot_B)
                q = np.vstack([placed, placed[:1]])
                lw = 1.3 if len(rec[part]["pivots"]) == 1 or piv == max(rec[part]["pivots"], key=lambda k: len(rec[part]["pivots"][k])) else 0.9
                ax.plot(q[:, 0], q[:, 1], color=col, ls=ls, lw=lw,
                        label=f"sim {set_name} ({', '.join(prs)}) about B({piv[0]:.3f}, {piv[1]:.3f})")
                ax.plot(*piv, marker="x", color=col, ms=9, mew=1.4, ls="none")
                for loop, label in cads:
                    cpts = loop.points(0.005)
                    r1 = g.outline_distance(placed, cpts)
                    r2 = g.outline_distance(at_cad, cpts)
                    dist.append({"part": part, "sim_set": set_name, "presets": prs, "sim_pivot_B": list(piv),
                                 "cad": f"{cname} {label}", "cad_pivot_B": list(P.pivot_B),
                                 "as_sim_places_it": {k: round(v, 3) for k, v in r1.items()},
                                 "moved_to_cad_pivot": {k: round(v, 3) for k, v in r2.items()}})
        ax.set_aspect("equal")
        ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(6))
        ax.grid(True, color="#e6e6e6", lw=0.6)
        ax.set_xlabel("x in frame B (mm)")
        ax.set_ylabel("z in frame B (mm)")
        ax.set_title(f"{part}: simulator outlines on the CAD-02 as-built outline, saved pose (drawings only)", fontsize=10)
        ax.legend(fontsize=7, loc="upper left", bbox_to_anchor=(1.01, 1.0), frameon=False)
        fig.savefig(OUT / f"asbuilt_overlay_{part}.png", dpi=150, bbox_inches="tight")
        plt.close(fig)
    tables["sim_vs_cad"] = dist
    (OUT / "asbuilt_geometry_tables.json").write_text(json.dumps(tables, indent=1, default=lambda o: list(o)), encoding="utf-8")


if __name__ == "__main__":
    main()
