"""Milling in time, cutter tip free to swing in x and y: does a mark left by one tooth grow at the next? Used by reach.py; helix, loss of contact and process damping included. mm, N, s."""
import math

import numba
import numpy as np


@numba.njit(cache=True, fastmath=True)
def grows(k, f, zeta, D, N, helix, ap, dz, w, ae, fz, rpm, ktc, krc, kte, kre, cpd, revs=50, spr=720):
    """w: bending shape at each slice. True if the once-per-tooth samples of the wall-side swing scatter by more than 1 um at the end"""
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
    s1 = s2 = 0.0
    x = 1e-3                                                       # a small knock at the start
    y = 1e-3
    for it in range(revs * spr):
        Fx = Fy = 0.0
        for j in range(N):
            for i in range(nz):
                a = (it + j * step - lag[i]) % spr
                ph = 2 * math.pi * a / spr
                if ph < math.pi - fe or ph > math.pi:
                    continue
                sn, cs = math.sin(ph), math.cos(ph)
                n = (x * sn + y * cs) * w[i]                       # outward swing of this slice along the tooth
                h = fz * sn + n - min(last[i, a], prev[i, a] + fz * sn)
                if h > 0:
                    nv = (vx * sn + vy * cs) * w[i]
                    ft = (ktc * h + kte) * dz * w[i]
                    fr = (krc * h + kre + cpd / v * nv) * dz * w[i]
                    Fx += -ft * cs - fr * sn
                    Fy += ft * sn - fr * cs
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
            return True
        if it % step == 0 and it // step >= n0:
            s1 += y + x
            s2 += (y + x) ** 2
    q = 12 * N
    return math.sqrt(max(0.0, s2 / q - (s1 / q) ** 2)) > 1e-3
