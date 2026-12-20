"""LIMB-TWIN: tabulated root kinematics, so the twin's builds can run on the crown + TPU root at near the rigid model's speed.

draw_force's two-support root (root.RootModel, STR-10) is a small contact FE that the shooting iterations call about
8 200 times per draw_force solve (19 ms each: 157 of 209 s for one p2_sized solve, LIMB-TWIN 12-17). A build calls
draw_force dozens of times (latch hand-over, shot dynamics, hooks), so the exact model cannot run in every build.

The root only feeds the free elastica through three numbers at the junction s_j: the axial shortening, the deflection
w(s_j) and the slope th(s_j). They are smooth functions of the three junction loads (moment m, shear v, axial
compression p, both limbs). This module interpolates them on a regular (m, v, p) grid (tricubic Catmull-Rom, exact on
quadratics). A query outside the grid, or whose stencil touches a grid point that does not solve, returns None and the
caller uses the exact solve.

The grid is filled on demand, one exact solve per grid point the first time a stencil needs it, and kept for the
process: the queries follow the draw path, so a few hundred to a few thousand grid points are solved, not the whole
box (a full 21 450-point box took more than 20 min on the shared PC, 12-17).

The grid points solved by a p2_sized build are stored in ``data/twin/root_table/<key>.json`` (``fill_store``) and read
when the table is first made in a process, so a build with an empty cache (the merge suite) does not solve them again;
a grid point the file does not hold is still solved on demand. The stored values are the exact solves themselves
(JSON floats round-trip exactly), so a stored and a fresh grid give the same numbers. The key holds the root option,
EI, thickness and the axes: another option or grid gets its own file (or none).

Since table version 2 the grid also holds what the twin's builds read from the root at each solved state: the root
energy, the largest |moment| over the root segment and the root's deflection at s 0, 5, 10, 15, 20 (``eval_diag``).
draw_force on the build's limb model (root_model 'crown_tpu') then takes the root energy, the root strain and the root
points of every solved state from the table, and calls the exact RootModel only where the table has no value. The
contact forces and positions (STR-10's diagnostics) are not tabulated: ``run_with(root=...)`` (the root studies)
still solves every state exactly. LIMB-TWIN session 6: a build called the exact root about 37 000 times for these
diagnostics. Accuracy: test_root_table.py, and LIMB-TWIN's handoff (table against exact on a whole p2_sized solve).
"""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import asdict
from pathlib import Path

import numpy as np

from px2_twin.sims.draw_force.root import RootModel, RootOption

TABLE_VERSION = "2"  # 2 (LIMB-TWIN session 6): diagnostics per grid point (energy, max |m|, w at DIAG_S)
STORE = Path(__file__).resolve().parents[3] / "data" / "twin" / "root_table"
# grid: covers the p2_sized / p2_pick solves at E35-E40 with margin (one p2_sized crown + TPU solve at E37 spans
# m -104 416 .. -9 188 N mm, v -216 .. +88 N, p 38 .. 1 590 N, both limbs). The stencil needs one grid line beyond each
# query, so the axes run past zero (a first grid from p 0 sent every brace query, p < 200 N, to the exact solve).
M_AX = np.linspace(-140000.0, 20000.0, 81)
V_AX = np.linspace(-400.0, 240.0, 33)
P_AX = np.linspace(-400.0, 2800.0, 17)
DIAG_S = (0.0, 5.0, 10.0, 15.0, 20.0)  # draw_force's root points (limb_xy_root)
N_VAL = 3 + 2 + len(DIAG_S)  # shorten, w_j, th_j | energy, max |m_stat| | w at DIAG_S


def _key(opt: RootOption, ei: float, t: float) -> str:
    g = asdict(opt.geometry)
    o = {k: v for k, v in asdict(opt).items() if k not in ("geometry", "record_profile")}
    txt = repr((TABLE_VERSION, type(opt.geometry).__name__, sorted(g.items()), sorted(o.items()), round(float(ei), 6),
                round(float(t), 9), M_AX.tolist(), V_AX.tolist(), P_AX.tolist()))
    return hashlib.sha256(txt.encode("utf-8")).hexdigest()[:20]


def _cr_weights(f: float) -> tuple[float, float, float, float]:
    f2 = f * f
    f3 = f2 * f
    return (-0.5 * f3 + f2 - 0.5 * f, 1.5 * f3 - 2.5 * f2 + 1.0, -1.5 * f3 + 2.0 * f2 + 0.5 * f, 0.5 * f3 - 0.5 * f2)


