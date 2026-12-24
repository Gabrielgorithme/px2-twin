"""DRYFIRE-SIGN: the saved cam (LeftCam_2026-12-23_dp4, "d13") elastic-plastic at its corrected own dry-fire loads.

CAM-DRYPROOF's fine mesh and boundary conditions (docs/cam_dryproof/run_fe.py), only the loads change:
  signed    Tp 1762 / Ts 3541 N   lumped model, zeta 0.05
  signedhi  Tp 1803 / Ts 3605 N   lumped model, zeta 0.025 (top of the band)
  freetip   Tp  340 / Ts 4865 N   free limb tip and cam, the instant the cable peaks (Tp from the trace of free_check.py)
Quasi-static, directions of the cords as in CAM-DRYPROOF. One density. Simulated on assumed loads.
  python -m docs.dryfire.sign.cam_ep signedhi freetip signed   -> cam_ep.json
"""
import json
import sys
from pathlib import Path

from docs.cam_dryproof import run_fe as F

HERE = Path(__file__).resolve().parent
LOADS = {"signed": (1762.0, 3541.0, 4592.0), "signedhi": (1803.0, 3605.0, 4683.0), "freetip": (340.0, 4865.0, 4615.0)}


def load_case(tag, shape):
    tp, ts, pin = LOADS[tag]
    F.R.LOADS["x"] = ("dry_fire_EA300_b", dict(Tp_N=tp, Ts_N=ts, axle_sim_N=pin))
    return F.R.load_case("x")


if __name__ == "__main__":
    src = json.loads((F.HERE / "fe.json").read_text(encoding="utf-8"))
    F.OUT, F.CKPT, F.load_case = HERE / "cam_ep.json", F.REPO / "scratch/sign/cam_ep_ckpt.json", load_case
    old = json.loads(F.OUT.read_text(encoding="utf-8")) if F.OUT.exists() else {}
    # the refinement places come from CAM-DRYPROOF's screening and mid solves, so they are carried along while solving
    places = {k: v for k, v in src.items() if k.startswith(("cad_", "d9_", "d13_")) and "_shot_" not in k and not k.endswith("_ep")}
    F.OUT.write_text(json.dumps({**places, **old}, indent=1) + "\n", encoding="utf-8", newline="\n")
    try:
        for t in sys.argv[1:]:
            F.solve("ep", t, "cad")
    finally:
        res = json.loads(F.OUT.read_text(encoding="utf-8"))
        F.OUT.write_text(json.dumps({k: v for k, v in res.items() if k.endswith("_ep")}, indent=1) + "\n", encoding="utf-8", newline="\n")
