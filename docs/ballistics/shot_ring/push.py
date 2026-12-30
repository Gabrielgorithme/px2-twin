"""SHOT-RING step 1: SHOT-SWING's ordinary shots run again with the push at the limbs' root read all along, on a root that stands still and on the riser's own spring.

    python -m docs.ballistics.shot_ring.push <case>:<crowd>[:runs] ... [workers]      e.g. still:190stiff 2:190stiff 5:190stiff still:190 still:250 2:250:10 4

Case: `still` = the root on a rock; `2`, `5` = on the riser half's spring (19.1 kN/mm, 150 g, POST-SWING's, docs/dryfire/swing/posts/gives.py) with 2 % (likely) or 5 % of critical damping, the bow's body held still.
Crowds: docs/dryfire/swing/shot/study.py (190 and 250 gr with the cord drawn from 170 to 313 kN; `stiff` at 313). Same bow, same 30 sets.
Histories, every 2 us, go to scratch/settle/shot_ring (git-ignored); peaks and checks to push.json. Needs scratch/settle as docs/dryfire/settle/study.py says, and POST-SWING's root table (made if missing).
SHOT-SWING's crowds are the check of a still root's (README). Per limb N for the root's loads, per side for cable, string and axle; ms. Simulated on assumed inputs; no shot has been measured."""
from __future__ import annotations

import json
import math
import sys
import time
import types
import warnings
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from docs.dryfire.swing.posts import gives as G
from docs.dryfire.swing.posts.push import GRID, Q, junction, table

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "push.json"
SCR = Q.S.SCR / "shot_ring"
K, M = G.CASES["riser"][:2]
CASES = {"still": G.CASES["rock"], "2": (K, M, 0.02), "5": (K, M, 0.05)}
KEYS = ("riser_gets", "limb_pushes", "limb_end", "post", "cushion", "rear", "cable", "cable_cam", "string", "axle")      # columns after the time
KEEP: dict = {}


def file(case: str, name: str) -> Path:
    return SCR / f"{case}_{name.replace(' ', '_')}.npz"


def one(case: str, name: str, kw: dict) -> tuple[str, str, dict]:
    from scipy.interpolate import RegularGridInterpolator

    warnings.filterwarnings("ignore")
    t0 = time.time()
    if not KEEP:
        KEEP["model"] = G.model()
    mod, c = KEEP["model"], Q.case()[0]
    b = mod.SwingBow(c["ft"], mod.Swing(**kw))
    k, m, z = CASES[case]
    q0, still = b.solve(b.guess(), b.held_nut()), types.SimpleNamespace(ns=b.ns, nc=b.nc, p=b.p.copy())
    b.root = np.array([k, m, 2 * z * math.sqrt(k * m)])
    r = b.run3(q0, Q.T_MS["shot"], snap_us=2.0)
    h, x, S = r["h"], r["g"][:, 11], r["g"][:, 12]
    t, F0 = h[:, 0] * 1e3, float(S[1])
    v = np.gradient(x, 1e-6)
    err = r["err"].copy()
    if case != "still":      # the model's own balance (it knows the bolt) lacks the root's share: what the root holds and what its damping took, both sides
        got = 2 * (F0 * x + 0.5 * k * x * x + 0.5 * m * v * v + np.cumsum(b.root[2] * v * v) * 1e-6)
        e = h[:, 1] + h[:, 2] + h[:, 3]
        err = np.abs(e + got - e[1])
        err[:2] = 0.0
    bad = np.flatnonzero(~(err < 0.01 * r["E0"]))
    n = min((max(int(bad[0]) - 10, 0) if len(bad) else len(t)) // 2, len(r["snap"]))
    if n < 6000:
        raise RuntimeError(f"{case} {name}: energy balance lost at {n / 500:.1f} ms")
    hh = h[:2 * n:2]
    t, x, S, q, th = t[:2 * n:2], x[:2 * n:2], S[:2 * n:2] / 2, r["snap"][:n].copy(), b.p[10]
    i = 3 + 2 * (b.ns - 1) + 2 * (b.nc - 1)
    q[:, i + 1] += x * math.cos(th)      # the first piece as seen from the root
    q[:, i + 2] += x * math.sin(th)
    J = junction(still, q, 2e-6)
    P = J[:, 2] / 2
    if case == "still":
        S = P
    F3 = np.clip(RegularGridInterpolator(GRID, table(float(c["ft"]["limb"]["ei"])), bounds_error=False, fill_value=None)(np.c_[np.minimum(J[:, 0], 0.0), J[:, 1:]]), 0.0, None)
    y = np.c_[S, P, hh[:, Q.COL["limb_end"]] / 2, F3, hh[:, [Q.COL[a] for a in ("cable", "cable_cam", "string", "axle")]]]
    SCR.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(file(case, name), t=t.astype(np.float32), y=y.astype(np.float32))
    return case, name, dict(peak={a: [round(float(y[:, j].max()), 1), round(float(t[y[:, j].argmax()]), 2)] for j, a in enumerate(KEYS)}, latched={a: round(float(y[0, j]), 1) for j, a in enumerate(KEYS)},
                            first_limb_end=round(2 * float(y[t < 12, 2].max()), 1), valid_to_ms=round(float(t[-1]), 1), energy_off_J=round(float(err[:2 * n].max()), 3), E0_J=round(float(r["E0"]), 2), seconds=round(time.time() - t0))


def main(a: list[str]) -> None:
    nw = int(a.pop()) if a[-1].isdigit() else 4
    db = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {}
    todo = []
    for q in a:
        c, g, *k = q.split(":")
        todo += [(c, n, kw) for n, kw in list(Q.draws(g).items())[:int(k[0]) if k else 30] if n not in db.get(c, {})]
    with ProcessPoolExecutor(nw) as ex:
        for f in as_completed([ex.submit(one, *x) for x in todo]):
            if f.exception():
                print("FAILED", f.exception(), flush=True)
                db["refused"] = sorted({*db.get("refused", []), str(f.exception())})
            else:
                c, n, r = f.result()
                db.setdefault(c, {})[n] = r
                print(c, n, {k: v[0] for k, v in r["peak"].items()}, r["valid_to_ms"], "ms, energy off", r["energy_off_J"], "J", r["seconds"], "s", flush=True)
            OUT.write_text(json.dumps(db).replace('}, "', '},\n "') + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:])
