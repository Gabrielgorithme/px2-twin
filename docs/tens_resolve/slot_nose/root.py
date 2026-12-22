"""TENSIONER-SLOT-NOSE: the rear corner (R3 + R1.5, not edited) with the wider nose: TENSIONER-CORNER's "screen" case (one mesh,
h 0.25 at the corner on both sides, 1 kN of cable) on the new part, against its own old value on the same mesh recipe
(screen.json r30_e15). The converged old value, 114.3 MPa/kN, times the ratio of the two gives the new corner.
    python -m docs.tens_resolve.slot_nose.root <shape>   -> root.json"""
import json
import sys
from pathlib import Path

from docs.tens_resolve.corner import cases as cc
from docs.tens_resolve.slot_nose.cases import step

OLD_CONVERGED = 114.3


def build(gmsh, shape="new", **_):
    cc.SAVED = step(shape)
    cc.build(gmsh, "saved")


def main(shape):
    from tools import fe
    cc.SAVED = step(shape)                # case("saved") hashes and solves this STEP
    c = cc.case("saved", "root", True)
    c["name"] = f"TNOSE_corner_{shape}"
    c["geometry"]["py"] = "docs.tens_resolve.slot_nose.root:build"
    c["geometry"]["args"] = {"shape": shape}
    r = fe.solve(c)
    old = json.loads((Path(cc.__file__).with_name("screen.json")).read_text(encoding="utf-8"))["r30_e15"]
    new = cc.spots(r)
    k = max(new[f"corner {s}"][0] for s in ("+y", "-y")) / max(old["MPa_per_kN"][f"corner {s}"][0] for s in ("+y", "-y"))
    d = dict(shape=shape, key=r["key"], n_nodes=r["n_nodes"], equilibrium_ok=(r.get("reaction_audit") or {}).get("equilibrium_ok"),
             label="simulated, one density; ratio to the old part on the same mesh recipe", MPa_per_kN=new,
             old_MPa_per_kN=old["MPa_per_kN"], old_key=old["key"], corner_ratio=round(k, 4), corner_MPa_per_kN=round(OLD_CONVERGED * k, 1))
    d["u"] = {n: round(OLD_CONVERGED * k * t / 1000 / lim, 3) for n, (t, lim) in cc.TS.items()}
    Path(__file__).with_name("root.json").write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print("DONE", json.dumps(d, default=float), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
