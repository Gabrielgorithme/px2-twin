"""DRYFIRE-SIGN: the limb clamp of his CAD, elastic-plastic with contact, at the corrected dry-fire axle loads.

CLAMP-BORE's model unchanged (docs/dryfire/clamp_bore/bore.py, case s31:t:part, 32 000 nodes), only the axle load moves:
4534.5 N (its own solve, bore.json) -> 4676 N (corrected) and 4901 N (cord at the stiff end of its spread). Simulated, one density.
  python -m docs.dryfire.sign.clamp_ep 4676 4901   -> clamp_ep.json
"""
import json
import sys
from pathlib import Path

from docs.dryfire.clamp_bore import bore as B
from docs.dryfire.clamp_bore import post as P
from tools import fe
from tools.fe.memgate import wait_for_memory

OUT = Path(__file__).with_name("clamp_ep.json")

if __name__ == "__main__":
    for a in sys.argv[1:]:
        c = B.case("s31", "t", F=float(a), part=True)
        c["name"] += f"_F{a}"
        if not fe.is_cached(c, where=B.WHERE):
            wait_for_memory(B.PEAK_GB)
        r = fe.solve(c, where=B.WHERE, timeout_s=5400, quiet=True)
        d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
        d[a] = dict(key=r["key"], label="simulated, elastic-plastic, one density", n_nodes=r["n_nodes"], axle_N=float(a), yield_MPa=460,
                    equilibrium_error_pct=r["reaction_audit"]["equilibrium_error_pct"], **P.post(r))
        OUT.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        print("DONE", a, json.dumps(d[a]["slot_face_over_bore"]), d[a]["clamp_bore"]["volume_over_1pct_mm3"], d[a]["clamp_bore"]["worst_in_tension"], flush=True)
