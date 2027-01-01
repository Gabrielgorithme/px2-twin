"""KNOB-B-MESH: the whole joint (KNOB-B-CHECK's model, its coarse mesh, under 6 GB) at the loads the cut-outs need and no one had solved: the design shot with ringing counted, and the largest knob under the screw's squeeze alone.

    python -m docs.dryfire.knob_mesh.whole <case> ...      -> whole.json (Winder, cached)
RING_N: 1520 N times the worst ringing factor of any place (ringfactor.json, 1.354), rounded up."""
import json
import sys
from pathlib import Path

from docs.dryfire.knob_b import model as B

RING_N, OUT = 2070.0, Path(__file__).with_suffix(".json")
B.CASES.update({"M_ring": dict(B.C0, geo={}, Ts=RING_N), "M_big_clamp": dict(B.C0, geo=dict(floor=19.0), Ts=1.0), "M_big_ring": dict(B.C0, geo=dict(floor=19.0), Ts=RING_N)})


def main(names):
    from tools import fe
    for n in names:
        row = B.M.read(n, fe.solve(B.case(n), where="winder", timeout_s=5400, quiet=True))
        d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"label": "simulated on assumed loads, one density"}
        d[n] = row | dict(Ts_N=B.CASES[n]["Ts"])
        OUT.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        print("DONE", n, row["key"], row["n_nodes"], round(row["solve_s"]), row["load_fraction"], row["warnings"], row["screw_section"], {k: row["spots_MPa"][k][0] for k in ("arm round the knob", "knob", "screw")}, flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
