"""TENS-TOPO: the whole bar shaped by an optimiser of our own, on the bodies and loads of the Fusion study (whole/step, whole/setup.json). Half the bar, mirror plane y -0.05. Simulated, for shape: linear, no stress limit.

    python -m docs.tens_topo.whole.wholeopt grid <n>                                  the room in cells of 10.55 / n mm (n 11: 0.96, 15: 0.70, 21: 0.50), once per n
    python -m docs.tens_topo.whole.wholeopt run <name> <grams> <n> [key=value ...]    -> scratch/tens_topo/whole/<name>.npz
    python -m docs.tens_topo.whole.wholeopt weigh <n> <name or STEP or STL> ...       work of the three load cases and the knob's way of any shape, same cells, same loads

What a cutter from above and one from below leave is built in: three numbers per column of cells, metal or not, height of the top, height of the underside. So no undercut and no closed hollow can come up.
Given: mount and open sleeve. Everything else, the tip too, is the optimiser's. Least sum of the three cases' work at a given mass."""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

for _k in ("MKL_NUM_THREADS", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_k, "4")

import numpy as np  # noqa: E402
import scipy.sparse as sp  # noqa: E402

from docs.tens_topo import build as B  # noqa: E402

HERE = B.HERE / "whole"
OUT = B.G.REPO / "scratch/tens_topo/whole"
X0, Y0, Z0, Z1, LY = B.X0, B.YM, B.ZB, B.ZT, 10.55               # the held side face y 10.5 lies on a plane of nodes
E0, NU, EMIN, RHO = 71700.0, 0.33, 1e-6, 2.81e-3
SET = dict(steps=70, rp=3.5, rh=4.0, pen=3.0, start=0.85, move=0.15, beta=16.0, thin=4.0, power=0.35, hard=0.4, card=0, stress=0.0, round=0.0, tip=0)      # rp, rh: mm over which metal-or-not and the two heights are averaged; thin: least height of metal, mm; stress: weight of the stress term beside the work (card only); hard: part of the run after which the outline is sharpened; round: see behind(); tip: 1 holds Fusion's tip B (tipkept.py) and shapes only what is behind it


def cube(hx, hz):
    """Stiffness of a box hx * hx * hz, E = 1."""
    C = np.zeros((6, 6))
    C[:3, :3] = NU
    C[range(3), range(3)] = 1 - NU
    C[range(3, 6), range(3, 6)] = (1 - 2 * NU) / 2
    C /= (1 + NU) * (1 - 2 * NU)
    c = np.array(CORNER) * 2.0 - 1
    K, g, h = np.zeros((24, 24)), 1 / np.sqrt(3), np.array([hx, hx, hz])
    for q in np.array(np.meshgrid(*[[-g, g]] * 3)).reshape(3, -1).T:
        n = np.stack([c[:, i] * np.prod([1 + c[:, j] * q[j] for j in range(3) if j != i], axis=0) / 8 for i in range(3)], 1) * 2 / h
        b = np.zeros((6, 24))
        for i in range(3):
            b[i, i::3] = n[:, i]
        for k, (i, j) in enumerate(((0, 1), (1, 2), (2, 0))):
            b[3 + k, i::3], b[3 + k, j::3] = n[:, j], n[:, i]
        K += b.T @ C @ b * h.prod() / 8
    return (K + K.T) / 2


CORNER = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]


def axes(n):
    """Cell sizes, counts and centres. n 11 and 15: cells as high as fits 14 mm; any other n: cubes, laid so that the sleeve's top, z 19, is a plane of nodes."""
    hx = LY / n
    nz = {11: 14, 15: 21}.get(n)
    if nz:
        hz, z0 = (Z1 - Z0) / nz, Z0
    else:
        hz, z0 = hx, 19 - round((19 - Z0) / hx) * hx
        nz = int(np.ceil((Z1 - z0) / hz - 0.1))
    nx, ny = int(np.ceil((B.X1 - X0) / hx)), int(np.ceil((B.YB - Y0) / hx))
    return hx, hz, (nx, ny, nz), [X0 + hx * (np.arange(nx) + 0.5), Y0 + hx * (np.arange(ny) + 0.5), z0 + hz * (np.arange(nz) + 0.5)]


