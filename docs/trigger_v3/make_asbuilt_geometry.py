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


def _envelope_loop_points(loop: dict, n_arc: int = 2000) -> list:
    """Points of a CAD-01 envelope loop (lines; arcs through p0, pm, p1 about c; the envelope has no span_deg,
    so the sweep is the one that passes through pm). Used for a neighbour only, not for a latch part."""
    pts = []
    for sg in loop["segments"]:
        if sg["type"] == "line":
            pts += [sg["p0"], sg["p1"]]
        elif sg["type"] == "arc":
            c = np.array(sg["c"]); a0, am, a1 = (np.arctan2(*(np.array(sg[k]) - c)[::-1]) for k in ("p0", "pm", "p1"))
            d1, dm = (a1 - a0) % (2 * np.pi), (am - a0) % (2 * np.pi)
            sweep = d1 if dm < d1 else d1 - 2 * np.pi
            t = a0 + np.linspace(0.0, sweep, n_arc)
            pts += list(np.c_[c[0] + sg["r"] * np.cos(t), c[1] + sg["r"] * np.sin(t)])
        else:
            raise ValueError(sg["type"])
    return [tuple(map(float, q)) for q in pts]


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
                            "features": [f.kind for f in b.features], "exact": b.exact,
                            "bracket_outer_area_mm2": round(b.bracket_outer.area(), 4) if b.bracket_outer else None,
                            "bracket_outer_lowest_z_B": round(b.bracket_outer.zmin(), 4) if b.bracket_outer else None,
                            "note": b.note} for b in P.bands]
                       for n, P in parts.items()}

    # ---- pair closest approach and y overlaps (geometry in the saved pose; reader's pair_table)
    def rnd(o):
        if isinstance(o, float):
            return round(o, 6)
        if isinstance(o, dict):
            return {k: rnd(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [rnd(v) for v in o]
        return o

    tables["pairs"] = rnd(g.pair_table(parts, snap))

    # ---- what the reader did to points-only loops, and whether each returned loop is simple
    tables["loops"] = [{"part": n, "y": f.y, "key": lo.key, "outer": lo.outer, "exact": lo.exact, "simple": lo.simple,
                        "polyline_edges": lo.polyline_edges, "joints_closed_by_a_line_mm": rnd([x for x in lo.gaps if x > g.JOIN_TOL_MM]),
                        "snapshot_max_joint_gap_mm": rnd(max(lo.snapshot_gaps, default=0.0)), "trims": rnd(lo.trims)}
                       for n, P in parts.items() for f in P.faces for lo in [f.outer] + f.holes]

    # ---- sear blind hole: section areas through its y band
    S = parts["Sear-1"]
    bh = next(f for f in S.features if f.kind == "blind_hole")
    full = S.section(0.5 * (bh.y_band[1] + S.y_range[1])).polygon().area
    tables["sear_blind_hole"] = {
        "key": bh.key, "y_band": list(bh.y_band), "d": bh.data["d"], "depth_mm": bh.data["depth_mm"],
        "section_area_outside_the_band_mm2": round(full, 4),
        "section_area_by_y_mm2": [[round(y, 3), round(S.section(y).polygon().area, 4)] for y in (0.0, 0.2, 0.4, 0.6, 0.79)],
        "material_behind_the_floor": bh.data["material_behind_the_floor"]}

    # ---- neighbour not in latch_polygons: TriggerSpringSupport-1 (audit TRIG-16.2 finding 3), from the
    # 2026-11-30 trigger-zone envelope (CAD-01, Load configuration). Its y faces are exact loops in the same format.
    from shapely.geometry import Polygon
    env_path = g.REPO / "data" / "cad_snapshots" / "2026-11-30_trigger_zone_envelope.json"
    env = json.loads(env_path.read_text(encoding="utf-8"))
    k = next(i for i, nb in enumerate(env["neighbours"]) if nb["name"] == "TriggerSpringSupport-1")
    nb = env["neighbours"][k]
    sf = nb["side_faces_B"][0]
    lo = next(lo for lo in sf["loops"] if lo["outer"])
    sup = Polygon(_envelope_loop_points(lo))
    T, S = parts["TriggerLeft-1"], parts["Sear-1"]
    sec_mid, sec_lobe = T.section(1.0), T.section(5.0)
    cands = {"trigger y 0 outline (|y| < 3.75)": Polygon(sec_mid.outer.points(1e-5)),
             "trigger lobe outline (|y| 5.25 face)": Polygon(sec_lobe.outer.points(1e-5)),
             "sear outline (+-5.25 face)": Polygon(S.section(3.0).outer.points(1e-5))}
    tables["neighbour_trigger_spring_support"] = {
        "key": f"{env_path.relative_to(g.REPO).as_posix()} neighbours[{k}] ({nb['instance']})",
        "y_range_B": nb["y_range_B"], "bbox_B": nb["bbox_B"], "face_used": f"side_faces_B[0] (y {sf['level_mm']})",
        "pose": "saved Load pose of the 2026-11-30 read; that the Slider had not moved by the CAD-02 read is inferred, not read",
        "in_latch_polygons": False,
        "distance_mm_saved_pose": {kk: round(float(sup.distance(v)), 4) for kk, v in cands.items()}}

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
        if part == "sear":
            sh = P.section(0.0).outer.points(0.005)
            sh = np.vstack([sh, sh[:1]])
            ax.plot(sh[:, 0], sh[:, 1], color=GREY, lw=1.0, ls=":", label="CAD section y 0 (blind hole d1.6, |y| < 0.8)")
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
