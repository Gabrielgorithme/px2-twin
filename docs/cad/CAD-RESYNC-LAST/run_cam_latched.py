"""CAD-RESYNC-LAST: the new cam (LeftCam_cf1.step, the saved part's export) at the latched seat, on CAM-FLOW-CAD's model and mesh
settings, for the twin's latched stress colours. Its shot and dry-fire solves exist (docs/cad/CAM-FLOW-CAD/fe.json).
Loads: bow_old_new.json new.latched (limb E 35, simulated); cord directions of FE-CAM's latched case.

    python docs/cad/CAD-RESYNC-LAST/run_cam_latched.py      -> cam_latched.json (one solve on Winder, cached)
"""
import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from docs.cam_dryproof import run_fe  # noqa: E402
from docs.fe.cam import cam_loads  # noqa: E402

FLOW = REPO / "docs/cad/CAM-FLOW-CAD"


def load(tag, shape):
    v = json.loads((HERE / "bow_old_new.json").read_text(encoding="utf-8"))["new"]["latched"]
    lc = copy.deepcopy(cam_loads.get_load_cases()["latched_E35_p2_sized"])
    lc.update(Tp_N=v["Tp_N"], Ts_N=v["Ts_N"], axle_sim_N=v["Tp_N"] + v["Ts_N"])        # both cords pull nearly parallel here
    lc["axle_sim_N"] = v.get("axle_N", lc["axle_sim_N"])
    lc.update(cam_loads._case_moments(lc["Tp_N"], lc["Ts_N"], lc["u_p_part"], lc["u_s_part"], 0.164, 10.621))
    lc["label"] = "simulated (latched, limb E 35, CAD-RESYNC-LAST's build)"
    return lc


if __name__ == "__main__":
    scratch = REPO / "scratch/cf"
    scratch.mkdir(parents=True, exist_ok=True)
    (REPO / "scratch/dp").mkdir(parents=True, exist_ok=True)
    out = HERE / "cam_latched.json"
    rows = json.loads((FLOW / "fe.json").read_text(encoding="utf-8"))
    out.write_text(json.dumps({"cf1_cable_scr": rows["cf1_cable_scr"]}), encoding="utf-8", newline="\n")
    run_fe.step_of = run_fe.R.step_of = lambda t: f"docs/cad/CAM-FLOW-CAD/LeftCam_{t}.step"
    run_fe.CKPT, run_fe.OUT, run_fe.MAX_NODES = scratch / "ckpt_latched.json", out, 250_000
    run_fe.wait_for_memory, run_fe.load_case = lambda gb: None, load
    solve = run_fe.fe.checkpoint_solve
    run_fe.fe.checkpoint_solve = lambda *a, **k: solve(*a, **dict(k, where="winder"))
    run_fe.solve("mid", "latched", "cf1")
    d = json.loads(out.read_text(encoding="utf-8"))
    d.pop("cf1_cable_scr")
    out.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
