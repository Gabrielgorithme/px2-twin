"""STRING-SWING: DRYFIRE-SETTLE's bow model with the bolt guide in the string's way.

`forces`, `_branches` and `march` are docs/dryfire/settle/model.py's with four additions, all on the string:
- a height z for every string node (nock included), so the string can climb the guide's 20 deg slope and has to stretch for it;
- the guide's two 0.66 mm walls and the deck beside it (plates, front lock, stowed carriage) push a string of its served diameter
  along the normal of his CAD's side outline (signed distance on a 0.1 mm grid), with a stiffness, a loss and friction; they stand
  still;
- since DRYFIRE-HITS, with `behind` on (off by default, and then every number is as before): the hinged bolt hold-down arm and what stands
  behind x -180, see docs/dryfire/hits;
- air drag across the string (cylinder, Cd 1.1); gravity.
Since STRING-FRONT a bolt can be shot (`bolt_kg`, 0 by default, and then every number is as before): it pushes along x only, the string's height stays free.
Left out against settle's: the study's ties. Not modelled: the string touching the cams' faces, itself or any other part,
its bending stiffness, a cut or worn string. `check` compares it with settle's own run when all four are off.
Units SI; frame B, z up. Simulated on assumed inputs."""

from __future__ import annotations

import math
from dataclasses import dataclass, fields
from pathlib import Path

import numpy as np
from numba import njit

from docs.dryfire.settle.model import NBR, Bow, Opt, _contact, _interp, _root_u
from px2_twin import cad_outline
from px2_twin.sims.bolt import guide_real

CACHE = Path(__file__).resolve().parents[3] / "scratch" / "settle"
Y_WALL = 3.07e-3  # middle of a wall's top (2.74 to 3.40)
GRID = 1e-4
DEEP = 3e-5  # m: a slack string that turns up more than this inside the guide or deck in one step came in by a way the model has no wall for
DEEP_G = 5e-6  # the same in the cams' far stiffer grooves
Y_DECK = (4.5e-3, 11.5e-3)  # the deck runs from 3.5 to 12.5 each side


