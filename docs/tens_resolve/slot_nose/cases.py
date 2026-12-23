"""TENSIONER-SLOT-NOSE: TENSIONER-SLOT-CONTACT's contact model (same joint, clamp, contacts, supports, mesh fields and
post-processing) on other shapes of the nose round the knob slot's end. The shapes are STEPs exported by SolidWorks from
copies of Components/Tensioner.SLDPRT (docs/cad/TENSIONER-SLOT-NOSE/copies.py); "new" is his edited file.

    python -m docs.tens_resolve.slot_nose.cases <shape>:<case> [...]    e.g. r90:low_3245   -> results.json
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

from docs.tens_resolve.slot_contact import cases as sc

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
NEW = REPO / "docs" / "fe" / "inputs" / "Tensioner_2026-12-22_nose.step"
SY = {"low_shot": 338.0}
HOT2 = dict(at=[-188.1, 40.77, 16.7], r=1.0, h=0.15)     # second density at the other flank too: on the wider nose both flanks peak


def step(shape):
    return {"old": sc.SAVED, "new": NEW}.get(shape, REPO / "scratch" / "tn" / f"{shape}.step")


def build(gmsh, shape="new", **kw):
    keep, sc.SAVED = sc.SAVED, step(shape)
    try:
        sc.build(gmsh, **kw)
    finally:
        sc.SAVED = keep


def case(shape, name, **over):
    kw = {**sc.CASES[name], **over}
    c = sc.case(f"TNOSE_{shape}_{name}", **kw)
    if name.endswith("_fine"):
        c["refine"].append(HOT2)
    g = c["geometry"]
    g["py"] = "docs.tens_resolve.slot_nose.cases:build"
    g["args"] = {**g["args"], "shape": shape}
    g["cache_tag"] = "nose_" + hashlib.sha256(step(shape).read_bytes()).hexdigest()[:12]
    return c


def extra(f):
    """Highest von Mises away from the joint: the wing beyond 8.5 mm of the knob, and the root (coarse mesh: ranks only)."""
    n0 = np.unique(f["tets"][f["body"] == 0])
    x, vm = f["nodes"][n0], f["vm"][n0]
    r = np.hypot(*(x[:, :2] - sc.F).T)
    out = {}
    for k, m in {"wing beyond 8.5 mm of F": (r > 8.5) & (x[:, 1] >= 21), "root and leg start, y 9-21": (x[:, 1] > 9) & (x[:, 1] < 21) & (x[:, 0] > -222),
                 "nose outer side (r > 5.5, z 10.4-18)": (r > 5.5) & (r < 11) & (x[:, 0] > -189.5) & (x[:, 1] >= 30)}.items():
        i = np.flatnonzero(m)
        j = i[np.argmax(vm[i])]
        out[k] = [round(float(vm[j]), 1), x[j].round(2).tolist()]
    return out


def main():
    from tools import fe
    out = HERE / "results.json"
    for a in sys.argv[1:]:
        shape, n = a.split(":")
        c = case(shape, n)
        r = fe.solve(c)
        t, g = sc.increments(r)[-1]
        ts = sc.CASES[n]["Ts"]
        p = sc.post(g, c)
        e = p["spots"]
        top = max((e[k] for k in ("slot wall", "slot bottom rim")), key=lambda q: q[0])
        row = dict(key=r["key"], eq_ok=r["reaction_audit"]["equilibrium_ok"], warnings=r["warnings"], load_fraction=t, Ts_N=ts,
                   slot_edge_MPa=top[0], at_B=top[1], u=round(top[0] / SY.get(n, 460.0), 3), elsewhere=extra(g), **p)
        d = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
        d[a] = row
        out.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        print("DONE", a, r["key"], round(r["solve_s"]), "s", top, "u", row["u"], json.dumps({"spots": e, "else": row["elsewhere"], "screw": p.get("screw")}, default=float), flush=True)


if __name__ == "__main__":
    main()
