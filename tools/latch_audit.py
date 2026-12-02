"""Independent latch audit: zoomed contact renders, contact-edge metrics, as-machined check, pivot tolerance sweep.

Usage (from DigitalTwin/):
    python -m tools.latch_audit --preset frozen_2026_11_29 --out audit_out
    python -m tools.latch_audit --preset my_candidate --tol --out audit_out

Read-only on the repo: writes only into --out. Clears the engine cache between tolerance runs
(latch_contact caches on the profile_spec_file NAME, not its contents).

2026-11-30 additions (trigger agent, separate change for the reviewer to accept or reject; every original output
key keeps its meaning):
  * Layers: when latch_contact outputs `sear_vs_nut_rings_rel_B` (a forked sear whose cheeks sit outside the nut's y
    band), the nut-sear contact metrics, the as-machined neighbour overlap between nut and sear, and the nut-sear
    zoom render use those rings instead of the full sear outline. Single-layer designs are unchanged.
  * `*_nearest_convex_corner_windowed_mm`: corner = convex turn >= 30 deg within 0.25 mm of boundary (the twin's
    vertex measure, on the k = 1 outlines). The original vertex test misses discretised edge breaks and small radii.
    TRIG-20: since Gabriel's decision A (2026-12-01) the twin's latch_corner_contact measures R1 / R3 / R4 along the
    true flat to the edge-break tangent point wherever the spec carries the generator's features; that figure is
    reported as `corner_measure` (the sim's unrounded outputs) and, per key frame, `corner_true_*` (the frame's own
    values, present on held trigger-pull frames). The windowed vertex figures stay as they were.
  * `*_tooth_dia_near_contact_mm`: largest inscribed circle whose edge passes within 0.5 mm of the contact. The
    original `*_inscribed_dia_r0.5_mm` caps at 1.0 mm by construction (centres within 0.5 mm of a boundary point).
  * Tolerance sweep: `converged_refined` re-runs at half travel step AND half trigger step and accepts a break
    angle inside the coarse interval (break - step, break]. `converged` is unchanged.
"""

from __future__ import annotations

import argparse
import copy
import json
import math
import os
import tempfile
from pathlib import Path

import numpy as np
from shapely.geometry import MultiPolygon, Point, Polygon

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import TwinEngine, load_preset
from px2_twin.core.paths import SNAPSHOTS_DIR
import px2_twin.sims.latch_contact.sim as L

BODY_OUTLINE = Path(__file__).resolve().parents[2] / "Handoff_2026-11-29" / "data" / "cad_temp" / "px2_outlines.json"


def place(piv, poly, deg_n):
    a = math.radians(-deg_n)
    c, s = math.cos(a), math.sin(a)
    return [(piv[0] + x * c - z * s, piv[1] + x * s + z * c) for x, z in poly]


def bodies(lc, f):
    out = {"nut": Polygon(place(lc["nut_pivot_B"], lc["nut_poly_rel_B"], f["nut_deg"]))}
    if f["sear_deg"] is not None and lc.get("sear_vs_nut_rings_rel_B"):
        out["sear@nut"] = MultiPolygon([Polygon(place(lc["sear_pivot_B"], r, f["sear_deg"])) for r in lc["sear_vs_nut_rings_rel_B"]])
    if f["sear_deg"] is not None:
        out["sear"] = Polygon(place(lc["sear_pivot_B"], lc["sear_poly_rel_B"], f["sear_deg"]))
    if f["trigger_deg"] is not None:
        out["trigger"] = Polygon(place(lc["trigger_pivot_B"], lc["trigger_poly_rel_B"], f["trigger_deg"]))
    return out


def key_frames(lc):
    ph = lambda p: [f for f in lc["frames"] if f["phase"] == p]
    out = {}
    if ph("pull_away"):
        out["latched"] = ph("pull_away")[-1]
    if ph("trigger_pull"):
        out["pre_break"] = ph("trigger_pull")[-1]
    if ph("fire"):
        out["break"] = ph("fire")[0]
        out["open"] = ph("fire")[-1]
    return out


