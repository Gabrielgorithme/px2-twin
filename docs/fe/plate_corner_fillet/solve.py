"""PLATE-CORNER-FILLET step 2/4: peak stress at the lane-to-head corner against the floor fillet radius, both plates.

PLATE-FIX's case (docs/fe/platefix/corners.py: cocking to the rear stop at E 40, same supports, load, material and mesh
sizes: 3 mm ball h 0.25, peak ball h 0.125 -> 0.0625, two-density check), on the geometry of fillet_geom.py. The left plate
takes the mirrored load and FE-COCK's own left support (tapped M2.5 bore held in y). Linear, so E37 = E40 x 37/40.

    python docs/fe/plate_corner_fillet/solve.py R:0.75 R:1.0 L:1.0 ...   -> results.json
"""
from __future__ import annotations
import gc, json, sys
from pathlib import Path
import numpy as np

REPO = Path(__file__).resolve().parents[3]
for p in (REPO, REPO / "docs/fe/cocking", REPO / "docs/fe/platefix"):
    sys.path.insert(0, str(p))
from tools import fe  # noqa: E402
import corners as PF  # noqa: E402
import fillet_geom as _pf_geom  # noqa: E402,F401  (PLATE-FIX's module of the same name; ours is loaded by path below)
import importlib.util  # noqa: E402

HERE = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("pcf_geom", HERE / "fillet_geom.py"); G = importlib.util.module_from_spec(_s); _s.loader.exec_module(G)
OUT, CKPT = HERE / "results.json", HERE / "ckpt.json"
FATIGUE, YIELD, K = 338.0, 460.0, 37.0 / 40.0


def case_of(side, r):
    name = f"pcf_{side}_r{str(r).replace('.', 'p')}_rear_stop_e40"
    case, (R, t) = PF.slider_case(G.step_path(side, r).relative_to(REPO).as_posix(), name, 0.25, 0.0625)
    if side == "L":                                        # mirror every selector and the load in y; the screw is a tapped bore
        m25 = R @ np.array([6.0, 24.0]) + t
        sel = lambda q: json.loads(json.dumps(q))
        case["refine"] = [dict(b, at=[b["at"][0], -b["at"][1], b["at"][2]]) for b in case["refine"]]
        lo, hi = case["peak_in"]["box"]
        case["peak_in"] = {"box": [[lo[0], -hi[1], lo[2]], [hi[0], -lo[1], hi[2]]]}
        F = case["loads"][0]; f = sel(PF.FC.json.loads(PF.FC.OUT.read_text(encoding="utf-8"))["loads"]["rear_stop_E40"])
        fx = R @ np.array([f["Fx_plate_N"], 0.0])
        pb = np.array([[-1.4, 18.2], [-1.4, 20.6], [0.5, 18.2], [0.5, 20.6]]) @ R.T + t; l, h = pb.min(0), pb.max(0)
        seat = {"box": [[l[0] - 0.2, 3.85, l[1] - 0.2], [h[0] + 0.2, 5.95, h[1] + 0.2]], "centroid": True}
        case["loads"] = [fe.force(seat, [float(fx[0]), -float(f["Fy_inward_plate_N"]), float(fx[1])])]
        sp = R @ np.array([5.93, 24.02]) + t
        case["fix"] = case["fix"][:2] + [fe.fix({"plane": ["y", 3.90], "tol": 0.05, "ball": [float(sp[0]), 3.90, float(sp[1]), 3.0]}, "y"),
                                         fe.fix(fe.cyl([float(m25[0]), 0, float(m25[1])], [0, 1, 0], 1.025, tol=0.15), "y")]
    return name, case


def counterbore_case(r, rc, hold=None):
    """The second hot spot: the screw counterbore's floor corner next to the string window (sharp in the CAD), as the real part
    comes off an end mill of corner radius rc. The screw holds only the flat its head sits on (radius 2.4 - rc; hold = a smaller
    held radius, to see how much the support near the corner matters)."""
    _, case = case_of("R", r)
    tag = f"r{str(r).replace('.', 'p')}_cb{str(rc).replace('.', 'p')}"
    case.update(name=f"pcf_R_{tag}" + (f"_hold{hold:g}".replace(".", "p") if hold else "") + "_rear_stop_e40", geometry={"step": f"docs/fe/inputs/plate_corner_fillet/R_{tag}.step"}, h_peak=0.04,
                peak_in={"box": [[1.4, -8.0, 12.2], [3.6, -7.3, 14.2]]})
    case["refine"] = case["refine"] + [dict(at=[2.6, -7.45, 12.8], r=1.2, h=0.1)]
    case["fix"][3] = fe.fix({"plane": ["y", -7.40], "tol": 0.05, "ball": [float(G.CB_AXIS[0]), -7.40, float(G.CB_AXIS[1]), (hold or 2.4 - rc) + 0.01]}, "y")
    return case["name"], case


def main(args):
    for a in args:
        side, r, *cb = a.split(":"); r = float(r)                  # R:1.25 or, with the counterbore corner rounded, R:1.25:0.2
        name, case = counterbore_case(r, *map(float, cb)) if cb else case_of(side, r)
        q = fe.checkpoint_solve(CKPT, name, case, where="winder")
        f = q.fields(); X, vm = f["nodes"], f["vm"]
        far = np.linalg.norm(X - np.array([PF.WINDOW_VERTEX_B[0], (-8.1 if side == "R" else 8.1), PF.WINDOW_VERTEX_B[2]]), axis=1) > 3.5
        i = np.flatnonzero(far)[vm[far].argmax()]
        pk = float(q["peak_vm"])
        row = dict(side=side, r_mm=r, fe_key=q["key"], n_nodes=q["n_nodes"], peak_E40_MPa=round(pk, 1), peak_E37_MPa=round(pk * K, 1),
                   u_fatigue_E37=round(pk * K / FATIGUE, 3), u_yield_E37=round(pk * K / YIELD, 3), peak_at_B=[round(float(v), 3) for v in q["peak_at"]],
                   peaks_by_pass_E40=[round(float(p["vm"]), 1) for p in q["peaks_by_pass"]], change_pct=round(q["change_pct"], 2), converged=q["converged"],
                   elsewhere_E37_MPa=round(float(vm[i]) * K, 1), elsewhere_at_B=[round(float(v), 2) for v in X[i]],
                   applied_N=[round(float(v), 2) for v in q["applied"]], equilibrium_error_pct=PF.FC._check_eq(q)[0], mem_GB=round(q["mem_GB"], 2))
        if cb:
            w = (np.abs(X - np.array([3.6, -7.3, 10.4])) <= [2.0, 1.3, 2.0]).all(1); row["lane_corner_same_solve_E37_MPa"] = round(float(vm[w].max()) * K, 1)
        res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else dict(
            task="PLATE-CORNER-FILLET", label="simulated", limits_MPa=dict(fatigue=FATIGUE, yield_=YIELD, target=round(0.85 * FATIGUE, 1)), rows={})
        res["rows"][f"{side}_r{r:g}" + (f"_counterbore_corner_r{cb[0]}" + (f"_hold{cb[1]}" if len(cb) > 1 else "") if cb else "")] = row
        OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
        print(json.dumps(row), flush=True)
        del f, X, vm; gc.collect()


if __name__ == "__main__":
    main(sys.argv[1:])