class RootTable:
    """Grid values filled on demand: a grid point is solved (exact RootModel) the first time a stencil needs it."""

    def __init__(self, opt: RootOption, ei: float, t: float, key: str = ""):
        self.rm = RootModel(opt, ei, t)
        self.key = key
        self.vals: dict[tuple[int, int, int], tuple[float, ...] | None] = {}
        self.n_solved = 0
        self.m0, self.dm, self.nm = float(M_AX[0]), float(M_AX[1] - M_AX[0]), len(M_AX)
        self.v0, self.dv, self.nv = float(V_AX[0]), float(V_AX[1] - V_AX[0]), len(V_AX)
        self.p0, self.dp, self.np_ = float(P_AX[0]), float(P_AX[1] - P_AX[0]), len(P_AX)

    @staticmethod
    def _cell(x, x0, dx, n):
        u = (x - x0) / dx
        i = int(math.floor(u))
        if i < 1 or i > n - 3:  # a 4-point stencil needs i-1 .. i+2
            return None
        return i, u - i

    def _at(self, i: int, j: int, k: int):
        key = (i, j, k)
        if key not in self.vals:
            m, v, p = float(M_AX[i]), float(V_AX[j]), float(P_AX[k])
            try:
                self.vals[key] = point_values(self.rm, self.rm.solve(m, v, p))
            except ValueError:
                self.vals[key] = self._mean_beside(m, v, p)
            self.n_solved += 1
        return self.vals[key]

    def _mean_beside(self, m: float, v: float, p: float):
        """A grid point where the exact root's contact iteration does not converge (it cycles in a narrow band: on
        the p2_sized grid (m -56 000, v -120, p 1 000) fails at m +-1 N mm and solves at +-10, 5e-6 mm apart in
        shortening): the mean of two solves at m +-dm, dm from 10 N mm (0.5 % of the grid step; the error of the
        mean is second order in dm). None if no pair solves up to dm 200 N mm (the stencil then falls back to the
        exact solve). LIMB-TWIN session 6 measured the fill (decision 30): the one failing point sat on the draw path
        and sent every query whose stencil touched it, about 3 090 per p2_sized draw_force solve, to the exact root;
        filled, a whole build ran 3.3x faster and the latched force moved by the table's error, 368.8 -> 368.9 N.
        Restored with Gabriel's approval, 12-20 ~14:30: "Yes, fill it" (run2/lock, the twin's root table)."""
        for dm in (10.0, 25.0, 50.0, 100.0, 200.0):
            try:
                a = point_values(self.rm, self.rm.solve(m - dm, v, p))
                b = point_values(self.rm, self.rm.solve(m + dm, v, p))
            except ValueError:
                continue
            return tuple(0.5 * (x + y) for x, y in zip(a, b))
        return None

    def eval(self, m: float, v: float, p: float):
        """(shorten, w, th) at the junction, or None (outside the grid or next to a grid point that does not solve)."""
        r = self._interp(m, v, p, 3)
        return None if r is None else (float(r[0]), float(r[1]), float(r[2]))

    def eval_diag(self, m: float, v: float, p: float):
        """(energy N mm, max |m_stat| N mm, w at DIAG_S mm) of the root at these junction loads, or None."""
        r = self._interp(m, v, p, N_VAL)
        return None if r is None else (float(r[3]), float(r[4]), tuple(float(x) for x in r[5:]))

    def _interp(self, m: float, v: float, p: float, n: int):
        a = self._cell(m, self.m0, self.dm, self.nm)
        b = self._cell(v, self.v0, self.dv, self.nv)
        c = self._cell(p, self.p0, self.dp, self.np_)
        if a is None or b is None or c is None:
            return None
        (i, fm), (j, fv), (k, fp) = a, b, c
        blk = np.empty((4, 4, 4, n))
        for di in range(4):
            for dj in range(4):
                for dk in range(4):
                    r = self._at(i - 1 + di, j - 1 + dj, k - 1 + dk)
                    if r is None:
                        return None
                    blk[di, dj, dk] = r[:n]
        w = np.einsum("a,b,c->abc", _cr_weights(fm), _cr_weights(fv), _cr_weights(fp))
        return np.tensordot(w, blk, axes=([0, 1, 2], [0, 1, 2]))


def point_values(rm: RootModel, rs: dict) -> tuple[float, ...]:
    """The N_VAL values a grid point holds, from one exact solve."""
    w_q = np.interp(np.asarray(DIAG_S), rm.s, rs["w"])
    return (float(rs["shorten"]), float(rs["w"][-1]), float(rs["th"][-1]), float(rs["energy"]),
            float(np.abs(rs["m_stat"]).max()), *(float(x) for x in w_q))


_MEM: dict[str, RootTable] = {}


def get_table(opt: RootOption, ei: float, t: float) -> RootTable:
    """One table per (option, EI, thickness) per process; its grid fills as the solves visit it."""
    key = _key(opt, ei, t)
    tab = _MEM.get(key)
    if tab is None:
        tab = _MEM[key] = RootTable(opt, ei, t, key)
        f = STORE / f"{key}.json"
        if f.is_file():
            d = json.loads(f.read_text(encoding="utf-8"))
            if d.get("key") == key:
                for i, j, k, *r in d["points"]:
                    tab.vals[(int(i), int(j), int(k))] = None if r[0] is None else tuple(float(x) for x in r)
    return tab


def store(tab: RootTable, note: str = "") -> Path:
    """Write the table's solved grid points (merged with the stored ones) to data/twin/root_table/<key>.json."""
    f = STORE / f"{tab.key}.json"
    pts = dict(tab.vals)
    if f.is_file():
        for i, j, k, *r in json.loads(f.read_text(encoding="utf-8"))["points"]:
            pts.setdefault((int(i), int(j), int(k)), None if r[0] is None else tuple(r))
    rows = [[i, j, k, *(v if v is not None else (None,) * N_VAL)] for (i, j, k), v in sorted(pts.items())]
    STORE.mkdir(parents=True, exist_ok=True)
    doc = {"format": "px2.draw_force.root_table", "key": tab.key, "table_version": TABLE_VERSION,
           "provenance": "simulated: exact RootModel solves at the grid points (shorten mm, w mm, th rad at s_j; energy "
                         "N mm and max |moment| N mm of the root, both limbs; w mm at s " + ", ".join(f"{x:g}" for x in DIAG_S) + ")",
           "axes": {"m_Nmm": [float(M_AX[0]), float(M_AX[-1]), len(M_AX)], "v_N": [float(V_AX[0]), float(V_AX[-1]), len(V_AX)],
                    "p_N": [float(P_AX[0]), float(P_AX[-1]), len(P_AX)]},
           "note": note, "n_points": len(rows), "points": rows}
    f.write_text(json.dumps(doc, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    return f