@njit(cache=True)
def forces(q, v, p, l0s, l0c, eas, eac, hc, curs, curc, icon, pr_q, branch, gp, stn, sd, drag, F, T, out, gout, sdb, gb, arm, hit, fset, fphi, fq, fv, ff):
    """settle/model.py's forces, line for line, but: the string's nodes carry a height z (after the planar entries of q: nock, then each
    side), so its pieces are straight lines in space; the guide pushes the string; air drags on it; no ties.
    gp: contact on/off, -, -, friction, -, grid x0, z0, step, the cams' z, gravity. stn, one row per place under the string: its y,
    stiffness N/m, loss N s/m, outline number, then the memory of `DEEP` per side. sd: signed distance of the string's centre to an outline less the string's radius.
    gout: force on the string x, z, push, power lost: 0-3 the guide, 4-7 the deck; 8 power lost on the places behind.
    stn[:, 8]: 0 guide or deck, 1 a fixed part behind, 2 the arm; the last two use the outlines sdb on the grid gb (x0, z0, step).
    arm: angle (foot up +), speed, torque from the string, hinge x, z. hit, per place: force on the string x, z, push, where x, z.
    stn[:, 9]: 0, or 1 + the number of the beam that gives way (up and down) under that place, 10: what to add to x to find the place in its shapes: fset (x0, step, force share, energy share), its
    shapes fphi[beam, place, shape], their size and speed fq, fv; ff: the push on each."""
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
    soft = p[32]
    mu_b = p[33]
    rth, rm = p[40:40 + nroot], p[40 + nroot:40 + 2 * nroot]
    U = 0.0
    D = 0.0
    gout[:] = 0.0
    low = np.zeros(max(4, stn.shape[0]))
    hit[:] = 0.0
    arm[2] = 0.0
    ff[:] = 0.0
    ca, sa = math.cos(arm[0]), math.sin(arm[0])
    zc = gp[8]
    iz0 = 3 + nside * (2 * (ns - 1) + 2 * (nc - 1) + 1 + 3 * (nl - 1) + 6)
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
                    h1, g1 = q[iz0], v[iz0]
                else:
                    x1, y1, u1, z1 = pox, poy, 0.0, 0.0
                    h1, g1 = zc, 0.0
                rate_m = tot / ltot if it else 0.0
                izs = iz0 + 1 + k * (ns - 1)
                if it and j == 0:
                    low[:] = 0.0
                for e in range(n):
                    if e < n - 1:
                        i2 = on + 2 * e
                        x2, y2, u2, z2 = q[i2], q[i2 + 1], v[i2], v[i2 + 1]
                        h2, g2 = (q[izs + e], v[izs + e]) if j == 0 else (zc, 0.0)
                    else:
                        i2 = -2
                        x2, y2, u2, z2 = Xc + anx, Yc + any_, VXc - wc * any_, VYc + wc * anx
                        h2, g2 = zc, 0.0
                    ddx, ddy = x2 - x1, y2 - y1
                    ddz = h2 - h1
                    L = math.sqrt(ddx * ddx + ddy * ddy + ddz * ddz)
                    cb, sb, zb = ddx / L, ddy / L, ddz / L
                    r = cb * (u2 - u1) + sb * (z2 - z1) + zb * (g2 - g1)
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
                                F[iz0] += t * zb
                        else:
                            i1 = on + 2 * (e - 1)
                            F[i1] += fx
                            F[i1 + 1] += fy
                            if j == 0:
                                F[izs + e - 1] += t * zb
                        if i2 == -2:
                            F[om] -= fx
                            F[om + 1] -= fy
                            F[om + 2] -= anx * fy - any_ * fx
                        else:
                            F[i2] -= fx
                            F[i2 + 1] -= fy
                            if j == 0:
                                F[izs + e] -= t * zb
                            # groove
                            rx, ry = x2 - Xc, y2 - Yc
                            lx, ly = cc * rx + sc * ry, -sc * rx + cc * ry
                            if lx * lx + ly * ly < 2.5e-3:
                                shut = icon[k, j, e] < 0  # came in from beyond the groove's end or from under it: no push until it has been outside
                                pen, nx, ny, ic = _contact(lx, ly, cur, -1 - icon[k, j, e] if shut else icon[k, j, e])
                                if pen > 0.0:
                                    shut = shut and pen > DEEP_G
                                else:
                                    shut = (nx == 0.0 and ny == 0.0) or (lx - cur[ic, 0]) * nx + (ly - cur[ic, 1]) * ny < -1e-3
                                icon[k, j, e] = -1 - ic if shut else ic
                                if pen > 0.0 and not shut:
                                    kk = hc * l0[e]
                                    U += 0.5 * kk * pen * pen
                                    wx, wy = kk * pen * (cc * nx - sc * ny), kk * pen * (sc * nx + cc * ny)
                                    F[i2] += wx
                                    F[i2 + 1] += wy
                                    F[om] -= wx
                                    F[om + 1] -= wy
                                    F[om + 2] -= rx * wy - ry * wx
                                    if j == 0:  # the groove's sides stop the string's up and down (a pure loss)
                                        cg = 5.8e-3 * l0[e] / 5e-6
                                        F[izs + e] -= cg * g2
                                        D += cg * g2 * g2
                        if j == 0:
                            # air: on the speed across the piece, half to each end
                            wx, wy, wz = 0.5 * (u1 + u2), 0.5 * (z1 + z2), 0.5 * (g1 + g2)
                            al = wx * cb + wy * sb + wz * zb
                            wx, wy, wz = wx - al * cb, wy - al * sb, wz - al * zb
                            cd = drag[e] * math.sqrt(wx * wx + wy * wy + wz * wz)
                            D += cd * (wx * wx + wy * wy + wz * wz)
                            if e == 0:
                                F[0] -= 0.5 * cd * wx
                                F[1] -= 0.5 * sg * cd * wy
                                F[iz0] -= 0.5 * cd * wz
                            else:
                                F[i1] -= 0.5 * cd * wx
                                F[i1 + 1] -= 0.5 * cd * wy
                                F[izs + e - 1] -= 0.5 * cd * wz
                            if i2 != -2:
                                F[i2] -= 0.5 * cd * wx
                                F[i2 + 1] -= 0.5 * cd * wy
                                F[izs + e] -= 0.5 * cd * wz
                            else:
                                D -= 0.5 * cd * (wx * u2 + wy * z2 + wz * g2)  # the eye's half is not applied
                            # what stands under the string (guide's wall, deck): at the point of the string that is over it now
                            for st in range(stn.shape[0] if gp[0] > 0.5 else 0):
                                ys, ks, cs, sf = stn[st, 0], stn[st, 1], stn[st, 2], (sd if stn[st, 8] == 0.0 else sdb)[int(stn[st, 3])]
                                if (y1 - ys) * (y2 - ys) > 0.0 or y1 == y2:
                                    continue
                                a = (ys - y1) / (y2 - y1)
                                kind = stn[st, 8]
                                gx0, gz0, gst = (gp[5], gp[6], gp[7]) if kind == 0.0 else (gb[0], gb[1], gb[2])
                                px, pz = x1 + a * ddx, h1 + a * ddz
                                rax, raz = px - arm[3], pz - arm[4]
                                if kind == 2.0:  # into the arm's own frame
                                    px, pz = arm[3] + ca * rax + sa * raz, arm[4] - sa * rax + ca * raz
                                fl, wv, sl = int(stn[st, 9]) - 1, 0.0, 0.0
                                if fl >= 0:
                                    fg = (px + stn[st, 10] - fset[fl, 0]) / fset[fl, 1]
                                    fi = int(fg)
                                    if fg < 0.0 or fi >= fphi.shape[1] - 1:
                                        fl = -1
                                    else:
                                        fg -= fi
                                        for m in range(fphi.shape[2]):
                                            ph = (1 - fg) * fphi[fl, fi, m] + fg * fphi[fl, fi + 1, m]
                                            pz -= ph * fq[fl, m]
                                            wv += ph * fv[fl, m]
                                            sl += (fphi[fl, fi + 1, m] - fphi[fl, fi, m]) / fset[fl, 1] * fq[fl, m]
                                gi, gj = (px - gx0) / gst, (pz - gz0) / gst
                                ii, jj = int(gi), int(gj)
                                if not (gi > 0.0 and gj > 0.0 and ii < sf.shape[0] - 1 and jj < sf.shape[1] - 1):
                                    continue
                                fa, fb = gi - ii, gj - jj
                                s00, s10, s01, s11 = sf[ii, jj], sf[ii + 1, jj], sf[ii, jj + 1], sf[ii + 1, jj + 1]
                                dist = (1 - fa) * (1 - fb) * s00 + fa * (1 - fb) * s10 + (1 - fa) * fb * s01 + fa * fb * s11
                                if dist >= 0.0:
                                    continue
                                low[st] = min(low[st], dist)
                                if dist < stn[st, 4 + k] - DEEP:  # it slid in sideways: no push until it has been outside
                                    stn[st, 6 + k] = 1.0
                                if stn[st, 6 + k] > 0.5:
                                    continue
                                nx = ((1 - fb) * (s10 - s00) + fb * (s11 - s01)) / gst
                                nz = ((1 - fa) * (s01 - s00) + fa * (s11 - s10)) / gst
                                nx -= sl * nz  # the bent or tilted beam's own slope
                                if kind == 2.0:
                                    nx, nz = ca * nx - sa * nz, sa * nx + ca * nz
                                vx, vz, vy = u1 + a * (u2 - u1), g1 + a * (g2 - g1), z1 + a * (z2 - z1)
                                vz -= wv
                                if kind == 2.0:
                                    vx, vz = vx + arm[1] * raz, vz - arm[1] * rax
                                nyv = -(nx * ddx + nz * ddz) / (y2 - y1) if abs(y2 - y1) > 0.3 * L else 0.0  # the point slides along the string
                                vn = nx * vx + nz * vz + nyv * vy
                                N = -ks * dist
                                Nd = -cs * vn if vn < 0.0 else max(-cs * vn, -N)
                                U += 0.5 * ks * dist * dist
                                N += Nd
                                nn = max(math.sqrt(nx * nx + nz * nz), 1e-9)
                                tx, tz = nz / nn, -nx / nn
                                vt = tx * vx + tz * vz
                                Ff = -gp[3] * N * math.tanh(vt / 0.5)
                                lost = -Nd * vn - Ff * vt
                                D += lost
                                gx, gy, gz = N * nx + Ff * tx, N * nyv, N * nz + Ff * tz
                                if fl >= 0:
                                    for m in range(fphi.shape[2]):
                                        ff[fl, m] -= fset[fl, 2] * gz * ((1 - fg) * fphi[fl, fi, m] + fg * fphi[fl, fi + 1, m])
                                if kind == 0.0:
                                    o4 = 0 if st == 0 else 4
                                    gout[o4] += gx
                                    gout[o4 + 1] += gz
                                    gout[o4 + 2] += N
                                    gout[o4 + 3] += lost
                                else:
                                    gout[8] += lost
                                    if kind == 2.0:
                                        arm[2] += raz * gx - rax * gz
                                hit[st, 0] += gx
                                hit[st, 1] += gz
                                hit[st, 2] += N
                                hit[st, 3], hit[st, 4] = x1 + a * ddx, h1 + a * ddz
                                if e == 0:
                                    F[0] += (1 - a) * gx
                                    F[1] += sg * (1 - a) * gy
                                    F[iz0] += (1 - a) * gz
                                else:
                                    F[i1] += (1 - a) * gx
                                    F[i1 + 1] += (1 - a) * gy
                                    F[izs + e - 1] += (1 - a) * gz
                                if i2 != -2:
                                    F[i2] += a * gx
                                    F[i2 + 1] += a * gy
                                    F[izs + e] += a * gz
                    x1, y1, u1, z1, h1, g1 = x2, y2, u2, z2, h2, g2
                if it and j == 0:
                    for st in range(stn.shape[0]):
                        stn[st, 4 + k] = low[st]
                        if low[st] == 0.0:
                            stn[st, 6 + k] = 0.0
    if p[34] > 0.0 and q[0] > q[2]:  # the bolt (`bolt_kg`, STRING-FRONT), as in settle/model.py: pushed only
        g = q[0] - q[2]
        F[2] += p[35] * g
        F[0] -= p[35] * g
        U += 0.5 * p[35] * g * g
    if nside == 1:
        U *= 2.0
        D *= 2.0
        F[1] = 0.0
    out[0], out[1] = U, D




