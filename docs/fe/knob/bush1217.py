"""LIMB-TWIN (12-18, coordinator: fields on parts other tasks reshaped are re-solved): FE-KNOB's registered EccentricBush
case (bush_pull45: 100 N per bush on the bore, cosine bearing along z, outer surface held) re-solved on the 12-17 bush
(TRIG-STOCK: outer D 6.5 -> 6.0, volume 137.3 -> 101.4 mm3 on the twin; bore D 4.0 still 0.200 mm off-centre, turned:
centre (-223.096, 6.514) -> (-223.081, 6.422), fitted on the px2_2026-12-17 twin mesh, scratch measure in the handoff).
Same load, support, material, mesh rule (h 0.25, converge) as fe_knob.bush_case; the selectors take the new radii.

    python docs/fe/knob/bush1217.py   -> docs/fe/knob/bush1217.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(HERE))

import fe_knob as K  # noqa: E402
from tools import fe  # noqa: E402

MESH_SET = "px2_2026-12-17"
BUSH_C = (-222.897, 9.0, 6.5)      # outer centre (x, y, z), axis y; R 3.000 (fit 3.0)
BORE = (-223.081, 6.422)           # bore centre (x, z), R 2.000
CKPT = HERE / "ckpt_1217.json"
OUT = HERE / "bush1217.json"


def bush_case_1217(F: float = 100.0) -> dict:
    c = K.bush_case(F=F, name="bush_pull45")
    cx, cy, cz = BUSH_C
    axis = [0.0, 1.0, 0.0]
    c["name"] = "bush_pull45_1217"
    c["geometry"] = {"part": "EccentricBush#1", "mesh_set": MESH_SET}
    c["fix"] = [fe.fix({"cyl": [[cx, cy, cz], axis, 3.0], "tol": 0.05}, "xyz")]
    c["loads"] = [fe.bearing({"cyl": [[BORE[0], cy, BORE[1]], axis, 2.0], "tol": 0.05, "centroid": True}, [0.0, 0.0, F])]
    return c


def main(where: str = "winder") -> dict:
    r = fe.checkpoint_solve(CKPT, "bush_pull45_1217", bush_case_1217(), where=where, quiet=True, timeout_s=7000.0)
    out = dict(key=r["key"], peak_vm_MPa=round(float(r["peak_vm"]), 3), peak_at_B=[round(float(v), 3) for v in r["peak_at"]],
               u_503=round(float(r["u"]), 5), converged=r.get("converged"), change_pct=r.get("change_pct"),
               convergence=r.get("convergence"), peaks_by_pass=r.get("peaks_by_pass"), n_nodes=r.get("n_nodes"),
               equilibrium_ok=r.get("equilibrium_ok"), warnings=r.get("warnings"),
               old_12_09={"key": "3ff12e6ebd6de54e", "peak_vm_MPa": 16.89, "peak_at_B": [-221.626, 11.7, 5.1],
                          "change_pct": 26.38, "converged": False})
    OUT.write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, default=str)[:1500], flush=True)
    return out


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "winder")
