"""POST-SWING: the riser half under each of the limbs' four pushes alone, so that any instant of a dry fire can be added up from them.

    python -m docs.dryfire.swing.posts.riser [a] [b]      a coarse, b fine; writes riser.json (keys) -- solves on Winder

Same part, supports and way of loading as docs/cad/CAD-RESYNC-BOW/limb_root_solve.py `riser_case` (his RiserLeft of 12-29, linear, held where body and clamp grip it), but one
push at a time, 1000 N per limb, on one mesh: `along`, `post`, `rear`, `cushion`. Mesh set by hand at the four spots that matter instead of by the solver's own search,
so the four cases share their nodes. Simulated."""
from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path

from tools import fe

HERE = Path(__file__).resolve().parent
OUT = HERE / "riser.json"
L = importlib.import_module("docs.cad.CAD-RESYNC-BOW.limb_root_solve")
UNIT = 1000.0
SPOTS = {"window end": (-285.57, 24.26, 26.01), "10 mm hole": (-330.19, 65.05, 18.41), "10 mm hole, other end": (-330.19, 65.05, 28.39)}
SIZE = {"a": 0.30, "b": 0.18}


def case(push: str, mesh: str) -> dict:
    # riser_case reads its loads through J: hand it one push at a time
    real, q = L.J, dict(post=0.0, cushion=0.0, rear=0.0, limb_end=0.0) | {{"along": "limb_end"}.get(push, push): UNIT}
    L.J = lambda p: {"loads": {"dry": q}} if Path(p).name == "limb_root.json" else real(p)
    try:
        c = L.riser_case("dry")
    finally:
        L.J = real
    keep = [f for f in c["loads"] if max(abs(x) for x in f.get("bearing") or f["force"]) > 1e-9]
    h = SIZE[mesh]
    c |= dict(name=f"post_swing_riser_{push}_{mesh}", loads=keep, h=2.0 if mesh == "a" else 1.7,
              refine=[r | {"h": r["h"] * h / 0.30} for r in c["refine"]] + [{"at": list(x), "r": 2.0, "h": h} for x in SPOTS.values()])
    c.pop("fields")
    c["converge"] = False      # one solve per mesh, on the mesh asked for; a against b is the convergence
    return c


if __name__ == "__main__":
    db = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {"label": "simulated; 1000 N per limb, one push at a time"}
    for m in sys.argv[1:] or ["a", "b"]:
        for p in ("along", "post", "rear", "cushion"):
            r = fe.solve(case(p, m), timeout_s=3600)
            db[f"{p}_{m}"] = dict(key=r.key, nodes=r["n_nodes"], peak_vm_MPa=round(r.peak_vm, 2), peak_at=[round(x, 2) for x in r.peak_at], equilibrium=(r.get("reaction_audit") or {}).get("equilibrium_ok"), where=r["where"], warnings=[w[:200] for w in r.get("warnings") or []])
            OUT.write_text(json.dumps(db, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
            print(p, m, db[f"{p}_{m}"], flush=True)