@njit(cache=True)
def _branches(q, p, l0s, l0c, eas, eac, pr_q, branch, zc, dt):
    """Maxwell branches driven by the strain of each piece, exact over a step of constant strain rate; a slack piece keeps its
    own length at no tension (it folds, it is not squeezed)."""
    ns, nc, nl, nside = int(p[0]), int(p[1]), int(p[2]), int(p[3])
    nps = 2 * (ns - 1) + 2 * (nc - 1) + 1 + 3 * (nl - 1) + 6
    iz0 = 3 + nside * nps
    for k in range(nside):
        sg = 1.0 if k == 0 else -1.0
        o = 3 + k * nps
        om = o + nps - 3
        cc, sc = math.cos(q[om + 2]), math.sin(q[om + 2])
        for j in range(2):
            n, l0, ea, on = (ns, l0s, eas, o) if j == 0 else (nc, l0c, eac, o + 2 * (ns - 1))
            ax, ay = (p[17], p[18]) if j == 0 else (p[19], p[20])
            x1, y1 = (q[0], sg * q[1]) if j == 0 else (p[21], p[22])
            h1 = q[iz0] if j == 0 else zc
            for e in range(n):
                if e < n - 1:
                    x2, y2 = q[on + 2 * e], q[on + 2 * e + 1]
                    h2 = q[iz0 + 1 + k * (ns - 1) + e] if j == 0 else zc
                else:
                    x2, y2 = q[om] + cc * ax - sc * ay, q[om + 1] + sc * ax + cc * ay
                    h2 = zc
                eps = math.sqrt((x2 - x1)**2 + (y2 - y1)**2 + (h2 - h1)**2) / l0[e] - 1.0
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
                x1, y1, h1 = x2, y2, h2


