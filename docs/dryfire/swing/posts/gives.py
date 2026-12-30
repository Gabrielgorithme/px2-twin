"""POST-SWING: does the riser feel the pull's short spikes? The same 30 dry fires with the limb's root on a spring along the limb instead of a rock.

    python -m docs.dryfire.swing.posts.gives [case ...] [workers]      cases: CASES below; one record per run in gives.json (a record there is not run again)

In the runs of push.py the root stands still and the riser is then loaded with the pull's highest instant, as if it followed at once. Here the root moves along the limb on the riser half's
own stiffness, with what moves with it as one weight, 5 % of critical damping: the spring's force is what the riser gets. Stiffness: riser.py's `along` solve, 2000 N over the 10 mm hole's
mean move, 0.1045 mm. Weight, 150 g: 63 of the riser (its kinetic energy in that shape), 45 rear holder, pin and screws, 42 of
limb behind the model's first piece (CAD record 12-29). What the riser itself stands on is held still: `soft` halves the stiffness for it. Joint friction is not in it.
The model is docs/dryfire/swing/model.py itself; this file adds the root's move to its text as it is loaded, nothing else. Per limb, N, ms. Simulated on assumed inputs."""
from __future__ import annotations

import json
import math
import sys
import time
import types
import warnings
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from docs.dryfire.swing.posts.push import GRID, HERE, Q, junction, table

import numpy as np

OUT = HERE / "gives.json"
# stiffness of one side N/m, weight kg, share of critical damping. `rock` = push.py's root, to check the text added
CASES = {"rock": (1e13, 1e4, 0.0), "riser": (1.91e7, 0.150, 0.05), "soft": (0.96e7, 0.150, 0.05), "free": (1.91e7, 0.150, 0.02), "damped": (1.91e7, 0.150, 0.15)}
RUNS = {"rock": 6, "riser": 30}      # the others: the first 10 sets
T_MS = 24.0      # past the second pull (19 ms); no later one is near it


def model():
    """swing/model.py with the root's move: p[8], p[9] where it is, p[37], p[38] how fast it goes; gh 11, 12 its move and the spring's force."""
    f = HERE.parent / "model.py"
    s = f.read_text(encoding="utf-8")

    def r(a, b):
        nonlocal s
        assert s.count(a) == 1, (s.count(a), a)
        s = s.replace(a, b)
    r("        u1, z1, w1 = 0.0, 0.0, v[ot0]\n", "        u1, z1, w1 = p[37], p[38], v[ot0]\n")
    r("def march(q, v, minv, p, ", "def march(q, v, minv, p, root, ")
    r("    dl = 0.0\n    gsum", "    dl = 0.0\n    jx0, jy0, cr, sr0, xr, vr, F0, S = p[8], p[9], math.cos(p[10]), math.sin(p[10]), 0.0, 0.0, 0.0, 0.0\n    gsum")
    # the root is kicked with the same positions as the limb, before both move: one step apart, the first piece's stiffness gives the root 68 N s/m of false push
    r("        for i in range(nq):\n            q[i] += dt * vh[i]\n", """        # the first beam piece's pull on the root, along the limb
        io = 3 + 2 * (ns - 1) + 2 * (nc - 1)
        t1, x2, y2, t2, w1, u2, z2, w2 = q[io], q[io + 1], q[io + 2], q[io + 3], vh[io], vh[io + 1], vh[io + 2], vh[io + 3]
        dx, dy, hl, kb = x2 - p[8], y2 - p[9], p[6], p[4] / p[6]
        L = math.sqrt(dx * dx + dy * dy)
        cb, sb, be = dx / L, dy / L, math.atan2(dy, dx)
        du, dz = u2 - p[37], z2 - p[38]
        bd = (cb * dz - sb * du) / L
        sh = 6 * kb * ((t1 + t2 - 2 * be) + p[7] * (w1 + w2 - 2 * bd)) / L
        Nt = p[5] * (L - hl) / hl + p[5] * 2e-7 * (cb * du + sb * dz) / hl
        push = -((Nt * cb + sh * sb) * cr + (Nt * sb - sh * cb) * sr0)
        if it == 0:
            F0 = push
        S = F0 + root[0] * xr + root[2] * vr
        vr += dt * (push - S) / root[1]
        xr += dt * vr
        p[8], p[9], p[37], p[38] = jx0 - xr * cr, jy0 - xr * sr0, -vr * cr, -vr * sr0
        for i in range(nq):
            q[i] += dt * vh[i]
""")
    r("            gh[row, 11], gh[row, 12] = arm[0], arm[1]\n", "            gh[row, 11], gh[row, 12] = xr, S\n")
    r("        row = march(q3, v, self.minv3, self.p, ", "        row = march(q3, v, self.minv3, self.p, self.root, ")
    s = s.replace("@njit(cache=True)", "@njit(cache=False)")
    m = types.ModuleType("docs.dryfire.swing.model_gives")
    m.__file__, m.__package__ = str(f), "docs.dryfire.swing"
    sys.modules[m.__name__] = m
    exec(compile(s, str(f), "exec"), m.__dict__)
    return m


