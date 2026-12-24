"""HANDLE-DESIGN-4: geometry checks of option 4 -> checks.json. Side views at the parts' own widths, every 2 deg; 3D for the solids
(model/bolster.glb, manifold booleans): locked, bolt opening, swinging; distance to the arm's sweep; hand room; wedge and slip zone inputs.
Run: python docs/handles/fold/option4/checks.py"""
import json
import math

import numpy as np
import trimesh

import shapes as S
from shapes import I, M, P

sc = trimesh.load(S.HERE / "model" / "bolster.glb")
DES = json.loads((S.HERE / "design.json").read_text(encoding="utf-8"))
PART = {}
for q in DES["parts"]:
    T, g = sc.graph[q["node"]]
    m = sc.geometry[g].copy()
    m.apply_transform(T)
    m.merge_vertices()
    PART[q["node"]] = (m, q)


def place(n, deg, out=0.0):
    m, q = PART[n]
    m = m.copy()
    if q["group"] == "latch" and out:
        m.apply_translation(np.array([S.D[0], 0, S.D[1]]) * out)
    if q["group"] != "fixed" and deg:
        m.apply_transform(M.turn(deg, P))
    return m


def overlap(a, b):
    if (a.bounds[0] > b.bounds[1]).any() or (b.bounds[0] > a.bounds[1]).any():
        return 0.0
    r = trimesh.boolean.intersection([a, b], engine="manifold", check_volume=False)
    return abs(float(r.volume)) if len(r.faces) else 0.0


# made to touch or drawn through each other: threads, press fits, the pivot in its holes
FIT = {("M6", "mount"), ("stop screw", "mount"), ("folding pin", "mount"), ("folding pin", "plate"), ("spring dowel", "plate"), ("M5", "M5")}
fits = lambda a, b: any((a.startswith(x) and b.startswith(y)) or (b.startswith(x) and a.startswith(y)) for x, y in FIT)


def clashes(deg, out, moving_only=False, tol=0.5):
    ms = {n: place(n, deg, out) for n in PART if n != "yellow mark"}
    ns, bad = list(ms), {}
    for i, a in enumerate(ns):
        for b in ns[i + 1:]:
            ga, gb = PART[a][1]["group"], PART[b][1]["group"]
            if fits(a, b) or (moving_only and "fixed" not in (ga, gb)) or ga == gb == "fixed":
                continue
            v = overlap(ms[a], ms[b])
            if v > tol:
                bad[f"{a} / {b}"] = round(v, 1)
    return bad


def bow_side(deg):
    """Side view of the handle at three widths against the bow inside the same width."""
    bad = {}
    for y, g in ((6.2, S.core().union(S.bolt())), (12.2, S.plate()), (15.0, S.grip_outline())):
        a = S.turned(g, deg).intersection(I.body(17 if y > 7 else 7.4)).area
        if a > 0.3:
            bad[str(y)] = round(a, 2)
    return bad


def bow_gap(deg):
    return round(min(S.turned(S.plate(), deg).distance(I.body(17)), S.turned(S.grip_outline(), deg).distance(I.body(17))), 2)


