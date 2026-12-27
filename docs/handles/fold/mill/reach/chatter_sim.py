"""Milling in time, cutter tip free to swing in x and y: how far it bends, what wall it leaves, and whether the mark of one tooth grows at the next (chatter). Used by reach.py; helix, loss of contact and process damping included. mm, N, s. Needs numba."""
import math

import numba
import numpy as np


@numba.njit(cache=True, fastmath=True)
def mill(k, f, zeta, D, N, helix, ap, dz, w, ae, fz, rpm, ktc, krc, kte, kre, cpd, revs=50, spr=720):
    """w: bending shape at each slice. Returns: wall left proud (mean, worst slice), scatter of the once-per-tooth samples (chatter when over 1 um), largest bend of the tip, mean push square to the wall, mean tangential force. Last 12 turns"""
    nz, step = len(w), spr // N
    fe = math.pi if ae >= D else math.acos(1 - 2 * ae / D)
    m = k / (2 * math.pi * f) ** 2
    c = 2 * zeta * math.sqrt(k * m)
    sub = 1 + int(f * 60 / rpm * 40 / spr)                          # 40 steps a swing at least
    dt = 60 / rpm / spr / sub
    v = math.pi * D * rpm / 60
    last = np.zeros((nz, spr))                                     # n-position left by the last tooth at this angle
    prev = np.zeros((nz, spr))
    x = y = vx = vy = 0.0
    lag = np.empty(nz, np.int64)
    for i in range(nz):
        lag[i] = int(round((i + 0.5) * dz * 2 * math.tan(helix) / D / (2 * math.pi) * spr))
    n0 = (revs - 12) * N
    s1 = s2 = big = push = tang = 0.0
    deep = np.full((2, nz), -1e9)                                  # deepest cut into each wall in this turn
    wall = np.zeros((2, nz))
    x = 1e-3                                                       # a small knock at the start
    y = 1e-3
    for it in range(revs * spr):
        Fx = Fy = 0.0
        for j in range(N):
            for i in range(nz):
                a = (it + j * step - lag[i]) % spr
                ph = 2 * math.pi * a / spr
                sn, cs = math.sin(ph), math.cos(ph)
                n = (x * sn + y * cs) * w[i]                       # outward swing of this slice along the tooth
                if it >= n0 * step and (a == spr // 2 or a == 0):
                    deep[1 if a == 0 else 0, i] = max(deep[1 if a == 0 else 0, i], n)
                if ph < math.pi - fe or ph > math.pi:
                    continue
                h = fz * sn + n - min(last[i, a], prev[i, a] + fz * sn)
                if h > 0:
                    nv = (vx * sn + vy * cs) * w[i]
                    ft = (ktc * h + kte) * dz * w[i]
                    fr = (krc * h + kre + cpd / v * nv) * dz * w[i]
                    Fx += -ft * cs - fr * sn
                    Fy += ft * sn - fr * cs
                    if it >= n0 * step:
                        push += ft / w[i] * sn - fr / w[i] * cs
                        tang += ft / w[i]
                    prev[i, a] = last[i, a]
                    last[i, a] = n
                else:
                    prev[i, a] = last[i, a]
                    last[i, a] = last[i, a] - fz * sn
        for _ in range(sub):
            vx += dt * (Fx - c * vx - k * x) / m
            vy += dt * (Fy - c * vy - k * y) / m
            x += dt * vx
            y += dt * vy
        if abs(x) > 0.5 or abs(y) > 0.5:
            return 9.0, 9.0, 9.0, 0.0, 0.0
        if it >= n0 * step:
            big = max(big, math.hypot(x, y))
            if it % spr == spr - 1:
                wall -= deep
                deep[:] = -1e9
        if it % step == 0 and it // step >= n0:
            s1 += y + x
            s2 += (y + x) ** 2
    q = 12 * N
    worst = 0.0
    for g in range(2 if ae >= D else 1):
        for i in range(nz):
            if abs(wall[g, i] / 12) > abs(worst):
                worst = wall[g, i] / 12
    return worst, math.sqrt(max(0.0, s2 / q - (s1 / q) ** 2)), big, push / (12 * spr), tang / (12 * spr)
