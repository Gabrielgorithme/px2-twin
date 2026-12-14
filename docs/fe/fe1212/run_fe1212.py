"""FE-1212: the 8 stress fields of the parts whose shape changed in the 12-12 CAD, re-solved on the 12-12 shapes.

Same method, material, holds, convergence rule (tools/fe two-density, 5 %) as the study each one replaces:
  * 5 limb retainers: FE-RISER retainer_case / mirror_case (docs/fe/riser/run_fe_riser.py), 6061-T6, latched_E40.
    Geometry: docs/fe/inputs/fe1212/<part>.step (12-12_b assembly STEP, docs/fe/fe1212/geom.py).
    Load: the crown load on main (docs/fe/riser/loads.py, 637.3 N per limb, E40, STR-08) applied on the R300 face
    over LIMB-CROWN2's E40 full-draw contact band s 20.2..24.5 mm (data/fe_fields/limb_root/root_full_E40.json),
    instead of a 2.4 mm strip at s 19.97 on the old R100 crown. Direction -n0 as before.
  * PlateMidarmV2 / _M: FE-COCK solve_midarm's case (docs/fe/cocking/fe_cock.py), 7075-T6, rear stop E40,
    geometry docs/fe/inputs/fe1212/PlateMidarmV2(_M)_1.step, load C from p2_pick carriage_statics on main.
  * TriggerReleaseBlock: FE-TRIG's case builds the block from the CAD-D3 sketch; the 12-12 twin block lies within
    0.003 mm of that FE surface (docs/cad/CAD-SYNC2/fe_remap_1212.json), so the re-solve is the cached key 42b850cd.
Runs where the Winder runner says (local while Winder is away). Checkpoint scratch/fe1212_ckpt.json.

  python docs/fe/fe1212/run_fe1212.py ret|midarm|all
"""

from __future__ import annotations

import gc
import json
import math
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import numpy as np  # noqa: E402

from tools import fe  # noqa: E402
from docs.fe.riser import run_fe_riser as R  # noqa: E402
from docs.fe.riser.loads import B, N0, load_cases  # noqa: E402

INPUTS = REPO / "docs" / "fe" / "inputs" / "fe1212"
CKPT = REPO / "scratch" / "fe1212_ckpt.json"
OUT = Path(__file__).resolve().parent / "results.json"
WHERE = os.environ.get("PX2_FE_WHERE", "local")
Z = [0.0, 0.0, 1.0]

ROOT_E40 = json.loads((REPO / "data" / "fe_fields" / "limb_root" / "root_full_E40.json").read_text(encoding="utf-8"))
S0, S1 = ROOT_E40["contact_strain"]["contact_s"]          # 20.2, 24.5 (LIMB-CROWN2, f_R300e, E40 full draw)
SC = 0.5 * (S0 + S1)
HALF = 0.5 * (S1 - S0)


# R300 crown face of the 12-12 retainer: n of the face against s, read from the 12-12 STEP (TopCylLimbRetainer_1,
# gmsh surface mesh 0.25 mm, z 40-50, max n in s +-0.3 mm bins); apex on the post axis, falling forward
FACE_S = [14.0, 15.0, 16.0, 17.0, 18.0, 19.0, 20.0, 21.0, 22.0, 23.0, 24.0, 25.0, 26.0, 27.0]
FACE_N = [-2.186, -2.148, -2.162, -2.194, -2.238, -2.276, -2.326, -2.381, -2.427, -2.489, -2.554, -2.609, -2.675, -2.777]


def n_face(s: float) -> float:
    return float(np.interp(s, FACE_S, FACE_N))


def ret_case_1212(part: str, lc: dict) -> dict:
    """FE-RISER's retainer case on the 12-12 shape: same holds, material, mesh rule; load on the R300 contact band."""
    left = R.RIGHT_OF.get(part, part)
    c = R.retainer_case(left, lc)
    g = R.RET[left]
    p0, p1 = g["post"]
    crown = B(SC, n_face(SC))
    F = [-N0[0] * lc["crown_N"], -N0[1] * lc["crown_N"], 0.0]
    patch = {"cyl": [crown, Z, 0.0], "tol": HALF, "normal": list(N0), "centroid": True,
             "box": [[-400, -200, p0 + HALF], [-200, 200, p1 - HALF]]}  # tol inflates the box back to p0..p1
    c["loads"] = [fe.force(patch, F)]
    z0, z1 = g["root"]
    zm = 0.5 * (z0 + z1)
    ss = (S0, SC, S1)
    c["refine"] = [{"at": B(s, n_face(s) + 0.75, zm), "r": 3.0, "h": 0.3} for s in ss]
    corners = [B(s, n, 0.0) for s in (S0 - 3.0, S1 + 3.0) for n in (n_face(S1) - 2.0, n_face(SC) + 2.5)]
    xs, ys = [p[0] for p in corners], [p[1] for p in corners]
    c["peak_in"] = {"box": [[min(xs), min(ys), z0], [max(xs), max(ys), z1]]}
    zc = p0 if g["seat_n"] < 0 else p1
    nc = [dict(where=f"end of the crown band load next to the post-root blend at s {s:.2f} (load model, not geometry)",
               at_B=B(s, n_face(s), zc), radius_mm=1.5,
               note="the uniform band load stops here (limb edge assumed to clear the root blend, as FE-RISER): "
                    "depends on how the limb edge actually bears, never quoted as a stress")
          for s in (S0 + 0.4, SC, S1 - 0.4)]
    c["not_converged"] = nc + R.ret_not_converged(left)  # the three M3 relief-cut corners, as FE-RISER
    nm = left.split("#")[0].replace("CylLimbRetainer", "Ret") + left.split("#")[1]
    c["name"] = f"fe1212_{nm}_{lc['name']}"
    c["geometry"] = str(INPUTS / (left.replace("#", "_") + ".step"))
    if part != left:
        m = R.mirror_case(c, part)
        m["geometry"] = str(INPUTS / (part.replace("#", "_") + ".step"))
        m["name"] = m["name"]
        return m
    return c