@njit(cache=True)
def march(q, v, minv, p, l0s, l0c, eas, eac, hc, curs, curc, icon, pr_q, branch, gp, stn, sd, drag, dt, nstep, every, hist, pk, pkt, gh, snap, severy, sdb, gb, arm, hits, fset, fphi, fw2, fw, flug, fb, fh):
    """Leapfrog. hist rows: t, U, KE, loss, nock x, y, bolt v, then per side Ts knob, Ts cam, Tp nock, Tp cam, axle load,
    limb end load, axle x, y, phi, tip angle, mean Ts, mean Tp. pk: peaks per side of the first six and of the means.
    gh: means over `every` steps of gout (both halves), then work lost there so far, x and z of the nock. snap: q now and then.
    arm goes on with: on/off, inertia, spring torque at rest, rate, stop stiffness and loss, largest angle. gh 11, 12: its angle and speed.
    hits: per row and place, `hit` of `forces`: means of the three forces, the last place.
    fw2, fw, flug, fb: the beams' frequencies squared, weight, shapes at the floors under them, stress per shape. fh, per row and beam: the
    largest stress along it, the piece, and its largest move."""
    nq = len(q)
    ns, nc = int(p[0]), int(p[1])
    F = np.zeros(nq)
    n_max = max(ns, nc)
    T = np.zeros((2, 2, n_max))
    out = np.zeros(12)
    nside = int(p[3])
    prony = p[28] > 0.5
    if prony:
        _branches(q, p, l0s, l0c, eas, eac, pr_q, branch, gp[8], dt)  # for the strains; the branches start relaxed
        pr_q[:, :, :, :NBR] = 0.0
    loss = 0.0
    nps = 2 * (ns - 1) + 2 * (nc - 1) + 1 + 3 * (int(p[2]) - 1) + 6
    iz0 = 3 + nside * nps
    gout = np.zeros(9)
    hit = np.zeros((stn.shape[0], 5))
    hs = np.zeros((stn.shape[0], 5))
    nf, nm = fphi.shape[0], fphi.shape[2]
    fq, fv, ff = np.zeros((nf, nm)), np.zeros((nf, nm)), np.zeros((nf, nm))
    fnow = np.zeros((nf, 3))
    at = 0
    flex = stn[:, 9].max() > 0.5
    look = max(1, int(round(4e-6 / dt)))
    lg = 0.0
    sr = 0
    row = 0
    vh = v.copy()
    val = np.zeros(8)
    half = 2.0 if nside == 1 else 1.0
    dl = 0.0
    gsum = np.zeros(8)
    for it in range(nstep + 1):
        forces(q, vh, p, l0s, l0c, eas, eac, hc, curs, curc, icon, pr_q, branch, gp, stn, sd, drag, F, T, out, gout, sdb, gb, arm, hit, fset, fphi, fq, fv, ff)
        a_dt = dt if it > 0 else 0.5 * dt
        ta = ka = 0.0
        if arm[5] > 0.5:
            over = arm[0] if arm[0] < 0.0 else max(arm[0] - arm[11], 0.0)
            on = 1.0 if over != 0.0 else 0.0
            ta = half * arm[2] - arm[7] - arm[8] * arm[0] - arm[9] * over - on * arm[10] * arm[1]
            out[0] += arm[7] * arm[0] + 0.5 * arm[8] * arm[0]**2 + 0.5 * arm[9] * over**2
            out[1] += on * arm[10] * arm[1]**2
            wn = arm[1] + a_dt * ta / arm[6]
            ka = 0.5 * arm[6] * (0.5 * (arm[1] + wn))**2 / half
            arm[1] = wn
        for fl in range(nf if flex else 0):
            for m in range(nm):
                ff[fl, m] += fw[fl, m]
                out[0] += fset[fl, 3] * (0.5 * fw2[fl, m] * fq[fl, m]**2 - fw[fl, m] * fq[fl, m])
            for g_ in range(flug.shape[1]):
                w = 0.0
                for m in range(nm):
                    w += flug[fl, g_, m] * fq[fl, m]
                if w < 0.0:
                    out[0] += fset[fl, 3] * 0.5 * 5e7 * w * w
                    for m in range(nm):
                        ff[fl, m] -= 5e7 * w * flug[fl, g_, m]
            for m in range(nm):
                cm = 0.02 * math.sqrt(fw2[fl, m])
                out[1] += fset[fl, 3] * cm * fv[fl, m]**2
                wn = fv[fl, m] + a_dt * (ff[fl, m] - fw2[fl, m] * fq[fl, m] - cm * fv[fl, m])
                ka += 0.5 * (0.5 * (fv[fl, m] + wn))**2 * fset[fl, 3] / half
                fv[fl, m] = wn
            if it % look == 0:
                bent = moved = 0.0
                for e in range(fb.shape[1]):
                    w = z1 = 0.0
                    for m in range(nm):
                        w += fb[fl, e, m] * fq[fl, m]
                        z1 += fphi[fl, e, m] * fq[fl, m]
                    if abs(w) > bent:
                        bent, at = abs(w), e
                    if abs(z1) > abs(moved):
                        moved = z1
                fnow[fl, 0], fnow[fl, 1], fnow[fl, 2] = bent, at, moved
        for i in range(iz0, nq):  # weight, for the string only
            F[i] -= gp[9] / minv[i]
            out[0] += gp[9] / minv[i] * q[i] * half
        ke = ka
        for i in range(nq):
            vn = vh[i] + a_dt * F[i] * minv[i]
            if minv[i] > 0.0:
                vm = 0.5 * (vh[i] + vn) if it > 0 else v[i]
                ke += 0.5 * vm * vm / minv[i]
            vh[i] = vn
        loss += 0.5 * dt * (out[1] + dl) if it > 0 else 0.0
        dl = out[1]
        t = it * dt
        lg += half * dt * (gout[3] + gout[7] + gout[8])
        for i in range(8):
            gsum[i] += half * gout[i] / every
        for st in range(stn.shape[0]):
            if hit[st, 2] > 0.0:
                for i in range(3):
                    hs[st, i] += half * hit[st, i] / every
                hs[st, 3], hs[st, 4] = hit[st, 3], hit[st, 4]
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
            gh[row, :8] = gsum
            gsum[:] = 0.0
            gh[row, 8], gh[row, 9], gh[row, 10] = lg, q[0], q[iz0]
            gh[row, 11], gh[row, 12] = arm[0], arm[1]
            hits[row] = hs
            fh[row] = fnow
            hs[:] = 0.0
            row += 1
        if it % severy == 0 and sr < snap.shape[0]:
            snap[sr] = q
            sr += 1
        for i in range(nq):
            q[i] += dt * vh[i]
        arm[0] += dt * arm[1]
        fq += dt * fv
        if prony:
            _branches(q, p, l0s, l0c, eas, eac, pr_q, branch, gp[8], dt)
        if not (abs(vh[0]) < 1e4):
            return row
    v[:] = vh
    return row


