"""SEAR-CAD session 9, exploratory: where could a FRAME-FIXED opening stop for the sear go (a dowel across the mid
plates, bare or with a TPU sleeve, like SEAR-BUSH's close stop), now that the trigger hook's impact pose is void
(roller_nose_s9.json)?

A candidate centre c with stop radius r (pin or sleeve) is feasible when:
- the sear (all three plates of docs/sear_chk/cad_profiles.json and the Ø7 roller) does NOT touch the stop anywhere from
  its close stop down to A_CONTACT + 0.5 deg, and DOES touch it by A_CONTACT - 1.0 deg (it is the stop at the designed
  contact angle; stop_dyn's A_CONTACT -34, deepest A_DEEP -43.3);
- the trigger halves (read-back silhouette, every z-face of both halves) clear it by >= 0.2 mm over the whole travel
  (rest -0.95 .. overtravel 19.871), without any hook;
- the frame-fixed environment of hook.py (nut sweep -15..62, spring coil and leg, tensioner, pin C, close-stop dowel)
  clears it by >= 0.2 mm;
- a Ø3 hole for it lies in MidPlateV2's full silhouette (read 12-18) with a 1.5 mm wall.
Reported: the feasible region per stop radius, the best centre (largest margin), which sear part hits it, and margins.

    python docs/sear_cad/open_stop_map_s9.py   -> docs/sear_cad/open_stop_map_s9.json
Labels: trigger and plates read from the CAD 12-18; sear plates from cad_profiles.json (current per the incident
report); environment from hook.py's environment(); feasibility simulated (2D sweeps); exploratory.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hook as HK  # noqa: E402
import partb_geom as PG  # noqa: E402
from design_point import A_CLOSE, AXLE, TH_OVER, TH_REST  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.geometry import Point, Polygon, shape  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

CLEAR = 0.2


def main():
    P = HK.sear_plates()
    sear = unary_union(list(P.values()) + [Point(AXLE).buffer(HK.R_B, 64)])
    roller = Point(AXLE).buffer(HK.R_B, 64)
    free_sweep = unary_union([HK.sear_at(sear, a) for a in np.arange(A_CLOSE, HK.A_CONTACT + 0.5 - 1e-6, -0.25)])
    hit = unary_union([HK.sear_at(sear, a) for a in np.arange(HK.A_CONTACT + 0.5, HK.A_CONTACT - 1.0 - 1e-6, -0.25)])
    hit_roller = unary_union([HK.sear_at(roller, a) for a in np.arange(HK.A_CONTACT + 0.5, HK.A_CONTACT - 1.0 - 1e-6, -0.25)])
    trig = []
    for f in ("trigL_faces_rb_s9.json", "trigR_faces_rb_s9.json"):
        F = json.loads((HERE / f).read_text(encoding="utf-8"))
        trig += [Polygon([PG.to_B(q) for q in lp["edges"][0]]).buffer(0) for loops in F.values() for lp in loops
                 if lp["outer"] and len(lp["edges"][0]) > 3]
    T0 = unary_union(trig)
    trig_sweep = unary_union([affinity.rotate(T0, -th, origin=HK.PT) for th in np.arange(TH_REST, TH_OVER + 1e-6, 0.25)])
    env = HK.environment((-202.0, 14.0))
    env = {k: v for k, v in env.items()}
    plate = shape(json.loads((HERE / "plates_rb_s9.json").read_text(encoding="utf-8"))["plates"]
                  ["SliderBody_MidPlateV2-1"]["silhouette_B_xz"])
    plate_core = plate.buffer(-(1.5 + 1.5))
    res = {}
    for r in (1.5, 2.0, 2.5, 3.25):
        feas = []
        for x in np.arange(-205.0, -183.0 + 1e-6, 0.1):
            for z in np.arange(-14.0, 6.0 + 1e-6, 0.1):
                c = Point(float(x), float(z))
                s = c.buffer(r, 48)
                if not plate_core.contains(c):
                    continue
                if not s.intersects(hit) or s.distance(free_sweep) < 1e-3:
                    continue
                dt = s.distance(trig_sweep)
                if dt < CLEAR:
                    continue
                de = min(s.distance(g) for g in env.values())
                if de < CLEAR:
                    continue
                feas.append({"c_B": [round(float(x), 2), round(float(z), 2)], "trigger_mm": round(dt, 3),
                             "env_mm": round(de, 3), "roller_hits": bool(s.intersects(hit_roller))})
        best = max(feas, key=lambda q: min(q["trigger_mm"], q["env_mm"])) if feas else None
        res[f"r{r}"] = {"n_feasible": len(feas), "best": best, "feasible": feas[:400]}
        print("r", r, "feasible", len(feas), "best", best, flush=True)
    out = {"_labels": "trigger and plates read from the CAD 12-18; sear plates cad_profiles.json; environment hook.py; "
                      "feasibility simulated (2D sweeps); exploratory",
           "rules": {"clear_mm": CLEAR, "contact_by_deg": HK.A_CONTACT - 1.0, "free_until_deg": HK.A_CONTACT + 0.5,
                     "trigger_travel_deg": [TH_REST, TH_OVER], "hole_wall_mm": 1.5},
           "env_keys": sorted(env), "results": res}
    (HERE / "open_stop_map_s9.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
