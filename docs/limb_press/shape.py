"""LIMB-PRESS: the one-piece clamp (docs/limbclamp_one) with its pocket getting very slightly longer (along z) towards the mouth.

The two flat walls stay flat and 5.10 apart, the two end rounds stay R2.55, the mouth keeps its R1.5. Only: from X0 on, the end rounds' centres move
apart on a large round, DEPTH each at x 18.5, and run out into the mouth's R1.5 at about x 19.05. Nothing outside the pocket changes.

    python -m docs.limb_press.shape        -> clamp_open.step, clamp_open_lower.step, shape.json"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
X0, DEPTH, XE = 11.0, 0.10, 18.5


def radius(x0=X0, depth=DEPTH):
    return ((XE - x0) ** 2 + depth**2) / (2 * depth)


def opened(occ, x0=X0, depth=DEPTH, lower=False):
    from docs.limbclamp_one.clamp import R, ZC, clamp
    out = clamp(occ, lower=lower)
    X = (lambda x: 20.0 - x) if lower else (lambda x: x)
    sx, rc = -1 if lower else 1, radius(x0, depth)
    p, line, arc = occ.addPoint, occ.addLine, occ.addCircleArc
    for z, e in ((-12.45, -1), (ZC, 1)):   # an end round with 3 mm of the flats, carried round a far axis: its centre moves out by DEPTH
        q = [p(X(x0), -R, z - 3 * e), p(X(x0), -R, z), p(X(x0), 0, z + e * R), p(X(x0), R, z), p(X(x0), R, z - 3 * e)]
        m = p(X(x0), 0, z)
        f = occ.addPlaneSurface([occ.addCurveLoop([line(q[0], q[1]), arc(q[1], m, q[2]), arc(q[2], m, q[3]), line(q[3], q[4]), line(q[4], q[0])])])
        t = [x for x in occ.revolve([(2, f)], X(x0), 0, z + e * rc, 0, 1, 0, -e * sx * math.asin((19.6 - x0) / rc)) if x[0] == 3]
        m0 = sum(occ.getMass(*v) for v in out if v[0] == 3)
        out, _ = occ.cut(out, t)
        assert m0 - sum(occ.getMass(*v) for v in out if v[0] == 3) > 0.5       # the kernel can leave a cut out without a word
    occ.synchronize()
    return out


def main():
    import gmsh

    from docs.limbclamp_one.clamp import RHO
    out = {"label": "geometry", "flat_to_x_mm": X0, "each_end_out_at_x18.5_mm": DEPTH, "end_path_radius_mm": round(radius(), 1)}
    for name, lower in (("clamp_open", False), ("clamp_open_lower", True)):
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        occ = gmsh.model.occ
        v = opened(occ, lower=lower)
        def wall(x, d, t0):                    # distance from the pocket's middle line to metal, by halving
            a, b = 0.0, t0
            for _ in range(20):
                m = (a + b) / 2
                q = [20 - x if lower else x, d[0] * m, 0.05 + d[1] * m]
                a, b = (a, m) if gmsh.model.isInside(3, v[0][1], q) else (m, b)
            return round(a, 3)
        half = {f"x {x:g}": dict(across=[wall(x, (s, 0), 4.3) for s in (-1, 1)], along_width=[wall(x, (0, s), 16.8) for s in (-1, 1)]) for x in (5.0, 10.9, 13.0, 15.0, 17.0, 18.5, 19.5, 19.9)}
        occ.synchronize()
        vol = sum(occ.getMass(*q) for q in v if q[0] == 3)
        out[name] = dict(solids=len(v), grams=round(vol * RHO, 2), half_openings_mm=half)
        gmsh.write(str(HERE / f"{name}.step"))
        gmsh.finalize()
    (HERE / "shape.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    sys.exit(main())
