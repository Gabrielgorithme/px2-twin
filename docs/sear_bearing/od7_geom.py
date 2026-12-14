"""SEAR-BEARING: what the Ø7 tire (axle moved 0.5 along the force line, block unchanged) changes in the outlines:
trigger 7075 removed by the regenerated roller clearance, sear pivot-to-axle distance, fork-slot floor, nut gap.
TRIG-FIX generator (trigfix.build) with tail_dowel_d_mm 6.0 vs 7.0, frame B.

    python docs/sear_bearing/od7_geom.py   -> docs/sear_bearing/od7_geom.json, od7_spec.json (outlines for a CAD task)   (simulated geometry)"""
import json, sys
from pathlib import Path
import numpy as np
from shapely.geometry import Point, Polygon
NL = chr(10)
ROOT = Path(__file__).resolve().parents[2]
for q in (ROOT, ROOT / "docs" / "trigger_v3", ROOT / "docs" / "trigger_chk1", ROOT / "docs" / "trigger_fix"):
    sys.path.insert(0, str(q))
import trigfix as TF  # noqa
from px2_twin.sims.latch_contact import trigger_v3 as G  # noqa


def outlines(od):
    p = TF.params0(); p["tail_dowel_d_mm"] = od
    s = TF.build(p)
    L = G.derive({**G.DEFAULTS, **p})
    poly = lambda k: Polygon([(s["pivots_B"][k][0] + x, s["pivots_B"][k][1] + z) for x, z in s["profiles_rel_B"][k]]).buffer(0)
    return {k: poly(k) for k in ("nut", "sear", "trigger")}, L


def main():
    (o6, L6), (o7, L7) = outlines(6.0), outlines(7.0)
    removed = o6["trigger"].difference(o7["trigger"])
    added = o7["trigger"].difference(o6["trigger"])
    S, P6, P7 = L6["S"], L6["P_t"], L7["P_t"]
    near = Point(*L6["C_st"]).buffer(8.0)
    # thinnest 7075 left between the roller clearance and the trigger's outer edge, near the contact: inscribed
    # half-width of the trigger outline in the 8 mm zone (largest-circle proxy: max distance to the boundary)
    out = {"provenance": "simulated geometry (TRIG-FIX generator, frame B)",
           "axle_B": {"od6": [round(float(v), 4) for v in P6], "od7": [round(float(v), 4) for v in P7]},
           "axle_shift_mm": round(float(np.linalg.norm(P7 - P6)), 4),
           "contact_B_unchanged": bool(np.allclose(L6["C_st"], L7["C_st"])),
           "sear_pivot_to_axle_mm": {"od6": round(float(np.linalg.norm(S - P6)), 3), "od7": round(float(np.linalg.norm(S - P7)), 3)},
           "fork_floor_to_pivot_bore_edge_mm": {"od6": round(float(np.linalg.norm(S - P6)) - 3.3 - 1.5, 3),
                                                "od7": round(float(np.linalg.norm(S - P7)) - 3.8 - 1.5, 3)},
           "trigger_area_mm2": {"od6": round(o6["trigger"].area, 3), "od7": round(o7["trigger"].area, 3)},
           "trigger_removed_mm2": round(removed.area, 3), "trigger_added_mm2": round(added.area, 3),
           "trigger_near_contact_mm2": {"od6": round(o6["trigger"].intersection(near).area, 3),
                                        "od7": round(o7["trigger"].intersection(near).area, 3)},
           "removed_bounds_B": [round(v, 3) for v in removed.bounds] if not removed.is_empty else None,
           "sear_area_mm2": {"od6": round(o6["sear"].area, 3), "od7": round(o7["sear"].area, 3)},
           "roller_to_nut_gap_latched_mm": {"od6": round(o6["nut"].distance(Point(*P6).buffer(3.0)), 3),
                                            "od7": round(o7["nut"].distance(Point(*P7).buffer(3.5)), 3)}}
    p7 = TF.params0(); p7["tail_dowel_d_mm"] = 7.0; p7["dowel_seat_wall_mm"] = -1.0
    spec = TF.build(p7)
    spec["note"] = ("SEAR-BEARING option: TRIG-FIX spec with a Ø7 tire (DIN 179 A 4x7x8 bush cut to 5.0); axle moved 0.5 "
                    "along the force line; block, nut and contact unchanged. Not applied to CAD. docs/handoffs/SEAR-BEARING.md")
    (Path(__file__).resolve().parent / "od7_spec.json").write_text(json.dumps(spec, indent=1) + NL, encoding="utf-8",
                                                                    newline=NL)
    (Path(__file__).resolve().parent / "od7_geom.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8",
                                                                    newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