KEEP: dict = {}      # per worker: the model, the riser's stresses


def one(case: str, name: str, kw: dict) -> tuple[str, str, dict]:
    from scipy.interpolate import RegularGridInterpolator

    from docs.dryfire.swing.posts import load as lo

    warnings.filterwarnings("ignore")
    t0 = time.time()
    if not KEEP:
        KEEP.update(model=model(), spots=lo.riser_spots(lo.FINE))
    M, c = KEEP["model"], Q.case()[0]
    b = M.SwingBow(c["ft"], M.Swing(**kw))
    k, m, z = CASES[case]
    q0, still = b.solve(b.guess(), b.held_nut()), types.SimpleNamespace(ns=b.ns, nc=b.nc, p=b.p.copy())
    b.root = np.array([k, m, 2 * z * math.sqrt(k * m)])
    r = b.run3(q0, T_MS, snap_us=2.0)
    h, x, S = r["h"], r["g"][:, 11], r["g"][:, 12]
    t, F0 = h[:, 0] * 1e3, float(S[1])
    # energy: the model's own balance plus the root's, both sides of the bow; nothing after 1 % is lost counts (as shot/study.py)
    v = np.gradient(x, 1e-6)
    e = h[:, 1] + h[:, 2] + h[:, 3] + 2 * (F0 * x + 0.5 * k * x * x + 0.5 * m * v * v + np.cumsum(b.root[2] * v * v) * 1e-6 if case != "rock" else 0.0)
    bad = np.flatnonzero(~(np.abs(e - e[1]) < 0.01 * r["E0"]))
    bad = bad[bad > 1]
    n = (max(int(bad[0]) - 10, 0) if len(bad) else len(t)) // 2
    n = min(n, len(r["snap"]))
    t, x, S, le, q, th = t[:2 * n:2], x[:2 * n:2], S[:2 * n:2] / 2, h[:2 * n:2, Q.COL["limb_end"]] / 2, r["snap"][:n].copy(), b.p[10]
    i = 3 + 2 * (b.ns - 1) + 2 * (b.nc - 1)
    q[:, i + 1] += x * math.cos(th)      # the first piece as seen from the root
    q[:, i + 2] += x * math.sin(th)
    J = junction(still, q, 2e-6)
    P = J[:, 2] / 2
    if case == "rock":      # its spring rings on its own: only the push on a root that stands still is read
        S = P
    F3 = np.clip(RegularGridInterpolator(GRID, table(float(c["ft"]["limb"]["ei"])), bounds_error=False, fill_value=None)(np.c_[np.minimum(J[:, 0], 0.0), J[:, 1:]]), 0.0, None)

    def hi(y, a, e):
        j = np.flatnonzero((t >= a) & (t < e))
        return [round(float(y[j].max()), 1), round(float(t[j[y[j].argmax()]]), 2)] if len(j) else None
    two = lambda y: [hi(y, 0, 12), hi(y, 12, T_MS)]  # noqa: E731
    top = lo.riser_highest(KEEP["spots"], np.c_[S, F3[:, 0], F3[:, 2], F3[:, 1]])
    return case, name, dict(riser_gets=two(S), limb_pushes=two(P), limb_end=two(le), post=two(F3[:, 0]), riser_MPa={a: [round(w, 1), round(float(t[j]), 2)] for a, (w, j) in top.items()},
                            moves_mm=round(float(x.max() * 1e3), 3), valid_to_ms=round(float(t[-1]), 1), energy_off_J=round(float(np.abs(e[1:2 * n] - e[1]).max()), 3), seconds=round(time.time() - t0))


def main(a: list[str]) -> None:
    nw = next((int(x) for x in a if x.isdigit()), 4)
    cases = [x for x in a if x in CASES] or list(CASES)
    db = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {}
    todo = [(c, n, k) for c in cases for n, k in Q.draws("dry").items() if n not in db.get(c, {})]
    todo = [x for x in todo if int(x[1][-2:]) < RUNS.get(x[0], 10)]
    if "try" in a:
        todo = todo[:1]
    with ProcessPoolExecutor(nw) as ex:
        for f in as_completed([ex.submit(one, *x) for x in todo]):
            c, n, r = f.result()
            db.setdefault(c, {})[n] = r
            print(c, n, r, flush=True)
            OUT.write_text(json.dumps(db).replace('}, "dry', '},\n "dry') + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:])
