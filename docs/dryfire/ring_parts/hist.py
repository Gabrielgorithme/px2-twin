"""PARTS-RING: the raw force histories of SHOT-SWING's 30 dry fires, how fast each load rises, and what a simple mass on a spring makes of them.

    python <folder>/hist.py            from the repository's root -> hist.json

Histories: docs/dryfire/swing/shot/study.py leaves them in scratch/settle/shot_swing (dry_00.npz ... dry_29.npz, every 1 us); another folder: environment PX2_SHOT_HIST.
Each must carry the peaks saved in docs/dryfire/swing/shot/runs.json. Per side, N. Simulated on assumed inputs; no dry fire has been measured.

`factor`: highest value of a mass on a spring (natural frequency f, share of critical damping z) that gets the load, over the load's own highest value, whole run (60 ms): 1 = follows at once.
The start is the latched bow at rest under its latched load."""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

import numpy as np
from scipy.signal import lfilter

HERE = Path(__file__).resolve().parent
REPO = Path.cwd()
SRC = Path(os.environ.get("PX2_SHOT_HIST", REPO / "scratch" / "settle" / "shot_swing"))
COL = dict(cable=2, cable_cam=3, string_nock=4, string=5, axle=6, limb_end=7)
F_KHZ = (1, 1.4, 1.8, 2.5, 3.5, 5, 7, 10, 14, 20, 28, 40, 60)
ZETA = (0.02, 0.05, 0.10)
DT = 1e-6


def runs() -> dict[str, np.ndarray]:
    want = json.loads((REPO / "docs/dryfire/swing/shot/runs.json").read_text(encoding="utf-8"))
    out = {}
    for i in range(30):
        n = f"dry {i:02d}"
        h = np.load(SRC / f"dry_{i:02d}.npz")["h"].astype(float)
        for k, j in COL.items():
            assert abs(h[:, j].max() - want[n]["peak"][k][0]) < 0.2, (n, k)
        out[n] = h
    return out


def sdof(p: np.ndarray, f: float, z: float, dt: float = DT) -> np.ndarray:
    """k x of a mass on a spring under p, exact for a load that is a straight line between samples; starts at rest under p[0]."""
    w = 2 * math.pi * f
    wd = w * math.sqrt(1 - z * z)
    e = math.exp(-z * w * dt)
    c, s = math.cos(wd * dt), math.sin(wd * dt)
    a1, a2 = 2 * e * c, -e * e
    r = 2 * z / (w * dt)
    # ramp-invariant recursion (as shock response spectra are computed)
    sp = e * s / (wd * dt)
    b0 = 1 - r * (1 - e * c) + (2 * z * z - 1) * e * s / (wd * dt)
    b2 = e * e * (1 + r) - r * e * c + (2 * z * z - 1) * sp
    b1 = 1 - a1 - a2 - b0 - b2
    return lfilter([b0, b1, b2], [1, -a1, -a2], p - p[0]) + p[0]


def rise(p: np.ndarray, t: np.ndarray) -> dict:
    """The highest hump: 10 to 90 % of its peak on the way up, width at half height, ms."""
    i = int(p.argmax())
    lo = i - int(np.argmax(p[i::-1] < 0.1 * p[i])) if (p[:i] < 0.1 * p[i]).any() else 0
    hi = i - int(np.argmax(p[i::-1] < 0.9 * p[i]))
    a = i - int(np.argmax(p[i::-1] < 0.5 * p[i]))
    b = i + int(np.argmax(p[i:] < 0.5 * p[i]))
    return dict(peak=p[i], at=t[i], up=(hi - lo) * 1e-3, half=(b - a) * 1e-3)


def main() -> None:
    db = runs()
    # the recursion against a known answer: a step doubles without damping; a half sine half as long as its period gives 1.57
    n = np.arange(20000) * DT
    assert abs(sdof(np.r_[0.0, np.ones(19999)], 2000.0, 1e-6).max() - 2) < 2e-3
    assert abs(sdof(np.where(n < 0.5e-3, np.sin(np.pi * n / 0.5e-3), 0.0), 1000.0, 1e-6).max() - 1.571) < 0.05
    out = dict(label="simulated on assumed inputs; per side; 30 dry fires, whole runs", source="scratch/settle/shot_swing of docs/dryfire/swing/shot/study.py")
    for k, j in COL.items():
        r = [rise(h[:, j], h[:, 0] * 1e3) for h in db.values()]
        first = [rise(h[:12000, j], h[:12000, 0] * 1e3) for h in db.values()]
        q = lambda x: [round(float(np.percentile(x, a)), 3) for a in (10, 50, 90)]  # noqa: E731
        o = out[k] = dict(peak_N=q([x["peak"] for x in r]), highest_N=round(max(x["peak"] for x in r)), first_swing=dict(peak_N=q([x["peak"] for x in first]), rise_10_90_ms=q([x["up"] for x in first]), width_half_ms=q([x["half"] for x in first])),
                          highest_hump=dict(rise_10_90_ms=q([x["up"] for x in r]), width_half_ms=q([x["half"] for x in r])), factor={})
        for z in ZETA:
            for f in F_KHZ:
                v = np.array([[sdof(h[:, j], f * 1e3, z).max(), h[:, j].max()] for h in db.values()])
                # what the design uses is the nine-in-ten load: compare nine in ten with nine in ten; and run by run
                o["factor"].setdefault(f"{z:g}", {})[f"{f:g}"] = dict(p90=round(float(np.percentile(v[:, 0], 90) / np.percentile(v[:, 1], 90)), 3), per_run=q(v[:, 0] / v[:, 1]))
        print(k, {a: b for a, b in o.items() if a != "factor"})
        for z in ZETA:
            print("  ", z, {f: (a["p90"], a["per_run"][1]) for f, a in o["factor"][f"{z:g}"].items()}, flush=True)
    (HERE / "hist.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
