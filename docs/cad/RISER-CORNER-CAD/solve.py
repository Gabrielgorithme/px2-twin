"""RISER-CORNER-CAD step 3: the rehearsed RiserLeft, solved with POST-SWING's four unit pushes on its two mesh sizes (0.30 and 0.18 mm at the corner). Supports, loads and
geometry are POST-SWING's own functions; only the STEP and the place of the fine mesh differ (the R6 arc instead of the R3 one). Needs docs/dryfire/swing/posts (POST-SWING). Simulated.
As run on 2026-12-30, except the paths, now relative: a new run gets new cache keys. Keys of that run: fe.json."""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from docs.dryfire.swing.posts import riser as R
from tools import fe
HERE = Path(__file__).resolve().parent
STEP = (HERE / "RiserLeft_drawn.step").as_posix()
OUT = HERE.parents[2] / "scratch/riser_corner_keys.json"
ARC = [(-287.9, 25.42), (-289.9, 23.5), (-287.15, 28.0)]      # middle of the R6 arc and near its two ends, frame B


def case(push, mesh):
    c = R.case(push, mesh)
    h = R.SIZE[mesh]
    old = list(R.SPOTS["window end"])
    ref = [r for r in c["refine"] if r["at"] != old]
    if mesh == "a":
        ref += [{"at": [*ARC[0], z], "r": 2.3, "h": h} for z in (18.5, 20.5, 23.0, 25.5, 26.6)] + [{"at": [*p, z], "r": 1.8, "h": 0.30} for p in ARC[1:] for z in (18.5, 21.0, 23.5, 26.0)]
        ref += [{"at": [-278.4, 23.6, z], "r": 2.3, "h": 0.25} for z in (18.5, 20.5, 23.0, 25.5, 26.6)]      # the next window's corner, R3 (Arc44 of the same sketch), other side of the neck
    if mesh == "b":      # fine only where mesh a has its peak, else over the node cap; the neighbour is mesh d's (POST-SWING's own way)
        c["h"] = 2.0
        ref += [{"at": [-287.72, 25.7, z], "r": 1.5, "h": h} for z in (25.0, 26.4)]
    c |= dict(name=f"riser_corner_cad_{push}_{mesh}", refine=ref, geometry={"py": "docs.cad.CAD-RESYNC-BOW.limb_root_solve:riser_build", "args": {"riser": STEP, "record": R.L.RECORD}, "cache_tag": "rcc2"})
    return c


if __name__ == "__main__":
    db = json.loads(OUT.read_text()) if OUT.is_file() else {}
    for m in sys.argv[1]:      # a: both corners 0.30 / 0.25 mm; b: this corner 0.18 mm; d: the neighbour 0.16 mm
        for p in ("along", "post", "rear", "cushion"):
            r = fe.solve(case(p, m), timeout_s=3600)
            db[f"{p}_{m}"] = dict(key=r.key, nodes=r["n_nodes"], peak_vm_MPa=round(r.peak_vm, 2), peak_at=[round(x, 2) for x in r.peak_at], pc=r.get("pc"), equilibrium=(r.get("reaction_audit") or {}).get("equilibrium_ok"), warnings=[w[:200] for w in r.get("warnings") or []])
            OUT.write_text(json.dumps(db, indent=1, default=float) + "\n", newline="\n")
            print(p, m, db[f"{p}_{m}"], flush=True)
