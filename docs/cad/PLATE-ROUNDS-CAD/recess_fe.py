"""PLATE-ROUNDS-CAD step 2 and 4: the right plate with both rounds, solved together (PLATE-CORNER-FILLET's case and mesh).

    python docs/cad/PLATE-ROUNDS-CAD/recess_fe.py 4.8:0.35 5.0:0.35 ...   recess diameter : floor round, lane R1.2 (study)
    ... q5.0:0.35     the same, one mesh only (quick choice)
    python docs/cad/PLATE-ROUNDS-CAD/recess_fe.py saved [saved_coarse]                 the STEP exported from the saved SLDPRT

The screw holds the flat its head sits on: out to the smaller of flat radius and head radius 2.25 (the wider hold reads higher).
-> fe_rounds.json. Simulated, E37 = E40 x 37/40, two densities at the recess in one solve; at the lane from saved against saved_coarse.
"""
from __future__ import annotations
import gc, importlib.util, json, math, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
_s = importlib.util.spec_from_file_location("pcf_solve", REPO / "docs/fe/plate_corner_fillet/solve.py")
P = importlib.util.module_from_spec(_s); _s.loader.exec_module(P)
from tools import fe  # noqa: E402
G, OUT, CKPT = P.G, HERE / "fe_rounds.json", HERE / "ckpt.json"
STEPS = REPO / "scratch/plate_rounds"
# part frame (m rows of the assembly transform of PlateSliderV3_M-2, PX2 Load, 12-22): B = p R + T
R_PB = np.array([[-0.987496, 0, -0.157643], [0.157643, 0, -0.987496], [0, -1, 0]])
T_PB = np.array([11.770, -7.165, -25.266])


def recess_step(D, rc):
    import gmsh
    out = STEPS / f"R_r1p2_D{D:g}_cb{rc:g}.step".replace(".", "p", 2).replace("pstep", ".step")
    if out.exists():
        return out
    STEPS.mkdir(parents=True, exist_ok=True)
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0); occ = gmsh.model.occ
    V = [x for x in occ.importShapes(str(G.step_path("R", 1.2))) if x[0] == 3]
    if D > 4.8:
        V, _ = occ.cut(V, [(3, occ.addCylinder(G.CB_AXIS[0], -7.4, G.CB_AXIS[1], 0, -4, 0, D / 2))])
    occ.synchronize(); e = []
    for _, c in gmsh.model.getEntities(1):
        if gmsh.model.getType(1, c) == "Circle":
            lo, hi = gmsh.model.getParametrizationBounds(1, c)
            X = np.array(gmsh.model.getValue(1, c, list(np.linspace(lo[0], hi[0], 5)))).reshape(-1, 3)
            if np.abs(X[:, 1] + 7.4).max() < 0.01 and np.ptp(X[:, 0]) + np.ptp(X[:, 2]) > 2 and abs(np.linalg.norm(X[:, [0, 2]] - G.CB_AXIS, axis=1) - D / 2).max() < 0.05:
                e.append(c)
    assert e
    v = occ.fillet([V[0][1]], e, [rc]); occ.synchronize()
    assert len(gmsh.model.getEntities(3)) == 1
    print(D, rc, "volume", round(occ.getMass(*v[0]), 3))
    gmsh.write(str(out)); gmsh.finalize()
    return out


def to_B(occ, V):
    """Rigid move (rotate + translate keeps planes and cylinders; affineTransform would turn them into splines)."""
    M = R_PB.T; a = math.acos((np.trace(M) - 1) / 2)
    ax = np.array([M[2, 1] - M[1, 2], M[0, 2] - M[2, 0], M[1, 0] - M[0, 1]]) / (2 * math.sin(a))
    occ.rotate(V, 0, 0, 0, *ax, a); occ.translate(V, *T_PB)


def saved_step():
    """The saved SLDPRT's own STEP export, moved from the part frame to frame B (stowed Load pose)."""
    import gmsh
    out = STEPS / "saved_B.step"; STEPS.mkdir(parents=True, exist_ok=True)
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0); occ = gmsh.model.occ
    V = [x for x in occ.importShapes(str(HERE / "PlateSliderV3_M_saved.step")) if x[0] == 3]
    to_B(occ, V); occ.synchronize()
    assert len(gmsh.model.getEntities(3)) == 1
    print("saved volume", round(occ.getMass(*V[0]), 3), "bbox B", [round(v, 3) for v in occ.getBoundingBox(*V[0])])
    gmsh.write(str(out)); gmsh.finalize()
    return out


def solve(tag, step, D, rc, quick=False, final=False):
    _, case = P.counterbore_case(1.2, rc, min(D / 2 - rc, 2.25))
    case.update(name="prc_" + tag.replace(".", "p").replace(":", "_"), geometry={"step": step.relative_to(REPO).as_posix()})
    if quick:                               # choosing between shapes: one mesh, h 0.06 at the recess corner
        case.update(converge=False); case["refine"] += [dict(at=[2.6, -7.5, 12.9], r=0.8, h=0.06)]
    if final:                               # both corners fine in the one solve: the lane's peak gets PLATE-CORNER-FILLET's 0.0625 too
        case["refine"] += [dict(at=[4.3, -8.09, 9.55], r=0.8, h=final)]
        if final > 0.1: case.update(converge=False)      # the lane's coarser density; the recess has its own two in the fine solve
    q = fe.checkpoint_solve(CKPT, case["name"], case, where="winder")
    f = q.fields(); X, vm = f["nodes"], f["vm"]
    lane = (np.abs(X - np.array([3.6, -7.3, 10.4])) <= [2.0, 1.3, 2.0]).all(1)
    rho = np.linalg.norm(X[:, [0, 2]] - G.CB_AXIS, axis=1)
    cb = (rho > 1.9) & (rho < D / 2 + 0.6) & (X[:, 1] < -7.35)
    def spot(m):
        i = np.flatnonzero(m)[vm[m].argmax()]; s = float(vm[i]) * P.K
        return dict(MPa=round(s, 1), u=round(s / P.FATIGUE, 3), at_B=[round(float(v), 2) for v in X[i]])
    row = dict(recess_d=D, floor_round=rc, flat_d=round(D - 2 * rc, 2), fe_key=q["key"], n_nodes=q["n_nodes"], recess=spot(cb), recess_peak_converged_MPa=round(float(q["peak_vm"]) * P.K, 1),
               recess_change_pct=q["change_pct"] and round(q["change_pct"], 2), converged=q["converged"], lane=spot(lane), elsewhere=spot(~(lane | cb)), eq_err_pct=P.PF.FC._check_eq(q)[0], mem_GB=round(q["mem_GB"], 2))
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else dict(task="PLATE-ROUNDS-CAD", label="simulated", limits_MPa=dict(fatigue=338.0, yield_=460.0, target=287.3), rows={})
    res["rows"][tag] = row
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print(tag, json.dumps(row), flush=True)
    del f, X, vm; gc.collect()


if __name__ == "__main__":
    for a in sys.argv[1:]:
        if a.startswith("saved"):
            D, rc = json.loads((HERE / "chosen.json").read_text())["recess"]
            solve(a, saved_step(), D, rc, final=0.125 if a.endswith("coarse") else 0.0625)
        elif a[0] == "q":
            D, rc = map(float, a[1:].split(":")); solve(a, recess_step(D, rc), D, rc, quick=True)
        else:
            D, rc = map(float, a.split(":")); solve(a, recess_step(D, rc), D, rc)
