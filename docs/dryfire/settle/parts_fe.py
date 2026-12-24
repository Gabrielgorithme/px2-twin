"""DRYFIRE-SETTLE: the new cam (CAM-TRACKS t5) and the limb clamp at the settled dry-fire loads, on Winder.

Their models unchanged (docs/cam_tracks/run.py, docs/dryfire/clamp_bore/bore.py); only the loads move:
  cam   cable  Tp 150 / Ts 5050 N   the instant the cable peaks: the string is nearly slack then
        string Tp 2500 / Ts 2000 N  the instant the string peaks
        neck   Tp 2630 / Ts 2170 N  the string's peak at its own post, elastic-plastic
  clamp axle 4750 N, elastic-plastic, two meshes (t 0.40 mm, s 0.28 mm)
Simulated on assumed loads.
    python -m docs.dryfire.settle.parts_fe cam:mid:cable cam:fine:cable cam:ep:cable cam:mid:string cam:fine:string cam:ep:neck clamp:t clamp:s tensioner     -> parts_fe.json"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OUT = HERE / "parts_fe.json"
LOADS = {"cable": (150.0, 5050.0, 4750.0), "string": (2500.0, 2000.0, 4000.0), "neck": (2630.0, 2170.0, 3600.0)}
AXLE_N = 4750.0


def save(k: str, v: dict) -> None:
    d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    d[k] = v
    OUT.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


def cam(level: str, tag: str) -> None:
    from docs.cam_dryproof import run_fe as F
    from docs.cam_tracks.run import step_of

    tmp = REPO / "scratch" / "settle" / f"cam_{level}_{tag}.json"
    src = json.loads((REPO / "docs/cam_tracks/fe.json").read_text(encoding="utf-8"))
    tmp.write_text(json.dumps({k: v for k, v in src.items() if k.startswith("t5_") and "_shot_" not in k}), encoding="utf-8", newline="\n")
    F.step_of = F.R.step_of = step_of
    F.OUT, F.CKPT, F.MAX_NODES, F.wait_for_memory = tmp, REPO / "scratch/settle/cam_ckpt.json", 250_000, lambda gb: None
    solve = F.fe.checkpoint_solve
    F.fe.checkpoint_solve = lambda *a, **k: solve(*a, **dict(k, where="winder"))
    tp, ts, pin = LOADS[tag]
    F.R.LOADS["x"] = ("dry_fire_EA300_b", dict(Tp_N=tp, Ts_N=ts, axle_sim_N=pin))
    F.load_case = lambda t, s: F.R.load_case("x")
    F.solve(level, tag, "t5")
    save(f"cam_t5_{tag}_{level}", json.loads(tmp.read_text(encoding="utf-8"))[f"t5_{tag}_{level}"])


def clamp(mesh: str) -> None:
    from docs.dryfire.clamp_bore import bore as B, post as P
    from tools import fe

    B.MESH.update(s=0.28, u=0.31)  # its own next mesh "a" (0.22) fails in the mesher on this shape
    c = B.case("s31", mesh, F=AXLE_N, part=True)
    c["name"] += f"_F{AXLE_N:.0f}"
    r = fe.solve(c, where="winder", timeout_s=7200, quiet=True)
    save(f"clamp_{mesh}", dict(key=r["key"], label="simulated, elastic-plastic", n_nodes=r["n_nodes"], axle_N=AXLE_N,
                               equilibrium_error_pct=r["reaction_audit"]["equilibrium_error_pct"], **P.post(r)))


def tensioner() -> None:
    """His Tensioner (nose R10, 12-22) with the knob in contact, elastic-plastic, cable up to 5050 N."""
    from docs.tens_resolve.slot_contact import cases as sc
    from docs.tens_resolve.slot_nose import cases as N
    from tools import fe

    c = N.case("new", "low_3481", Ts=5050.0, inc=0.25)
    c["name"] = "TNOSE_new_5050"
    r = fe.solve(c, where="winder", timeout_s=7200, quiet=True)
    save("tensioner", dict(key=r["key"], label="simulated, elastic-plastic, one density", warnings=r["warnings"],
                           increments=[dict(Ts_N=round(t * 5050.0, 1), **sc.post(g, c), **N.extra(g)) for t, g in sc.increments(r)]))


if __name__ == "__main__":
    for a in sys.argv[1:]:
        q = a.split(":")
        dict(cam=cam, clamp=clamp, tensioner=tensioner)[q[0]](*q[1:])
        print("DONE", a, flush=True)
