"""OTHER-EDGES: room round the metal that is added (front spacer's notch, trigger's web corner) and of the soft chin.
    python docs/cad/OTHER-EDGES/room.py     -> room.json    (simulated, CAD shapes, mesh set px2_2026-12-27, nominal, no play)
Only added metal can lose room: the chin and the bevels take metal away. Paths: tools/pad_room.py (carriage, mid arm, lever); trigger rest to its stop, 21.75 deg."""
import json
import math
import sys
from pathlib import Path

import numpy as np
import shapely
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE)]
import build as B  # noqa: E402
import edges as E  # noqa: E402
from tools import pad_room as R  # noqa: E402

TPIV, TURN, STOP_DEG = np.array([-215.8867, 6.0]), 0.0408, 21.75          # trigger pivot, drawn angle (TRIGGER-TOUCH's fit), over-travel stop (TRIG-STOP-TRIM)


def trig_to_b(p):
    q = np.asarray(p, float) * [1, -1]
    c, s = math.cos(TURN), math.sin(TURN)
    return np.c_[q[:, 0] * c - q[:, 1] * s, q[:, 0] * s + q[:, 1] * c] + TPIV


def web_metal(r=B.WEB_R):
    """added corner, part frame"""
    p = E.outline("TriggerLeft", -1.0)
    air = max(shapely.get_parts(shapely.box(-10, 10, 60, 60).difference(shapely.Polygon(p.exterior))), key=lambda q: q.area)
    return air.difference(air.buffer(-r, quad_segs=100).buffer(r, quad_segs=100)).intersection(shapely.box(0, 14, 9, 24)).buffer(-1e-3).buffer(1e-3)


def least(metal, y0, y1, parts, skip, poses, mover=None, way=None):
    """least gap of the added prism to the other parts: {part: (gap, pose)}. poses: [(tag, {group: (from, to)})]; mover turns the metal itself;
    way: the metal's outline where the parts are stowed, when their path only brings them near it later"""
    out = {}
    pts = {n: R.sample(t, 0.0, y1 + 3, shapely.get_coordinates(metal) if way is None else way, 40.0) for n, t in parts.items() if not any(s in n for s in skip)}
    for k, (tag, F) in enumerate(poses):
        m = metal if mover is None else shapely.transform(metal, lambda p, a=tag: mover(p, a))
        tree = cKDTree(shapely.get_coordinates(shapely.segmentize(m, 0.05)))   # its edge every 0.05
        for n, q in pts.items():
            g = R.group(n)
            if not len(q) or (k and mover is None and g == "static"):         # neither moves: once is enough
                continue
            xz = q[:, [0, 2]] if F is None or g == "static" else R.xf(q[:, [0, 2]], *F[g])
            dy = np.maximum(0, np.maximum(y0 - np.abs(q[:, 1]), np.abs(q[:, 1]) - y1))
            d = np.hypot(tree.query(xz, distance_upper_bound=20.0)[0], dy)
            i = int(d.argmin())
            if np.isfinite(d[i]) and (n not in out or d[i] < out[n][0]):
                out[n] = (round(float(d[i]), 2), tag if isinstance(tag, float) else [round(float(v), 2) for v in tag])
    return dict(sorted(out.items(), key=lambda kv: kv[1][0])[:8])


def main():
    parts = R.mesh_parts("px2_2026-12-27")
    F0 = R.frames(*R._PATH[-1])
    pB, sB = E.frames_of()
    plate, spacer = E.outline("PlateSliderV3", 1.0), E.outline("FrontSpacer", 1.5)
    soft, (full, add) = E.chin(plate, B.CHIN_R)[0], E.notch(spacer, B.NOTCH_R)
    T = lambda g, f: shapely.transform(g, f)  # noqa: E731
    res = dict(label="simulated on CAD shapes, nominal", plate_to_spacer_stowing_mm=dict(
        today=E.swing(T(plate, pB), T(spacer, sB))[0], soft_plate_today_spacer=E.swing(T(soft, pB), T(spacer, sB))[0], today_plate_soft_spacer=E.swing(T(plate, pB), T(full, sB))[0],
        both_soft=E.swing(T(soft, pB), T(full, sB))[0]))
    print(res, flush=True)
    poses = [(q, {g: (F0[g], f[g]) for g in ("carriage", "midarm", "lever")}) for q in R.poses(1.0) for f in [R.frames(*q)]]
    res["added_notch_metal_to_others_mm"] = least(T(add.buffer(-1e-3), sB), 7.5, 10.5, parts, ("FrontSpacer", "PlateSliderV3", "Oblong"), poses)
    print(res["added_notch_metal_to_others_mm"], flush=True)
    web = T(web_metal(), trig_to_b)

    def turn(p, a):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        q = p - TPIV
        return np.c_[q[:, 0] * c - q[:, 1] * s, q[:, 0] * s + q[:, 1] * c] + TPIV
    # pulled: the blade below the pivot goes to the rear, x down: a negative angle in (x, z)
    still = {n: t for n, t in parts.items() if R.group(n) != "midarm"}
    res["added_web_metal_to_others_mm_through_the_pull"] = least(web, 0.0, 5.25, still, ("Trigger", "M3x6"), [(float(a), None) for a in np.arange(0, -STOP_DEG - 0.5, -1.0)], turn)
    print(res["added_web_metal_to_others_mm_through_the_pull"], flush=True)
    # M3x6 is the screw that holds the two trigger halves together: it turns with them
    arms = {n: t for n, t in parts.items() if R.group(n) == "midarm"}
    res["added_web_metal_to_todays_mid_arm_last_5mm"] = least(web, 0.0, 5.25, arms, ("Trigger",), [((R.STOP + b, 0.0), {g: (F0[g], R.frames(R.STOP + b, 0.0)[g]) for g in ("midarm",)}) for b in (0, .2, .45, 1, 2, 3, 5)],
        way=R.xf(shapely.get_coordinates(web), R.frames(R.STOP, 0.0)["midarm"], F0["midarm"]))
    print(res["added_web_metal_to_todays_mid_arm_last_5mm"], flush=True)
    finger = shapely.Point(trig_to_b([[-2.9 + 9.0 + 1.016, 29.13]])[0]).buffer(9.0)
    tl = T(E.outline("TriggerLeft", -1.0), trig_to_b)
    res["finger"] = dict(model="round fingertip R9 resting in the groove (assumed)", gap_to_todays_web=round(float(finger.distance(tl.intersection(shapely.box(-216, -14, -196, 4)))), 2), gap_to_added_metal=round(float(finger.distance(web)), 2))
    print(res["finger"])
    (HERE / "room.json").write_text(json.dumps(res, indent=1, default=float) + "\n", newline="\n")


if __name__ == "__main__":
    main()
