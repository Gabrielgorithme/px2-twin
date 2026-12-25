"""CAD-RESYNC-LAST: today's limb clamp at the design shot, axle 2020 N (SHOT-CORD), for the twin's stress colours. DRYFIRE-SETTLE's contact
model and mesh "s" (0.28 mm) unchanged, only the load is lower. The picture it replaces was solved on the clamp of 12-17.

    python docs/cad/CAD-RESYNC-LAST/clamp_shot.py       -> clamp_shot.json (one solve on Winder, cached)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from docs.dryfire.clamp_bore import bore as B  # noqa: E402
from docs.dryfire.clamp_bore import post as P  # noqa: E402
from tools import fe  # noqa: E402

AXLE_N = 2020.0


def case():
    B.MESH.update(s=0.28, u=0.31)
    c = B.case("s31", "s", F=AXLE_N, part=True)
    c["name"] += f"_F{AXLE_N:.0f}"
    return c


if __name__ == "__main__":
    c = case()
    print({k: c[k] for k in ("peak_in", "loads") if k in c}, flush=True)
    r = fe.solve(c, where="winder", timeout_s=7200, quiet=True)
    out = dict(key=r["key"], label="simulated, elastic-plastic, one density", n_nodes=r["n_nodes"], axle_N=AXLE_N, warnings=r["warnings"],
               equilibrium_error_pct=r["reaction_audit"]["equilibrium_error_pct"], **P.post(r))
    (HERE / "clamp_shot.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print("DONE", r["key"], r.get("max_peeq"), out["slot_face_over_bore"], out["cap_bore"]["worst_in_tension"], flush=True)
