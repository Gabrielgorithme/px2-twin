"""TENS-TOPO: wholeopt.py's cells, hold and loads solved on the graphics card with TOF3D (MIT, L. T. Pedrini, zenodo.org/records/24050327), a copy of which lies in scratch/tof3d.

Run with C:/PX2work/tools_ext/tof3d/venv/Scripts/python.exe and PYTHONUTF8=1. Cells are cubes; the grid is padded with nothing until its sides halve four times."""
from __future__ import annotations

import sys

import numpy as np

from docs.tens_topo import build as B
from docs.tens_topo.whole import wholeopt as O

EMIN = 1e-4                                                      # single precision: less contrast than the direct solve's 1e-6


class GBody(O.Body):
    def __init__(s, n, on, mem_gb=5.0, tol=3e-5):
        sys.path.insert(0, str(B.G.REPO / "scratch/tof3d"))
        import tof3d_core as C
        C.init("cuda", mem_gb=mem_gb)
        import tof3d_mg as M
        s.cells(n, on)
        assert abs(s.hx - s.hz) < 1e-9, "cubes only"
        s.C, s.tol = C, tol
        pad = tuple(int(np.ceil(q / 16) * 16) for q in s.N)
        s.fe = C.FE(*pad, nu=O.NU)
        s.act = np.zeros(pad)
        s.act[tuple(slice(0, q) for q in s.N)] = on
        s.node = tuple(np.stack(np.unravel_index(s.used, np.array(s.N) + 1), 0))
        f = np.zeros(s.fe.nshape + (3,))
        f[s.node] = s.live.reshape(-1, 3)
        s.fe.set_bc(f)
        s.mg, s.warm, s.its = M.MG(s.fe), {}, []
        s.P = []
        for k in range(s.F.shape[1]):
            p = np.zeros(s.fe.nshape + (3,))
            p[s.node] = (s.F[:, k] * s.live).reshape(-1, 3)
            s.P.append(p)

    def solve(s, E):
        full = np.zeros(s.act.shape)
        full[tuple(slice(0, q) for q in s.N)][s.on] = E
        s.fe.set_E(np.where(s.act > 0, np.maximum(full, EMIN), 0.0))
        s.mg.setup()
        x, es, work, s.its = np.zeros((3 * len(s.X), len(s.P))), 0.0, [], []
        for k, p in enumerate(s.P):
            u, it, rel = s.mg.solve(p, s.warm.get(k), tol=s.tol, maxit=150)
            if not rel <= s.tol:
                print("  card: case", k, "stopped at", rel, flush=True)
            s.warm[k] = u
            s.its.append(it)
            e = s.fe.aKb(u, u)[tuple(slice(0, q) for q in s.N)][s.on] / (O.E0 * s.hx)
            es = es + e
            work.append(float((p * u).sum()) / (O.E0 * s.hx))
            x[:, k] = u[s.node].ravel() / (O.E0 * s.hx)
        return es, np.array(work), x

    def stress(s, rho, mask, p=8.0, q=0.5):
        """For the last solve: per case the p-norm of the stress in the cells of `mask` (MPa, eased by rho^q so that thin metal does not count as broken), the highest one, and minus the p-norm's slopes by rho directly and by E through the displacements."""
        cut = tuple(slice(0, n) for n in s.N)

        def full(v):
            a = np.zeros(s.act.shape)
            a[cut][s.on] = v
            return a
        r, m, out = np.maximum(full(rho), 1e-3), full(mask) > 0, []
        for k in range(len(s.P)):
            u = s.warm[k]
            vm = s.fe.vm(u) / s.hx**2
            a = np.where(m, r**q * vm, 0.0)
            top = a.max()
            pn = top * ((a / top) ** p).sum() ** (1 / p)
            d = np.where(m, (a / pn) ** (p - 1), 0.0)
            lam, _, _ = s.mg.solve(s.fe.stress_rhs(u, d * r**q / s.hx**2), s.warm.get(("adj", k)), tol=1e-4, maxit=150)
            s.warm["adj", k] = lam
            out.append((pn, top, -(d * q * r ** (q - 1) * vm)[cut][s.on], s.fe.aKb(lam, u)[cut][s.on]))
        return out
