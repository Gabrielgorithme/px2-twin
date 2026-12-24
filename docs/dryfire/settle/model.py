"""DRYFIRE-SETTLE: a second bow model, written without free_check.py / free_tip.py, for the dry-fire load.

What moves (frame B, planar; every side in its own mirrored frame, y outwards; SI inside):

- limb: corotational Euler-Bernoulli beam elements (x, y, angle at each node) with their own mass, from the root junction to
  the clamp; root = rotary spring with draw_force's crown law (moment against angle), junction position fixed.
- tip body: clamps, holder, axle and the 20 mm of limb in the clamp, one rigid body on the last limb node.
- cam: a free rigid body (x, y, angle), held on the axle by a stiff bearing spring. Axle load = that spring's force.
- string and cable: chains of point masses over their WHOLE length, the wrapped part too. A node inside the groove's pitch
  curve is pushed out along the normal (no friction): wrap, lift-off and slack come out of the contact, no tangent point is
  computed. A piece pulls or does nothing, it never pushes.
- both sides of the bow with their own state, joined at the nock; or one side with the nock held on the centre line.

Integration: explicit leapfrog, fixed step. Energy: kinetic + strain + contact + losses counted against the start.
Damping of a cord: 'kv' = a time constant on the cord's mean stretch rate plus a small one on the waves (the meaning of the
older models' 0.05), or 'prony' = Maxwell branches with the same loss at every speed (how HMPE behaves).
The static states are Newton solutions of the same forces. Simulated on assumed inputs."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from numba import njit

NBR = 6  # Maxwell branches


@njit(cache=True, fastmath=False)
def _contact(px, py, cur, i0):
    """Node (cam frame) against a convex pitch curve cur[:, (x, y, nx, ny)]: penetration >= 0, normal, index."""
    n = cur.shape[0]
    i = i0
    d = (px - cur[i, 0])**2 + (py - cur[i, 1])**2
    while True:  # walk to the nearest point
        moved = False
        for st in (16, 1):
            while i + st < n:
                e = (px - cur[i + st, 0])**2 + (py - cur[i + st, 1])**2
                if e >= d:
                    break
                d, i, moved = e, i + st, True
            while i - st >= 0:
                e = (px - cur[i - st, 0])**2 + (py - cur[i - st, 1])**2
                if e >= d:
                    break
                d, i, moved = e, i - st, True
        if not moved:
            break
    if i == 0 or i == n - 1:
        return 0.0, 0.0, 0.0, i
    j = i + 1  # the cell the projection falls in
    if (px - cur[i, 0]) * (cur[i + 1, 0] - cur[i - 1, 0]) + (py - cur[i, 1]) * (cur[i + 1, 1] - cur[i - 1, 1]) < 0.0:
        j = i
    tx, ty = cur[j, 0] - cur[j - 1, 0], cur[j, 1] - cur[j - 1, 1]
    u = ((px - cur[j - 1, 0]) * tx + (py - cur[j - 1, 1]) * ty) / (tx * tx + ty * ty)
    u = min(max(u, 0.0), 1.0)
    nx = cur[j - 1, 2] + u * (cur[j, 2] - cur[j - 1, 2])
    ny = cur[j - 1, 3] + u * (cur[j, 3] - cur[j - 1, 3])
    g = (px - cur[j - 1, 0] - u * tx) * nx + (py - cur[j - 1, 1] - u * ty) * ny
    if g < -3e-3:
        return 0.0, nx, ny, i
    return (-g if g < 0.0 else 0.0), nx, ny, i


@njit(cache=True)
def _interp(x, xs, ys):
    """Linear, the end slopes going on; value and slope."""
    n = len(xs)
    i = min(max(np.searchsorted(xs, x) - 1, 0), n - 2)
    s = (ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i])
    return ys[i] + s * (x - xs[i]), s


@njit(cache=True)
def forces(q, v, p, l0s, l0c, eas, eac, hc, curs, curc, icon, pr_q, branch, tie_y, tie_f, F, T, out):
    """F: generalised forces. T[side, 0/1, piece]: tensions. out: U, dissipated power, axle load per side, limb-end load,
    axle x, y per side. p: scalars and small vectors, laid out in Bow._pack."""
    F[:] = 0.0
    out[:] = 0.0
    ns, nc, nl, nside = int(p[0]), int(p[1]), int(p[2]), int(p[3])
    ei, ea_l, hl, tau_b = p[4], p[5], p[6], p[7]
    jx, jy, th0 = p[8], p[9], p[10]
    dex, dey, dax, day = p[11], p[12], p[13], p[14]  # limb end and axle from the tip body's CoM, tip frame
    cax, cay = p[15], p[16]  # axle from the cam's CoM, cam frame
    asx, asy, acx, acy = p[17], p[18], p[19], p[20]  # anchors from the cam's CoM, cam frame
    pox, poy = p[21], p[22]
    k_pin, c_pin, tau_m, tau_w = p[23], p[24], p[25], p[26]
    nroot = int(p[27])
    prony = p[28] > 0.5
    k_tie_phi, k_tie_x, k_tie_th, soft = p[29], p[30], p[31], p[32]
    mu_b = p[33]
    rth, rm = p[40:40 + nroot], p[40 + nroot:40 + 2 * nroot]
    U = 0.0
    D = 0.0
    nps = 2 * (ns - 1) + 2 * (nc - 1) + 1 + 3 * (nl - 1) + 6
    for k in range(nside):
        sg = 1.0 if k == 0 else -1.0
        o = 3 + k * nps  # 0, 1: nock; 2: bolt
        os_, oc = o, o + 2 * (ns - 1)
        ot0 = oc + 2 * (nc - 1)
        ol = ot0 + 1
        ob = ol + 3 * (nl - 1)
        om = ob + 3
        # bodies
        X, Y, th = q[ob], q[ob + 1], q[ob + 2]
        VX, VY, w = v[ob], v[ob + 1], v[ob + 2]
        c, s = math.cos(th), math.sin(th)
        ex_, ey_ = c * dex - s * dey, s * dex + c * dey
        ax_, ay_ = c * dax - s * day, s * dax + c * day
        Xc, Yc, ph = q[om], q[om + 1], q[om + 2]
        VXc, VYc, wc = v[om], v[om + 1], v[om + 2]
        cc, sc = math.cos(ph), math.sin(ph)
        cx_, cy_ = cc * cax - sc * cay, sc * cax + cc * cay
        # axle spring
        dx, dy = X + ax_ - Xc - cx_, Y + ay_ - Yc - cy_
        dvx, dvy = VX - w * ay_ - VXc + wc * cy_, VY + w * ax_ - VYc - wc * cx_
        fx, fy = k_pin * dx + c_pin * dvx, k_pin * dy + c_pin * dvy  # on the cam
        U += 0.5 * k_pin * (dx * dx + dy * dy)
        D += c_pin * (dvx * dvx + dvy * dvy)
        fp = math.sqrt(fx * fx + fy * fy)
        mb = -mu_b * 3e-3 * fp * math.tanh((wc - w) / 5.0)
        D += -mb * (wc - w)
        F[om] += fx
        F[om + 1] += fy
        F[om + 2] += cx_ * fy - cy_ * fx + mb
        F[ob] -= fx
        F[ob + 1] -= fy
        F[ob + 2] -= ax_ * fy - ay_ * fx + mb
        out[2 + k] = fp
        xa, ya = X + ax_, Y + ay_
        vya, vxa = VY + w * ax_, VX - w * ay_
        out[6 + 2 * k], out[7 + 2 * k] = xa, ya
        # ties to a given path, functions of the axle's y (study: which motion makes the difference)
        if k_tie_phi > 0.0 or k_tie_x > 0.0 or k_tie_th > 0.0:
            fya = fxa = 0.0
            if k_tie_phi > 0.0:
                f0, df = _interp(ya, tie_y, tie_f[0])
                e = ph - f0
                U += 0.5 * k_tie_phi * e * e
                m = -k_tie_phi * e
                F[om + 2] += m
                fya += -m * df
            if k_tie_x > 0.0:
                f0, df = _interp(ya, tie_y, tie_f[1])
                e = xa - f0
                U += 0.5 * k_tie_x * e * e
                m = -k_tie_x * e
                fxa += m
                fya += -m * df
            if k_tie_th > 0.0:
                f0, df = _interp(ya, tie_y, tie_f[2])
                e = th - f0
                U += 0.5 * k_tie_th * e * e
                m = -k_tie_th * e
                F[ob + 2] += m
                fya += -m * df
            F[ob] += fxa
            F[ob + 1] += fya
            F[ob + 2] += ax_ * fya - ay_ * fxa
        # limb
        x1, y1, t1 = jx, jy, q[ot0]
        u1, z1, w1 = 0.0, 0.0, v[ot0]
        i1 = -1
        m0, sm = _interp(t1 - th0, rth, rm)
        F[ot0] -= m0
        # energy of the root spring by its table (trapezes from 0)
        U += _root_u(t1 - th0, rth, rm)
        for e in range(nl):
            if e < nl - 1:
                i2 = ol + 3 * e
                x2, y2, t2, u2, z2, w2 = q[i2], q[i2 + 1], q[i2 + 2], v[i2], v[i2 + 1], v[i2 + 2]
            else:
                i2 = -2
                x2, y2, t2 = X + ex_, Y + ey_, th
                u2, z2, w2 = VX - w * ey_, VY + w * ex_, w
            ddx, ddy = x2 - x1, y2 - y1
            L = math.sqrt(ddx * ddx + ddy * ddy)
            cb, sb = ddx / L, ddy / L
            be = math.atan2(ddy, ddx)
            du, dz = u2 - u1, z2 - z1
            Ld, bd = cb * du + sb * dz, (cb * dz - sb * du) / L
            a1, a2, r1, r2 = t1 - be, t2 - be, w1 - bd, w2 - bd
            kb = ei / hl * (p[36] if k == 1 else 1.0)
            Me1, Me2 = kb * (4 * a1 + 2 * a2), kb * (2 * a1 + 4 * a2)
            Md1, Md2 = kb * tau_b * (4 * r1 + 2 * r2), kb * tau_b * (2 * r1 + 4 * r2)
            N = ea_l * (L - hl) / hl
            Nd = ea_l * 2e-7 * Ld / hl
            U += 0.5 * (Me1 * a1 + Me2 * a2) + 0.5 * N * (L - hl)
            D += Md1 * r1 + Md2 * r2 + Nd * Ld
            M1, M2, Nt = Me1 + Md1, Me2 + Md2, N + Nd
            sh = (M1 + M2) / L
            gx, gy = Nt * cb + sh * sb, Nt * sb - sh * cb
            if i1 == -1:
                F[ot0] -= M1
            else:
                F[i1] += gx
                F[i1 + 1] += gy
                F[i1 + 2] -= M1
            if i2 == -2:
                F[ob] -= gx
                F[ob + 1] -= gy
                F[ob + 2] -= M2 + ex_ * gy - ey_ * gx
                out[4 + k] = math.sqrt(gx * gx + gy * gy)
            else:
                F[i2] -= gx
                F[i2 + 1] -= gy
                F[i2 + 2] -= M2
            i1, x1, y1, t1, u1, z1, w1 = i2, x2, y2, t2, u2, z2, w2
        # cords
        for j in range(2):
            n, l0, ea, on, cur = (ns, l0s, eas, os_, curs) if j == 0 else (nc, l0c, eac, oc, curc)
            anx, any_ = (asx, asy) if j == 0 else (acx, acy)
            anx, any_ = cc * anx - sc * any_, sc * anx + cc * any_
            # mean stretch rate first
            tot = 0.0
            ltot = 0.0
            for it in range(2):
                if j == 0:
                    x1, y1, u1, z1 = q[0], sg * q[1], v[0], sg * v[1]
                else:
                    x1, y1, u1, z1 = pox, poy, 0.0, 0.0
                rate_m = tot / ltot if it else 0.0
                for e in range(n):
                    if e < n - 1:
                        i2 = on + 2 * e
                        x2, y2, u2, z2 = q[i2], q[i2 + 1], v[i2], v[i2 + 1]
                    else:
                        i2 = -2
                        x2, y2, u2, z2 = Xc + anx, Yc + any_, VXc - wc * any_, VYc + wc * anx
                    ddx, ddy = x2 - x1, y2 - y1
                    L = math.sqrt(ddx * ddx + ddy * ddy)
                    cb, sb = ddx / L, ddy / L
                    r = cb * (u2 - u1) + sb * (z2 - z1)
                    if e == 0:  # the knob's support in series with the cable's first piece
                        ea = (eac * soft) if j == 1 else ea
                    elif j == 1:
                        ea = eac
                    if it == 0:
                        tot += r
                        ltot += l0[e]
                    else:
                        eps = (L - l0[e]) / l0[e]
                        el = ea * eps if eps > 0.0 else 0.0
                        if prony:
                            em = pr_q[k, j, e, NBR]  # the cord's own strain: more than eps when it hangs slack
                            t = ea * em
                            U += 0.5 * ea * em * em * l0[e]
                            for b in range(NBR):
                                t += pr_q[k, j, e, b]
                                U += 0.5 * pr_q[k, j, e, b]**2 / (ea * branch[0, b]) * l0[e]
                                D += pr_q[k, j, e, b]**2 / (ea * branch[0, b] * branch[1, b]) * l0[e]
                            t = max(t, 0.0)
                            if tau_w > 0.0 and em <= eps:
                                t2 = max(t + ea * tau_w * r / l0[e], 0.0)
                                D += (t2 - t) * r
                                t = t2
                            el = 0.0
                        else:
                            t = ea * eps + ea * tau_w * r / l0[e] + ea * (tau_m - tau_w) * rate_m
                            t = max(t, 0.0)
                            D += (t - el) * r
                        U += 0.5 * el * eps * l0[e]
                        T[k, j, e] = t
                        fx, fy = t * cb, t * sb
                        if e == 0:
                            if j == 0:
                                F[0] += fx
                                F[1] += sg * fy
                        else:
                            i1 = on + 2 * (e - 1)
                            F[i1] += fx
                            F[i1 + 1] += fy
                        if i2 == -2:
                            F[om] -= fx
                            F[om + 1] -= fy
                            F[om + 2] -= anx * fy - any_ * fx
                        else:
                            F[i2] -= fx
                            F[i2 + 1] -= fy
                            # groove
                            rx, ry = x2 - Xc, y2 - Yc
                            lx, ly = cc * rx + sc * ry, -sc * rx + cc * ry
                            if lx * lx + ly * ly < 2.5e-3:
                                pen, nx, ny, icon[k, j, e] = _contact(lx, ly, cur, icon[k, j, e])
                                if pen > 0.0:
                                    kk = hc * l0[e]
                                    U += 0.5 * kk * pen * pen
                                    wx, wy = kk * pen * (cc * nx - sc * ny), kk * pen * (sc * nx + cc * ny)
                                    F[i2] += wx
                                    F[i2 + 1] += wy
                                    F[om] -= wx
                                    F[om + 1] -= wy
                                    F[om + 2] -= rx * wy - ry * wx
                    x1, y1, u1, z1 = x2, y2, u2, z2
    # bolt: pushed only, stiff nock contact
    if p[34] > 0.0:
        g = q[0] - q[2]
        if g > 0.0:
            fb = p[35] * g
            F[2] += fb
            F[0] -= fb
            U += 0.5 * p[35] * g * g
    if nside == 1:
        U *= 2.0
        D *= 2.0
        F[1] = 0.0
    out[0], out[1] = U, D


@njit(cache=True)
def _root_u(x, xs, ys):
    n = len(xs)
    # integral of the piecewise linear law from xs[-1] to x
    u = 0.0
    if x >= xs[n - 1]:
        s = (ys[n - 1] - ys[n - 2]) / (xs[n - 1] - xs[n - 2])
        d = x - xs[n - 1]
        return ys[n - 1] * d + 0.5 * s * d * d
    i = n - 2
    while i > 0 and xs[i] > x:
        u -= 0.5 * (ys[i] + ys[i + 1]) * (xs[i + 1] - xs[i])
        i -= 1
    s = (ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i])
    yx = ys[i] + s * (x - xs[i])
    return u - 0.5 * (yx + ys[i + 1]) * (xs[i + 1] - x)


@njit(cache=True)
def _branches(q, p, l0s, l0c, eas, eac, pr_q, branch, dt):
    """Maxwell branches driven by the strain of each piece, exact over a step of constant strain rate; a slack piece keeps its
    own length at no tension (it folds, it is not squeezed)."""
    ns, nc, nl, nside = int(p[0]), int(p[1]), int(p[2]), int(p[3])
    nps = 2 * (ns - 1) + 2 * (nc - 1) + 1 + 3 * (nl - 1) + 6
    for k in range(nside):
        sg = 1.0 if k == 0 else -1.0
        o = 3 + k * nps
        om = o + nps - 3
        cc, sc = math.cos(q[om + 2]), math.sin(q[om + 2])
        for j in range(2):
            n, l0, ea, on = (ns, l0s, eas, o) if j == 0 else (nc, l0c, eac, o + 2 * (ns - 1))
            ax, ay = (p[17], p[18]) if j == 0 else (p[19], p[20])
            x1, y1 = (q[0], sg * q[1]) if j == 0 else (p[21], p[22])
            for e in range(n):
                if e < n - 1:
                    x2, y2 = q[on + 2 * e], q[on + 2 * e + 1]
                else:
                    x2, y2 = q[om] + cc * ax - sc * ay, q[om + 1] + sc * ax + cc * ay
                eps = math.sqrt((x2 - x1)**2 + (y2 - y1)**2) / l0[e] - 1.0
                eb = ea * (p[32] if (j == 1 and e == 0) else 1.0)
                old = pr_q[k, j, e, NBR]
                q0, g = 0.0, eb  # tension at the end of the step = q0 + g * strain
                for b in range(NBR):
                    a = dt / branch[1, b]
                    f = math.exp(-a)
                    c = eb * branch[0, b] * (1.0 - f) / a
                    q0 += pr_q[k, j, e, b] * f - c * old
                    g += c
                em = eps if q0 + g * eps > 0.0 else -q0 / g  # slack: the strain at which it pulls nothing
                for b in range(NBR):
                    a = dt / branch[1, b]
                    f = math.exp(-a)
                    pr_q[k, j, e, b] = pr_q[k, j, e, b] * f + eb * branch[0, b] * (1.0 - f) / a * (em - old)
                pr_q[k, j, e, NBR] = em
                x1, y1 = x2, y2


@njit(cache=True)
def march(q, v, minv, p, l0s, l0c, eas, eac, hc, curs, curc, icon, pr_q, branch, tie_y, tie_f, dt, nstep, every, hist, pk, pkt):
    """Leapfrog. hist rows: t, U, KE, loss, nock x, y, bolt v, then per side Ts knob, Ts cam, Tp nock, Tp cam, axle load,
    limb end load, axle x, y, phi, tip angle, mean Ts, mean Tp. pk: peaks per side of the first six and of the means."""
    nq = len(q)
    ns, nc = int(p[0]), int(p[1])
    F = np.zeros(nq)
    n_max = max(ns, nc)
    T = np.zeros((2, 2, n_max))
    out = np.zeros(12)
    nside = int(p[3])
    prony = p[28] > 0.5
    if prony:
        _branches(q, p, l0s, l0c, eas, eac, pr_q, branch, dt)  # for the strains; the branches start relaxed
        pr_q[:, :, :, :NBR] = 0.0
    loss = 0.0
    nps = (nq - 3) // nside
    row = 0
    vh = v.copy()
    val = np.zeros(8)
    half = 2.0 if nside == 1 else 1.0
    dl = 0.0
    for it in range(nstep + 1):
        forces(q, vh, p, l0s, l0c, eas, eac, hc, curs, curc, icon, pr_q, branch, tie_y, tie_f, F, T, out)
        a_dt = dt if it > 0 else 0.5 * dt
        ke = 0.0
        for i in range(nq):
            vn = vh[i] + a_dt * F[i] * minv[i]
            if minv[i] > 0.0:
                vm = 0.5 * (vh[i] + vn) if it > 0 else v[i]
                ke += 0.5 * vm * vm / minv[i]
            vh[i] = vn
        loss += 0.5 * dt * (out[1] + dl) if it > 0 else 0.0
        dl = out[1]
        t = it * dt
        for k in range(nside):
            ms = mp = lt = 0.0
            for e in range(nc):
                ms += T[k, 1, e] * l0c[e]
                lt += l0c[e]
            ms /= lt
            lt = 0.0
            for e in range(ns):
                mp += T[k, 0, e] * l0s[e]
                lt += l0s[e]
            mp /= lt
            val[0], val[1], val[2], val[3] = T[k, 1, 0], T[k, 1, nc - 1], T[k, 0, 0], T[k, 0, ns - 1]
            val[4], val[5], val[6], val[7] = out[2 + k], out[4 + k], ms, mp
            for m in range(8):
                if val[m] > pk[k, m]:
                    pk[k, m], pkt[k, m] = val[m], t
            if it % every == 0 and row < hist.shape[0]:
                b = 7 + 12 * k
                om = 3 + (k + 1) * nps - 3
                hist[row, b:b + 6] = val[:6]
                hist[row, b + 6], hist[row, b + 7] = out[6 + 2 * k], out[7 + 2 * k]
                hist[row, b + 8], hist[row, b + 9] = q[om + 2], q[om - 1]
                hist[row, b + 10], hist[row, b + 11] = ms, mp
        if it % every == 0 and row < hist.shape[0]:
            hist[row, 0], hist[row, 1], hist[row, 2], hist[row, 3] = t, out[0], ke * half, loss
            hist[row, 4], hist[row, 5], hist[row, 6] = q[0], q[1], vh[2]
            row += 1
        for i in range(nq):
            q[i] += dt * vh[i]
        if prony:
            _branches(q, p, l0s, l0c, eas, eac, pr_q, branch, dt)
        if not (abs(vh[0]) < 1e4):
            return row
    v[:] = vh
    return row


@dataclass
class Opt:
    h_cord: float = 2.5e-3  # piece of string and cable, m
    n_limb: int = 24
    dt: float = 0.05e-6
    nside: int = 1
    damping: str = "kv"
    tau_m: float | None = None  # s; None: zeta's meaning in the older models, times zeta / 0.05
    zeta: float = 0.05
    tau_w: float = 3e-7
    eta: float = 0.05  # 'prony': loss factor
    eta_limb: float = 0.0206  # at 320 Hz
    k_pin: float = 1.0e8
    hc: float = 5.0e10  # groove contact, N/m per m of cord
    mu_bearing: float = 0.0025
    ea: float = 312.8e3
    split: tuple = (170.2 / 222.5, 238.3 / 222.5)  # string 10, cable 14 strands (data/string_spec.json)
    bolt_kg: float = 0.0
    limb_rho: float = 1.0  # factor on the limb's mass; the rest goes on the tip as `tip_add_kg` if asked
    tip_add_kg: float = 0.0
    ei2: float = 1.0  # stiffness factor of the second side's limb (two sides only)
    cam: tuple | None = None  # (mass kg, inertia about the axle kg m2, CoM x, y from the axle m); None: the build's
    string_uniform: bool = False  # True: the older models' uniform string mass
    tie_phi: float = 0.0
    tie_x: float = 0.0
    tie_th: float = 0.0
    k_post: float = 0.0  # N/m, stiffness of what holds the cable's fixed end; 0: rigid
    dl_string: float = 0.0  # string half made longer, m
    dl_cable: float = 0.0
    nock_add_kg: float = 0.0  # weight tied on the string's middle
    prony_lo_s: float = 2e-7
    prony_hi_s: float = 2e-1


def curve(poly: tuple) -> np.ndarray:
    """Pitch curve of a groove: points and outward normals from the export's points and piece directions, m."""
    p, t = np.asarray(poly[0], float), np.asarray(poly[2], float)
    t = np.vstack([t[:1], t[1:] + t[:-1], t[-1:]])
    t /= np.hypot(t[:, 0], t[:, 1])[:, None]
    n = np.c_[t[:, 1], -t[:, 0]]
    if ((p - p.mean(axis=0)) * n).sum() < 0:
        n = -n
    return np.c_[p * 1e-3, n]


