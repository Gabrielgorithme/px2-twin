"""FEWER-SCREWS: the lever's middle arm with one tie screw (rear) against two: how far the halves open, what the screw carries, stress.

    python -m docs.fe.fewer_screws.midarm <one|two>:<cock|side|snap>[:h] ...     -> midarm_results.json
Frame: the left half's part axes (z 5.5 = the plane between the halves). Shapes: docs/cad/TRIGGER-TOUCH/new_PlateMidarmV2.step, the next CAD
shape; the right half is the left one mirrored, with the screws' clear holes and head recesses; rear screw at its final place (-17.5, 17.85).
- halves: two bodies that touch (friction 0.1) and can part; a tie screw = the head's seat and the thread move together, no tightening counted
  (the worst case for opening); rear eye held round its bore; no help from the two pins against opening (cock, side);
- cock: 644 N pull (rear stop, per lever); side: the same with 25 N sideways on one half's crank end, inwards, as the lever's arm pushes it (LEVER-RING: at 120 N sideways on the grip the
  eye is bent by 11 N per half); snap: 2708 N push when the lever snaps back (upper bound, TOY-STOP), the crank ends held sideways by the lever's arms.
Linear metal, one mesh density. Loads simulated, friction assumed.
"""
import json
import sys
from pathlib import Path

import numpy as np

from tools import fe

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "midarm_results.json"
SRC = ROOT / "docs/cad/TRIGGER-TOUCH"
WHERE = "local"
MID, EYE, CRANK, REAR, FRONT = 5.5, (-54.916, 3.4556), (70.4313, -0.1777), (-17.5, 17.85), (37.0705, 4.2221)


def build(gmsh, front=True):
    o = gmsh.model.occ
    zc = lambda p, z0, z1, r: (3, o.addCylinder(p[0], p[1], z0, 0, 0, z1 - z0, r))  # noqa: E731
    a = o.importShapes(str(SRC / "new_PlateMidarmV2.step"))
    fill = [zc(REAR, -0.95, MID, 1.3)] + ([] if front else [zc(FRONT, -0.95, MID, 1.3)])          # no front screw: its holes are simply not there
    a, _ = o.fuse(a, fill)
    b = o.copy(a)
    o.affineTransform(b, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, -1, 2 * MID])
    a, _ = o.cut(a, [zc(REAR, -3, 9, 1.25)])
    b, _ = o.cut(b, [q for p in ((REAR, FRONT) if front else (REAR,)) for q in (zc(p, 4, 14, 1.55), zc(p, MID + 3.45, 14, 3.1))])
    o.synchronize()


def case(n, load, h=2.2):
    ax = [0, 0, 1]
    L = np.array([CRANK[0] - EYE[0], CRANK[1] - EYE[1], 0.0])
    d = L / np.linalg.norm(L)
    F = {"cock": 644.0, "side": 644.0, "snap": -2708.0}[load] / 2 * d
    bore = lambda b: fe.cyl([*CRANK, 0], ax, 1.55, tol=0.14, body=b)  # noqa: E731
    loads = [fe.bearing(bore(b), F.tolist()) for b in (0, 1)]
    if load == "side":
        loads.append(fe.force(bore(0), [0, 0, 25.0]))                # the lever's arm pushes from outside, on one half only
    ties = []
    for p in (REAR, FRONT)[: 2 if n == "two" else 1]:
        ring = {"box": [[p[0] - 2.75, p[1] - 2.75, MID + 3.44], [p[0] + 2.75, p[1] + 2.75, MID + 3.46]], "body": 1, "centroid": True}
        ties.append(fe.tie(ring, fe.cyl([*p, 0], ax, 1.25, tol=0.12, body=0, centroid=True, box=[[p[0] - 2, p[1] - 2, -1], [p[0] + 2, p[1] + 2, 3.0]])))
    hold = [fe.fix(fe.cyl([*EYE, 0], ax, 2.55, tol=0.2, body=b), "xyz") for b in (0, 1)]
    if load == "snap":                                          # the lever's two arms stand 0.1 beside the halves at the crank and keep them there
        hold += [fe.fix(bore(b), "z") for b in (0, 1)]
    return dict(name=f"FS_midarm_{n}_{load}", geometry={"py": "docs.fe.fewer_screws.midarm:build", "args": {"front": n == "two"}, "cache_tag": "v1"},
                material="7075-T6", allowable=460.0, h=h, curvature=8, converge=False, high_order_optimize=0, straighten_bad=True, second_order_linear=True,
                nlgeom=False, fix=hold, loads=loads, ties=ties,
                contacts=[fe.contact(fe.plane("z", MID, tol=0.01, body=0), fe.plane("z", MID, tol=0.01, body=1), 0.1, 5e4)],
                refine=[dict(at=[*REAR, 7.0], r=4.0, h=0.9), dict(at=[*CRANK, MID], r=4.0, h=1.0)])


def main(args):
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    for a in args:
        q = a.split(":")
        c = case(q[0], q[1], *(float(v) for v in q[2:]))
        r = fe.solve(c, where=WHERE, quiet=True, timeout_s=3000)
        f = r.fields()
        X, U, vm, T, b = f["nodes"], f["disp"], f["vm"], f["tets"], f["body"]
        na, nb = (np.unique(T[b == i]) for i in (0, 1))
        pa, pb = (n[np.abs(X[n, 2] - MID) < 0.01] for n in (na, nb))
        from scipy.spatial import cKDTree
        t = cKDTree(X[pb, :2])
        dist, j = t.query(X[pa, :2])
        k = dist < 1.0
        gap = (U[pb[j[k]], 2] - U[pa[k], 2])
        P = X[pa[k]]
        i = int(np.argmax(gap))
        away = lambda n: (np.hypot(X[n, 0] - EYE[0], X[n, 1] - EYE[1]) > 3.5) & (np.hypot(X[n, 0] - CRANK[0], X[n, 1] - CRANK[1]) > 2.6)  # noqa: E731
        n = np.r_[na, nb]
        m = n[away(n)]
        w = m[np.argmax(vm[m])]
        near = lambda p: round(float(gap[np.hypot(P[:, 0] - p[0], P[:, 1] - p[1]) < 6].max()), 4)  # noqa: E731
        out[a] = dict(key=r["key"], label="simulated, one density", nodes=int(len(X)), opens_mm=round(float(gap[i]), 4), opens_at=P[i, :2].round(1).tolist(),
                      opens_at_front_place_mm=near(FRONT), opens_at_crank_mm=near(CRANK), crank_moves_sideways_mm=round(float(U[n[np.hypot(X[n, 0] - CRANK[0], X[n, 1] - CRANK[1]) < 2.0], 2].mean()), 3),
                      stress_away_from_pins_MPa=round(float(vm[w]), 1), at=X[w].round(1).tolist(), u=round(float(vm[w] / 460), 2), warnings=r["warnings"][:3])
        OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(a, out[a], flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
