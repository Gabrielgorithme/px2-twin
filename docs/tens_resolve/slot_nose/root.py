"""TENSIONER-SLOT-NOSE: the rear corner (R3 + R1.5, not edited) on the new part, TENSIONER-CORNER's converged per-kN case,
to see that the wider nose did not raise it.   python -m docs.tens_resolve.slot_nose.root <shape>   -> root.json"""
import json
import sys
from pathlib import Path

from docs.tens_resolve.corner import cases as cc
from docs.tens_resolve.slot_nose.cases import step


def build(gmsh, shape="new", **_):
    cc.SAVED = step(shape)
    cc.build(gmsh, "saved")


def main(shape):
    from tools import fe
    cc.SAVED = step(shape)                # case("saved") hashes and solves this STEP
    c = cc.case("saved", "root", False)
    c["name"] = f"TNOSE_root_{shape}"
    c["geometry"]["py"] = "docs.tens_resolve.slot_nose.root:build"
    c["geometry"]["args"] = {"shape": shape}
    r = fe.solve(c)
    out = Path(__file__).with_name("root.json")
    d = dict(shape=shape, key=r["key"], peak_MPa_per_kN=round(r["peak_vm"], 1), converged=r.get("converged"), change_pct=r.get("change_pct"),
             equilibrium_ok=(r.get("reaction_audit") or {}).get("equilibrium_ok"), MPa_per_kN=cc.spots(r))
    d["u"] = {k: round(d["peak_MPa_per_kN"] * n / 1000 / lim, 3) for k, (n, lim) in cc.TS.items()}
    out.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print("DONE", json.dumps(d, default=float), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
