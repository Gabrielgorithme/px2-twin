"""SEAR-BEARING (variant B1, REJECTED: see the handoff, Decisions): geometry check of a Ø7 tire (DIN 179 A 4 x 7 drill bush) on today's
needles and axle, axle NOT moved, the release block face offset 0.5 into the block (R6 -> R5.5, release R1.5 -> R1.0,
same centres). By the offset identity the roller centre path, every contact normal and so every latch force is
unchanged; what changes is the room the bigger roller needs. This script measures it on the TRIG-FIX generator
outlines (frame B), over the generator's own coupled motion (every sear angle x every trigger angle, 0.5 deg).

    python docs/sear_bearing/od7_check.py      -> docs/sear_bearing/od7_check.json   (simulated geometry)"""
import json, sys
from pathlib import Path
import numpy as np
from shapely import affinity
from shapely.geometry import Point
from shapely.ops import unary_union
ROOT = Path(__file__).resolve().parents[2]
for q in (ROOT, ROOT / "docs" / "trigger_v3", ROOT / "docs" / "trigger_chk1", ROOT / "docs" / "trigger_fix"):
    sys.path.insert(0, str(q))
import trigfix as TF  # noqa
from px2_twin.sims.latch_contact import trigger_v3 as G  # noqa
from px2_twin.core.cad_import import load_snapshot  # noqa

R_OLD, R_NEW, OFF = 3.0, 3.5, 0.5


def main():
    p = {**G.DEFAULTS, **TF.params0()}
    lc = load_snapshot().latch
    L = G.derive(p)
    nut, _ = G._nut(p, L, G._nut_base_rel(p, L["N"], lc.nut_poly_rel))
    G._sear(p, L)
    trig, _ = G._trigger(p, L, lc.trigger_poly_rel, L["_sear_no_tail_dowel"])
    blade = L["_trig_blade"]
    S, T, Pt, d = L["S"], L["T"], L["P_t"], L["d_t"]
    clear = p["sear_clear_mm"]
    s_lo, s_hi, _ = p["coupled_sear_deg"]
    t_lo, t_hi, _ = p["coupled_trig_deg"]
    old, new, n_pos = [], [], 0
    for a_s in np.arange(s_lo, s_hi + 1e-9, 0.5):
        for a_t in np.arange(t_lo, t_hi + 1e-9, 0.5):
            c = affinity.rotate(affinity.rotate(Point(*Pt), -a_s, origin=tuple(S)), a_t, origin=tuple(T))
            r_old = c.buffer(R_OLD, quad_segs=32)
            if r_old.intersection(blade).area < 1e-4:       # same test as the generator (offset identity: the R3.5
                old.append(c.buffer(R_OLD + clear, quad_segs=32))   # roller on the offset face <=> R3 on today's)
                new.append(c.buffer(R_NEW + clear, quad_segs=32))
                n_pos += 1
    u_old, u_new = unary_union(old), unary_union(new)
    body = trig.difference(blade.buffer(1e-3))                  # the 7075 trigger halves (block excluded)
    # the block offset 0.5 into itself on the roller side: everything of today's blade within 0.5 of the R3 sweep
    blade_cut = blade.intersection(u_old.buffer(OFF - clear + 1e-9)) if clear < OFF else None
    extra = body.intersection(u_new)
    depth = 0.0
    if not extra.is_empty:
        # how deep the new sweep reaches into today's 7075: max distance of extra-area points from the old sweep edge
        pts = []
        for g in getattr(extra, "geoms", [extra]):
            pts += list(g.exterior.coords)
        depth = max(Point(q).distance(u_old.exterior) if not u_old.contains(Point(q)) else 0.0 for q in pts)
    # the 7075 left around the block after the extra cut, near the contact (thinnest section through the remaining
    # trigger body within 6 mm of the latched contact)
    body_after = body.difference(u_new)
    near = Point(*L["C_st"]).buffer(6.0)
    # sear: fork-slot floor (straight, perpendicular to the pivot-axle line) at R + 0.3 from the axle
    sp = float(np.linalg.norm(S - Pt))
    boss_hole_r = 1.5
    floor_old, floor_new = R_OLD + 0.3, R_NEW + 0.3
    # nut: closest approach of the Ø7 roller to the nut at latch (sear and nut at their latched poses)
    gap_nut_old = nut.distance(Point(*Pt).buffer(R_OLD, quad_segs=32))
    gap_nut_new = nut.distance(Point(*Pt).buffer(R_NEW, quad_segs=32))
    out = {"provenance": "simulated geometry (TRIG-FIX generator outlines, frame B); offset identity is exact geometry",
           "roller_positions": n_pos, "sear_clear_mm": clear,
           "trigger_extra_cut_area_mm2": round(extra.area, 3), "trigger_extra_cut_depth_mm": round(depth, 3),
           "trigger_body_area_mm2": round(body.area, 2),
           "trigger_body_near_contact_before_mm2": round(body.intersection(near).area, 3),
           "trigger_body_near_contact_after_mm2": round(body_after.intersection(near).area, 3),
           "block_area_mm2": round(blade.area, 3),
           "sear_pivot_to_axle_mm": round(sp, 3),
           "sear_floor_to_pivot_bore_edge_mm": {"today_R3": round(sp - floor_old - boss_hole_r, 3),
                                                 "od7_R3.5": round(sp - floor_new - boss_hole_r, 3)},
           "sear_lug_r_mm": R_OLD + p["dowel_seat_wall_mm"],
           "nut_gap_at_latch_mm": {"today_R3": round(gap_nut_old, 3), "od7_R3.5": round(gap_nut_new, 3)},
           "extra_cut_centroid_B": [round(extra.centroid.x, 3), round(extra.centroid.y, 3)] if not extra.is_empty else None,
           "contact_B": [round(float(v), 3) for v in L["C_st"]], "axle_B": [round(float(v), 3) for v in Pt]}
    (Path(__file__).resolve().parent / "od7_check.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8",
                                                                    newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