def corners(poly: Polygon, min_turn_deg: float = 30.0):
    """Convex and concave corners of a CCW polygon: (x, z, included_angle_deg, convex)."""
    pts = list(poly.exterior.coords)[:-1]
    if not poly.exterior.is_ccw:
        pts = pts[::-1]
    res = []
    n = len(pts)
    for i in range(n):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
        v1 = (b[0] - a[0], b[1] - a[1])
        v2 = (c[0] - b[0], c[1] - b[1])
        turn = math.degrees(math.atan2(v1[0] * v2[1] - v1[1] * v2[0], v1[0] * v2[0] + v1[1] * v2[1]))
        if abs(turn) >= min_turn_deg:
            res.append((b[0], b[1], 180.0 - abs(turn), turn > 0))
    return res


def windowed_convex_corners(poly, turn_deg: float = 30.0, window: float = 0.25):
    """Convex corner points: boundary stretches that turn >= turn_deg (convex) within `window` mm of arc length."""
    polys = list(poly.geoms) if poly.geom_type == "MultiPolygon" else [poly]
    out = []
    for P in polys:
        pts = np.asarray(P.exterior.coords)[:-1]
        if not P.exterior.is_ccw:
            pts = pts[::-1]
        v1 = pts - np.roll(pts, 1, axis=0)
        v2 = np.roll(pts, -1, axis=0) - pts
        turn = np.degrees(np.arctan2(v1[:, 0] * v2[:, 1] - v1[:, 1] * v2[:, 0], np.sum(v1 * v2, axis=1)))
        seg = np.hypot(v2[:, 0], v2[:, 1])
        s_arc = np.concatenate([[0.0], np.cumsum(seg)[:-1]])
        per = float(np.sum(seg))
        for i in range(len(pts)):
            if turn[i] <= 0:
                continue
            d = np.abs(s_arc - s_arc[i])
            d = np.minimum(d, per - d)
            if float(np.sum(turn[d <= window / 2 + 1e-12])) >= turn_deg:
                out.append((float(pts[i, 0]), float(pts[i, 1])))
    return out


def tooth_dia_near_contact(poly, c, reach: float = 0.5, search: float = 3.0, n: int = 61) -> float:
    """Largest inscribed circle (diameter) whose edge passes within `reach` of contact c."""
    best = 0.0
    bnd = poly.boundary
    for x in np.linspace(c[0] - search, c[0] + search, n):
        for z in np.linspace(c[1] - search, c[1] + search, n):
            p = Point(x, z)
            if not poly.contains(p):
                continue
            r = bnd.distance(p)
            if math.hypot(x - c[0], z - c[1]) <= r + reach:
                best = max(best, 2.0 * r)
    return best


def local_inscribed_diameter(poly: Polygon, c, radius: float) -> float:
    """Largest inscribed-circle diameter of the body among points within `radius` of contact c."""
    best = 0.0
    for x in np.linspace(c[0] - radius, c[0] + radius, 41):
        for z in np.linspace(c[1] - radius, c[1] + radius, 41):
            p = Point(x, z)
            if math.hypot(x - c[0], z - c[1]) <= radius and poly.contains(p):
                best = max(best, 2.0 * poly.boundary.distance(p))
    return best