def share(m, n):
    """Part of each cell that a closed surface fills: 2 x 2 x 2 points, each softened over its own eighth."""
    from docs.tens_topo.check import signed
    hx, hz, N, a = axes(n)
    out = np.zeros(N)
    lo, hi = m.bounds
    i = [np.flatnonzero((q > lo[k] - hx) & (q < hi[k] + hx)) for k, q in enumerate(a)]
    G = np.stack(np.meshgrid(*[q[j] for q, j in zip(a, i)], indexing="ij"), -1)
    c = G.reshape(-1, 3)
    mid = signed(m, c)
    v, edge = (mid < 0).astype(float), abs(mid) < 0.9 * max(hx, hz)      # only cells the surface may cross are looked at closer
    q = 0
    for d in np.array(np.meshgrid(*[[-0.25, 0.25]] * 3)).reshape(3, -1).T:
        q = q + np.clip(0.5 - signed(m, c[edge] + d * [hx, hx, hz]) / (0.5 * hx), 0, 1)
    v[edge] = q / 8
    out[np.ix_(*i)] = v.reshape(G.shape[:3])
    return out


def grid(n):
    from docs.tens_topo import check as C
    old, B.STEP = B.STEP, HERE / "step"
    try:
        one = lambda q: share(C.surface(q), n)  # noqa: E731
        keep = np.maximum(one("keep_mount"), one("keep_sleeve_left"))
        plug = one("nogo_plug_left")
        no_tip = np.max([plug, *(one(q) for q in ("nogo_bow_body", "nogo_rear_left", "nogo_hole_m3_front", "nogo_hole_m3_rear"))], 0)
        no = np.maximum(no_tip, one("nogo_cable_left"))
    finally:
        B.STEP = old
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT / f"grid_{n}.npz", keep=keep.astype(np.float32), no=no.astype(np.float32), no_tip=no_tip.astype(np.float32), plug=plug.astype(np.float32))
    print("grid", n, [round(q, 3) for q in axes(n)[:2]], keep.shape, "kept mm3, half", round(keep.sum() * axes(n)[0] ** 2 * axes(n)[1]))


def body(n, on, card=0):
    if card:
        from docs.tens_topo.whole.gpubody import GBody
        return GBody(n, on)
    return Body(n, on)