@dataclass
class Swing(Opt):
    guide: bool = True
    deck: bool = True  # the plates' top, the front lock and the stowed carriage under the string
    r_str: float = 1.3365e-3  # served centre, data/string_spec.json d_served_mm 2.673 (assumed; the twin draws the bare 1.895)
    k_wall: float = 1e6  # N/m per wall: string squashed on a 0.66 mm edge; 1e5 to 1e7 run (assumed)
    zeta_wall: float = 0.2  # share of critical on 5 mm of string (assumed)
    mu_wall: float = 0.1
    z_nut: float = 24.985e-3  # string at the nut, as the twin draws it (docs/cad/BOLT-GUIDE-WALL-CAD)
    z_cam: float = 25.51e-3
    cd: float = 1.1  # cylinder across the wind, Re 3 000 to 15 000
    g: float = 9.81
    behind: bool = False  # the hold-down arm and the parts behind x -180 (docs/dryfire/hits/behind.py)
    arm: bool = True  # with `behind`: the arm itself
    gives: bool = False  # the guide and OutPlateV2's top strip bend under the string (docs/dryfire/hits/parts.py)
    strips: str = ""  # with `gives`: a shape of docs/dryfire/guide_hold/hold.py SHAPES; MidPlateV2's strips bend too, and OutPlateV2 has its own outline


