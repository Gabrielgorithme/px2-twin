"""TRIG-STOPS2: the tooth outlines for STOPS-CAD, in the sear part's sketch frame (CAD-D2 snapshot: sketch plane = Top
Plane, (u, v) -> frame B at the latch pose x = Sx + v, z = Sz - u, S = (-195.4327, 9.5901)), and in frame B.
Reads docs/trig_stops2/stops2.json; writes docs/trig_stops2/tooth_cad.json.
    python docs/trig_stops2/tooth_cad.py
"""
import json
from pathlib import Path

from shapely.geometry import Polygon

HERE = Path(__file__).resolve().parent
S = (-195.4327, 9.5901)


def to_part(x, z):
    return [round(S[1] - z, 3), round(x - S[0], 3)]          # (u, v)


def main():
    d = json.loads((HERE / "stops2.json").read_text(encoding="utf-8"))
    out = {"frame": "part sketch (u, v) on Sear.SLDPRT Top Plane, as CAD-D2: x_B = Sx + v, z_B = Sz - u, "
                    "S = (-195.4327, 9.5901); frame B at the latch pose beside it",
           "note": "the outlines are the material to ADD (union with the existing centre-plate Sketch1 profile and the "
                   "CheekSketch profile); they overlap the existing plates where they join, by design"}
    for k in ("centre", "cheek"):
        t = d["tooth"][k]
        poly = Polygon(t["outline_B_latch_pose"]).simplify(0.03)
        q = t["cradle_centre_B_latch_pose"]
        out[k] = {"cradle_arc": {"R_mm": t["cradle_R_mm"], "centre_B": q, "centre_part_uv": to_part(*q)},
                  "outline_B": [[round(x, 3), round(z, 3)] for x, z in poly.exterior.coords],
                  "outline_part_uv": [to_part(x, z) for x, z in poly.exterior.coords],
                  "area_mm2": round(poly.area, 3), "bounds_B": [round(v, 3) for v in poly.bounds]}
    (HERE / "tooth_cad.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk in ("cradle_arc", "area_mm2", "bounds_B")}
                      for k, v in out.items() if isinstance(v, dict)}, indent=1))


if __name__ == "__main__":
    main()
