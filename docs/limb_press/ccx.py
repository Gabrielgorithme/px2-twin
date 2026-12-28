"""LIMB-PRESS: CalculiX runs of the limb's end in the clamp (docs/limbclamp_one/pocket.py's model and loads), kept as keys in ccx.json.

    python -m docs.limb_press.ccx new:shot old:shot ..."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from docs.limb_press import press as S
from docs.limbclamp_one import pocket as P
from tools import fe

OUT = Path(__file__).resolve().parent / "ccx.json"


def build(gmsh, shape="crown"):
    """pocket.py's build with the crowned clamp in place of its new one."""
    from docs.limb_press.shape import crowned
    keep, P.clamp = P.clamp, lambda occ, lead=None: crowned(occ)
    try:
        P.build(gmsh, "new")
    finally:
        P.clamp = keep


def case(shape, state, mesh=1.0):
    if shape != "crown":
        return P.case(shape, state, mesh)
    c = P.case("new", state, mesh)
    c["name"] = c["name"].replace("new", "crown")
    c["geometry"] = dict(py="docs.limb_press.ccx:build", args=dict(shape="crown"), cache_tag="crown_11_010_14")
    return c


def main():
    for a in sys.argv[1:]:
        q = a.split(":")
        c = case(q[0], q[1], float(q[2]) if len(q) > 2 else 1.0)
        where = next((w for w in ("local", "winder") if fe.is_cached(c, where=w)), "winder")
        r = fe.solve(c, where=where, timeout_s=7000, quiet=True)
        d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"label": "simulated"}
        d[a] = dict(key=r["key"], n_nodes=r["n_nodes"], solve_s=r["solve_s"], warnings=r["warnings"], spots=P.post(r), means=S.from_ccx(r["key"]))
        OUT.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        print("DONE", a, r["key"], r["solve_s"], flush=True)


if __name__ == "__main__":
    main()