_SD: dict = {}
GUIDE, DECK = ("BoltGuide#1",), ("SliderBody_MidPlateV2#1", "IgliCoating#1", "FrontLock#1", "PlateSliderV3#1")


def signed_distance(r: float) -> tuple[np.ndarray, float, float]:
    """Distance of a point to the side outlines (guide, deck; negative inside) less r, on a grid (x, z), m. The deck is the union of
    the plates and the stowed carriage as his CAD's Load pose has them. Made once, kept in scratch."""
    keep = CACHE / f"distance_{guide_real.MESH_SET}.npz"
    if not _SD and keep.exists():
        k = np.load(keep)
        _SD.update(d=k["d"], x0=float(k["x0"]), z0=float(k["z0"]))
    if not _SD:
        import shapely
        from scipy.spatial import cKDTree

        x, z = np.arange(-200e-3, 25e-3, GRID), np.arange(5e-3, 45e-3, GRID)
        X, Z = (a.ravel() for a in np.meshgrid(x, z, indexing="ij"))
        out = []
        for part in (GUIDE, DECK):
            g = shapely.union_all([shapely.Polygon(cad_outline.silhouette(guide_real.MESH_SET, [n]) * 1e-3).buffer(0) for n in part])
            b = g.boundary
            edge = shapely.get_coordinates(shapely.line_interpolate_point(b if b.geom_type == "LineString" else shapely.get_parts(b)[:, None], np.linspace(0, 1, 100_001), normalized=True).ravel())
            shapely.prepare(g)
            d = cKDTree(edge).query(np.c_[X, Z], workers=4)[0]
            d[shapely.contains_xy(g, X, Z)] *= -1.0
            out.append(d.reshape(len(x), len(z)))
        _SD.update(d=np.stack(out), x0=float(x[0]), z0=float(z[0]))
        CACHE.mkdir(parents=True, exist_ok=True)
        np.savez(keep, **_SD)
    return _SD["d"] - r, _SD["x0"], _SD["z0"]