def contact_metrics(lc, f):
    b = bodies(lc, f)
    out = {}
    for key, pair in (("contact_ns_B", ("nut", "sear")), ("contact_st_B", ("sear", "trigger"))):
        c = f.get(key)
        if c is None or pair[1] not in b:
            continue
        m = {"contact_B": c}
        for nm in pair:
            P = b["sear@nut"] if (nm == "sear" and key == "contact_ns_B" and "sear@nut" in b) else b[nm]
            if P.geom_type == "MultiPolygon":
                conv = [k for g in P.geoms for k in corners(g) if k[3]]
            else:
                conv = [k for k in corners(P) if k[3]]
            wc = windowed_convex_corners(P)
            if wc:
                m[f"{nm}_nearest_convex_corner_windowed_mm"] = round(min(math.dist(q, c) for q in wc), 3)
            m[f"{nm}_tooth_dia_near_contact_mm"] = round(tooth_dia_near_contact(P, c), 3)
            if conv:
                k = min(conv, key=lambda k: math.dist((k[0], k[1]), c))
                m[f"{nm}_nearest_convex_corner_mm"] = round(math.dist((k[0], k[1]), c), 3)
                m[f"{nm}_that_corner_included_deg"] = round(k[2], 1)
            m[f"{nm}_inscribed_dia_r0.5_mm"] = round(local_inscribed_diameter(P, c, 0.5), 3)
            m[f"{nm}_inscribed_dia_r1.0_mm"] = round(local_inscribed_diameter(P, c, 1.0), 3)
        out[key] = m
    return out


def as_machined_delta(lc, f, tool_r: float, edge_break: float):
    """Material a tool of radius tool_r leaves in inside corners, and material an edge break removes, near contacts."""
    b = bodies(lc, f)
    near = [Point(*f[k]).buffer(1.5) for k in ("contact_ns_B", "contact_st_B") if f.get(k)]
    res = {}
    for nm, P in b.items():
        if nm == "sear@nut":
            continue
        added = P.buffer(tool_r, join_style=1).buffer(-tool_r, join_style=1).difference(P)
        removed = P.difference(P.buffer(-edge_break, join_style=1).buffer(edge_break, join_style=1))
        a_add = sum(added.intersection(z).area for z in near)
        a_rem = sum(removed.intersection(z).area for z in near)
        clash = 0.0
        for on, O in b.items():
            if on == nm or on == "sear@nut":
                continue
            # layered parts: the nut only meets the sear's rings seen by the nut
            if "sear@nut" in b and {nm, on} == {"nut", "sear"}:
                O = b["sear@nut"] if on == "sear" else O
                if nm == "sear":
                    continue
            clash += added.intersection(O).area
        res[nm] = {"added_near_contacts_mm2": round(a_add, 4), "removed_near_contacts_mm2": round(a_rem, 4),
                   "inside_corner_fill_overlaps_neighbour_mm2": round(clash, 4)}
    return res


def render(lc, out_dir: Path, tag: str):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MP

    kf = key_frames(lc)
    body = json.loads(BODY_OUTLINE.read_text()) ["body"] if BODY_OUTLINE.exists() else []
    colors = {"nut": "#9c6", "sear": "#e96", "trigger": "#8ab"}
    fig, axs = plt.subplots(3, len(kf), figsize=(5 * len(kf), 14))
    for j, (nm, f) in enumerate(kf.items()):
        b = bodies(lc, f)
        views = [((-232, -170), (-12, 30), "overview")]
        for k in ("contact_ns_B", "contact_st_B"):
            c = f.get(k) or (kf["latched"].get(k) if "latched" in kf else None)
            if c:
                views.append(((c[0] - 1.8, c[0] + 1.8), (c[1] - 1.8, c[1] + 1.8), k))
        for i, (xl, zl, vn) in enumerate(views[:3]):
            ax = axs[i][j]
            if vn == "overview":
                for loop in body:
                    ax.add_patch(MP([(x + 5.24, z) for x, z in loop["pts"]], closed=True, fill=False, ec="0.6", lw=0.6))
                ax.add_patch(plt.Circle(f["string_B"], 1.5, fc="y", ec="k"))
            for bn, P in b.items():
                if bn == "sear@nut":
                    continue
                if bn == "sear" and vn == "contact_ns_B" and "sear@nut" in b:
                    for g in b["sear@nut"].geoms:
                        ax.add_patch(MP(list(g.exterior.coords), closed=True, fc=colors["sear"], ec="k", lw=0.7, alpha=0.75))
                    continue
                ax.add_patch(MP(list(P.exterior.coords), closed=True, fc=colors[bn], ec="k", lw=0.7, alpha=0.75))
            for k in ("contact_ns_B", "contact_st_B"):
                if f.get(k):
                    ax.plot(*f[k], "rx", ms=9)
            ax.set_xlim(*xl); ax.set_ylim(*zl); ax.set_aspect("equal"); ax.grid(alpha=0.3); ax.minorticks_on()
            ax.set_title(f"{nm} | {vn} | nut {f['nut_deg']:.2f} sear {f['sear_deg']} trig {f['trigger_deg']}", fontsize=8)
    plt.tight_layout()
    p = out_dir / f"{tag}_contacts.png"
    plt.savefig(p, dpi=110)
    plt.close(fig)
    return p


