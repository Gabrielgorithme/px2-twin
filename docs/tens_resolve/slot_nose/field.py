"""TENSIONER-FIELD: the three solves the twin shows on his saved Tensioner (nose R10, 02bd291f): TENSIONER-SLOT-NOSE's contact
model (same joint, clamp 4.17 kN, contacts, friction, supports, and h 0.4 at the slot), with a finer mesh away from the joint:
h 1.5 instead of 2.5, and h 0.3 at the rear corner. On the coarse mesh the twin's surface points sat up to 0.66 mm from their
tet (limit 0.5 mm) and the rear corner read 5 % high.

"latched" is a new load for this model: the cable leaves the knob at 25 deg instead of 41 deg, which bends the leg more per
newton. Direction and pull are the twin's: p2_sized, 190 gr, sample "latch.pull_away", cable from B(-190.5, 38.5) to
B(-69.8, 95.5), 577.8 N.

    python -m docs.tens_resolve.slot_nose.field shot|dry_3245|latched [...]   -> field.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from docs.tens_resolve.slot_contact import cases as sc
from docs.tens_resolve.slot_nose import cases as sn

OUT = Path(__file__).with_name("field.json")
BRACE, LATCHED = [float(v) for v in sc.D], [-69.8 + 190.5, 95.5 - 38.5]
CASES = {"shot": (sc.SHOT, BRACE, 338.0), "dry_3245": (3245.0, BRACE, 460.0), "latched": (577.8, LATCHED, 338.0)}
# 338 = fatigue, loads of every shot; 460 = yield, the one-off dry fire (ledger #24)
ROOT = {"box": [[-222.0, 9.0, 10.0], [-196.0, 22.0, 23.5]], "body": 0}     # docs/tens_resolve/cases.py
CORNER = dict(at=[-218.8, 11.9, 18.6], r=2.5, h=0.3)


def turned(fn, d, *a, **kw):
    """fn with the contact model's cable direction set to d."""
    keep, sc.D = sc.D, np.asarray(d, float) / np.hypot(*d)
    try:
        return fn(*a, **kw)
    finally:
        sc.D = keep


def build(gmsh, dir=BRACE, **kw):
    turned(sn.build, dir, gmsh, **kw)


def case(name):
    ts, d, _ = CASES[name]
    c = turned(sc.case, d, f"TFIELD_{name}", Ts=ts, h=0.4, **sc.LOW)
    c["h"] = 1.5
    c["refine"].append(CORNER)
    c["peak_in"] = [c["peak_in"], ROOT]     # the wing and the root: either can govern, latched the root carries more
    g = c["geometry"]
    g["py"] = "docs.tens_resolve.slot_nose.field:build"
    g["args"] = {**g["args"], "shape": "new", "dir": d}
    g["cache_tag"] = "nose_" + sn.hashlib.sha256(sn.step("new").read_bytes()).hexdigest()[:12]
    return c


def main():
    from tools import fe
    for n in sys.argv[1:]:
        ts, d, al = CASES[n]
        c = case(n)
        r = fe.solve(c)
        t, g = sc.increments(r)[-1]
        p = turned(sc.post, d, g, c)
        x, vm = g["nodes"], g["vm"]
        n0 = np.unique(g["tets"][g["body"] == 0])
        near = n0[np.linalg.norm(x[n0] - CORNER["at"], axis=1) < 2.5]
        j = near[np.argmax(vm[near])]
        top = max((p["spots"][k] for k in ("slot wall", "slot bottom rim")), key=lambda q: q[0])
        row = dict(key=r["key"], eq_ok=r["reaction_audit"]["equilibrium_ok"], warnings=r["warnings"], load_fraction=t, Ts_N=ts,
                   direction=(np.array(d) / np.hypot(*d)).round(4).tolist(), allowable_MPa=al, slot_edge_MPa=top[0], at_B=top[1],
                   u=round(top[0] / al, 3), rear_corner_MPa=[round(float(vm[j]), 1), x[j].round(2).tolist()],
                   elsewhere=sn.extra(g), **p)
        o = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {
            "label": "simulated (CalculiX contact), one density; clamp 4.17 kN, friction 0.2 and supports assumed"}
        o[n] = row
        OUT.write_text(json.dumps(o, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        print("DONE", n, json.dumps(row, default=float), flush=True)


if __name__ == "__main__":
    main()