class Body:
    """Cells that may hold metal, their nodes, the hold, the loads, and a direct solve (PARDISO)."""

    def cells(s, n, on):
        s.hx, s.hz, s.N, s.a = axes(n)
        s.cell = s.hx**2 * s.hz
        s.on = on
        c = np.argwhere(on)
        M = np.array(s.N) + 1
        en = np.stack([((c + q) * [M[1] * M[2], M[2], 1]).sum(1) for q in np.array(CORNER)], 1)
        used, en = np.unique(en, return_inverse=True)
        en, s.used = en.reshape(-1, 8), used
        s.X = np.stack(np.unravel_index(used, M), 1) * [s.hx, s.hx, s.hz] + [X0, Y0, s.a[2][0] - s.hz / 2]
        s.dof = (3 * en[:, :, None] + np.arange(3)).reshape(len(en), 24)
        x, y, z = s.X.T
        live = np.ones(3 * len(s.X), bool)
        live[3 * np.flatnonzero(abs(y - Y0) < 1e-6) + 1] = False                                                      # mirror plane
        held = (abs(y - 10.5) < 1e-6) & (x < -229.5) & (z > 13.4) & (z < 22.1)                                            # the flat side face the handle holds (read from keep_mount)
        live[(3 * np.flatnonzero(held)[:, None] + np.arange(3)).ravel()] = False
        s.live = live
        s.F = s.loads()

    def __init__(s, n, on):
        from pypardiso import PyPardisoSolver
        s.cells(n, on)
        live, idx = s.live, np.cumsum(s.live) - 1
        s.ke = cube(s.hx, s.hz)
        a, b = np.triu_indices(24)
        I, J = s.dof[:, a], s.dof[:, b]
        ok = (live[I] & live[J]).ravel()
        I, J = idx[I].ravel()[ok], idx[J].ravel()[ok]
        nn = int(live.sum())
        code = np.minimum(I, J).astype(np.int64) * nn + np.maximum(I, J)
        del I, J
        u, at = np.unique(code, return_inverse=True)
        del code
        s.at, s.ok, s.val = at.astype(np.int32), ok, s.ke[a, b]
        s.K = sp.csr_matrix((np.ones(len(u)), (u % nn).astype(np.int32), np.r_[0, np.cumsum(np.bincount(u // nn, minlength=nn))]), shape=(nn, nn))
        s.sol = PyPardisoSolver(mtype=2)

    def loads(s, share=None):
        """Each push spread over its nodes so that force and moment are exact on any grid; share: how much each node may take (surface round it), else all the same."""
        J = json.loads((HERE / "setup.json").read_text(encoding="utf-8"))
        L = [q["left"] for q in J["load_cases_N"].values()]
        u = np.array(L[0]["wall"][:2]) / np.hypot(*L[0]["wall"][:2])
        d, z = s.X[:, :2] - B.S, s.X[:, 2]
        r, f = np.hypot(*d.T), d @ u
        t = 0.75 * s.hx
        from docs.tens_topo import tip as T
        arm = T.loads(5050, 0)[1]
        sets = dict(wall=((abs(r - 6.7) < t) & (f > 0) & (z > 13.9) & (z < 18.1), [*B.S, T.Z_WALL]), foot=((abs(z - 19) < 1e-6) & (f > 0) & (r > 7.1 - t) & (r < 8.3 + 0.3 * s.hx), [*(B.S + arm * u), 19.0]), seat=((z > 9.5) & (z < 12.1) & (r < 7.6) & (r > 2.9), [*B.S, 10.4]))
        F = np.zeros((3 * len(s.X), len(L)))
        for k, (m, c) in sets.items():
            i = np.flatnonzero(m if share is None else m & (share > 0))
            v = np.repeat(np.ones(len(i)) if share is None else share[i], 3)
            q = s.X[i] - c
            A = np.zeros((6, 3 * len(i)))                        # force and moment about c of unit pushes
            for j in range(3):
                A[j, j::3] = 1
                e = np.zeros(3)
                e[j] = 1
                A[3:, j::3] = np.cross(q, e).T
            for n, l in enumerate(L):
                F[(3 * i[:, None] + np.arange(3)).ravel(), n] += v * (A.T @ (np.linalg.pinv(A * v @ A.T) @ np.r_[l[k], 0, 0, 0]))
        return F

    def solve(s, E):
        """Work of each cell with E = 1 summed over the cases, work per case, displacements."""
        v = (E0 * E[:, None] * s.val[None]).ravel()[s.ok]
        s.K.data = np.bincount(s.at, v, minlength=s.K.nnz)
        del v
        x = np.zeros((len(s.live), s.F.shape[1]))
        x[s.live] = s.sol.solve(s.K, np.asfortranarray(s.F[s.live]))
        s.sol.free_memory(everything=True)
        q = x[s.dof]
        e = np.stack([(q[:, :, k] @ s.ke * q[:, :, k]).sum(1) for k in range(q.shape[2])], 1) * E0
        return e.sum(1), (e * E[:, None]).sum(0), x

    def knob(s, x):
        """Mean way of the sleeve's upper rim in the three cases, mm."""
        k = (abs(s.X[:, 2] - 19) < 1e-6) & (abs(np.hypot(*(s.X[:, :2] - B.S).T) - 7.4) < 0.9)
        return x.reshape(-1, 3, x.shape[1])[k].mean(0).T


def cone(r, h):
    k = int(r / h)
    i = np.arange(-k, k + 1) * h
    return np.maximum(0, r - np.hypot(i[:, None], i[None]))


def behind(x, y, r):
    """How far (mm, along x) a place lies ahead of the line where the arm may begin, left hand: a round of radius r out of the mount's side, clear of the handle's nose (x -220.8, y 11), then slowly back to the handle's line. Without it the arm hooks behind that nose and leaves a notch. Nothing is asked of the metal ahead of it."""
    x1 = -220.5 - np.sqrt(r * r - (r - 0.5) ** 2) + r             # the round's foremost point
    t = np.clip(np.asarray(y, float) - 10.5, 0, None)
    line = np.where(t < r, x1 - r + np.sqrt(np.maximum(r * r - (r - np.minimum(t, r)) ** 2, 0)), x1 - 0.045 * (t - r) ** 2)
    return np.where(np.asarray(y) > 10.5, x - line, 9.0)


def joined(n, low, top):
    """Behind the held tip: per column the bounds of the top and of the underside, which open up with the way from the tip so that the metal runs on from it; where there must be metal and where none may be."""
    from docs.tens_topo.whole import tipkept as K
    a = axes(n)[3]
    u, hi, lo, wide = K.read(np.stack(np.meshgrid(a[0], a[1], indexing="ij"), -1))
    d = np.maximum(K.UJ - u, 0)
    open_, side = 0.06 * d + 0.022 * d**2, 0.08 * d + 0.055 * d**2
    clip = lambda v: np.clip(v, low, top)  # noqa: E731
    return dict(must=(u <= K.UJ) & (d < 7) & (wide > side + 0.5) | (a[0] > B.CUT)[:, None] & (a[0] < -201.5)[:, None] & (a[1] < 12)[None], never=(u > K.UJ) | ((d < 16) & (wide < -side)), T=(clip(hi - open_), clip(hi + open_)), L=(clip(lo - open_), clip(lo + open_)))


def room(n, round_=0.0, tip=0):
    """Kept share, share the optimiser may fill, and per column the heights between which it is free in one piece."""
    q = dict(np.load(OUT / f"grid_{n}.npz"))                     # read once: unpacking it again for every column took 19 s
    hx, hz, N, a = axes(n)
    keep = q["keep"].astype(float)
    if tip:                                                      # the tip's own cells; the cable's room is in its shape already
        from docs.tens_topo.whole import tipkept as K
        q["no"] = q["no_tip"]
        u, hi, lo, wide = K.read(np.stack(np.meshgrid(a[0], a[1], indexing="ij"), -1))
        z = a[2][None, None]
        fill = np.clip((np.minimum(hi[:, :, None] - z, z - lo[:, :, None])) / hz + 0.5, 0, 1) * (np.clip(wide / hx + 0.5, 0, 1) * (u > K.UJ))[:, :, None]
        keep = np.maximum(keep, np.clip(fill - q["plug"], 0, 1))
    may = np.clip(1 - keep - q["no"], 0, 1)
    may[a[0] < B.CUT] = 0                                        # the mount stays his
    if round_:
        may[(a[0] > -192)[:, None] & (a[1] < 11.5)[None]] = 0       # no link between the hands in front of the trigger: one came up that never grew solid and left two pointed stubs
        may *= np.clip(0.5 + behind(a[0][:, None], a[1][None], round_) / hx, 0, 1)[:, :, None]
    may[may < 0.05] = 0
    top, low = np.full(N[:2], Z1), np.full(N[:2], Z0)
    for i, j in np.argwhere((may > 0).any(2)):
        ok = np.r_[False, may[i, j] + keep[i, j] > 0.3, False].astype(int)
        s, e = np.flatnonzero(np.diff(ok) == 1), np.flatnonzero(np.diff(ok) == -1)
        if not len(s):
            may[i, j] = 0
            continue
        k = np.argmax([keep[i, j, p:r].sum() * 100 + r - p for p, r in zip(s, e)])
        may[i, j, : s[k]] = 0
        may[i, j, e[k]:] = 0
        z0 = a[2][0] - hz / 2
        f = np.r_[0, np.clip(1 - q["no"][i, j], 0, 1), 0]         # heights to the part of a cell that is free, so that they run smoothly from column to column
        low[i, j] = z0 + hz * (s[k] + 1 - f[s[k] + 1] - f[s[k]])
        top[i, j] = z0 + hz * (e[k] - 1 + f[e[k]] + f[e[k] + 1])
    low = np.maximum(low, Z0)
    top = np.maximum(np.minimum(top, Z1), low)
    if round_:                                                   # beside the plates the underside comes down on a slope of 2.5, not as an upright wall: the finished surface cannot follow one there (smooth.py, clear)
        over = np.where((low > Z0 + 1) & (top - low > 2) & (a[1][None] < 14), low + 0.3, -np.inf)
        new, m = low.copy(), int(5 / hx)
        for i in range(-m, m + 1):
            for j in range(0, m + 1):
                q = np.full(N[:2], -np.inf)
                q[max(i, 0):N[0] + min(i, 0), j:] = over[max(-i, 0):N[0] + min(-i, 0), : N[1] - j]
                new = np.maximum(new, q - 2.5 * max(0.0, hx * np.hypot(i, j) - 0.6))
        low = np.minimum(new, np.maximum(top - 1, low))
        may *= np.clip((a[2][None, None] - low[:, :, None]) / hz + 0.5, 0, 1)
    keep[keep < 0.02] = 0
    if tip:
        J = joined(n, low, top)
        may[J["never"]] = 0
        return keep, may, low, top, J
    return keep, may, low, top


def run(name, grams, n, **kw):
    import psutil
    from scipy.signal import fftconvolve
    g = SET | kw
    t0 = time.time()
    keep, may, low, top, *J = room(n, g["round"], g["tip"])
    (Ta, Tb), (La, Lb) = (J[0]["T"], J[0]["L"]) if J else ((low, top), (low, top))
    must = J[0]["must"] & may.any(2) if J else np.zeros(low.shape, bool)
    on = keep + may > 0
    b = body(n, on, g["card"])
    ij = np.argwhere(on)
    col = ij[:, 0] * b.N[1] + ij[:, 1]
    z, k3, m3 = b.a[2][ij[:, 2]], keep[on], may[on]
    dc = may.any(2)                                              # columns to be designed
    solid = keep.sum(2) * b.hz > (1.0 if J else 3.0)
    goal = (grams / RHO / 2 - keep.sum() * b.cell) / b.cell
    nc = b.N[0] * b.N[1]
    take = lambda v: np.bincount(col, v, nc).reshape(b.N[:2])  # noqa: E731
    cv = lambda v, k: fftconvolve(v, k, "same")  # noqa: E731
    Kp, Kh = cone(g["rp"], b.hx), cone(g["rh"], b.hx)
    wp, wh = Kp.sum(), np.maximum(cv(dc * 1.0, Kh), 1e-9)
    d = np.stack([np.full(dc.shape, goal / m3.sum()), np.full(dc.shape, g["start"]), np.full(dc.shape, g["start"])])
    print(name, "cells", len(ij), "unknowns", len(b.F), "aimed g", grams, "set up", round(time.time() - t0), "s", flush=True)

    def shape(d, beta, w):
        q = np.where(dc, cv(np.where(dc, d[0], solid) * 1.0, Kp) / wp, 0)
        th = lambda v: np.tanh(beta * v)  # noqa: E731
        p, dp = (th(.5) + th(q - .5)) / (2 * th(.5)), beta * (1 - th(q - .5) ** 2) / (2 * th(.5))
        s1, s2 = (np.where(dc, cv(np.where(dc, v, 0), Kh) / wh, 0) for v in d[1:])
        span, more = top - low, w - b.hz                         # a soft edge w high: at 1 the last cell is still full
        T, L = Ta + s1 * (Tb - Ta) + (s1 - .5) * more, Lb - s2 * (Lb - La) - (s2 - .5) * more
        mid, need = (T + L) / 2, np.minimum(g["thin"], span) / 2
        slim = T - L < 2 * need
        T, L = np.where(slim, mid + need, T), np.where(slim, mid - need, L)
        up = np.maximum(low - L, 0) - np.maximum(T - top, 0)      # a least wall pushed back into the room
        T, L = np.where(slim, T + up, T), np.where(slim, L + up, L)
        a1, a2 = (T.ravel()[col] - z) / w + .5, (z - L.ravel()[col]) / w + .5      # not yet cut off
        return p, dp, T, L, np.clip(a1, 0, 1), np.clip(a2, 0, 1), (a1 > 0) & (a1 < 1 + 1e-9), (a2 > 0) & (a2 < 1 + 1e-9), (Tb - Ta + more, Lb - La + more), slim

    d[0][must] = 1
    far = (b.a[0][ij[:, 0]] > -226) & (np.hypot(b.a[0][ij[:, 0]] - B.S[0], b.a[1][ij[:, 1]] - B.S[1]) > 9.5)      # the hold's and the pushes' own marks are left out
    if J:                                                        # the held tip's stress is not the arm's to mend
        from docs.tens_topo.tip import U
        far &= (b.a[0][ij[:, 0]] - B.S[0]) * U[0] + (b.a[1][ij[:, 1]] - B.S[1]) * U[1] < -16

    def aim(E, rho, full):
        """Log of the work plus `stress` times the mean log of the stress p-norms, with slopes by E and by rho; without a stress term the plain work."""
        e, work, x = b.solve(E)
        if not (g["stress"] and full):
            return work.sum(), e, 0.0, work, x, []
        q = b.stress(rho, far)
        t = g["stress"] / len(q)
        return np.log(work.sum()) + t * sum(np.log(v[0]) for v in q), e / work.sum() + t * sum(v[3] / v[0] for v in q), t * sum(v[2] / v[0] for v in q), work, x, [v[1] for v in q]

    def slopes(e, more, pen, w, P, Dp, c1, c2, e1, e2, Li, clip=0.0):
        """Work saved and metal spent per unit of each of the three numbers of a column."""
        back = lambda v, K, wt: cv(np.where(dc, take(v), 0) / wt, K)  # noqa: E731
        gs, vs = [], []
        for a, v, K, wt in ((m3 * pen * P ** (pen - 1) * Dp * c1 * c2, m3 * Dp * c1 * c2, Kp, wp), (m3 * P**pen * e1 * c2 * Li[0] / w, m3 * P * e1 * c2 * Li[0] / w, Kh, wh), (m3 * P**pen * c1 * e2 * Li[1] / w, m3 * P * c1 * e2 * Li[1] / w, Kh, wh)):
            gs.append(np.maximum(back(a * e + v * more, K, wt), clip)), vs.append(np.maximum(back(v, K, wt), 0))
        return np.stack(gs), np.stack(vs)

    if g.get("check"):                                           # slopes against finite differences, at a design that is nowhere special
        rng = np.random.default_rng(1)
        d = np.stack([cv(rng.random(dc.shape), cone(4, 1)) for _ in range(3)])
        d = 0.25 + 0.5 * (d - d.min((1, 2), keepdims=True)) / np.ptp(d, (1, 2), keepdims=True)
        w, pen, beta = 2.5, 3.0, 4.0

        def at(d, full=False):
            p, dp, T, L, c1, c2, e1, e2, lift, _ = shape(d, beta, w)
            P, Dp, Li = p.ravel()[col], dp.ravel()[col], [v.ravel()[col] for v in lift]
            j, e, more, *_ = aim(EMIN + k3 + m3 * P**pen * c1 * c2, k3 + m3 * P * c1 * c2, True)
            return (j, (m3 * P * c1 * c2).sum()) + ((slopes(e, more, pen, w, P, Dp, c1, c2, e1, e2, Li, -np.inf),) if full else ())
        _, _, (G, V) = at(d, True)
        for k, what in enumerate(("metal or not", "top", "underside")):
            for t in range(3):
                v = np.zeros_like(d)
                v[k] = np.where(dc, rng.random(dc.shape), 0)
                h = 1e-3
                a, c = at(d + h * v), at(d - h * v)
                print("slope", what, "work", round(-(a[0] - c[0]) / (2 * h) / float((G * v).sum()), 4), "metal", round((a[1] - c[1]) / (2 * h) / float((V * v).sum()), 4), "(1 is right)", flush=True)
        return
    log, steps = [], int(g["steps"])
    for it in range(steps + 1):
        f = it / steps
        pen = min(g["pen"], 1.5 + 6 * f)
        w = b.hz * 1.5 + max(0.0, 5.0 - b.hz * 1.5) * np.clip(1 - (f - .15) / .4, 0, 1)
        beta = 1.0 if f < g["hard"] else g["beta"] ** min(1, (f - g["hard"]) / (.9 - g["hard"]))
        p, dp, T, L, c1, c2, e1, e2, lift, slim = shape(d, beta, w)
        P, Dp, Li = p.ravel()[col], dp.ravel()[col], [v.ravel()[col] for v in lift]
        E = EMIN + k3 + m3 * P**pen * c1 * c2
        rho = k3 + m3 * P * c1 * c2
        _, e, more, work, x, high = aim(E, rho, f >= .25)
        mass = 2 * b.cell * RHO * (k3 + m3 * P * c1 * c2).sum()
        grey = 4 * (m3 * P * (1 - P) * c1 * c2).sum() / goal
        ch = 0.0
        if it < steps:
            G, V = slopes(e, more, pen, w, P, Dp, c1, c2, e1, e2, Li)
            eps = 0.01 * V.max((1, 2), keepdims=True) + 1e-9
            l0, l1 = 1e-12, 1e9
            while l1 / l0 > 1 + 1e-5:
                m = np.sqrt(l0 * l1)
                new = np.clip(d * ((G / m + eps) / (V + eps)) ** g["power"], np.maximum(.001, d - g["move"]), np.minimum(1, d + g["move"]))
                new[0][must] = 1
                new[1:] = np.where(slim, np.maximum(new[1:], d[1:]), new[1:])      # at the least height already
                q = shape(new, beta, w)
                l0, l1 = (m, l1) if (m3 * q[0].ravel()[col] * q[4] * q[5]).sum() > goal else (l0, m)
            ch, d = float(abs(new - d)[:, dc].max()), new
        log.append([it, round(time.time() - t0, 1), *work.round(1).tolist(), round(mass, 2), round(grey, 3), round(ch, 3)])
        if it % 5 == 0 or it == steps:
            print(name, it, "work", work.round(0), "sum", round(work.sum()), "g", round(mass, 1), "grey %", round(100 * grey), "change", round(ch, 2), *(["cells' highest MPa", np.round(high)] if high else []), "|", round(time.time() - t0), "s, peak GB", round(psutil.Process().memory_info().peak_wset / 2**30, 2), flush=True)
            full = np.zeros(b.N)
            full[on] = rho
            np.savez_compressed(OUT / f"{name}.npz", rho=full.astype(np.float32), p=p, T=T, L=L, low=low, top=top, dc=dc, n=n, grams=mass, work=work, knob=b.knob(x), log=np.array(log), d=d, rp=g["rp"], round=g["round"], tip=g["tip"], solid=solid)


def weigh(n, *names, card=0):
    """Any finished shape in the same cells under the same pushes: metal shares from its surface."""
    import trimesh
    from docs.tens_topo import check as C
    keep = room(n)[0]
    for q in names:
        if (OUT / f"{q}.npz").exists():
            rho = np.load(OUT / f"{q}.npz")["rho"].astype(float)
        else:
            f = Path(q)
            if f.suffix.lower() == ".stl":
                m = trimesh.load(str(f))
                m.merge_vertices()
            else:
                old, B.STEP = B.STEP, f.parent
                try:
                    m = C.surface(f.stem)
                finally:
                    B.STEP = old
            if m.bounds[0, 0] > B.X0 + 5 or m.bounds[0, 2] < 5:   # his part's own frame
                m.apply_transform(np.array([*B.AFFINE, 0, 0, 0, 1][:16]).reshape(4, 4))
            rho = share(m, n)
        mm3 = 2 * rho.sum() * axes(n)[0] ** 2 * axes(n)[1]
        on = rho > 0.02
        b = body(n, on | (keep > 0.02), card)
        _, work, x = b.solve(EMIN + np.maximum(rho, 0)[b.on])
        print(Path(q).stem, "n", n, "g", round(mm3 * RHO, 1), "work", work.round(0), "sum", round(work.sum()), "knob mm", b.knob(x).round(3).tolist(), flush=True)


if __name__ == "__main__":
    k, a = sys.argv[1], sys.argv[2:]
    if k == "grid":
        grid(int(a[0]))
    elif k == "weigh":
        weigh(int(a[0]), *[q for q in a[1:] if q != "card=1"], card="card=1" in a)
    else:
        if int(a[2]) > 11 and "card=1" not in a:                                       # measured: n 15 takes 4.3 GB
            from tools.fe.memgate import wait_for_memory
            wait_for_memory({15: 4.5}.get(int(a[2]), 11.0))
        run(a[0], float(a[1]), int(a[2]), **{p: float(v) for p, v in (q.split("=") for q in a[3:])})