class SwingBow(Bow):
    def __init__(self, ft: dict, o: Swing):
        super().__init__(ft, Opt(**{f.name: getattr(o, f.name) for f in fields(Opt)}))
        self.w = o
        nz = 1 + o.nside * (self.ns - 1)
        self.sidx = np.r_[0, np.concatenate([3 + k * self.nps + 2 * np.arange(self.ns - 1) for k in range(o.nside)])]  # planar x entry of each z entry
        self.minv3 = np.r_[self.minv, self.minv[self.sidx]]
        sd, x0, z0 = signed_distance(o.r_str)
        c = 2 * o.zeta_wall * math.sqrt(o.k_wall * 5.8e-3 * 5e-3)
        self.gp = np.array([float(o.guide or o.deck), 0.0, 0.0, o.mu_wall, 0.0, x0, z0, GRID, o.z_cam, o.g])
        self.stn = np.array([[Y_WALL, o.k_wall * o.guide, c * o.guide, 0.0]] + [[y, o.k_wall * 3 * o.deck, c * 3**0.5 * o.deck, 1.0] for y in Y_DECK])
        self.stn = np.hstack([self.stn, np.zeros((3, 7))])  # per side: how deep the string was a step ago, and whether its push is shut off; kind of place
        self.sdb, self.gb, self.arm = np.zeros((1, 2, 2)), np.array([0.0, 0.0, 1.0]), np.zeros(12)
        if o.behind:
            from docs.dryfire.hits import behind

            sdb, self.gb, ys, self.arm = behind.places(o.arm)
            self.sdb = sdb - o.r_str
            for i, y in enumerate(ys):  # the arm first
                f = 1.0 if i == 0 else 3.0
                self.stn = np.vstack([self.stn, [y, o.k_wall * f * (o.arm or i > 0), c * f**0.5 * (o.arm or i > 0), i, 0, 0, 0, 0, 2.0 if i == 0 else 1.0, 0.0, 0.0]])
        self.sd = sd
        mid = np.cumsum(self.l0s) - self.l0s / 2
        d = np.where((mid > 0.050) & (mid < 0.127), 1.895e-3, 2.673e-3)
        self.drag = 0.5 * 1.2 * o.cd * d * self.l0s
        assert len(self.minv3) == self.nq + nz

        z3 = np.zeros((1, 1, 1))
        self.fl = (np.array([[0.0, 1.0, 0.0, 0.0]]), np.zeros((1, 2, 1)), np.zeros((1, 1)), np.zeros((1, 1)), z3, z3)
        if o.gives:
            from docs.dryfire.hits import parts

            assert o.nside == 1
            self.fl = parts.flex()
            self.stn[0, 9], self.stn[2, 9] = 1, 2
            if o.strips:
                from docs.dryfire.guide_hold import hold

                self.fl, self.stn[1, 10] = hold.flex(o.strips)
                self.stn[1, 9] = 1
                self.sd = np.concatenate([sd, hold.outplate_distance(x0, z0, sd.shape[1:], GRID)[None] - o.r_str])
                self.stn[2, 3] = 2.0

    def run3(self, q: np.ndarray, t_ms: float, every_us: float = 1.0, snap_us: float = 20.0, z: np.ndarray | None = None) -> dict:
        """From the static planar latched pose; the string's height runs straight from the nut to the cams."""
        o = self.w
        n = int(round(t_ms * 1e-3 / o.dt))
        every, sev = (max(1, int(round(a * 1e-6 / o.dt))) for a in (every_us, snap_us))
        self.seat(q)
        if z is None:
            y = np.abs(q[self.sidx + 1])
            z = o.z_nut + (o.z_cam - o.z_nut) * np.clip((y - 3.4e-3) / 60e-3, 0, 1)
        q3 = np.r_[q, z]
        hist, gh = np.zeros((n // every + 2, 7 + 12 * o.nside)), np.zeros((n // every + 2, 13))
        hits = np.zeros((n // every + 2, len(self.stn), 5), np.float32)
        snap = np.zeros((n // sev + 1, len(q3)))
        pk, pkt = np.zeros((2, 8)), np.zeros((2, 8))
        v = np.zeros(len(q3))
        fh = np.zeros((n // every + 2, len(self.fl[0]), 3), np.float32)
        row = march(q3, v, self.minv3, self.p, self.l0s, self.l0c, self.eas, self.eac, o.hc, self.kcs, self.kcc, self.icon,
                    np.zeros((2, 2, max(self.ns, self.nc), NBR + 1)), self.branch, self.gp, self.stn, self.sd, self.drag, o.dt, n, every, hist, pk, pkt, gh, snap, sev, self.sdb, self.gb, self.arm, hits, *self.fl, fh)
        h = hist[:row]
        e = h[:, 1] + h[:, 2] + h[:, 3]
        return dict(h=h, g=gh[:row], hits=hits[:row], bend=fh[:row], snap=snap, E0=float(e[0] - 2 * o.g * (z * (1 / self.minv3[self.nq:])).sum() / o.nside), err=np.abs(e - e[0]), done=row >= n // every)
