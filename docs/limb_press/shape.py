"""LIMB-PRESS: the one-piece clamp (docs/limbclamp_one) with its pocket opening very slightly towards the mouth, all round.

The pocket's wall stays flat from the floor (x 3) to X0, then falls away on a round, DEPTH deep at x 18.6; the mouth's own round is R1.4 (R1.5 before),
so that it still ends inside the outer edge's chamfer.

    python -m docs.limb_press.shape        -> clamp_crown.step, clamp_crown_lower.step, shape.json"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
X0, DEPTH, RM = 11.0, 0.10, 1.4
XE = 20.0 - RM


def radius(x0=X0, depth=DEPTH):
    return ((XE - x0) ** 2 + depth**2) / (2 * depth)


def crowned(occ, x0=X0, depth=DEPTH, lower=False):
    from docs.limbclamp_one.clamp import R, ZC, clamp
    out = clamp(occ, lower=lower)
    X = (lambda x: 20.0 - x) if lower else (lambda x: x)
    sx, zs, rc = -1 if lower else 1, (-12.45, ZC), radius(x0, depth)
    p, line, arc = occ.addPoint, occ.addLine, occ.addCircleArc
    # the old R1.5 filled up again (as clamp(lead=...) does), then the new opening cut in one go

    def track(xa, xb, r):
        return [(3, occ.addBox(min(X(xa), X(xb)), -r, zs[0], xb - xa, 2 * r, zs[1] - zs[0]))] + [(3, occ.addCylinder(X(xa), 0, z, (xb - xa) * sx, 0, 0, r)) for z in zs]
    grown = track(18, 20, R + 1.5)
    ring, _ = occ.fuse(grown[:1], grown[1:])
    for t in track(17, 21, R):
        ring, _ = occ.cut(ring, [t])
    out, _ = occ.fuse(out, ring)

    def half(z, s):
        h = R + depth
        q = [p(X(x0), 0, z), p(X(x0), s * R, z), p(X(XE), s * h, z), p(X(20), s * (h + RM), z), p(X(20.5), s * (h + RM), z), p(X(20.5), 0, z)]
        k = [line(q[0], q[1]), arc(q[1], p(X(x0), s * (R + rc), z), q[2]), arc(q[2], p(X(XE), s * (h + RM), z), q[3]), line(q[3], q[4]), line(q[4], q[5]), line(q[5], q[0])]
        return occ.addPlaneSurface([occ.addCurveLoop(k)])
    cuts = [x for s in (1, -1) for x in occ.extrude([(2, half(zs[0], s))], 0, 0, zs[1] - zs[0]) if x[0] == 3]
    cuts += [x for z, a in zip(zs, (-math.pi, math.pi)) for x in occ.revolve([(2, half(z, 1))], 0, 0, z, 1, 0, 0, a) if x[0] == 3]
    for t in cuts:
        out, _ = occ.cut(out, [t])
    occ.synchronize()
    return out


def main():
    import gmsh

    from docs.limbclamp_one.clamp import RHO
    out = {"label": "geometry", "flat_to_x_mm": X0, "depth_at_x18.6_mm": DEPTH, "crown_radius_mm": round(radius(), 1), "mouth_round_mm": RM}
    for name, lower in (("clamp_crown", False), ("clamp_crown_lower", True)):
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        occ = gmsh.model.occ
        v = crowned(occ, lower=lower)
        def wall(x, d, t0):                    # distance from the pocket's middle line to metal, by halving
            a, b = 0.0, t0
            for _ in range(20):
                m = (a + b) / 2
                q = [20 - x if lower else x, d[0] * m, 0.05 + d[1] * m]
                a, b = (a, m) if gmsh.model.isInside(3, v[0][1], q) else (m, b)
            return round(a, 3)
        half = {f"x {x:g}": dict(across=[wall(x, (s, 0), 3.4) for s in (-1, 1)], along_width=[wall(x, (0, s), 16.0) for s in (-1, 1)]) for x in (5.0, 10.9, 13.0, 15.0, 17.0, 18.5)}
        occ.synchronize()
        vol = sum(occ.getMass(*q) for q in v if q[0] == 3)
        out[name] = dict(solids=len(v), grams=round(vol * RHO, 2), half_openings_mm=half)
        gmsh.write(str(HERE / f"{name}.step"))
        gmsh.finalize()
    (HERE / "shape.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    sys.exit(main())