def spec_for(design, cad, lc):
    """Spec dict usable by latch_contact profile_spec_file (from the preset's spec, or from CAD baseline)."""
    if design.latch.profile_spec_file:
        p = Path(design.latch.profile_spec_file)
        if not p.exists():
            p = SNAPSHOTS_DIR / design.latch.profile_spec_file
        return json.loads(p.read_text())
    return {
        "pivots_B": {"nut": list(design.latch.nut_pivot_B), "sear": list(lc["sear_pivot_B"]), "trigger": list(lc["trigger_pivot_B"])},
        "profiles_rel_B": {"nut": lc["nut_poly_rel_B"], "sear": lc["sear_poly_rel_B"], "trigger": lc["trigger_poly_rel_B"]},
    }


def tolerance_sweep(eng, cad, design, lc0, steps=(0.05, 0.10, 0.15), stops=(-1.0, 1.0)):
    spec = spec_for(design, cad, lc0)
    tmp = tempfile.mkdtemp()
    orig = L._build_latch_cfg
    stop = [None]

    def patched(d, c):
        cfg = orig(d, c)
        if stop[0] is not None:
            cfg["parts"]["trigger"]["min"] = stop[0]
        return cfg

    L._build_latch_cfg = patched
    rows = []
    cases = [("nominal", (0, 0), (0, 0), None)]
    for d in steps:
        for sg in (1, -1):
            v = sg * d
            cases += [(f"sear_z{v:+.2f}", (0, v), (0, 0), None), (f"sear_x{v:+.2f}", (v, 0), (0, 0), None),
                      (f"trig_z{v:+.2f}", (0, 0), (0, v), None), (f"trig_x{v:+.2f}", (0, 0), (v, 0), None)]
        for sz, tz in ((d, -d), (-d, d)):
            cases.append((f"sear_z{sz:+.2f}&trig_z{tz:+.2f}", (0, sz), (0, tz), None))
    cases += [(f"trig_stop{s:+.1f}deg", (0, 0), (0, 0), s) for s in stops]
    try:
        for name, ds, dt, st in cases:
            sp = copy.deepcopy(spec)
            sp["pivots_B"]["sear"] = [spec["pivots_B"]["sear"][0] + ds[0], spec["pivots_B"]["sear"][1] + ds[1]]
            sp["pivots_B"]["trigger"] = [spec["pivots_B"]["trigger"][0] + dt[0], spec["pivots_B"]["trigger"][1] + dt[1]]
            p = os.path.join(tmp, f"case_{len(rows)}.json")
            Path(p).write_text(json.dumps(sp))
            res_by_step = []
            tstep = float(getattr(design.solver, "latch_trigger_step_deg", 0.25))
            for step, tst in ((design.solver.latch_travel_step_mm, tstep), (design.solver.latch_travel_step_mm / 2, tstep),
                              (design.solver.latch_travel_step_mm / 2, tstep / 2)):
                dd = design.model_copy(deep=True)
                dd.latch.profile_spec_file = p
                dd.solver.latch_travel_step_mm = step
                if hasattr(dd.solver, "latch_trigger_step_deg"):
                    dd.solver.latch_trigger_step_deg = tst
                if hasattr(dd.solver, "latch_convergence_check"):
                    dd.solver.latch_convergence_check = False
                stop[0] = st
                eng.clear_cache()
                lc = eng.run(dd, cad=cad, targets=["latch_contact"]).sims["latch_contact"]
                res_by_step.append(lc)
            a, b, c3 = res_by_step
            ba, bc = a["sear_break_deg"], c3["sear_break_deg"]
            refined = (a["captured"] == c3["captured"] and a["released"] == c3["released"]
                       and ((ba is None and bc is None) or (ba is not None and bc is not None and ba - tstep - 1e-9 < bc <= ba + 1e-9)))
            kf = key_frames(a)
            cm = contact_metrics(a, kf["latched"]) if a["captured"] and "latched" in kf else {}
            rows.append({
                "case": name, "captured": a["captured"], "released": a["released"],
                "break_deg": a["sear_break_deg"], "neutral_deg": a["trigger_neutral_angle_deg"],
                "pull_N": a["peak_trigger_pull_N"], "N_ns": a["latched_N_ns_N"], "N_st": a["latched_N_st_N"],
                "converged": (a["captured"] == b["captured"] and a["sear_break_deg"] == b["sear_break_deg"]),
                "converged_refined": refined,
                "ns_edge_mm": cm.get("contact_ns_B", {}).get("sear_nearest_convex_corner_mm"),
                "st_edge_mm": cm.get("contact_st_B", {}).get("sear_nearest_convex_corner_mm"),
                "ns_edge_windowed_mm": min([v for k, v in cm.get("contact_ns_B", {}).items() if k.endswith("corner_windowed_mm")] or [None], key=lambda v: 1e9 if v is None else v),
                "st_edge_windowed_mm": min([v for k, v in cm.get("contact_st_B", {}).items() if k.endswith("corner_windowed_mm")] or [None], key=lambda v: 1e9 if v is None else v),
            })
            print(rows[-1], flush=True)
    finally:
        L._build_latch_cfg = orig
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preset", required=True)
    ap.add_argument("--out", default="audit_out")
    ap.add_argument("--tol", action="store_true", help="run sear/trigger pivot + trigger stop tolerance sweep")
    ap.add_argument("--tool-r", type=float, default=0.5, help="smallest cutter radius (mm)")
    ap.add_argument("--edge-break", type=float, default=0.1, help="edge break radius (mm)")
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    eng, cad = TwinEngine(), load_snapshot()
    design = load_preset(a.preset)
    eng.clear_cache()
    lc = eng.run(design, cad=cad).sims["latch_contact"]
    report = {"preset": a.preset, "captured": lc["captured"], "released": lc["released"],
              "break_deg": lc["sear_break_deg"], "neutral_deg": lc["trigger_neutral_angle_deg"],
              "pull_N": lc["peak_trigger_pull_N"], "frames": {}}
    report["corner_measure"] = {k: lc.get(k) for k in (
        "corner_measure_R1", "corner_measure_R3_R4", "corner_R1_latch_mm", "corner_R3_latch_mm", "corner_R4_mm",
        "corner_R1_window_mm", "corner_vertex_R1_latch_mm", "corner_vertex_R3_latch_mm", "corner_vertex_R4_mm",
        "corner_vertex_R1_window_mm", "corner_export_facet_k")}
    for nm, f in key_frames(lc).items():
        report["frames"][nm] = {"contacts": contact_metrics(lc, f),
                                "corner_true": {k: f.get(k) for k in ("corner_true_ns_mm", "corner_true_ns_at",
                                                                      "corner_true_st_mm", "corner_true_st_at")},
                                "as_machined": as_machined_delta(lc, f, a.tool_r, a.edge_break)}
    report["render"] = str(render(lc, out, a.preset))
    if a.tol:
        report["tolerance"] = tolerance_sweep(eng, cad, design, lc)
    (out / f"{a.preset}_audit.json").write_text(json.dumps(report, indent=2))
    print(json.dumps({k: v for k, v in report.items() if k != "tolerance"}, indent=1))


if __name__ == "__main__":
    main()
