"""BOLT-CARRIAGE step 1: where the carriage meets the bolt over the whole lever stroke, for every bolt we show.

Sections (x-z) of the drawn carriage (mesh of p2_sized) against each bolt's own outline: tang, shaft, 10 mm point, at the
latched place. The lever angles come from Play's cocking pack (stow and hooks tables). CAD geometry, no force.

    python docs/bolt/carriage/stroke.py      # writes stroke.json beside this file
"""
import json
import math
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
from shapely import affinity
from shapely.geometry import Polygon, box

REPO = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "px2_twin/web/3d/checks")]
import small_movers as sm  # noqa: E402

from px2_twin.core.bolt_carriage import clearance_mm  # noqa: E402
from px2_twin.sims.bolt import design as D  # noqa: E402
from px2_twin.twin.toy_pack import get_pack  # noqa: E402

XR = -181.635                      # rear face at the latch (bolt sim display_pose)
YS = (-2.4, -1.25, 0.0, 1.25, 2.4)
MESH = json.loads((REPO / "px2_twin/web/3d/meshes/index.json").read_text(encoding="utf-8"))["builds"]["p2_sized"]


def bolts():
    b = {x.id: x for x in D.bolts_from(D.load_designs())}
    long = replace(b["B154"], id="B190 (longest it could be, not drawn)",
                   length=round(D.length_for_mass(b["B154"], 190 * D.GRAIN_G), 1))
    return [("154 and 190 gr as drawn", b["B154"].length), ("250 gr", b["B250"].length), ("400 gr", b["B400"].length), (long.id, long.length)]


def outline(length: float) -> dict:
    z = sm.BOLT_LINE[0] + sm.BOLT_LINE[1] * XR
    parts = {"nock (tang)": box(0, -2.0, 18.0, 2.0), "shaft": box(18.0, -2.5, length - 10.0, 2.5),
             "point": Polygon([(length - 10.0, -2.5), (length, 0.0), (length - 10.0, 2.5)])}
    return {k: affinity.translate(affinity.rotate(g, math.degrees(math.atan(sm.BOLT_LINE[1])), origin=(0, 0)), XR, z) for k, g in parts.items()}


def main():
    G = sm.Geo(MESH)
    c = G.map["parts"]["carriage"]
    o = c["cad_pose"]
    sec = [(n, G.section(n, y)) for n in c["nodes"] for y in YS if not G.section(n, y).is_empty]
    T = get_pack("p2_sized", "cocking")["tables"]
    rows = sorted((th, x, ti) for k in ("stow", "hooks") for x, th, ti in zip(
        T[k]["x"]["values"], T[k]["columns"]["lever_deg"]["values"], T[k]["columns"]["carriage_tilt_deg"]["values"]))
    L, X, A = (np.array(v) for v in zip(*rows))
    lever = np.concatenate([np.arange(L[0], 32, 0.1), np.arange(32, L[-1], 0.5), [L[-1]]])
    out = {"mesh": MESH, "label": "CAD geometry (drawn parts), nominal", "bolts": {}}
    for name, length in bolts():
        ob, tab = outline(length), []
        for th in lever:
            x, a = float(np.interp(th, L, X)), float(np.interp(th, L, A))
            best = {}
            for n, g in sec:
                p = affinity.rotate(affinity.translate(g, x - o["origin_B"][0], 6.0 - o["origin_B"][2]), a - o["angle_deg"], origin=(x, 6.0))
                for k, q in ob.items():
                    d = sm.depth(p, q)
                    if d > best.get(k, (0.02,))[0]:
                        best[k] = (round(d, 2), n)
            tab.append((round(float(th), 2), round(x, 2), best))
        r = {"length_mm": length, "tip_x": round(XR + length, 1), "first_touch_lever_deg": next((t[0] for t in tab if t[2]), None)}
        for k in ob:
            hit = [t for t in tab if k in t[2]]
            if hit:
                w = max(hit, key=lambda t: t[2][k][0])
                r[k] = {"lever_from_deg": hit[0][0], "lever_to_deg": hit[-1][0], "deepest_mm": w[2][k][0], "at_lever_deg": w[0], "part": w[2][k][1]}
        r["straight_stroke_shaft_mm"] = next((t[2]["shaft"][0] for t in tab if t[0] > 60 and "shaft" in t[2]), None)
        out["bolts"][name] = r
    # the pose where it first meets a bolt, coming back from the stow stop (the twin's rule), for the picture
    k = next(i for i, th in enumerate(lever) if clearance_mm(float(np.interp(th, L, X)), 6.0, float(np.interp(th, L, A))) < 0)
    lo, hi = lever[k - 1], lever[k]
    for _ in range(40):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if clearance_mm(float(np.interp(m, L, X)), 6.0, float(np.interp(m, L, A))) >= 0 else (lo, m)
    x, a = float(np.interp(lo, L, X)), float(np.interp(lo, L, A))
    pts = [q for _, g in sec for q in np.array(affinity.rotate(affinity.translate(g, x - o["origin_B"][0], 6.0 - o["origin_B"][2]),
                                                              a - o["angle_deg"], origin=(x, 6.0)).convex_hull.exterior.coords)]
    out["meet_pose"] = {"lever_deg": round(lo, 2), "rear_pin_x": round(x, 3), "tilt_deg": round(a, 3),
                        "touch_x": round(float(max(pts, key=lambda q: q[1])[0]), 1)}
    (Path(__file__).with_name("stroke.json")).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
