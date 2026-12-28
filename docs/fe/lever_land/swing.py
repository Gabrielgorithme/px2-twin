"""LEVER-LAND: does the body swing back, and what does that do to fatigue? 12 ms instead of 4.   -> swing.json   (simulated, flat model of land.py)

    python swing.py solve 0.35      (about 30 min; histories' extremes per node go to scratch/lever_land/)
    python -m tools.fe.pyjob docs/fe/lever_land/swing.py solve 0.25 --peak-gb 3.7 --where local --out scratch/lever_land      (3.6 GB measured: behind the memory gate)
    python swing.py read            (-> swing.json)

338 MPa is the 25 000-cycle limit for a stress that goes 0 -> peak -> 0. Smith-Watson-Topper turns a swing (min, max) into the 0 -> peak stress that
does the same harm: sqrt(2 x tensile max x half swing). Taken at every node, on planes every 10 deg, with the real signs: a large peak in compression
counts through the swing only. `upper bound` uses the largest size as if it were tension: only where the metal yields can that be near the truth (a spot
squashed past yield is left in tension afterwards)."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import land as A  # noqa: E402

TMP = HERE.parents[2] / "scratch/lever_land"
CASES = {0.35: ((1.25, 0.0), (1.25, 0.02), (0.25, 0.0), (0.25, 0.02), (0.1, 0.0)), 0.25: ((1.25, 0.0), (0.25, 0.0))}


def extremes(S, q):
    """per node: SWT stress (real signs), its plane's max and min, the flipped-sign bound, and the largest von Mises, over the whole history"""
    n = len(S)
    best, hi, lo, bound, vm = (np.zeros(n) for _ in range(5))
    a = np.radians(np.arange(0, 180, 10))
    c, s = np.cos(a), np.sin(a)
    W = np.stack([c * c, s * s, 2 * s * c])                                  # normal stress on each plane from xx, zz, xz
    for i in range(0, n, 250):
        j = slice(i, i + 250)
        t = np.einsum("ncm,tm->nct", S[j], q, optimize=True)
        vm[j] = np.sqrt(t[:, 0]**2 + t[:, 1]**2 - t[:, 0] * t[:, 1] + 3 * t[:, 2]**2).max(1)
        p = np.einsum("nct,ca->nat", t, W, optimize=True)
        mx, mn = p.max(2), p.min(2)
        half = (mx - mn) / 2
        e = np.sqrt(2 * np.maximum(mx, 0) * half)
        k, r = e.argmax(1), np.arange(len(e))
        best[j], hi[j], lo[j] = e[r, k], mx[r, k], mn[r, k]
        bound[j] = np.sqrt(2 * np.maximum(np.maximum(mx, -mn), 0) * half).max(1)
    return dict(swt=best, max=hi, min=lo, bound=bound, vm=vm)


def solve(fine):
    TMP.mkdir(parents=True, exist_ok=True)
    B = A.body(fine=fine)
    for k in ("lu", "K"):                                                    # not needed for the landing; kept, the fine mesh peaks near 6 GB instead of 3.6
        B.pop(k)
    Sm = {k: A.stress_modes(B, k).astype(np.float32) for k in ("mid", "out")}
    for e, z in CASES[fine]:
        o = A.land(B, energy=e, zeta=z, T=12e-3)
        d = {}
        for k in Sm:
            d[f"{k}_X"] = B["M_"][k][0]
            d.update({f"{k}_{n}": v for n, v in extremes(Sm[k], o["q"]).items()})
        np.savez(TMP / f"swing_{fine}_{e}_{z}.npz", **d)
        print(fine, e, z, {k: round(float(d[f"{k}_swt"].max())) for k in Sm}, flush=True)


def left_out(X):
    """the dent under the lever's edge (not resolved, reported apart) and the rear holes the model clamps"""
    touch = (X[:, 1] < 1.5) & (X[:, 0] > -40) & (X[:, 0] < -2.0)
    held = np.min([np.hypot(*(X - c).T) for c in A.REAR], axis=0) < 4.0
    return touch, held


def read():
    res = dict(label="simulated, plane-stress transient model, 12 ms, MPa, flat (3D: x 0.94 middle, x 0.99 outer)",
               note="fatigue: worst node of the whole plate except the touch (z < 1.5, x -40..-2) and 4 mm round the clamped rear holes; upper_bound: compression taken as tension", rows=[])
    for fine, cases in CASES.items():
        for e, z in cases:
            d = np.load(TMP / f"swing_{fine}_{e}_{z}.npz")
            row = dict(mesh_mm=fine, energy_J=e, damping=z)
            for k in ("mid", "out"):
                X = d[f"{k}_X"]
                touch, held = left_out(X)
                ok = ~touch & ~held

                def top(q, m):
                    i = np.flatnonzero(m)
                    return i[d[f"{k}_{q}"][i].argmax()]
                f, y, b, t = top("swt", ok), top("vm", ok), top("bound", ok), top("swt", touch)
                g = {q: float(d[f"{k}_{q}"][f]) for q in ("swt", "max", "min")}
                vm, bd = float(d[f"{k}_vm"][y]), float(d[f"{k}_bound"][b])
                row[k] = dict(largest=round(vm), at_largest=X[y].round(1).tolist(), u_yield=round(vm / A.YIELD, 2),
                              fatigue_0_to_peak=round(g["swt"]), at_fatigue=X[f].round(1).tolist(), max=round(g["max"]), min=round(g["min"]), u_fatigue=round(g["swt"] / A.FATIGUE, 2),
                              upper_bound=dict(MPa=round(bd), at=X[b].round(1).tolist(), u=round(bd / A.FATIGUE, 2)),
                              touch_dent_not_resolved=dict(largest=round(float(d[f"{k}_vm"][touch].max())), fatigue_0_to_peak=round(float(d[f"{k}_swt"][t])), at=X[t].round(1).tolist()))
            res["rows"].append(row)
            print(json.dumps(row))
    (HERE / "swing.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    solve(float(sys.argv[2])) if sys.argv[1] == "solve" else read()
