"""CARRIAGE-TAPE-CAD step 3: one stress solve of each carriage plate, on the shape drawn in the CAD (STEP of the edited part).

Case, supports and load of docs/carriage_friction/TWIST.md: cocking to the rear stop, E 37 GPa, 208.7 N back and 144.0 N inward per side, fatigue limit 338 MPa.
Left plate: its lane-to-head corner is sharp in the CAD and cut with the r 0.75 cutter, so the STEP carries that 0.75 round (put on in SolidWorks, not saved).
The STEP is moved to frame B with the part's own place in PX2 (Load), then 0.10 back towards the middle, so that supports and load stay where the case has them.

    python docs/cad/CARRIAGE-TAPE-CAD/fe_final.py R L R:coarse     -> fe_final.json (simulated)
"""
import gc, importlib.util, json, math, sys
from pathlib import Path
import numpy as np

H = Path(__file__).resolve().parent
REPO = H.parents[2]
sys.path[:0] = [str(REPO)]
s = importlib.util.spec_from_file_location("recess_fe", REPO / "docs/cad/PLATE-ROUNDS-CAD/recess_fe.py")
RF = importlib.util.module_from_spec(s); s.loader.exec_module(RF)
P, G, fe = RF.P, RF.G, RF.fe
STEP = {"R": H / "PlateSliderV3_M_drawn.step", "L": H / "PlateSliderV3_drawn_cut0p75.step"}
PART = {"R": "A. Slider-1/PlateSliderV3_M-2", "L": "A. Slider-1/PlateSliderV3-4"}
FAT, FX, FY, YL = 338.0, 208.7, 144.0, 7.75


def to_b(side):
    import gmsh
    out = REPO / f"scratch/fe_final_{side}.step"
    t = np.array(json.loads((H / "places_load.json").read_text())[PART[side]]); M = t[:9].reshape(3, 3).T
    sg = -1 if side == "R" else 1
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0); occ = gmsh.model.occ
    V = [x for x in occ.importShapes(str(STEP[side])) if x[0] == 3]
    a = math.acos(max(-1, min(1, (np.trace(M) - 1) / 2))); ax = np.array([M[2, 1] - M[1, 2], M[0, 2] - M[2, 0], M[1, 0] - M[0, 1]]) / (2 * math.sin(a))
    occ.rotate(V, 0, 0, 0, *ax, a); occ.translate(V, *(t[9:] * 1e3 - [0, sg * 0.10, 0])); occ.synchronize()
    assert len(gmsh.model.getEntities(3)) == 1
    print(side, "volume", round(occ.getMass(*V[0]), 2), "box B", [round(v, 3) for v in occ.getBoundingBox(*V[0])], flush=True)
    gmsh.write(str(out)); gmsh.finalize()
    return out


def solve(a):
    side, *q = a.split(":"); sg = -1 if side == "R" else 1
    st = to_b(side)
    _, c = P.counterbore_case(1.2, .3, 2.1) if side == "R" else P.case_of("L", .75)
    c.update(name="carriage_tape_" + a.replace(":", "_"), geometry={"step": st.relative_to(REPO).as_posix()})
    c["refine"] = c["refine"] + [dict(at=[4.3, sg * (YL + .01), 9.55], r=.8, h=.125 if q else .0625)]
    if side == "L":
        lo, hi = c["peak_in"]["box"]; c["peak_in"] = {"box": [[lo[0], YL - 1.3, lo[2]], [hi[0], YL + 1.3, hi[2]]]}
    if q: c.update(converge=False)
    F = c["loads"][0]; f = np.array(F["force"]); d = np.array([f[0], 0, f[2]]); d /= np.linalg.norm(d)
    F["force"] = [float(d[0] * FX), float(np.sign(f[1]) * FY), float(d[2] * FX)]
    r = fe.solve(c, where="winder", quiet=True); w = r.fields(); X, vm = w["nodes"], w["vm"]; ay = abs(X[:, 1])
    rho = np.linalg.norm(X[:, [0, 2]] - G.CB_AXIS, axis=1); cb = (rho > 1.9) & (rho < 3.) & (ay > 7.35) & (side == "R")
    lane = (abs(X[:, 0] - 3.6) < 2) & (abs(X[:, 2] - 10.4) < 2) & (ay > YL - 1.3) & (ay < YL + .6) & ~cb
    root = (np.linalg.norm(X[:, [0, 2]] - [-2.4, 14.5], axis=1) < 4.5) & (ay < 7.) & (ay > 3.9) & ~lane & ~cb
    def spot(m):
        i = np.flatnonzero(m)[vm[m].argmax()]; return dict(MPa=round(float(vm[i]), 1), u=round(float(vm[i]) / FAT, 3), at_B=X[i].round(2).tolist())
    row = dict(key=r["key"], nodes=int(r["n_nodes"]), load_N=[FX, FY], lane_corner=spot(lane), hook_notch=spot(root), elsewhere=spot(~(lane | cb | root)),
               overall=spot(np.ones(len(vm), bool)), change_pct=r["change_pct"] and round(r["change_pct"], 2), converged=r["converged"], equilibrium_error_pct=P.PF.FC._check_eq(r)[0])
    if side == "R": row["recess"] = spot(cb)
    f = H / "fe_final.json"; R = json.loads(f.read_text()) if f.exists() else dict(task="CARRIAGE-TAPE-CAD", label="simulated", fatigue_MPa=FAT, target_u=0.85, rows={})
    R["rows"][a] = row; f.write_text(json.dumps(R, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(a, json.dumps(row), flush=True); del w, X, vm; gc.collect()


if __name__ == "__main__":
    for a in sys.argv[1:]: solve(a)
