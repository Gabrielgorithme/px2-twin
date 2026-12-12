"""DRY-LOADS B.4: a stadium (teardrop) post stretched away from the pull, where the cam is free.

    python docs/dryfire/stadium_post.py cam.stl out.json

The post keeps its centre, flange radius R and groove on the side facing the throat (the legs leave it at the same
tangent points, so the string beyond the throat is unchanged; the eye is made longer by the stretch on each leg). It is
stretched by L along the pull's opposite direction. The cutter runs on the stadium offset by 1.5 + c (shank), head
Rh = 3.0 + c; same clearance rules as cutter_envelope.py, on the groove's whole arc (all but the gap between the legs, next to
the throat). Root section modulus about the
bending axis (load along the stadium's long axis) against the R4 circle: closed form, solid stadium, labelled scaled
(DRY-PAST's k = 2.11 for the post root was a 1/r^3 scaling too).
"""
import json
import math
import sys

import numpy as np
import trimesh
from shapely.affinity import rotate, translate
from shapely.geometry import LineString, Point
from shapely.ops import unary_union

sys.path.insert(0, __file__.rsplit("/", 1)[0] if "/" in __file__ else ".")
from cutter_envelope import POSTS, RUNOUT_DEG, THROAT, cord_leaves_flange, section  # noqa: E402

CEN = {"main": (12.581, 8.559), "H1": (-8.115, 21.332)}


def z_ratio(R, L):
    """Section modulus of a solid stadium (two R semicircles L apart) for bending along its length, over pi R^3 / 4."""
    i = math.pi * R ** 4 / 4 + math.pi * R ** 2 * (L / 2) ** 2 + 2 * R * L ** 3 / 12
    return (i / (R + L / 2)) / (math.pi * R ** 3 / 4)


def main(stl, out):
    m = trimesh.load(stl)
    res = {}
    for name in ("main", "H1"):
        p = POSTS[name]
        cen = CEN[name]
        C = Point(cen)
        tx, ty = THROAT[name]
        pull = math.degrees(math.atan2(ty - cen[1], tx - cen[0]))
        away = pull + 180.0
        zmid = 0.5 * sum(p["z_groove"])
        zg = np.linspace(p["z_groove"][0] + 0.02, p["z_groove"][1] - 0.02, 11)
        oth = {}
        for z in list(p["z_shank"]) + list(zg):
            reg = section(m, float(z))
            oth[round(float(z), 3)] = unary_union([g for g in getattr(reg, "geoms", [reg]) if g.distance(C) > 1e-6])
        R = p["R"]
        # the near (throat) side is today's post, so the legs and the groove's free arc are today's (audit 12-12:
        # the groove runs on to where the legs' cord leaves the flange circle, not only to the tangent points)
        _h, (e_lo, e_hi) = cord_leaves_flange(name, cen, R)
        rows = []
        for L in np.arange(0.0, 12.01, 0.5):
            seg = LineString([cen, (cen[0] + L * math.cos(math.radians(away)), cen[1] + L * math.sin(math.radians(away)))]) if L > 0 else C
            worst = {}
            for c in (0.1, 0.2, 0.3):
                path = (seg.buffer(R + 1.5 + c, 128)).exterior
                cl = 99.0
                where = None
                for k in range(0, 720):
                    q = path.interpolate(k / 720.0, normalized=True)
                    ang = math.degrees(math.atan2(q.y - cen[1], q.x - cen[0]))
                    rel = ((ang - pull + 180.0) % 360.0) - 180.0
                    if e_lo + RUNOUT_DEG < rel < e_hi - RUNOUT_DEG:
                        continue  # between the legs, next to the throat: no groove there
                    s_ = min(q.distance(oth[round(float(z), 3)]) for z in p["z_shank"]) - 1.5
                    h_ = min(q.distance(oth[round(float(z), 3)]) - (1.5 + c + math.sqrt(max(2.25 - (z - zmid) ** 2, 0.0))) for z in zg)
                    v = min(s_, h_)
                    if v < cl:
                        cl, where = v, round(ang % 360.0, 1)
                worst[f"c{c}"] = {"min_clear": round(cl, 3), "at_deg": where, "ok": cl >= c}
            rows.append({"L_mm": round(float(L), 2), "Z_ratio_scaled": round(z_ratio(R, L), 3),
                         "extra_eye_length_per_leg_mm": round(float(L), 2), **worst})
        ok02 = [r for r in rows if r["c0.2"]["ok"]]
        res[name] = {"centre": cen, "pull_deg": round(pull % 360, 2), "stretch_toward_deg": round(away % 360, 2),
                     "rows": rows, "L_max_c0.2": ok02[-1]["L_mm"] if ok02 else None,
                     "Z_ratio_at_L_max_c0.2": ok02[-1]["Z_ratio_scaled"] if ok02 else None}
        print(name, res[name]["pull_deg"], "Lmax c0.2", res[name]["L_max_c0.2"], "Z x", res[name]["Z_ratio_at_L_max_c0.2"],
              [(r["L_mm"], r["Z_ratio_scaled"], r["c0.2"]["min_clear"]) for r in rows[::2]], flush=True)
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(res, fh, indent=1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
