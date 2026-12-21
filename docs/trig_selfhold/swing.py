"""TRIG-SELFHOLD step 6: does the roller, or a sear arm, catch the trigger halves anywhere in the swing? Old and new block.

3D cuts of the CAD export: the roller plane (|y| <= 3: halves cut at y 2.9 plus the block) and the arm planes (y 3.55 to 5,
sear arm against trigger cheek). The sear opens from its CAD pose; at each sear angle the trigger is turned to where the
roller rests on the block (touch pose), from both sides, and every other free pose is searched for a roller-halves touch.
    python docs/trig_selfhold/swing.py   -> docs/trig_selfhold/swing.json   (simulated, rigid, geometry from the CAD)
"""
import json
import sys
from pathlib import Path

import numpy as np
from shapely import affinity
from shapely.geometry import Point

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cad_shape as K  # noqa: E402
import selfhold as H  # noqa: E402

CC = K.CC
D = K.ROOT / "docs/cad/TRIG-SELFHOLD"
LAT, STOP = -0.8, 20.56                                 # trigger rest and stop (deg, pull +)


def main():
    from shapely.geometry import Polygon
    sc = CC._scene(CC.MESH_SET)
    spec = json.loads((H.ROOT / "data/twin/builds/p2_pick_latch_spec.json").read_text(encoding="utf-8"))
    S, T = (tuple(spec["pivots_B"][k]) for k in ("sear", "trigger"))
    ro = CC.roller_exact(sc)["c_B"]
    roller = Point(ro).buffer(3.5, 512)
    L, SE = CC._mesh(sc, "TriggerLeft#1"), CC._mesh(sc, "Sear#1")
    rt = lambda g, t: affinity.rotate(g, -t, origin=T)   # trigger pulled by t: clockwise in B (x, z)
    rs = lambda g, a: affinity.rotate(g, a, origin=S)
    ys = (3.55, 4.0, 4.6, 5.0)
    arm, chk = [K._cut(SE, y) for y in ys], [K._cut(L, y) for y in ys]
    halves = K._cut(L, 2.9)
    lim = [abs(v) for v in CC.roller_exact(sc)["y_span_B"]]
    slot = next(float(y) for y in np.arange(3.0, 4.0, 0.01) if (c := K._cut(SE, y)) and c.intersects(Point(ro).buffer(1.6)))
    out = {"label": "simulated (rigid), geometry from the CAD export and the STEP of the block",
           "roller_half_length_mm": max(lim), "sear_arm_starts_at_y_mm": round(slot, 2), "pocket_half_width_mm": 3.5}
    for name in ("before", "copy"):
        m = K.mesh_B(D / f"TriggerReleaseBlock_{name}.step")
        b = Polygon(K.CO.outline_of(K.CO._project_y(m.vertices, m.faces), 0.0))
        best = [9.0, None], [9.0, None]
        catch = []
        for a in np.arange(-1.0, 46.0, 0.5):
            r, ar = rs(roller, a), [rs(q, a) for q in arm]
            ts = np.arange(LAT, STOP + 0.01, 0.25)
            free = [(t, r.distance(rt(b, t)), r.distance(rt(halves, t))) for t in ts]
            catch += [(round(float(a), 2), round(float(t), 2), round(dh, 3)) for t, db, dh in free if db > 0 and dh < 0.02]
            # touch poses: the ends of the free ranges on the block
            for (t0, d0, _), (t1, d1, _) in zip(free, free[1:]):
                if (d0 > 0) != (d1 > 0):
                    lo, hi = (t0, t1) if d0 > 0 else (t1, t0)      # lo free, hi overlapping
                    for _ in range(14):
                        mid = 0.5 * (lo + hi)
                        lo, hi = (mid, hi) if r.distance(rt(b, mid)) > 0 else (lo, mid)
                    dh = r.distance(rt(halves, lo))
                    da = min(q.distance(rt(c, lo)) for q, c in zip(ar, chk))
                    for w, d in ((best[0], dh), (best[1], da)):
                        if d < w[0]:
                            w[0], w[1] = d, [round(float(a), 2), round(float(lo), 2)]
        out[name] = {"roller_to_halves_min_mm": round(best[0][0], 3), "at_sear_trigger_deg": best[0][1],
                     "arm_to_cheek_min_mm": round(best[1][0], 3), "arm_at_sear_trigger_deg": best[1][1],
                     "free_poses_where_roller_touches_halves": len(catch), "poses_sear_trigger_gap": catch}
        print(name, out[name], flush=True)
    print({k: v for k, v in out.items() if k not in ("before", "copy")})
    (H.HERE / "swing.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