OMEGA_STOP = 5.2e3  # rad/s: the cable's pull in the dry fire rises and falls in about 0.6 ms


def maxwell(eta: float, lo: float, hi: float) -> tuple[np.ndarray, float]:
    """Branch stiffnesses (share of the slow EA) and times for a loss factor eta that is flat between 1/hi and 1/lo rad/s,
    and the ratio of the stiffness at OMEGA_STOP to the slow one. Loss over stiffness is eta at OMEGA_STOP."""
    tau = np.geomspace(lo, hi, NBR)
    a = OMEGA_STOP * tau
    los, sto = (a / (1 + a * a)).sum(), (a * a / (1 + a * a)).sum()
    if eta * sto >= 0.35 * los:
        raise ValueError(f"loss factor {eta} too high for branches over {lo:g} to {hi:g} s")
    g = eta / (los - eta * sto)
    return np.vstack([np.full(NBR, g), tau]), 1.0 + g * sto


class Bow:
    """``c``: the build's data (cam grooves, limb, masses, latched pose), read from a case of docs.dryfire.sign."""

    def __init__(self, ft: dict, opt: Opt):
        self.o = o = opt
        fam, lim, mm = ft["setup"].family, ft["limb"], ft["setup"].mass_model
        pr, b = ft["probe"], fam.bodies
        self.probe = pr
        self.curs, self.curc = curve(ft["polys"][0]), curve(ft["polys"][1])
        self.branch, ratio_dyn = maxwell(o.eta, o.prony_lo_s, o.prony_hi_s)
        ea = o.ea / (ratio_dyn if o.damping == "prony" else 1.0)  # o.ea is the stiffness at the stop's speed
        eas, eac = ea * o.split[0], ea * o.split[1]
        # cam
        m_cam, i_ax, gx, gy = o.cam or (b["cam_kg"], b["cam_I_axle_kgm2"], *b["cam_com_m"])
        i_cam = i_ax - m_cam * (gx * gx + gy * gy)
        self.g = np.array([gx, gy])
        self.kcs, self.kcc = (a - np.r_[self.g, 0.0, 0.0] for a in (self.curs, self.curc))  # from the cam's CoM
        # limb and tip body
        self.nl = nl = o.n_limb
        sj = float(lim["s_arr"][0]) * 1e-3
        lfree = lim["lfree"] * 1e-3
        hl = (lfree - sj) / nl
        rho = float(mm.v("limb_free_mass_per_side")) * 1e-3 / lfree * o.limb_rho
        t2 = (lim["t"] * 1e-3)**2 / 12.0
        aoff = np.array(lim["ax_off"]) * 1e-3
        k_r = float(mm.v("tip_rest_radius_of_gyration")) * 1e-3
        l_r = float(mm.v("limb_tip_rigid_length")) * 1e-3
        parts = [(b["tip_rest_kg"] + o.tip_add_kg, np.array(b["tip_rest_com_m"]) + aoff, k_r**2),
                 (b["limb_tip_rigid_kg"], np.array(b["limb_tip_rigid_com_m"]) + aoff, l_r**2 / 12.0 + t2),
                 (0.5 * rho * hl, np.zeros(2), hl**2 / 39.0 + t2)]
        mb = sum(m for m, _, _ in parts)
        com = sum(m * r for m, r, _ in parts) / mb
        ib = sum(m * (k2 + ((r - com)**2).sum()) for m, r, k2 in parts)
        self.com, self.aoff = com, aoff
        # cords: pieces, masses
        lat = ft["latched"]
        self.L0s = fam.Lp * 1e-3 / (1.0 + lat["Tp"] / eas) + o.dl_string
        self.L0c = fam.Ls * 1e-3 / (1.0 + lat["Ts"] / eac) + o.dl_cable
        ky, r = (a * 1e-3 for a in ft["nut_kink"])
        ux, uy = -pr["u_primary"][0], -pr["u_primary"][1]
        al = math.atan2(ux, uy)
        path, y_c = ky + r * al - r * math.tan(al / 2), ky + r * math.tan(al / 2)  # path to the corner of the two straight runs
        d = (y_c - path) / (1.0 - uy)
        self.hold = np.array([pr["string_x_B"] * 1e-3 + d * ux, y_c + d * uy])  # a point on the leg with the true path length
        first = self.hold[1] / (1.0 + lat["Tp"] / eas)
        self.ns = ns = 1 + int(round((self.L0s - first) / o.h_cord))
        self.nc = nc = int(round(self.L0c / o.h_cord))
        self.l0s = np.r_[first, np.full(ns - 1, (self.L0s - first) / (ns - 1))]
        self.l0c = np.full(nc, self.L0c / nc)
        if o.string_uniform:
            dens = np.full(ns, float(mm.v("string_primary_linear_density")) * 1e-3)
        else:  # data/string_spec.json: served 50 mm each side of the centre and from 127 mm on, bare between
            e = np.r_[0.0, np.cumsum(self.l0s)]
            bare = np.clip(np.minimum(e[1:], 0.127) - np.maximum(e[:-1], 0.050), 0.0, None) / self.l0s
            dens = (5.821 * (1 - bare) + 2.221 * bare) * 1e-3
        ms, mc = dens * self.l0s, np.full(nc, float(mm.v("string_secondary_linear_density")) * 1e-3) * self.l0c
        self.string_kg, self.cable_kg = ms.sum(), mc.sum()
        for m_half, p0 in ((ms[-1] / 2, self.curs[0, :2]), (mc[-1] / 2, self.curc[0, :2])):  # the eyes' half piece turns with the cam
            i_cam += m_half * ((p0 - self.g)**2).sum()
            m_cam += m_half
        nps = 2 * (ns - 1) + 2 * (nc - 1) + 1 + 3 * (nl - 1) + 6
        self.nps, self.nq = nps, 3 + o.nside * nps
        m = np.zeros(self.nq)
        m[0] = m[1] = ms[0] / 2 * o.nside + o.nock_add_kg / (2.0 if o.nside == 1 else 1.0)
        m[2] = o.bolt_kg / (2.0 if o.nside == 1 else 1.0)
        side = np.r_[np.repeat((ms[1:] + ms[:-1]) / 2, 2), np.repeat((mc[1:] + mc[:-1]) / 2, 2),
                     rho * hl * (0.5 * (hl**2 / 39.0 + t2) + 0.0) + rho * sj**3 / 3.0,
                     np.tile([rho * hl, rho * hl, rho * hl * (hl**2 / 39.0 + t2)], nl - 1), mb, mb, ib, m_cam, m_cam, i_cam]
        for k in range(o.nside):
            m[3 + k * nps:3 + (k + 1) * nps] = side
        self.m = m
        self.minv = np.where(m > 0, 1.0 / np.where(m > 0, m, 1.0), 0.0)
        if o.nside == 1:
            self.minv[1] = 0.0
        # the older models' damping as a time constant: c / k of the bow's mass on the two cords in series at brace
        ratio = float(fam.Ts[0] / fam.Tp[0])
        k0 = o.ea / (fam.Lp + ratio**2 * fam.Ls) * 1e3
        mu0 = float(sum(np.asarray(v, float)[0] for v in fam.mu_beta_terms.values())) * 1e-3
        self.tau_m = o.tau_m if o.tau_m is not None else o.zeta * math.sqrt(2.0 * mu0 / k0)
        th, mo = lim["root"][:2]
        th0 = float(lim["th0"])
        w = float(np.mean(lim["root"][3]))
        c, s = math.cos(th0), math.sin(th0)
        jx, jy = lim["clamp"][0] * 1e-3 + c * sj - s * w, lim["clamp"][1] * 1e-3 + s * sj + c * w
        k_post = o.k_post / (ratio_dyn if o.damping == "prony" else 1.0)  # the branches stiffen the whole first piece: back to k_post at the stop
        p = np.zeros(40 + 2 * len(th))
        p[:40] = [ns, nc, nl, o.nside, lim["ei"] * 1e-6, lim["ea"], hl, o.eta_limb / (2 * math.pi * 320.0), jx, jy, th0,
                  *(-com), *(aoff - com), *(-self.g), *(self.curs[0, :2] - self.g), *(self.curc[0, :2] - self.g),
                  *(np.array(fam.secondary_post) * 1e-3), o.k_pin, 2 * 0.02 * math.sqrt(o.k_pin * m_cam), self.tau_m, o.tau_w,
                  len(th), float(o.damping == "prony"), o.tie_phi, o.tie_x, o.tie_th, 1.0 / (1.0 + (ea * o.split[1] / (self.l0c[0] * k_post) if o.k_post else 0.0)), o.mu_bearing,
                  float(o.bolt_kg > 0), 2.0e7, o.ei2, 0, 0, 0]
        p[40:40 + len(th)], p[40 + len(th):] = th, mo
        self.p, self.eas, self.eac = p, eas, eac
        self.icon = np.zeros((2, 2, max(ns, nc)), np.int64)
        self.tie_y, self.tie_f = np.array([0.0, 1.0]), np.zeros((3, 2))

    # --- static states ---------------------------------------------------------------------------------------------
    def _path(self, start: np.ndarray, cur: np.ndarray, tang: np.ndarray, axle: np.ndarray, phi: float, l0: np.ndarray) -> np.ndarray:
        """Nodes at equal strain along the straight run to the tangent point and then round the groove to its anchor."""
        c, s = math.cos(phi), math.sin(phi)
        R = np.array([[c, -s], [s, c]])
        i = int(np.argmin(((cur[:, :2] - R.T @ (tang - axle))**2).sum(axis=1)))
        pts = np.vstack([start, axle + cur[i::-1, :2] @ R.T])
        a = np.r_[0.0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
        x = np.r_[0.0, np.cumsum(l0)] * a[-1] / l0.sum()
        return np.c_[np.interp(x, a, pts[:, 0]), np.interp(x, a, pts[:, 1])]

    def guess(self) -> np.ndarray:
        """The latched state from draw_force's pose, as a first guess only."""
        pr, q = self.probe, np.zeros(self.nq)
        ax, phi, th = np.array(pr["axle_xy"]) * 1e-3, math.radians(pr["phi_deg"]), math.radians(pr["tip_deg"])
        c, s = math.cos(th), math.sin(th)
        R = np.array([[c, -s], [s, c]])
        end = ax - R @ self.aoff
        lim = np.array(pr["limb_xy"])[-31:] * 1e-3
        u = np.linspace(0, 1, self.nl + 1)
        jx = self.p[8:10]
        X = np.c_[np.interp(u, np.linspace(0, 1, 31), lim[:, 0]), np.interp(u, np.linspace(0, 1, 31), lim[:, 1])]
        X += (1 - u)[:, None] * (jx - X[0]) + u[:, None] * (end - X[-1])
        t = np.arctan2(np.gradient(X[:, 1]), np.gradient(X[:, 0]))
        S = self._path(self.hold, self.curs, np.array(pr["primary_tangent_xy"]) * 1e-3, ax, phi, self.l0s[1:])
        C = self._path(self.p[21:23], self.curc, np.array(pr["secondary_tangent_xy"]) * 1e-3, ax, phi, self.l0c)
        cp, sp = math.cos(phi), math.sin(phi)
        side = np.r_[S[:-1].ravel(), C[1:-1].ravel(), t[0], np.c_[X[1:-1], t[1:-1]].ravel(), end + R @ self.com, th,
                     ax + np.array([[cp, -sp], [sp, cp]]) @ self.g, phi]
        q[0] = q[2] = self.hold[0]
        for k in range(self.o.nside):
            q[3 + k * self.nps:3 + (k + 1) * self.nps] = side
        return q

    def f(self, q: np.ndarray, v: np.ndarray | None = None) -> tuple:
        p = self.p.copy()
        p[28] = 0.0  # at rest the branches are relaxed: plain elastic cords
        F, T, out = np.zeros(self.nq), np.zeros((2, 2, max(self.ns, self.nc))), np.zeros(12)
        forces(q, np.zeros(self.nq) if v is None else v, p, self.l0s, self.l0c, self.eas, self.eac, self.o.hc, self.kcs,
               self.kcc, self.icon, np.zeros((2, 2, max(self.ns, self.nc), NBR + 1)), self.branch, self.tie_y, self.tie_f, F, T, out)
        return F, T, out

    def seat(self, q: np.ndarray) -> None:
        """First nearest-point index of every node on its groove."""
        for k in range(self.o.nside):
            o = 3 + k * self.nps
            om = o + self.nps - 3
            c, s = math.cos(q[om + 2]), math.sin(q[om + 2])
            for j, (n, on, cur) in enumerate(((self.ns, o, self.curs), (self.nc, o + 2 * (self.ns - 1), self.curc))):
                P = q[on:on + 2 * (n - 1)].reshape(-1, 2) - q[om:om + 2]
                P = P @ np.array([[c, -s], [s, c]]) + self.g  # cam frame from the axle
                d = ((P[:, None, 0] - cur[None, ::8, 0])**2 + (P[:, None, 1] - cur[None, ::8, 1])**2)
                self.icon[k, j, :n - 1] = 8 * d.argmin(axis=1)

    def solve(self, q: np.ndarray, held: list[int], tol: float = 1e-4, itmax: int = 200) -> np.ndarray:
        """Newton (Levenberg) on the forces with the entries ``held`` fixed; all ties and speeds off."""
        q = q.copy()
        self.seat(q)
        fixed = set(held) | {2}
        if self.o.nside == 1:
            fixed.add(1)
        idx = np.array([i for i in range(self.nq) if i not in fixed])
        lam, h = 1.0, 1e-8
        F, _, out = self.f(q)
        F, U = F[idx], out[0]
        two = 2.0 if self.o.nside == 1 else 1.0
        self.trace = []
        for self.it in range(itmax):
            J = np.empty((len(idx), len(idx)))
            self.seat(q)
            for a, i in enumerate(idx):
                x = q[i]
                q[i] = x + h
                fp = self.f(q)[0][idx]
                q[i] = x - h
                J[:, a] = (fp - self.f(q)[0][idx]) / (2 * h)
                q[i] = x
            K = -0.5 * (J + J.T)
            D = np.abs(np.diag(K)) + 1e4
            for _ in range(40):
                try:
                    dq = np.linalg.solve(K + np.diag(lam * D), F)
                except np.linalg.LinAlgError:
                    lam = max(lam, 1e-9) * 5
                    continue
                pred = two * float(F @ dq)
                qn = q.copy()
                qn[idx] += dq
                if pred > 0 and np.abs(dq).max() < 5e-3:
                    self.seat(qn)
                    Fn, _, out = self.f(qn)
                    if out[0] < U - 1e-4 * pred + 1e-15 or (np.abs(Fn[idx]).max() < 0.5 * np.abs(F).max() and np.abs(F).max() < 5.0):
                        q, F, U, lam = qn, Fn[idx], out[0], lam * 0.1
                        break
                lam = max(lam, 1e-9) * 5
                self.why = (pred, float(np.abs(dq).max()), U, out[0], float(np.abs(F).max()))
            else:
                break
            self.trace.append((U, float(np.abs(F).max()), lam))
            if np.abs(F).max() < tol:
                break
        self.res = float(np.abs(F).max())
        return q

    def describe(self, q: np.ndarray) -> dict:
        F, T, out = self.f(q)
        o = 3 + self.nps
        return dict(x_mm=q[0] * 1e3, hook_N=-(F[0] + F[3]) * 2, Tp_N=T[0, 0, 5:self.ns].mean(), Tp1_N=T[0, 0, 0],
                    Tp_minmax=(T[0, 0, 1:self.ns].min(), T[0, 0, 1:self.ns].max()), Ts_N=T[0, 1, :self.nc].mean(), U_J=out[0], axle_mm=(out[6:8] * 1e3).tolist(), phi_deg=math.degrees(q[o - 1]),
                    tip_deg=math.degrees(q[o - 4]), axle_N=out[2], res_N=getattr(self, "res", None))

    def held_nut(self) -> list[int]:
        return [0, 1] + [3 + k * self.nps + i for k in range(self.o.nside) for i in (0, 1)]

    # --- time ------------------------------------------------------------------------------------------------------
    def run(self, q: np.ndarray, t_ms: float, every_us: float = 1.0) -> dict:
        o = self.o
        n = int(round(t_ms * 1e-3 / o.dt))
        every = max(1, int(round(every_us * 1e-6 / o.dt)))
        hist = np.zeros((n // every + 2, 7 + 12 * o.nside))
        pk, pkt = np.zeros((2, 8)), np.zeros((2, 8))
        self.seat(q)
        q1, v = q.copy(), np.zeros(self.nq)
        row = march(q1, v, self.minv, self.p, self.l0s, self.l0c, self.eas, self.eac, o.hc, self.kcs, self.kcc, self.icon,
                    np.zeros((2, 2, max(self.ns, self.nc), NBR + 1)), self.branch, self.tie_y, self.tie_f, o.dt, n, every, hist, pk, pkt)
        h = hist[:row]
        e = h[:, 1] + h[:, 2] + h[:, 3]
        names = ("Ts_knob", "Ts_cam", "Tp_nock", "Tp_cam", "axle", "limb_end", "Ts_mean", "Tp_mean")
        return dict(h=h, q=q1, v=v, peak={a: pk[:o.nside, i].tolist() for i, a in enumerate(names)},
                    t_ms={a: (pkt[:o.nside, i] * 1e3).tolist() for i, a in enumerate(names)},
                    E0=float(e[0]), err_J=float(np.abs(e - e[0]).max()), done=row >= n // every)
