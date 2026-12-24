"""DRYFIRE-SETTLE: model.py where the answer is known. Writes checks.json.

    python -m docs.dryfire.settle.checks

1. Statics: pull, string, cable and axle along the draw, and at rest, against draw_force (the twin's static solver).
2. Free ringing of the limb with its tip body and cam: against the beam equation (transcendental)."""

from __future__ import annotations

import json
import math
from pathlib import Path

from docs.dryfire.settle.study import case  # puts numba on the path

import numpy as np  # noqa: E402
from docs.dryfire.settle.model import Bow, Opt  # noqa: E402
from scipy.optimize import brentq  # noqa: E402


def statics() -> list[dict]:
    ft = case()["ft"]
    fam = ft["setup"].family
    b = Bow(ft, Opt())
    q = b.solve(b.guess(), b.held_nut())
    total = b.L0s
    out = [dict(pose="latched", own=b.describe(q), draw_force={k: ft["probe"][k] for k in ("hook_N", "Tp_N", "Ts_N", "axle_xy", "phi_deg", "tip_deg")})]
    r = fam.pin_r * 1e-3
    pts = [p for p in fam.pts if p["draw_mm"] > 8.0]
    for p in (pts[int(i)] for i in np.linspace(len(pts) - 6, 0, 7)):
        t, (x, y) = np.array(p["primary_tangent_xy"]) * 1e-3, (p["string_x_B"] * 1e-3, 0.0)
        for _ in range(20):  # leg direction from the nock's round to the cam, then a point on the leg with the true path length
            al = math.atan2(t[0] - x, t[1] - y)
            c = r * math.tan(al / 2)
            d = (c - r * (al - math.tan(al / 2))) / (1 - math.cos(al))
            x, y = p["string_x_B"] * 1e-3 + d * math.sin(al), c + d * math.cos(al)
        b.hold = np.array([x, y])
        first = y / (1 + p["Tp_N"] / b.eas)
        b.l0s[:] = np.r_[first, np.full(b.ns - 1, (total - first) / (b.ns - 1))]
        b.probe = p
        q = b.solve(b.guess(), b.held_nut(), tol=1e-2, itmax=300)
        out.append(dict(pose=f"draw {p['draw_mm']:.1f} mm", own=b.describe(q),
                        draw_force={k: p[k] for k in ("hook_N", "Tp_N", "Ts_N", "axle_xy", "phi_deg", "tip_deg")}))
        print(out[-1], flush=True)
    b.l0s[:] = total / b.ns
    p = b.probe = fam.pts[0]
    b.hold = np.array([p["string_x_B"] * 1e-3, b.l0s[0]])
    q = b.solve(b.guess(), [], tol=1e-2, itmax=300)
    out.append(dict(pose="at rest", own=b.describe(q), draw_force={k: p[k] for k in ("hook_N", "Tp_N", "Ts_N", "axle_xy", "phi_deg", "tip_deg", "string_x_B")}))
    print(out[-1])
    return out


def stiffness(b: Bow, q: np.ndarray, idx: np.ndarray, h: float = 1e-7) -> np.ndarray:
    K = np.empty((len(idx), len(idx)))
    for a, i in enumerate(idx):
        x = q[i]
        q[i] = x + h
        f1 = b.f(q)[0][idx]
        q[i] = x - h
        K[:, a] = -(f1 - b.f(q)[0][idx]) / (2 * h)
        q[i] = x
    return 0.5 * (K + K.T)


