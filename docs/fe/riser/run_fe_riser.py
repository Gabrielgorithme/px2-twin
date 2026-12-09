"""FE-RISER runner: CalculiX (tools/fe, Winder) on the parts that hold the limb roots.

Stage 'ret': the CylLimbRetainer posts (Top#1 upper-left, Bottom#1 lower-left, Top#2: a second Top retainer the
12-05 CAD also places in the lower-left slot, see the handoff), meshed from the closed twin GLB solids, 6061-T6.
Each retainer is held where it sits in the riser (flange seat face, flange rim, boss: bonded to a rigid riser,
assumed) and loaded by the limb's crown reaction (docs/fe/riser/loads.py) on the crown face along the contact line
at the sim's contact abscissa, over the limb's z band (straight part of the post: the limb edge clears the R~1.5
post-root fillet, assumed). Right-side parts are the y-mirror (checked in register_fields.py).

Results: docs/fe/riser/results.json (checkpoint scratch/fe_riser_ckpt.json). Run:
  python docs/fe/riser/run_fe_riser.py --stage ret
"""

from __future__ import annotations

import argparse
import gc
import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from tools import fe  # noqa: E402
from docs.fe.riser.loads import B, N0, Z_LOWER, Z_UPPER, load_cases  # noqa: E402

OUT = Path(__file__).resolve().parent / "results.json"
CKPT = REPO / "scratch" / "fe_riser_ckpt.json"
AX = B(15.3429, -7.0)  # post axis (the M5x50 axis in the CAD: (-269.80, 69.95))
Z = [0.0, 0.0, 1.0]
ALLOW_6061 = 276.0

# retainer layouts (z of the faces read from the twin GLB: seat face, flange top, boss end, straight post band)
RET = {
    "TopCylLimbRetainer#1": dict(seat=25.9, seat_n=-1.0, flange=(25.9, 29.9), boss=(24.65, 25.9), boss_end=24.65,
                                 post=(32.6, Z_UPPER[1]), root=(29.85, 33.0), corner_z=29.9, limb=Z_UPPER),
    "BottomCylLimbRetainer#1": dict(seat=20.9, seat_n=1.0, flange=(16.9, 20.9), boss=(20.9, 22.15), boss_end=22.15,
                                    post=(Z_LOWER[0], 14.2), root=(13.8, 16.95), corner_z=16.9, limb=Z_LOWER),
    "TopCylLimbRetainer#2": dict(seat=20.9, seat_n=1.0, flange=(16.9, 20.9), boss=(20.9, 22.15), boss_end=22.15,
                                 post=(Z_LOWER[0], 14.2), root=(13.8, 16.95), corner_z=16.9, limb=Z_LOWER),
}


def _ret_fix(g: dict) -> list:
    z0, z1 = g["flange"]
    b0, b1 = g["boss"]
    return [
        fe.fix({"plane": ["z", g["seat"]], "normal": [0, 0, g["seat_n"]], "tol": 0.03}),
        fe.fix({"cyl": [AX, Z, 12.35], "tol": 0.08, "box": [[-400, -200, z0 - 0.01], [-200, 200, z1 + 0.01]]}),
        fe.fix({"cyl": [AX, Z, 4.85], "tol": 0.08, "box": [[-400, -200, b0 - 0.01], [-200, 200, b1 + 0.01]]}),
        fe.fix({"plane": ["z", g["boss_end"]], "tol": 0.03}),
    ]


# screw-head relief cuts through the post-root blend (three M3x16 flange screws at -165, -75, +15 deg about the post
# axis in B; GLB radial profile r 5.0 down to the flange face, i.e. no fillet): sharp inside corners, never quoted
RELIEF_DEG = (-165.0, -75.0, 15.0)


def ret_not_converged(part: str) -> list[dict]:
    g = RET[part]
    out = []
    for a in RELIEF_DEG:
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        out.append(dict(where=f"post root at the M3 screw-head relief cut ({a:+.0f} deg about the post axis)",
                        at_B=[AX[0] + 5.0 * ca, AX[1] + 5.0 * sa, g["corner_z"]], radius_mm=2.0,
                        note="sharp inside corner where the relief cut meets the flange face (no fillet in the CAD); "
                             "grows with refinement; on the -75 deg cut (-n side) always in compression"))
    return out


def retainer_case(part: str, lc: dict, h: float = 1.0) -> dict:
    g = RET[part]
    crown = B(lc["crown_s"], -2.15)
    F = [-N0[0] * lc["crown_N"], -N0[1] * lc["crown_N"], 0.0]
    p0, p1 = g["post"]
    patch = {"cyl": [crown, Z, 0.0], "tol": 1.2, "normal": list(N0), "centroid": True,
             "box": [[-400, -200, p0 + 1.2], [-200, 200, p1 - 1.2]]}  # tol 1.2 inflates the box back to p0..p1
    z0, z1 = g["root"]
    tc = B(15.3429, -7.0 + 5.6)  # post-root blend on the tension (+n) side
    nm = part.split("#")[0].replace("CylLimbRetainer", "Ret") + part.split("#")[1]
    return dict(
        name=f"riser_{nm}_{lc['name']}",
        geometry={"part": part},
        material="6061-T6",
        fix=_ret_fix(g),
        loads=[fe.force(patch, F)],
        h=h,
        refine=[{"at": [tc[0], tc[1], 0.5 * (z0 + z1)], "r": 3.0, "h": 0.3}],
        peak_in={"box": [[tc[0] - 3.2, tc[1] - 3.2, z0], [tc[0] + 3.2, tc[1] + 3.2, z1]]},
        not_converged=ret_not_converged(part),
        allowable=ALLOW_6061,
    )


def post_spots(r) -> dict:
    ra = r.get("reaction_audit") or {}
    up = r.get("unmasked_peak") or {}
    return dict(peak_vm=r["peak_vm"], peak_at=r["peak_at"], u=r["u"], converged=r["converged"],
                change_pct=r.get("change_pct"), eq_err_pct=ra.get("equilibrium_error_pct"),
                eq_ok=ra.get("equilibrium_ok"), unmasked=dict(vm=up.get("vm"), at=up.get("at")))


RET_RUNS = (("TopCylLimbRetainer#1", "latched_E40"), ("BottomCylLimbRetainer#1", "latched_E40"),
            ("TopCylLimbRetainer#2", "latched_E40"), ("TopCylLimbRetainer#1", "brace_E40"),
            ("BottomCylLimbRetainer#1", "brace_E40"))


def run_ret() -> dict:
    lcs = load_cases()
    out = {}
    for part, st in RET_RUNS:
        if True:
            c = retainer_case(part, lcs[st])
            slot = c["name"]
            print(f"--- {slot}", flush=True)
            r = fe.checkpoint_solve(CKPT, slot, c, post_fn=post_spots)
            out[slot] = dict(part=part, state=st, fe_key=r["key"], load=lcs[st], **post_spots(r),
                             reaction_audit=r.get("reaction_audit"), warnings=r.get("warnings") or [])
            del r
            gc.collect()
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="ret")
    a = ap.parse_args()
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {"format": "px2.fe_riser", "cases": {}}
    if a.stage == "ret":
        res["cases"].update(run_ret())
    OUT.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
