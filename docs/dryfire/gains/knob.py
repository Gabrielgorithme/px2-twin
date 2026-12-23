"""DRYFIRE-GAINS-DRAFT, cable knob: AS-SIZE-FE's knob model (docs/as_size_fe/knob_fe.py, unchanged supports and loads) with
the 90 deg countersink d mm higher: its rim is 12.6 - 2 d mm wide, the screw head sits d mm higher, and the lip between the
cable groove and the cone grows by d / sqrt(2). Both cord-pressure laws ("eye" rope wrap = main case, "eye_cos" = upper band).
The loads are combined exactly at 3481 N and at both ends of the clamp band (4.167-5.833 kN) in each run.

    python -m docs.dryfire.gains.knob <level> <d> [r_head]     -> knob.json
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "as_size_fe"))
LIP = "upper lip (groove flank to countersink, z > 2.0)"
CASES = [(p, t, n) for t, n in ((3.4811, "dry 3481"), (1.4157, "shot 1416")) for p in (4.167, 5.833)]


def quality(X, T):
    """6 sqrt(2) V / l_rms^3 of every tet (1 = regular, below 0.1 = flat)."""
    P = X[T[:, :4]]
    V = np.abs(np.linalg.det(P[:, 1:] - P[:, :1])) / 6
    e = np.stack([P[:, a] - P[:, b] for a, b in ((0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3))], 1)
    return 6 * math.sqrt(2) * V / np.sqrt((e**2).sum(2).mean(1)) ** 3


def surface(npz, d, rh):
    """Lip stresses at element corners only, off flat elements: the symmetry plane has a few flat elements next to the groove
    whose mid-edge nodes read up to 30 % high (found 12-23: 353 MPa beside 270). Groove flank, and the cone under the head."""
    f = np.load(npz)
    X, T = f["X"], f["tets"]
    q = np.ones(len(X))
    np.minimum.at(q, T.ravel(), np.repeat(quality(X, T), 10))
    corner = np.zeros(len(X), bool)
    corner[T[:, :4]] = True
    r = np.hypot(X[:, 0], X[:, 1])
    ok = corner & (q > 0.15) & (X[:, 2] > 2.0) & (X[:, 2] < 3.999)
    dg = np.hypot(r - 7.5, X[:, 2] - 2.0)
    cone = np.abs(r - X[:, 2] - 2.3 + d) < 0.01
    reg = {"groove flank": ok & (np.abs(dg - 1.5) < 0.01), "cone, clear of the head rim": ok & cone & (np.abs(r - rh) > 0.25), "cone, at the head rim": ok & cone & (np.abs(r - rh) <= 0.25)}
    out = {}
    for P, Ts, tag in CASES:
        for ek in ("eye", "eye_cos"):
            s = Ts * f[ek] + P * f["preload"]
            vm = np.sqrt(0.5 * ((s[:, 0] - s[:, 1])**2 + (s[:, 1] - s[:, 2])**2 + (s[:, 2] - s[:, 0])**2) + 3 * (s[:, 3:]**2).sum(1))
            out[f"{tag} | {ek} | preload {P:g} kN"] = {k: [round(float(vm[m].max()), 1), X[m][np.argmax(vm[m])].round(2).tolist()] for k, m in reg.items()}
    return out


def main():
    import knob_fe
    level, d = int(sys.argv[1]), float(sys.argv[2])
    rh = min(float(sys.argv[3]) if len(sys.argv) > 3 else 5.9, 6.3 - d - 0.02)
    npz = HERE.parents[2] / "scratch" / "dg" / f"knob_L{level}_d{d:g}.npz"
    r = knob_fe.run(level, rh, d=d, pairs=CASES, save=npz)
    surf = surface(npz, d, rh)
    out = HERE / "knob.json"
    db = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    row = {k: dict(MPa=v["regions"][LIP]["vm"], at=v["regions"][LIP]["at"], u=round(v["regions"][LIP]["vm"] / (460.0 if "dry" in k else 338.0), 3),
                   groove_side=[v["regions"]["lip, groove side"]["vm"], v["regions"]["lip, groove side"]["at"]],
                   under_head=[v["regions"]["cone under the head (contact)"]["vm"], v["regions"]["cone under the head (contact)"]["at"]],
                   lower_ring_MPa=max(v["regions"][q]["vm"] for q in v["regions"] if q.startswith("bore")),
                   groove_MPa=max(v["regions"][q]["vm"] for q in v["regions"] if q.startswith("groove")), cone_open=v["cone_area_open_fraction"], surface=surf[k])
           for k, v in r["combos"].items()}
    db[f"L{level} d{d:g} rh{rh:g}"] = dict(n_tet=r["n_tet"], secs=r["secs"], peak_mem_GB=r["peak_mem_GB"], cases=row)
    out.write_text(json.dumps(db, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"L{level} d{d:g} rh{rh:g}", {k: (v["MPa"], v["surface"], v["lower_ring_MPa"]) for k, v in row.items() if "dry" in k}, r["secs"], r["peak_mem_GB"], flush=True)


if __name__ == "__main__":
    main()