def main():
    out = {"labels": "geometry on the drawn solids; CAD export px2_2026-12-22; arm sweep simulated"}
    out["locked_down_mm3"], out["locked_folded_mm3"] = clashes(0, 0), clashes(I.FOLD, 0)
    print(out, flush=True)
    out["bolt_opening_mm3"] = {f"{d} deg, {o} mm": c for d in (0, I.FOLD) for o in (1.5, 3, 4.5, 6) if (c := clashes(d, o))}
    print(out["bolt_opening_mm3"], flush=True)
    out["swinging_mm3"] = {str(a): c for a in range(5, 150, 5) if (c := clashes(a, S.TRAVEL, True))}
    print(out["swinging_mm3"], flush=True)
    out["bow_overlap_mm2"] = {str(a): c for a in (0, *np.arange(2, 151, 2)) if (c := bow_side(a))}
    out["bow_smallest_gap_from_4_deg_mm"] = min((bow_gap(a), float(a)) for a in np.arange(4, 151, 2))
    sw = I.sweep()
    side = S.unary_union([S.plate(), S.grip_outline()])
    fold = S.turned(side, I.FOLD)
    fixed = S.unary_union([S.hub(), M.base()])
    out["arm_sweep_mm"] = {"folded handle": round(fold.distance(sw), 1), "hub and base": round(fixed.distance(sw), 1), "rule": 2.0}
    tr = [m for n, m in I.bow().items() if n.startswith("Trigger")]
    blade = S.unary_union([I.side(m) for m in tr])
    out["trigger"] = {"grip_to_trigger_mm": round(side.distance(blade), 1), "guideline": "about 20 (assumed)"}
    web = next(u for u in np.arange(0, 60, .5) if not S.plate(9.0).intersects(S.LineString([I.g(u, -26), I.g(u, -6)])))
    out["hand"] = {"room_along_grip_mm": round(S.U_END - web, 1), "hand_95_mm": I.HAND_BREADTH, "width_mm": 2 * S.HALF_W,
                   "girth_mm": {str(u): round(S.girth(u), 1) for u in (36, 45, 62, 80, 98)}, "shelf_stands_out_mm": round(float(S.ff(12) - S.ff(36)), 1),
                   "reach_to_trigger_mm": round(float(I.TRIGGER_FACE[0] - I.g(web, S.fb(web))[0]), 1)}
    # hand at the web's new place, folded, against bow and sweep
    d = web - I.HAND_U0
    hz = S.affinity.translate(I.hand_zone(), *(I.AX * d))
    hf = S.turned(hz, I.FOLD)
    out["hand_folded_mm"] = {"to_bow": round(hf.distance(I.body(46)), 1), "to_arm_sweep": round(hf.distance(sw), 1),
                             "to_pulling_hand": round(hf.distance(S.Point(I.lever_hand(-I.ARM_STOP_DEG)).buffer(45)), 1)}
    # seat: turn the handle by a hair each way with the bolt home
    b, h = S.bolt(), S.hub()
    hit = lambda deg, v=0.0: S.turned(S.affinity.translate(b, *(-S.D * v)), deg).intersection(h).area
    out["seat"] = {}
    for pos, d0, s in (("down", 0.0, -1), ("folded", I.FOLD, 1)):
        # s: direction in which the hub lets the handle go on (towards its stop)
        first = next(a for a in np.arange(0, 2, .005) if hit(d0 - s * a) > .02)
        far = next(a for a in np.arange(0, 6, .01) if hit(d0 + s * a) > .02)
        out["seat"][pos] = {"loaded_side_free_mm_at_grip_end": round(math.radians(first) * 141, 2), "other_side_free_mm_at_grip_end": round(math.radians(far) * 141, 2),
                            "bolt_can_sink_mm": next((round(v, 1) for v in np.arange(0, 4, .1) if hit(d0 + s * math.degrees(v * S.K / 16.9), v) > .05), None)}
    # wood over moving parts
    o = S.strip(18, S.TAIL + S.TRAVEL, 5.6)
    c = S.core()
    lo = [c.intersection(S.LineString([S.at(r, -5.6), S.at(r, -40)])).length for r in range(32, 78, 2)]
    out["wood_beside_bolt_thinnest_mm"] = round(min(lo), 1)
    fr = c.intersection(S.LineString([S.at(S.TAIL + S.TRAVEL, 0), S.at(130, 0)])).length
    out["wood_in_front_of_bolt_mm"] = round(fr, 1)
    # a hand pressing 105 N along the folded grip towards the hinge
    out["slide_105N"] = {"push_on_the_pad_in_its_opening_direction_N": round(float(-105 * (I.AX @ S.D)), 1), "note": "negative = pushes it shut"}
    (S.HERE / "checks.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
