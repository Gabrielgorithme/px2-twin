"""SEAR-7075D: the sear's close stop once R3 deletes the upper stop sleeve.

Why: SEAR-7075C proposed a bare Ø3 dowel at B(-202.0, 14.0) meeting the lobe at +2.27 deg closing (scanned on the old
TRIG-FIX outline, hw_geom.sear_B). SEAR-BUSH latches the sear at +2.8 deg (same twin frame) and keeps 1.97 deg to its
close stop (+4.77). A close stop below the latch angle would hold the sear off its latched pose. This scan uses today's
plates (SEAR-CHK read-back) and asks, for a close stop at latch + 1.9..2.6 deg (latch = 2.8 + 5.6 x (-0.52 - v) deg, the
SEAR-BUSH slope: 0.56 deg per 0.1 mm of v):
  (a) design S's existing plate hole B(-202.50, 14.18) with a TPU collar of OD d (Carbon 4A, no new plate hole);
  (b) a bare Ø3 dowel at a new hole near it.
Each candidate: closing contact angle, opening contact angle (must stay beyond the deepest stop -43.3 and the leg reach
-48.5 by >= 1 deg), clearance to the spring coil, leg sweep and Tensioner (>= 0.2; SEAR-7075C's environment).

    python docs/sear_7075d/close_stop.py [v]       -> docs/sear_7075d/close_stop.json
Labels: geometry simulated (2D, frame B, CAD read-backs), contact angles simulated (2D sweeps).
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (ROOT, ROOT / "docs" / "trig_stops2", ROOT / "docs" / "trig_stops", ROOT / "docs" / "trigger_hw", HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
from shapely import affinity  # noqa: E402
from shapely.geometry import Point  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

PS = (-195.43266, 9.59015)
HOLE_S = (-202.50, 14.18)


def plates():
    from hook import sear_plates
    return unary_union(list(sear_plates().values()))


def first_contact(sear, obst, a0, a1, step):
    for a in np.arange(a0, a1 + (step if a1 > a0 else -step) * 0.5, step if a1 > a0 else -step):
        if affinity.rotate(sear, -a, origin=PS).intersects(obst):
            return round(float(a), 3)
    return None


def main():
    import sear_lobe_scan as SL
    v = float(sys.argv[1]) if len(sys.argv) > 1 else -0.52
    latch = 2.8 + 5.6 * (-0.52 - v)
    S = plates()
    E = SL.env_all()
    keep = unary_union([E["spring_coil"], E["spring_leg_sweep"], E["tensioner"]])
    out = {"_labels": __doc__.split("Labels:")[1].strip(), "v_mm": v, "latch_deg": round(latch, 3),
           "target_close_deg": [round(latch + 1.9, 2), round(latch + 2.6, 2)],
           "sear7075c_bare_dowel_-202.0_14.0": {"close_deg": first_contact(S, Point(-202.0, 14.0).buffer(1.5, 64), 0.0, 9.0, 0.02),
                                                 "open_deg": first_contact(S, Point(-202.0, 14.0).buffer(1.5, 64), 0.0, -60, 0.1)},
           "collars_at_design_S_hole": {}, "bare_candidates": []}
    for d in (3.0, 4.0, 4.4, 5.0, 5.5, 6.0, 6.5):
        ob = Point(HOLE_S).buffer(d / 2, 64)
        out["collars_at_design_S_hole"][f"OD{d}"] = {
            "close_deg": first_contact(S, ob, 0.0, 9.0, 0.02), "open_deg": first_contact(S, ob, 0.0, -60, 0.1),
            "clear_coil_leg_tensioner_mm": round(float(ob.distance(keep)), 3), "rest_overlap": S.intersects(ob)}
    for cx in np.arange(-206.0, -198.99, 0.25):
        for cz in np.arange(10.0, 18.01, 0.25):
            pin = Point(cx, cz).buffer(1.5, 64)
            if pin.distance(keep) < 0.2 or affinity.rotate(S, -latch, origin=PS).buffer(0.2).intersects(pin):
                continue
            ac = first_contact(S, pin, 0.0, 9.0, 0.05)
            if ac is None or not (latch + 1.9 <= ac <= latch + 2.6):
                continue
            ao = first_contact(S, pin, 0.0, -60.0, 0.2)
            if ao is not None and ao > -44.3:
                continue
            out["bare_candidates"].append({"c_B": [round(float(cx), 2), round(float(cz), 2)], "close_deg": ac, "open_deg": ao,
                                           "clear_coil_leg_tensioner_mm": round(float(pin.distance(keep)), 3),
                                           "dist_to_design_S_hole_mm": round(float(np.hypot(cx - HOLE_S[0], cz - HOLE_S[1])), 3)})
    # (c) constructed: the 0.25 mm grid above cannot land in the ~0.05 mm wide band where a dowel both clears the
    # latched sear by 0.2 and meets it within 1.9..2.6 deg of closing. Here: for each point P of the latched sear's
    # outline (0.3 mm steps), the dowel centre on P's outward normal at the distance (bisection) that makes the first
    # closing contact at latch + 2.25 deg; then the latched clearance, opening contact and environment are checked.
    lat = affinity.rotate(S, -latch, origin=PS)
    ring = lat.exterior
    n_pts = int(ring.length / 0.3)
    target = latch + 2.25
    for i in range(n_pts):
        P = np.array(ring.interpolate(i * 0.3).coords[0])
        Q = np.array(ring.interpolate(i * 0.3 + 0.05).coords[0])
        t = (Q - P) / max(np.linalg.norm(Q - P), 1e-9)
        nrm = np.array([t[1], -t[0]])
        if lat.contains(Point(*(P + 0.05 * nrm))):
            nrm = -nrm
        c0 = P + 1.6 * nrm
        if not (-206.5 <= c0[0] <= -197.0 and 9.0 <= c0[1] <= 19.0):
            continue
        lo, hi = 1.5, 2.6
        ok = False
        for _ in range(10):
            mid = 0.5 * (lo + hi)
            pin = Point(*(P + mid * nrm)).buffer(1.5, 48)
            if lat.intersects(pin):
                lo = mid
                continue
            ac = first_contact(S, pin, latch, latch + 6.0, 0.02)
            if ac is None or ac > target:
                hi = mid
            else:
                lo = mid
            ok = True
        cen = P + 0.5 * (lo + hi) * nrm
        pin = Point(*cen).buffer(1.5, 48)
        if not ok or lat.intersects(pin):
            continue
        ac = first_contact(S, pin, latch, latch + 6.0, 0.02)
        if ac is None or not (latch + 1.9 <= ac <= latch + 2.6):
            continue
        cl_lat = float(lat.distance(pin))
        cl_env = float(pin.distance(keep))
        if cl_env < 0.2:
            continue
        ao = first_contact(S, pin, latch, -60.0, 0.2)
        out.setdefault("constructed", []).append({"c_B": [round(float(cen[0]), 3), round(float(cen[1]), 3)],
                                                  "close_deg": ac, "open_deg": ao,
                                                  "latched_clearance_mm": round(cl_lat, 3),
                                                  "clear_coil_leg_tensioner_mm": round(cl_env, 3),
                                                  "dist_to_design_S_hole_mm": round(float(np.hypot(*(cen - np.array(HOLE_S)))), 3)})
    out.setdefault("constructed", [])
    good = [c for c in out["constructed"] if c["latched_clearance_mm"] >= 0.2 and (c["open_deg"] is None or c["open_deg"] <= -44.3)]
    out["constructed_good"] = sorted(good, key=lambda c: -c["latched_clearance_mm"])[:12]
    print("constructed", len(out["constructed"]), "good", len(good))
    # (d) a pad grown on the lobe against a bare Ø3 dowel in design S's existing hole: in the sear frame the dowel at
    # the target angle is the circle rotated +target about PS; the pad fills the gap between the lobe and that circle
    # over a 1.6 mm wide strip along the line of the shortest gap (its face is the dowel's R1.5 arc), so the first
    # closing contact is at the target. Checks: pad height, opening contact (bumped sear), environment.
    from shapely.geometry import LineString
    from shapely.ops import nearest_points
    dow = Point(HOLE_S).buffer(1.5, 96)
    circ = affinity.rotate(dow, target, origin=PS)
    a, b = nearest_points(S, circ)
    gap = a.distance(b)
    d = np.array(b.coords[0]) - np.array(a.coords[0])
    d = d / max(np.linalg.norm(d), 1e-9)
    strip = LineString([np.array(a.coords[0]) - 0.6 * d, np.array(b.coords[0]) + 0.6 * d]).buffer(0.8, cap_style=2)
    swept = unary_union([affinity.rotate(dow, th, origin=PS) for th in np.arange(-60.0, target - 0.01, 0.05)])
    pad = strip.intersection(S.buffer(gap + 0.3)).difference(swept.buffer(0.01, 32)).difference(S)
    pad = max(getattr(pad, "geoms", [pad]), key=lambda g: g.area) if not pad.is_empty else pad
    S2 = unary_union([S, pad]).buffer(0)
    out["lobe_pad_on_design_S_dowel"] = {
        "dowel_B": list(HOLE_S), "pad_height_mm": round(float(gap), 3), "pad_area_mm2": round(float(pad.area), 3),
        "pad_root_sear_frame_B": [round(v, 3) for v in a.coords[0]],
        "close_deg": first_contact(S2, dow, latch, latch + 6.0, 0.02),
        "open_deg": first_contact(S2, dow, latch, -60.0, 0.1),
        "latched_gap_mm": round(float(affinity.rotate(S2, -latch, origin=PS).distance(dow)), 3),
        "clear_coil_leg_tensioner_mm": round(float(dow.distance(keep)), 3),
        "close_deg_per_0.05mm": None}
    for dz in (0.05,):
        dow2 = Point(HOLE_S[0], HOLE_S[1] + 0.0).buffer(1.5 + dz, 96)
        a2 = first_contact(S2, dow2, latch - 1.0, latch + 6.0, 0.02)
        if a2 is not None and out["lobe_pad_on_design_S_dowel"]["close_deg"] is not None:
            out["lobe_pad_on_design_S_dowel"]["close_deg_per_0.05mm"] = round(out["lobe_pad_on_design_S_dowel"]["close_deg"] - a2, 3)
    print("pad", out["lobe_pad_on_design_S_dowel"])
    out["bare_candidates"].sort(key=lambda c: (c["open_deg"] if c["open_deg"] is not None else -99) + 0.5 * c["dist_to_design_S_hole_mm"])
    out["chosen"] = (out["bare_candidates"][0] if out["bare_candidates"] else
                     (out["constructed_good"][0] if out["constructed_good"] else None))
    (HERE / "close_stop.json").write_text(json.dumps(out, indent=1) + chr(10), encoding="utf-8", newline=chr(10))
    print(json.dumps({k: v_ for k, v_ in out.items() if k != "bare_candidates"}, indent=1))
    print(out["bare_candidates"][:6])


if __name__ == "__main__":
    main()
