"""PLATE-FIX: sharp corners re-solved at the real tool radius (CalculiX, local: Winder's window closed 12-15 17:00).

PlateSliderV3_M (right carriage plate, CAD-CARW shape), FE-COCK's case `plateslider_carw_R_rear_stop_e40` unchanged
(E40 rear stop, supports, load, mesh sizes) except:
  - geometry: docs/fe/inputs/platefix/PlateSliderV3_M_CARW_r{0p5,0p75}.step = FE-COCK's STEP with the floor-to-head
    corner (the lane face |y| 8.1 meeting the head walls, the chain from the string window to the R3 head end) rounded
    to the end mill's corner radius r (docs/fe/platefix/fillet_geom.py: one fillet section swept along the corner);
  - the local mesh at the window corner is h 0.25 -> h_peak 0.125 (two-density check, tools/fe converge).

    python docs/fe/platefix/corners.py [slider|slider_fine]   -> docs/fe/platefix/corners.json
"""
from __future__ import annotations

import gc
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "docs" / "fe" / "cocking"))
from tools import fe  # noqa: E402
import fe_cock as FC  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "corners.json"
CKPT = HERE / "ckpt.json"
WINDOW_VERTEX_B = [3.617, -8.1, 10.375]   # FE-COCK's singular peak (3.684, -8.1, 10.362) sits on it
# the two-density check reads the peak in a 2 mm box around the window corner (the round's far end, left sharp where
# the floor runs out at the outline, sits at x 7.0-7.3, z 14-15.4, outside it); the global peak is reported too
WINDOW_BOX = [[1.6, -8.6, 8.4], [5.6, -6.0, 12.4]]


def _res() -> dict:
    return json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"task": "PLATE-FIX", "slider": {}}


def _save(res: dict) -> None:
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")


def slider_case(step: str, name: str, h_loc: float = 0.25, h_peak: float = 0.125) -> dict:
    loads = json.loads(FC.OUT.read_text(encoding="utf-8"))["loads"]
    rs = loads["rear_stop_E40"]
    R = np.array(FC.META["carriage"]["R_c2b"]); t = np.array(FC.META["carriage"]["t_c2b"])
    fx_B = R @ np.array([rs["Fx_plate_N"], 0.0]); Fy = float(rs["Fy_inward_plate_N"])
    pts_C = np.array([[-1.4, 18.2], [-1.4, 20.6], [0.5, 18.2], [0.5, 20.6]])
    pb = pts_C @ R.T + t; lo, hi = pb.min(0), pb.max(0)
    m25 = R @ np.array([6.0, 24.0]) + t
    sp_c = R @ np.array([5.93, 24.02]) + t
    root_b = R @ np.array([-0.5, 21.2]) + t
    s = -1.0
    ylo, yhi = sorted([s * 3.85, s * 5.95])
    tooth_seat = {"box": [[lo[0] - 0.2, ylo, lo[1] - 0.2], [hi[0] + 0.2, yhi, hi[1] + 0.2]], "centroid": True}
    spacer_face = {"plane": ["y", s * 3.90], "tol": 0.05, "ball": [float(sp_c[0]), s * 3.90, float(sp_c[1]), 3.0]}
    screw = {"plane": ["y", -7.40], "tol": 0.05, "ball": [float(m25[0]), -7.40, float(m25[1]), 2.45]}
    return dict(
        name=name, geometry={"step": step}, material="7075-T6", allowable=503.0, h=1.0, h_peak=h_peak,
        refine=[dict(at=[float(root_b[0]), s * 5.9, float(root_b[1])], r=3.0, h=0.3),
                dict(at=WINDOW_VERTEX_B, r=3.0, h=h_loc)],
        fix=[fe.fix(fe.cyl([-19.133, 0, 6.013], [0, 1, 0], 2.49, tol=0.15), "xyz"),
             fe.fix(fe.cyl([1.296, 0, -4.139], [0, 1, 0], 1.494, tol=0.15), "xz"),
             fe.fix(spacer_face, "y"), fe.fix(screw, "y")],
        loads=[fe.force(tooth_seat, [float(fx_B[0]), -s * Fy, float(fx_B[1])])],
        peak_in={"box": WINDOW_BOX},
    ), (R, t)


def run_slider(fine: bool = False) -> None:
    """fine: the two-density check one level finer at the peak (h 0.125 -> 0.0625 in the 0.375 mm peak ball of tools/fe;
    r 0.5 was +8.0 % at h 0.25 -> 0.125). The 3 mm corner ball stays h 0.25: at h 0.125 it reached 8.4 GB in ccx (stopped)."""
    res = _res()
    for tag in ("r0p75", "r0p5"):
        step = f"docs/fe/inputs/platefix/PlateSliderV3_M_CARW_{tag}.step"
        name = f"platefix_slider_R_{tag}_rear_stop_e40" + ("_fine" if fine else "")
        case, (R, t) = slider_case(step, name, *((0.25, 0.0625) if fine else ()))
        tag = tag + ("_fine" if fine else "")
        r = fe.checkpoint_solve(CKPT, name, case, where="local")
        f = r.fields(); X, vm = f["nodes"], f["vm"]
        X_C = (X[:, [0, 2]] - t) @ R; ay = np.abs(X[:, 1])
        win = np.linalg.norm(X - np.array(WINDOW_VERTEX_B), axis=1) <= 1.5
        lane_corner_m = (ay >= 8.0) & (X_C[:, 0] >= 8.5) & (X_C[:, 0] <= 14.5) & (X_C[:, 1] >= 16.5) & (X_C[:, 1] <= 23.0)
        notch_m = np.hypot(X_C[:, 0] - 0.215, X_C[:, 1] - 19.389) <= 2.2
        res["slider"][tag] = dict(
            fe_key=r["key"], step=step, n_nodes=r.get("n_nodes"), peak_vm_MPa=round(float(r["peak_vm"]), 2),
            peak_at_B=[round(float(v), 3) for v in r["peak_at"]], converged=r.get("converged"),
            change_pct=r.get("change_pct"), convergence=r.get("convergence"),
            peaks_by_pass=[round(float(p["vm"]), 2) for p in r.get("peaks_by_pass", [])],
            global_max_vm_MPa=round(float(vm.max()), 2), global_max_at_B=[round(float(v), 3) for v in X[int(vm.argmax())]],
            window_corner_1p5mm=FC._spot_max(X, vm, win), lane_window_corner=FC._spot_max(X, vm, lane_corner_m),
            notch_r15_seat=FC._spot_max(X, vm, notch_m), eq=FC._check_eq(r)[0])
        print(tag, json.dumps(res["slider"][tag])[:600], flush=True)
        _save(res)
        del f, X, vm
        gc.collect()


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "slider"
    if what in ("slider", "slider_fine"):
        run_slider(what == "slider_fine")
