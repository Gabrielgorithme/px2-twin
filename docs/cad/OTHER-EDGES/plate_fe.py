"""OTHER-EDGES: both carriage plates with the soft chin (R5) in the cases that rated today's, same loads, supports and mesh.
    python docs/cad/OTHER-EDGES/plate_fe.py R Rcoarse L      -> plate_fe.json     (Winder)
Right: PLATE-ROUNDS-CAD's saved plate (rows saved, saved_coarse). Left: PLATE-CORNER-FILLET's L r 0.75. Cocking to the rear stop, E37. Simulated."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(REPO), str(HERE)]
_s = importlib.util.spec_from_file_location("prc", REPO / "docs/cad/PLATE-ROUNDS-CAD/recess_fe.py")
Q = importlib.util.module_from_spec(_s)
_s.loader.exec_module(Q)
import edges as E  # noqa: E402
from tools import fe  # noqa: E402

P, G = Q.P, Q.G
OUT, CKPT, IN = HERE / "plate_fe.json", HERE / "plate_ckpt.json", REPO / "docs/fe/inputs/other_edges"
TIP = np.array([10.32, 9.50])                                             # the chin, frame B x, z, stowed


def soft_step(side):
    import gmsh
    out = IN / f"{side}_soft_B.step"
    if out.exists():
        return out
    IN.mkdir(parents=True, exist_ok=True)
    if side == "L":
        cc, t1, t2 = E.chin(E.outline("PlateSliderV3", 1.0), 5.0)[1:]
        X = E.corner(E.CHIN[0], E.CHIN[1] - E.CHIN[0], E.CHIN[3], E.CHIN[2] - E.CHIN[3])
        a, c, b, x = E.frames_of()[0](np.array([t1, cc, t2, X]))
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    o = gmsh.model.occ
    V = [d for d in o.importShapes(str(HERE / "PlateSliderV3_M_soft.step" if side == "R" else G.step_path("L", 0.75))) if d[0] == 3]
    if side == "R":
        Q.to_B(o, V)
    else:
        o.synchronize()
        old = o.getMass(*V[0])
        p = [o.addPoint(q[0], 7.5, q[1]) for q in (a, c, b, x)]
        f = o.addPlaneSurface([o.addCurveLoop([o.addCircleArc(p[0], p[1], p[2]), o.addLine(p[2], p[3]), o.addLine(p[3], p[0])])])
        V, _ = o.cut(V, [d for d in o.extrude([(2, f)], 0, 3, 0) if d[0] == 3])
        print("left plate", round(old, 2), "->", round(o.getMass(*V[0]), 2))
    o.synchronize()
    assert len(gmsh.model.getEntities(3)) == 1
    gmsh.write(str(out))
    gmsh.finalize()
    return out


def spots(X, vm, side):
    y = X[:, 1] * (-1 if side == "R" else 1)
    lane = (np.abs(np.c_[X[:, 0], -y, X[:, 2]] - np.array([3.6, -7.3, 10.4])) <= [2.0, 1.3, 2.0]).all(1)
    chin = np.hypot(X[:, 0] - TIP[0], X[:, 2] - TIP[1]) < 6
    rho = np.linalg.norm(X[:, [0, 2]] - G.CB_AXIS, axis=1)
    cb = (rho > 1.9) & (rho < 3.0) & (y > 7.35) & (side == "R")
    r = {}
    for n, m in dict(lane=lane, recess=cb, front_edge=chin & ~cb, elsewhere=~(lane | cb | chin)).items():
        if m.any():
            i = np.flatnonzero(m)[vm[m].argmax()]
            s = float(vm[i]) * P.K
            r[n] = dict(MPa=round(s, 1), u=round(s / P.FATIGUE, 3), at_B=[round(float(v), 2) for v in X[i]])
    return r


def case_of(tag):
    side = tag[0]
    if side == "L":
        _, case = P.case_of("L", 0.75)
    else:
        D, rc = json.loads((Q.HERE / "chosen.json").read_text())["recess"]
        h = 0.125 if tag.endswith("coarse") else 0.0625
        _, case = P.counterbore_case(1.2, rc, min(D / 2 - rc, 2.25))
        case["refine"] += [dict(at=[4.3, -8.09, 9.55], r=0.8, h=h)]
        if h > 0.1:
            case.update(converge=False)
    case.update(name="oe_" + tag, geometry={"step": soft_step(side).relative_to(REPO).as_posix()})
    return case


def main(tags):
    today = json.loads((Q.HERE / "fe_rounds.json").read_text(encoding="utf-8"))["rows"]
    left = json.loads((P.HERE / "results.json").read_text(encoding="utf-8"))["rows"]
    keys = {"R": today["saved"]["fe_key"], "Rcoarse": today["saved_coarse"]["fe_key"], "L": left["L_r0.75"]["fe_key"]}
    for t in tags:
        case = case_of(t)
        rows = {}
        for n, q in (("today", fe.load(keys[t])), ("soft", fe.checkpoint_solve(CKPT, case["name"], case, where="winder"))):
            f = q.fields()
            rows[n] = dict(fe_key=q["key"], n_nodes=q["n_nodes"], converged=q["converged"], change_pct=q["change_pct"], **spots(f["nodes"], f["vm"], t[0]))
        d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else dict(label="simulated", limit_MPa=P.FATIGUE, case="cocking to the rear stop, E37, fatigue", rows={})
        d["rows"][t] = rows
        OUT.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        print(t, json.dumps(rows, default=float), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
