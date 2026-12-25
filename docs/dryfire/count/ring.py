"""DRYFIRE-COUNT step 0: DRYFIRE-SETTLE's bow model run 60 ms past release instead of 8, for the ringing after the first peak.

Model and inputs unchanged (docs/dryfire/settle/study.py, `BEST`, cam t5). Nothing is assumed about the ringing: it comes out of the run.
Needs numba in scratch/settle/nb and scratch/settle/case_t5.pkl, as study.py says.
    python -m docs.dryfire.count.ring        -> ring.json (every turning point of the cable and string force over 100 N)
Simulated on assumed inputs; per side, N, ms."""
from __future__ import annotations

import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "scratch" / "settle" / "nb"))

import numpy as np  # noqa: E402

from docs.dryfire.settle import study as S  # noqa: E402

T_MS = 60.0 if len(sys.argv) < 2 else float(sys.argv[1])
RUNS = {"dry fire, likely": S.BEST | dict(case="t5"),
        "dry fire, high corner": S.BEST | dict(case="t5", eta=0.02, ea=340e3),
        "dry fire, softer cord EA 272": S.BEST | dict(case="t5", ea=272e3),
        "dry fire, likely, finer cords": S.BEST | dict(case="t5", h_cord=1.7e-3, dt=0.035e-6),
        "dry fire, likely, half step": S.BEST | dict(case="t5", dt=0.025e-6),
        "shot 190 gr": S.BEST | dict(case="t5", bolt_kg=190 * S.GRAIN)}
COL = dict(cable=8, string=10, axle=11)      # hist: t U KE loss x y v | Ts_knob Ts_cam Tp_nock Tp_cam axle limb_end ...


def turning(x: np.ndarray, gate: float) -> list[int]:
    """Indices of the turning points of x; swings smaller than `gate` are ignored."""
    out, hi, lo, up = [0], 0, 0, None
    for i in range(1, len(x)):
        if x[i] > x[hi]:
            hi = i
        if x[i] < x[lo]:
            lo = i
        if up is not False and x[hi] - x[i] > gate:
            out.append(hi)
            up, lo, hi = False, i, i
        elif up is not True and x[i] - x[lo] > gate:
            out.append(lo)
            up, lo, hi = True, i, i
    out.append(len(x) - 1)
    return sorted(set(out))


def one(name: str) -> tuple[str, dict]:
    n, r = S.one("count " + name, RUNS[name] | dict(t_ms=T_MS))
    h = np.load(S.SCR / ("h_" + re.sub(r"[^A-Za-z0-9.]+", "_", n) + ".npz"))["h"]
    rec = dict(label="simulated on assumed inputs", t_end_ms=T_MS, energy_error_J=r["err_J"], peak=r["peak"], gate_N=100)
    for k, c in COL.items():
        j = turning(h[:, c], 100.0)
        rec[k] = [[round(float(h[i, 0]) * 1e3, 3), round(float(h[i, 8]), 1), round(float(h[i, 10]), 1), round(float(h[i, 11]), 1)] for i in j]
    return name, rec


if __name__ == "__main__":
    out = HERE / "ring.json"
    db = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {"columns": "t_ms, cable N at the cam, string N at the cam, axle N"}
    with ProcessPoolExecutor(4) as ex:
        for f in as_completed([ex.submit(one, n) for n in RUNS if n not in db]):
            if f.exception():
                print("FAILED", f.exception(), flush=True)
                continue
            n, r = f.result()
            db[n] = r
            out.write_text(json.dumps(db) + "\n", encoding="utf-8", newline="\n")
            print("DONE", n, {k: v for k, v in r["peak"].items()}, flush=True)
