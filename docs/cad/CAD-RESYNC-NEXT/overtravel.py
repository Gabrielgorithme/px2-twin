"""CAD-RESYNC-NEXT step 4: trigger over-travel on the exported mesh set alone (no single-part STEP).

stop  = trigger angle from the CAD pose at which the halves' stop window meets the SafetyStopBolt (TRIG-STOP-TRIM's
        measure.py: section cuts at |y| 2.6-4.8, exact D4 bolt);
need  = the largest, over the sear's opening, of the smallest trigger angle at which the Ø7 roller is clear of the
        trigger group (halves + release block), section cuts over the roller's width (TRIG-INSERT section 4).
Both in the twin's frame: trigger 0 = CAD pose, pull +.

    python docs/cad/CAD-RESYNC-NEXT/overtravel.py [mesh_id ...]   -> overtravel.json
"""
import json
import sys
from pathlib import Path

import numpy as np
from shapely import affinity
from shapely.geometry import Point
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "docs/cad/TRIG-STOP-TRIM")]
import measure as M  # noqa: E402  (TRIG-STOP-TRIM's cut / contact / turn, unchanged)

CC = M.CC
WORST = M.WORST
SPEC = json.loads((ROOT / "data/twin/builds/p2_pick_latch_spec.json").read_text(encoding="utf-8"))
S = tuple(SPEC["pivots_B"]["sear"])


def measure(mesh_id):
    sc = CC._scene(mesh_id)
    bolt = Point(M.cut(CC._mesh(sc, "SafetyStopBolt#1"), 3.0).centroid).buffer(2.0, 512)
    stop, rest = {}, {}
    for part, s in (("TriggerLeft", 1), ("TriggerRight", -1)):
        m = CC._mesh(sc, part + "#1")
        cuts = [M.cut(m, s * y) for y in (2.6, 3.0, 4.0, 4.8)]
        stop[part] = min(M.contact(c, bolt, 10.0, 25.0) for c in cuts)
        rest[part] = max(M.contact(c, bolt, 10.0, -3.0) for c in cuts)
    rol = CC._mesh(sc, "SearRoller#1")
    c0 = 0.5 * (rol.bounds[0] + rol.bounds[1])[[0, 2]]
    y0, y1 = rol.bounds[:, 1]
    ys = np.linspace(y0 + 0.02, y1 - 0.02, 9)
    group = [CC._mesh(sc, n) for n in CC.TRIGGER_NODES]
    secs = [unary_union([k for m in group if m.bounds[0][1] < y < m.bounds[1][1] and (k := M.cut(m, y)) is not None]) for y in ys]

    def need(op):
        r = affinity.rotate(Point(c0), op, origin=S).buffer(3.5, 256)       # the sear opens counter-clockwise in B (x, z)
        hit = lambda t: any(M.turn(g, t).intersection(r).area > 1e-6 for g in secs)
        t = 26.0
        if hit(t):
            return None
        while t > -1.0 and not hit(t - 0.25):
            t -= 0.25
        lo, hi = t - 0.25, t
        for _ in range(14):
            q = 0.5 * (lo + hi)
            lo, hi = (q, hi) if hit(q) else (lo, q)
        return hi
    curve = {round(float(o), 2): need(o) for o in np.arange(0.0, 45.1, 1.0)}
    pk = max((v, k) for k, v in curve.items() if v is not None)
    fine = {round(float(o), 2): need(o) for o in np.arange(pk[1] - 1.5, pk[1] + 1.51, 0.1)}
    n, at = max((v, k) for k, v in fine.items() if v is not None)
    st = min(stop.values())
    arm = float(np.hypot(*(np.array(affinity.rotate(Point(c0), at, origin=S).coords[0]) - np.array(M.T))))
    return dict(mesh_id=mesh_id, stop_deg={k: round(v, 3) for k, v in stop.items()}, rest_deg={k: round(v, 3) for k, v in rest.items()},
                roller_centre_B=[round(float(v), 4) for v in c0], roller_y_mm=[round(float(y0), 3), round(float(y1), 3)],
                need_deg=round(n, 3), need_at_sear_open_deg=at, margin_deg=round(st - n, 3),
                roller_centre_from_trigger_pivot_mm=round(arm, 3), margin_mm=round(np.radians(st - n) * arm, 3),
                margin_over_worst_deg=round(st - n - WORST, 3), curve={k: None if v is None else round(v, 3) for k, v in curve.items()})


if __name__ == "__main__":
    ids = sys.argv[1:] or ["px2_2026-12-21", "px2_2026-12-22"]
    res = {"label": "simulated (rigid), geometry of the exported mesh sets", "worst_stack_deg": WORST, "sets": [measure(i) for i in ids]}
    (HERE / "overtravel.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    for r in res["sets"]:
        print({k: v for k, v in r.items() if k != "curve"})
        print("   ", list(r["curve"].items())[::3])
