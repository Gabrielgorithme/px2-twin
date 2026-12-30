"""POST-SWING: SHOT-SWING's 30 dry fires run again with the limb's root read all along: push on the limb posts, cushion, rear holder and along the limb, swing by swing.

    python -m docs.dryfire.swing.posts.push [again] [workers]      one record per run in runs.json (a record there is not run again)

Same model, same 30 sets, same tips (docs/dryfire/swing/shot/study.py), the algebra on one thread. The first version ran on several, gave SHOT-SWING's saved peaks to the last digit (0.0 N) and is in git
(e5d3e7311); one thread moves the latched pose in its last digits, so first pulls come back within a few % and later swings as another draw of the same crowd (`load.py` compares the two crowds).
`again` (runs_again.json): the same sets with the string 0.01 mm higher at the nut, a change nobody could measure: it shows how much is chance.
Root: moment M, force across V and compression P at the limb's junction, from the first beam piece every 2 us (as RETAINER-FLAT's push.py), then the project's
two-support root (px2_twin/sims/draw_force/root.py, crown R300e) as a table over M, V, P at a cushion of 26 and 50 MPa, carried on in a straight line to 100 MPa,
the hardest, never measured: the way the posts' 1540 N was made. The root's 80 mm follow at once (no mass of their own).
Forces per limb, N (half a side's), ms; `along` = half the limb end's load, the way the riser was solved; `root_P` = half the compression at the junction itself.
Simulated on assumed inputs."""
from __future__ import annotations

import json
import math
import os
import sys
import time
import warnings
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):      # read when numpy loads, here and in the workers
    os.environ[_v] = "1"

from docs.dryfire.swing.shot import study as Q  # puts numba on the path
from docs.dryfire.swing.shot.load import humps

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "runs.json"
SCR = Q.S.SCR / "post_swing"
KEYS = ("post", "cushion", "rear", "along", "root_P")
AXIAL = 2e-7      # s: the model's damping of the limb's own squash (swing/model.py `Nd`); its bending has p[7], 1.02e-5. Until the audit of 12-30 this file used the bending's for both: +0.6 to 2.9 %
GRID = (np.linspace(-85e3, -15e3, 15), np.linspace(-1200.0, 600.0, 7), np.linspace(-1500.0, 5500.0, 6))      # N mm, N, N; both limbs


def root(ei: float, tpu: float):
    from px2_twin.sims.draw_force.crown import CrownR300e
    from px2_twin.sims.draw_force.root import RootModel, RootOption

    r = RootModel(RootOption(geometry=CrownR300e(), tpu_E_MPa=tpu), ei, 5.0)
    return lambda q: [r.solve(*q)[k]["R"] / 2 for k in ("crown", "cushion", "rear")]


def hardest(ei: float):
    a, b = root(ei, 26.0), root(ei, 50.0)

    def at(q):
        x, y = np.array(a(q)), np.array(b(q))
        return y + (y - x) * 50 / 24
    return at


def column(j: tuple[float, float]) -> np.ndarray:
    """One moment of the table."""
    m, ei = j
    g, t = hardest(ei), np.full((len(GRID[1]), len(GRID[2]), 3), np.nan)
    for j, v in enumerate(GRID[1]):
        for k, p in enumerate(GRID[2]):
            for e in (0.0, 3e-3):      # the contact search misses here and there: a hair beside it
                try:
                    t[j, k] = g((m * (1 + e), v, p))
                    break
                except ValueError:
                    pass
    return t


def table(ei: float) -> np.ndarray:
    from scipy.interpolate import griddata

    f = SCR / f"table_{ei:.0f}.npy"
    if not f.is_file():
        SCR.mkdir(parents=True, exist_ok=True)
        with ProcessPoolExecutor(4) as ex:
            t = np.array(list(ex.map(column, [(m, ei) for m in GRID[0]])))
        hole = np.isnan(t[..., 0])
        ok = np.argwhere(~hole)
        for q in range(3):      # what is still missing: from its neighbours (smooth); the peaks are solved again below
            t[hole, q] = griddata(ok, t[~hole, q], np.argwhere(hole), "linear")
            left = np.isnan(t[..., q])
            t[left, q] = griddata(ok, t[~hole, q], np.argwhere(left), "nearest")
        print("root table: filled from neighbours", int(hole.sum()), "of", hole.size, flush=True)
        np.save(f, t)
    return np.load(f)


def junction(b, snap: np.ndarray, dt: float) -> np.ndarray:
    """M, V, P of both limbs at the junction, N and mm."""
    p, i = b.p, 3 + 2 * (b.ns - 1) + 2 * (b.nc - 1)
    ei, ea, hl, tau, jx, jy, th0 = (p[k] for k in range(4, 11))
    t1, x2, y2, t2 = q = snap[:, i:i + 4].T
    w1, u2, z2, w2 = np.gradient(q, dt, axis=1)
    dx, dy = x2 - jx, y2 - jy
    L = np.hypot(dx, dy)
    cb, sb, be = dx / L, dy / L, np.arctan2(dy, dx)
    bd = (cb * z2 - sb * u2) / L
    a1, a2, r1, r2, kb = t1 - be, t2 - be, w1 - bd, w2 - bd, ei / hl
    M1 = kb * (4 * a1 + 2 * a2) + kb * tau * (4 * r1 + 2 * r2)
    M2 = kb * (2 * a1 + 4 * a2) + kb * tau * (2 * r1 + 4 * r2)
    N, sh = ea * (L - hl) / hl + ea * AXIAL * (cb * u2 + sb * z2) / hl, (M1 + M2) / L
    gx, gy, c, s = N * cb + sh * sb, N * sb - sh * cb, math.cos(th0), math.sin(th0)
    return np.c_[-M1 * 1e3, -s * gx + c * gy, -(c * gx + s * gy)]


