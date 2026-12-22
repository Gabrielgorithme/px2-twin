"""BUILD-DOCS-FIX: the bench-sheet numbers no earlier task had. Nothing here changes a design value.

geo  (computed from the CAD export px2_2026-12-21 with the release block as saved 12-21): section 3's strip (sear pivot pin to
     release block, against the rest) and section 5 item 8 (lever and latch position of the sear roller, spring lever ratio, scale reading)
run  (simulated, TRIG-TOL-REAL's model): break at rest -1.00 with the trigger spring out (S1 1 N mm: tests 1, 2, 2b) and at
     100 / 300 N with it in (section 2 step 8). The corner needs TRIG-TOL-REAL's oat rows: appended to RAW first.
    python docs/trigger_hw/bench_fix.py run | geo      -> audit_out/build_docs_fix/rows.jsonl | docs/trigger_hw/bench_fix.json
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for q in ("docs/trig_selfhold", "docs/trig_tol_real", "."):
    sys.path.insert(0, str(ROOT / q))
import tol_real as T  # noqa: E402

T.RAW = T.H.RAW = ROOT / "audit_out" / "build_docs_fix"
SEAR, TRIG, COIL = (-195.43266, 9.59015), (-215.89, 6.0), (-210.621, 11.662)    # B; coil seated, SEAR-CAD spring_s18.json
MU, LEG, RATE = 0.15, 9.4, 12.846                                              # assumed; S1 mm; N mm/deg (spring_s18.json)


def sets(_):
    D, L = T.draws(), []
    for F in (100.0, 200.0, 331.0, 517.0):
        L += [T.nominal(f"out_{F:.0f}_{c}", F, c, -1.0, S1=1.0) for c in ("mu030", "mu005")]
    for t, d in (("sh14", D["sh14"]), ("sh06", D["sh06"]), ("open", T.vec(T.corner("open")))):
        c = "mu030" if t == "sh06" else "mu005"
        L += [T.case(f"out_{t}_{F:.0f}_{c}", F, c, -1.0, tol=d, S1=1.0) for F in (100.0, 331.0, 517.0)]
    L += [T.case(f"in_{t}_100_{c}", 100.0, c, -1.0, tol=D[t]) for t, c in (("sh14", "mu005"), ("sh06", "mu030"))]
    return L + [T.nominal(f"nom_{F:.0f}_{c}", F, c, -1.0) for F in (100.0, 300.0, 600.0) for c in ("mu030", "mu005")]


T.sets = sets


def geo():
    import numpy as np
    import cad_shape as CS
    from px2_twin import cad_outline as CO
    from px2_twin.sims.latch_contact import cad_contact as CC
    from shapely import affinity
    from shapely.geometry import LineString, Point, Polygon
    sc = CC._scene(CC.MESH_SET)
    P, Q = np.array(SEAR), np.array(TRIG)
    c = CC._mesh(sc, "SearRoller#1").bounds.mean(0)[[0, 2]]
    m = CS.mesh_B(ROOT / "docs/cad/TRIG-SELFHOLD/TriggerReleaseBlock_saved.step")
    blk = Polygon(CO.outline_of(CO._project_y(m.vertices, m.faces), 0.0))
    pin = Point(P).buffer(1.5, 256)
    # trigger mesh as exported = rest -0.80 (TRIG-STOCK -0.805, TRIG-STOP-TRIM); more rest turns it ccw in (x, z)
    strip = {f"{r:.2f}": round(pin.distance(affinity.rotate(blk, -(r + 0.80), origin=tuple(Q))), 3) for r in (-0.8, -0.9, -1.0, -1.1)}
    r = float(np.hypot(*(c - P)))
    sear, ax = affinity.rotate(CS._cut(CC._mesh(sc, "Sear#1"), 4.375), 0).buffer(0.7, 64), np.array(COIL)

    def leg(op):
        s = affinity.rotate(sear, op, origin=tuple(P))
        for g in np.arange(-60, 20, 0.02):
            u = np.array([math.cos(math.radians(g)), math.sin(math.radians(g))])
            w = LineString([ax, ax + LEG * u]).intersection(s)
            if not w.is_empty:
                q = np.array(w.centroid.coords[0]) - P
                return g, u, q, -(q[0] * u[0] + q[1] * u[1]) / LEG
    g0, u, q, k = leg(0.0)
    N = 68.0 / LEG
    fr = MU * N * abs(q[0] * u[1] - q[1] * u[0]) + MU * 1.5 * (N + 3.75)
    kg = lambda t: round(1000 * t / r / 9.80665, 1)
    gap = lambda op: float(np.hypot(*(P + np.array([[math.cos(op), -math.sin(op)], [math.sin(op), math.cos(op)]]) @ (c - P) - Q))) - 5.0
    out = {"labels": "geo computed from the CAD export; sim simulated (2D); spring rate, friction and bands assumed",
           "strip_pin_to_block_mm_by_rest": strip,
           "item8": {"roller_lever_mm": round(r, 3), "over_pin_and_roller_mm": round(r + 5.0, 2), "strip_latch_mm": round(gap(0.0), 3),
                     "strip_mm_per_deg": round(gap(math.radians(1)) - gap(0.0), 3), "closing_per_coil_torque": round(k, 4),
                     "jig_65.9_70.1_Nmm_gives_closing_Nmm": [round(k * v, 1) for v in (65.9, 70.1)],
                     "grams_at_40.5_43.1_Nmm": [kg(40.5), kg(43.1)], "grams_per_deg_of_S2_bend": kg(RATE * k),
                     "friction_each_way_Nmm_and_grams_mu0.15": [round(fr, 1), kg(fr)]},
           "sim_rest-1.00": {n: {o: round(v[o], 3) for o in ("break_deg", "R6_deg", "pull_r38_N")} for n, v in sorted(T.rows_ok().items())
                             if not n.startswith("oat_")}}
    (ROOT / "docs/trigger_hw/bench_fix.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    geo() if sys.argv[1:] == ["geo"] else T.run("x", "4")
