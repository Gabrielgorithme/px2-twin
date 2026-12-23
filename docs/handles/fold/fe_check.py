"""HANDLE-CONCEPT: CalculiX check of the two bones where the hand calculation leaves the shape to decide (u about 0.6):
the 12 mm bone of `pin` at its lock-pin hole, one 5 mm side plate of `rocker`. Load: the 400 N knock at the grip end,
in the folding direction, through the two grip screws. Run on Winder; writes fe_check.json."""
import json
import math

import gmsh
import numpy as np

import interface as I
import mechanisms as M
from tools import fe

STEP = I.ROOT / "scratch" / "handle_fold"
W = STEP


def step(name, part):
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Verbosity", 0)
    occ = gmsh.model.occ
    q = part.poly.simplify(0.03)
    ps = [occ.addPoint(x, part.y0, z) for x, z in list(q.exterior.coords)[:-1]]
    s = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(a, b) for a, b in zip(ps, ps[1:] + ps[:1])])])
    b = [e for e in occ.extrude([(2, s)], 0, part.y1 - part.y0, 0) if e[0] == 3]
    b, _ = occ.cut(b, [(3, occ.addCylinder(x, part.y0 - 1, z, 0, 40, 0, d / 2)) for x, z, d in part.holes])
    occ.synchronize()
    gmsh.write(str(W / f"{name}.step"))
    gmsh.finalize()
    return str(W / f"{name}.step")


def case(name, part, lock, d_lock, half, share):
    """half: unit (x, z) towards the side of the lock hole that is pressed."""
    end = np.array(I.g(I.U_END, 21))
    v = end - M.P
    f = 400.0 * share * np.array([v[1], -v[0]]) / np.linalg.norm(v)      # folding direction (rearward)
    h1, h2 = (np.array(h[:2]) for h in M.GRIP_HOLES)
    k = np.linalg.norm(end - h1) / np.linalg.norm(h2 - h1)
    ym = (part.y0 + part.y1) / 2
    lo = [lock[0] - 6, -30, lock[1] - 6]
    hi = [lock[0] + 6, 30, lock[1] + 6]
    i = 0 if abs(half[0]) > abs(half[1]) else 2
    (lo if half[i // 2] > 0 else hi)[i] = lock[i // 2] + 1.0 * half[i // 2]
    hold = {**fe.cyl([lock[0], ym, lock[1]], [0, 1, 0], d_lock / 2, tol=0.2), **fe.box(lo, hi), "centroid": True}
    cyl = lambda c, r: fe.cyl([c[0], ym, c[1]], [0, 1, 0], r, tol=0.05)
    return dict(name=name, geometry=step(name, part), material="7075-T6",
                fix=[fe.fix(cyl(M.P, 4.0), "x", cyl=[[M.P[0], ym, M.P[1]], [0, 1, 0]]),
                     fe.fix(hold, "x", cyl=[[lock[0], ym, lock[1]], [0, 1, 0]]),
                     fe.fix([cyl(h1, 4.0), cyl(h2, 4.0)], "y")],
                loads=[fe.force(cyl(h2, 4.0), [f[0] * k, 0, f[1] * k]), fe.force(cyl(h1, 4.0), [-f[0] * (k - 1), 0, -f[1] * (k - 1)])],
                h=1.6, converge=True)


def main():
    out = {}
    p, info = M._pin()
    bone = next(q for q in p if q.name == "bone")
    r_, inf2 = M._rocker()
    pl = next(q for q in r_ if q.name == "plate right")
    qx = np.array(inf2["rocker_pin_xz"])
    c1 = np.array(bone.holes[1][:2])
    for c in (case("hc_bone_pin", bone, c1, 8.0, (0, 1), 1.0), case("hc_plate_rocker", pl, qx, 6.0, (1, 0), 0.5)):
        r = fe.solve(c)
        out[c["name"]] = {"key": r.key if hasattr(r, "key") else r["key"], "peak_vm_MPa": round(float(r.peak_vm), 1),
                          "u_yield_460": round(float(r.peak_vm) / 460, 3), "peak_at_B": [round(float(v), 1) for v in r.peak_at],
                          "converged": bool(r.converged), "change_pct": r["change_pct"], "max_disp_mm": round(float(r["max_disp"]), 3),
                          "warnings": [str(w)[:200] for w in (r.warnings or [])]}
        print(out[c["name"]], flush=True)
    (I.HERE / "fe_check.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