def one(name: str, kw: dict, want: dict, keep: bool = True) -> tuple[str, dict]:
    from scipy.interpolate import RegularGridInterpolator

    from docs.dryfire.swing.model import Swing, SwingBow

    warnings.filterwarnings("ignore")
    t0 = time.time()
    c, _ = Q.case()
    b = SwingBow(c["ft"], Swing(**kw))
    r = b.run3(b.solve(b.guess(), b.held_nut()), Q.T_MS["dry"], snap_us=2.0)
    bad = np.flatnonzero(~(r["err"] < 0.01 * r["E0"]))
    n = max(int(bad[0]) - 10, 0) if len(bad) else len(r["err"])
    h, t = r["h"][:n], r["h"][:n, 0] * 1e3
    w, at = want["peak"]["limb_end"]
    off = round(100 * (float(h[t < 12, Q.COL["limb_end"]].max()) / w - 1), 2) if at < 12 else None      # the first pull is not chance: it must come back
    m = min(len(r["snap"]), (n + 1) // 2)
    J = junction(b, r["snap"][:m], 2e-6)
    ei = float(c["ft"]["limb"]["ei"])
    R = RegularGridInterpolator(GRID, table(ei), bounds_error=False, fill_value=None)
    lo = J[:, 0] > GRID[0][-1]      # limb nearly straight or bent the other way: no peak there
    F = np.zeros((m, 3))
    F[~lo] = R(J[~lo])
    y = np.c_[F, h[:2 * m:2, Q.COL["limb_end"]][:m] / 2, J[:, 2] / 2]
    ts = t[:2 * m:2][:m]
    assert abs(ts[-1] - (m - 1) * 2e-3) < 1e-3
    if keep:
        SCR.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(SCR / (name.replace(" ", "_") + ".npz"), t=ts.astype(np.float32), J=J.astype(np.float32), y=y.astype(np.float32))
    # limb end's swings as SHOT-SWING cuts them (at its low points). The posts are pushed hardest near those low points, when the limb whips past with a slack string,
    # so their swings are cut at the limb end's high points: 0 is before the string first stops the limb, 1 after it, and so on.
    le = h[:, Q.COL["limb_end"]]
    low = humps(t, le)
    s = np.convolve(le, np.ones(1000) / 1000, "same")
    high = [0] + [int(a + s[a:e].argmax()) for a, e in zip(low, low[1:])] + [len(t)]
    ten = np.convolve(y[:, 0], np.ones(10) / 10, "same")      # 20 us means
    exact, sw = hardest(ei), dict(pull=[], whip=[])
    peak = lambda j, a, e: (lambda i: [round(float(y[i, j]), 1), round(float(ts[i]), 2)])(a + int(np.argmax(y[a:e, j])))  # noqa: E731
    for a, e in zip(low, low[1:]):
        sw["pull"].append({k: peak(KEYS.index(k), a // 2, min(e // 2, m)) for k in ("along", "root_P")})
    for a, e in zip(high, high[1:]):
        a, e = a // 2, min(e // 2, m)
        if e - a < 250:
            continue
        i = a + int(np.argmax(y[a:e, 0]))
        o = {k: peak(j, a, e) for j, k in enumerate(KEYS[:3])} | dict(post_20us=round(float(ten[max(a, 5):e - 5].max()), 1), at_post_peak={k: round(float(y[i, j]), 1) for j, k in enumerate(KEYS)}, MVP=[round(float(x), 1) for x in J[i]])
        try:
            o["post_solved"] = round(float(exact(tuple(J[i]))[0]), 1)
        except ValueError:
            o["post_solved"] = None
        sw["whip"].append(o)
    rec = dict(first_pull_off_pct=off, latched_MVP=[round(float(x), 1) for x in J[0]], latched={k: round(float(v), 1) for k, v in zip(KEYS, y[0])},
               valid_to_ms=round(float(t[-1]), 1), table_off_share=round(float((~lo & ((J < [g[0] for g in GRID]) | (J > [g[-1] for g in GRID])).any(1)).mean()), 4), **sw, seconds=round(time.time() - t0))
    return name, rec


def main(a: list[str]) -> None:
    twin = "again" in a
    out = HERE / "runs_again.json" if twin else OUT
    nw = next((int(x) for x in a if x.isdigit()), 4)
    want = json.loads(Q.OUT.read_text(encoding="utf-8"))
    db = json.loads(out.read_text(encoding="utf-8")) if out.is_file() else {"label": "simulated on assumed inputs; per limb, N, ms; limb E 37 GPa; cushion 100 MPa (straight line from 26 and 50)"}
    table(float(Q.case()[0]["ft"]["limb"]["ei"]))
    todo = [(n, k | dict(z_nut=k["z_nut"] + 1e-5) if twin else k) for n, k in Q.draws("dry").items() if n not in db]
    with ProcessPoolExecutor(nw) as ex:
        for f in as_completed([ex.submit(one, n, k, want[n], not twin) for n, k in todo]):
            n, r = f.result()
            if r["first_pull_off_pct"] is not None and abs(r["first_pull_off_pct"]) > 5.0:
                print(n, "REFUSED: not the saved run, limb end's first pull off by", r["first_pull_off_pct"], "%", flush=True)
                continue
            db[n] = r
            top = max(r["whip"], key=lambda s: s["post"][0])
            print(n, "post", top["post"], "solved", top.get("post_solved"), "along", max(s["along"][0] for s in r["pull"]), "root", max(s["root_P"][0] for s in r["pull"]), "first pull off", r["first_pull_off_pct"], "%", r["seconds"], "s", flush=True)
            out.write_text(json.dumps(db).replace('}, "dry', '},\n "dry') + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:])
