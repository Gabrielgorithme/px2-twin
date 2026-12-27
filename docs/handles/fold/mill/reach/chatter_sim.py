"""Milling in time, cutter tip free to swing in x and y: how far it bends, what wall it leaves, and whether the mark of one tooth grows at the next (chatter). Used by reach.py; helix, loss of contact and process damping included. mm, N, s. Needs numba.
Grid: 0.1 mm slices and 2880 steps a turn; at 0.25 and 720 the slices switching on and off made chatter that is not there."""
import math

import numba
import numpy as np


@numba.njit(cache=True, fastmath=True)
def mill(k, f, zeta, D, N, helix, ap, w, a1, a2, ae, fz, rpm, ktc, krc, kte, kre, cpd, revs=36, spr=2880):
    """w: bending shape at each slice; a1, a2: its lever arms to the flutes' root and to the collet. Over the last 12 turns, returns: metal left on the wall (worst slice), cut too deep (worst slice), scatter of the once-per-tooth samples (chatter), largest bend of the tip, mean push square to the wall, mean tangential force, largest moments at the two roots. First number -1: it ran away"""
    nz, step = len(w), spr // N
    dz = ap / nz
    half = spr // 2
    first = 0 if ae >= D else half - int(round(math.acos(1 - 2 * ae / D) / (2 * math.pi) * spr))
    m = k / (2 * math.pi * f) ** 2
    c = 2 * zeta * math.sqrt(k * m)
    sub = 1 + int(f * 60 / rpm * 40 / spr)                          # 40 steps a swing at least
    dt = 60 / rpm / spr / sub
    v = math.pi * D * rpm / 60
    S, C = np.sin(np.arange(spr) * 2 * math.pi / spr), np.cos(np.arange(spr) * 2 * math.pi / spr)
    last = np.zeros((nz, spr))                                     # the surface standing at this angle, seen from the tooth that left it
    lag = np.empty(nz, np.int64)
    for i in range(nz):
        lag[i] = int(round((i + 0.5) * dz * 2 * math.tan(helix) / D / (2 * math.pi) * spr))
    n0 = (revs - 12) * N
    s1 = s2 = big = push = tang = m1 = m2 = vx = vy = 0.0
    deep = np.full((2, nz), -1e9)                                  # deepest cut into each wall in this turn
    wall = np.zeros((2, nz))
    x = y = 1e-3                                                   # a small knock at the start
    for it in range(revs * spr):
        Fx = Fy = px = py = qx = qy = 0.0
        late = it >= n0 * step
        for j in range(N):
            for i in range(nz):
                a = (it + j * step - lag[i]) % spr
                if a > half or a < first:
                    if not (late and a == 0):
                        continue
                sn, cs = S[a], C[a]
                n = (x * sn + y * cs) * w[i]                       # outward swing of this slice along the tooth
                if late and (a == half or a == 0):
                    g = 1 if a == 0 else 0
                    deep[g, i] = max(deep[g, i], n)
                if a < first:
                    continue
                h = fz * sn + n - last[i, a]
                if h > 0:
                    nv = (vx * sn + vy * cs) * w[i]
                    ft = (ktc * h + kte) * dz
                    fr = (krc * h + kre + cpd / v * nv) * dz
                    gx, gy = -ft * cs - fr * sn, ft * sn - fr * cs
                    Fx += gx * w[i]
                    Fy += gy * w[i]
                    if late:
                        push += gy
                        tang += ft
                        px += gx * a1[i]
                        py += gy * a1[i]
                        qx += gx * a2[i]
                        qy += gy * a2[i]
                    last[i, a] = n
                else:
                    last[i, a] = last[i, a] - fz * sn              # missed: the same surface, one feed further on
        for _ in range(sub):
            vx += dt * (Fx - c * vx - k * x) / m
            vy += dt * (Fy - c * vy - k * y) / m
            x += dt * vx
            y += dt * vy
        if abs(x) > 0.5 or abs(y) > 0.5:
            return -1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
        if late:
            big = max(big, math.hypot(x, y))
            m1 = max(m1, math.hypot(px, py))
            m2 = max(m2, math.hypot(qx, qy))
            if it % spr == spr - 1:
                wall -= deep
                deep[:] = -1e9
        if it % step == 0 and it // step >= n0:
            s1 += y + x
            s2 += (y + x) ** 2
    q = 12 * N
    left = over = 0.0
    for g in range(2 if ae >= D else 1):
        for i in range(nz):
            left = max(left, wall[g, i] / 12)
            over = max(over, -wall[g, i] / 12)
    return left, over, math.sqrt(max(0.0, s2 / q - (s1 / q) ** 2)), big, push / (12 * spr), tang / (12 * spr), m1, m2