RET_PARTS = ("TopCylLimbRetainer#1", "BottomCylLimbRetainer#1", "TopCylLimbRetainer#2", "TopCylLimbRetainer#3",
             "BottomCylLimbRetainer#2")


def post(r) -> dict:
    ra = r.get("reaction_audit") or {}
    up = r.get("unmasked_peak") or {}
    return dict(peak_vm=r["peak_vm"], peak_at=r["peak_at"], u=r["u"], converged=r["converged"],
                change_pct=r.get("change_pct"), eq_err_pct=ra.get("equilibrium_error_pct"),
                eq_ok=ra.get("equilibrium_ok"), unmasked=dict(vm=up.get("vm"), at=up.get("at")),
                n_nodes=r.get("n_nodes"), peaks_by_pass=[round(p["vm"], 2) for p in r.get("peaks_by_pass") or []])


def _save(key: str, val: dict) -> None:
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {"task": "FE-1212", "solves": {}}
    res["solves"][key] = val
    OUT.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


def run_ret(parts=RET_PARTS) -> None:
    lc = load_cases()["latched_E40"]
    for part in parts:
        c = ret_case_1212(part, lc)
        print(f"--- {c['name']}", flush=True)
        r = fe.checkpoint_solve(CKPT, c["name"], c, where=WHERE, post_fn=post, timeout_s=5400)
        if r.get("status") != "ok":  # another process of this task is solving it: leave it to that one
            print(f"    {c['name']}: {r.get('status')} elsewhere, skipped here", flush=True)
            continue
        _save(c["name"], dict(part=part, fe_key=r["key"], where=WHERE, crown_N=lc["crown_N"], contact_s=[S0, S1],
                              load_source=lc["source"] + "; band from data/fe_fields/limb_root/root_full_E40.json",
                              **post(r), warnings=r.get("warnings") or []))
        del r
        gc.collect()


def midarm_loads() -> dict:
    from docs.fe.cocking.fe_cock import get_governing_loads
    return get_governing_loads()["rear_stop_E40"]


def midarm_case(name: str, step: Path, y_sign: float, C_N: float) -> dict:
    """FE-COCK solve_midarm._run (reversed_bc False, converge True), verbatim but for the geometry and C."""
    C_half = 0.5 * float(C_N)
    J = np.array([-144.1332, -4.5493], float)
    R_pt = np.array([-19.1777, 6.0], float)
    u = (R_pt - J) / np.linalg.norm(R_pt - J)
    rear_bore = fe.cyl([-19.178, 0, 6.0], [0, 1, 0], 2.55, tol=0.08)
    crank_bore = fe.cyl([-144.133, 0, -4.549], [0, 1, 0], 1.55, tol=0.08)
    y0_face = fe.plane("y", 0.0, tol=0.02)
    shank_pt = J + 110.85 * u
    return dict(
        name=name, geometry={"step": str(step.relative_to(REPO)).replace("\\", "/")}, material="7075-T6",
        allowable=503.0, h=2.5, h_peak=0.25, converge=True, second_order_linear=True,
        refine=[dict(at=[-19.178, y_sign * 1.25, 6.0], r=6.5, h=0.35),
                dict(at=[-144.133, y_sign * 3.2, -4.549], r=5.5, h=0.35),
                dict(at=[float(shank_pt[0]), y_sign * 3.2, float(shank_pt[1])], r=10.0, h=0.55)],
        fix=[fe.fix(crank_bore, "xz"), fe.fix(y0_face, "y")],
        loads=[fe.bearing(rear_bore, [C_half * float(u[0]), 0.0, C_half * float(u[1])])],
    )


def run_midarm() -> None:
    rs = midarm_loads()
    print("rear_stop_E40 C_N", rs["C_N"], flush=True)
    for name, f, ys, part in (("fe1212_midarm_v2_rear_stop_e40", "PlateMidarmV2_1.step", 1.0, "PlateMidarmV2#1"),
                              ("fe1212_midarm_v2_m_rear_stop_e40", "PlateMidarmV2_M_1.step", -1.0, "PlateMidarmV2_M#1")):
        c = midarm_case(name, INPUTS / f, ys, rs["C_N"])
        print(f"--- {name}", flush=True)
        r = fe.checkpoint_solve(CKPT, name, c, where=WHERE, post_fn=post, timeout_s=5400)
        X = None
        _save(name, dict(part=part, fe_key=r["key"], where=WHERE, C_N=rs["C_N"], **post(r),
                         warnings=r.get("warnings") or []))
        del r, X
        gc.collect()


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("ret", "all"):
        run_ret()
    if which == "ret_parts":
        run_ret(tuple(sys.argv[2:]))
    if which in ("midarm", "all"):
        run_midarm()
    print("=== done", flush=True)