def ringing() -> dict:
    ft = case()["ft"]
    b = Bow(ft, Opt(cam=(0.017535, 6.57e-6, 0.0, 0.0)))
    b.eas = b.eac = 1e-3  # cords out of the way
    b.o.hc = 0.0
    q = b.guess()
    # the limb straight and unloaded, tip and cam where that puts them
    th0, hl, nl = b.p[10], b.p[6], b.nl
    base = b.p[8:10]
    ot = 3 + 2 * (b.ns - 1) + 2 * (b.nc - 1)
    rth, rm = b.p[40:72], b.p[72:104]
    rel = rth[-1] - rm[-1] * (rth[-1] - rth[-2]) / (rm[-1] - rm[-2])  # the root's own unloaded turn
    k_root = (rm[-1] - rm[-2]) / (rth[-1] - rth[-2])
    a0 = th0 + rel
    u = np.array([math.cos(a0), math.sin(a0)])
    R = np.array([[u[0], -u[1]], [u[1], u[0]]])
    q[ot] = a0
    for i in range(1, nl):
        q[ot + 1 + 3 * (i - 1):ot + 4 + 3 * (i - 1)] = [*(base + i * hl * u), a0]
    end = base + nl * hl * u
    ob = ot + 1 + 3 * (nl - 1)
    q[ob:ob + 3] = [*(end + R @ b.com), a0]
    q[ob + 3:ob + 5] = end + R @ b.aoff
    idx = np.r_[ot, np.arange(ot + 1, ob + 5)]
    b.seat(q)
    K = stiffness(b, q, idx)
    m = b.m[idx]
    w = np.sqrt(np.abs(np.linalg.eigvalsh(K / np.sqrt(m)[:, None] / np.sqrt(m)[None, :])))
    f_model = np.sort(w)[:2] / 2 / math.pi
    # the beam equation: root spring, tip body (without the half element the model lumps on it) + cam mass at the axle
    ei = b.p[4]
    lfree = ft["limb"]["lfree"] * 1e-3
    L = nl * hl
    rho = float(ft["setup"].mass_model.v("limb_free_mass_per_side")) * 1e-3 / lfree
    mh = 0.5 * rho * hl
    mt, it = b.m[ob], b.m[ob + 2]
    m1 = mt - mh
    c1 = b.com * mt / m1  # CoM from the limb's end without the half element
    i1 = it + mt * (b.com**2).sum() - mh * (hl**2 / 39 + 25e-6 / 12) - m1 * (c1**2).sum()
    mc = b.m[ob + 3]
    M = m1 + mc
    S = m1 * c1[0] + mc * b.aoff[0]
    I_ = i1 + m1 * (c1**2).sum() + mc * (b.aoff**2).sum()

    def det(w_: float) -> float:
        k = (rho * w_**2 / ei)**0.25
        z = k * L
        A = np.array([[1, 0, 1, 0], [0, k, 0, k], [-k * k, 0, k * k, 0]], float)  # w, w', w'' at the root for cos, sin, cosh, sinh
        g = [A[0], ei * A[2] - k_root * A[1]]
        W = np.array([math.cos(z), math.sin(z), math.cosh(z), math.sinh(z)])
        W1 = k * np.array([-math.sin(z), math.cos(z), math.sinh(z), math.cosh(z)])
        W2 = k * k * np.array([-math.cos(z), -math.sin(z), math.cosh(z), math.sinh(z)])
        W3 = k**3 * np.array([math.sin(z), -math.cos(z), math.sinh(z), math.cosh(z)])
        g += [ei * W2 - w_**2 * (S * W + I_ * W1), ei * W3 + w_**2 * (M * W + S * W1)]
        return float(np.linalg.det(np.array(g) / np.abs(np.array(g)).max(axis=1)[:, None]))

    ws = np.linspace(20, 2e4, 4000)
    v = [det(x) for x in ws]
    roots = [brentq(det, ws[i], ws[i + 1]) / 2 / math.pi for i in range(len(ws) - 1) if v[i] * v[i + 1] < 0][:2]
    return dict(limb_tip_Hz_model=f_model.tolist(), limb_tip_Hz_beam_equation=roots, tip_kg=mt, cam_kg=mc, root_Nm_per_rad=k_root)


if __name__ == "__main__":
    r = dict(ringing=ringing())
    print(r["ringing"], flush=True)
    r["statics"] = statics()
    Path(__file__).with_name("checks.json").write_text(json.dumps(r, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
