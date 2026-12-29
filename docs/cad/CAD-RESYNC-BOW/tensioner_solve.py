"""CAD-RESYNC-BOW: the chamfered Tensioner as saved in his CAD on 12-29 under the dry fire's, the shot's and the latched cable pull, for the twin's stress pictures:
docs/cad/CAD-RESYNC-MOUNT/mount_solve.py's arm alone, same loads, holds and mesh sizes, on today's STEP. The judged number stays TENSIONER-CHAMFER's contact solve (359 MPa at the rear corner).

    python docs/cad/CAD-RESYNC-BOW/tensioner_solve.py [local]      -> tensioner_solve.json
"""
import hashlib
import importlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
M = importlib.import_module("docs.cad.CAD-RESYNC-MOUNT.mount_solve")
STEP = HERE / "steps/Tensioner.step"
FINE = [*M.FINE[:3], dict(at=[-219.3, 12.7, 22.0], r=2.0, h=0.3), dict(at=[-189.7, 23.1, 14.0], r=6.0, h=0.6)]     # the last two: the highest spot, the rear corner (the pocket is gone); the arm's outer edge, where a coarse curved element read 11 % off its own nodes
SPOTS = {"rear corner": ((-219.3, 12.7, 22.0), 3.0), "where the pocket was": ((-202.4, 4.7, 17.9), 3.0), "root, rear": ((-215.4, 21.3, 19.3), 2.0)}


def arm_build(gmsh, sha=""):
    with M.U.part(STEP):
        M.DR.wing(gmsh)


def main():
    M.U.HOLE, M.FINE, M.SPOTS = STEP, FINE, SPOTS
    solve = M.fe.solve
    where = {"where": "local"} if "local" in sys.argv else {}

    def named(c, **k):
        g = {**c["geometry"], "py": "docs.cad.CAD-RESYNC-BOW.tensioner_solve:arm_build", "cache_tag": "b1"}
        return solve({**c, "name": c["name"].replace("CRM_", "CRB_"), "geometry": g}, **{**k, **where})
    M.fe.solve = named
    out = {"label": "simulated; arm alone, linear, one density", "step": STEP.relative_to(REPO).as_posix(), "step_sha256": hashlib.sha256(STEP.read_bytes()).hexdigest()}
    for n in M.PULL:
        r = M.arm(n)
        out[n] = {"key": r["key"], "Ts_N": M.TS[n], "pull": M.PULL[n], "reactions": r["reactions"], "max_vm_MPa": M.read(r["key"])}
        print(n, json.dumps(out[n]), flush=True)
    (HERE / "tensioner_solve.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
