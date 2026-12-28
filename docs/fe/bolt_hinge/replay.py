"""BOLT-HINGE: what the hinge of the bolt hold arm carries when the loose string hits the arm.

The arm is a free elastic beam (his CAD section, BoltHoldArm_new.step) held by two springs only: the hinge (screw or pin, with the ear) in x and z, and the stop screw
under it, which can only push up. The spring's 66 N mm turns the foot down. Every push of hits.json is played on it, 1 us at a time.
No friction or play; 2 % damping. The pushes were worked out on an arm whose hinge does not give, so they are on the high side.
Frame B, SI inside. Simulated load, hand model."""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "scratch/settle/nb"))           # numba, as docs/dryfire/settle/study.py
from numba import njit  # noqa: E402

PIVOT, STOP_X, UNDER = (-206.0, 35.5), -199.5, 33.3
E, RHO = 71.7e9, 2810.0
SPRING = 66e-3                                                          # N m, foot down
OUT_ARM = 5.0                                                           # mm, ear's near face to the arm's middle


def outline(x):
    """Bottom and top of the arm, mm above the hinge, at x mm ahead of it (BoltHoldArm_new.step)."""
    top = 2.2 if abs(x) < 1.8 else 0.8
    p = (43.365, -4.791, 3.0)                                           # foot pad: centre, radius (lowest point 7.791 under)
    if 36.854 <= x <= 49.876:
        low = max(-2.522 - abs(x - 43.365) * -1 - 6.511, -7.791)
        low = min(low, -2.2)
        if abs(x - p[0]) < 2.12:
            low = p[1] - math.sqrt(p[2] ** 2 - (x - p[0]) ** 2)
    else:
        low = -2.2
    return low, top


class Arm:
    def __init__(self, n=54, modes=9):
        self.x = x = np.linspace(-3.0, 51.2, n + 1) * 1e-3
        h = x[1] - x[0]
        N = 2 * (n + 1)
        K, M = np.zeros((N, N)), np.zeros((N, N))
        self.mass, zc = 0.0, 0.0
        for e in range(n):
            xm = (x[e] + x[e + 1]) / 2 * 1e3
            lo, hi = outline(xm)
            A, I = 3.0 * (hi - lo) * 1e-6, 3.0 * (hi - lo) ** 3 / 12 * 1e-12
            hole = 2 * math.sqrt(max(1.0 - xm ** 2, 0.0))
            A, I = A - 3.0 * hole * 1e-6, I - 3.0 * hole ** 3 / 12 * 1e-12
            s = slice(2 * e, 2 * e + 4)
            K[s, s] += E * I / h ** 3 * np.array([[12, 6 * h, -12, 6 * h], [6 * h, 4 * h * h, -6 * h, 2 * h * h], [-12, -6 * h, 12, -6 * h], [6 * h, 2 * h * h, -6 * h, 4 * h * h]])
            M[s, s] += RHO * A * h / 420 * np.array([[156, 22 * h, 54, -13 * h], [22 * h, 4 * h * h, 13 * h, -3 * h * h], [54, 13 * h, 156, -22 * h], [-13 * h, -3 * h * h, -22 * h, 4 * h * h]])
            self.mass += RHO * A * h
            zc += RHO * A * h * (lo + hi) / 2
        self.zc = zc / self.mass                                        # mm above the hinge: height of the beam's axis
        L = np.linalg.cholesky(M)
        w2, V = np.linalg.eigh(np.linalg.solve(L, np.linalg.solve(L, K).T))
        self.V, self.w2 = np.linalg.solve(L.T, V)[:, :modes], np.clip(w2[:modes], 0, None)
        self.w2[:2] = 0.0

    def row(self, x_mm):
        """Move and slope of the axis at x (mm ahead of the hinge), per mode."""
        s = np.clip((x_mm * 1e-3 - self.x[0]) / (self.x[1] - self.x[0]), 0, len(self.x) - 1 - 1e-9)
        e, a, h = int(s), s - int(s), self.x[1] - self.x[0]
        N = np.array([1 - 3 * a ** 2 + 2 * a ** 3, h * (a - 2 * a ** 2 + a ** 3), 3 * a ** 2 - 2 * a ** 3, h * (a ** 3 - a ** 2)])
        dN = np.array([-6 * a + 6 * a ** 2, h * (1 - 4 * a + 3 * a ** 2), 6 * a - 6 * a ** 2, h * (3 * a ** 2 - 2 * a)]) / h
        q = self.V[2 * e:2 * e + 4]
        return N @ q, dN @ q


@njit(cache=True)
def _run(fx, fz, B, S, Pz, Ps, Tz, w2, mass, kx, kz, ks, zh, zeta, dt, sub, out):
    """fx, fz: pushes per us. B, S: move and slope per mode at the push, already with its height in S. Pz, Ps hinge, Tz stop."""
    m = len(w2)
    q, v = np.zeros(m), np.zeros(m)
    u = vu = 0.0
    c = 2 * zeta * np.sqrt(w2)
    cx, cz = 2 * zeta * math.sqrt(kx * mass), 2 * zeta * math.sqrt(kz * mass)
    # still pose: spring's moment against hinge and stop, by letting it settle with strong damping
    for i in range(-3000, len(fx)):
        for _ in range(sub):
            w = th = vw = vt = ws = vs = 0.0
            for j in range(m):
                w += Pz[j] * q[j]
                th += Ps[j] * q[j]
                vw += Pz[j] * v[j]
                vt += Ps[j] * v[j]
                ws += Tz[j] * q[j]
                vs += Tz[j] * v[j]
            ux, vx = u - zh * th, vu - zh * vt
            Hx, Hz = -kx * ux - cx * vx, -kz * w - cz * vw
            R = max(-ks * ws - cz * vs, 0.0) if ws < 0.0 else 0.0
            px, pz = (fx[i], fz[i]) if i >= 0 else (0.0, 0.0)
            extra = 0.0 if i >= 0 else 3e4
            vu += dt * ((Hx + px) / mass - extra * vu)
            for j in range(m):
                a = Hz * Pz[j] - zh * Hx * Ps[j] + R * Tz[j] - SPRING * Ps[j] - w2[j] * q[j] - (c[j] + extra) * v[j]
                if i >= 0:
                    a += pz * B[i, j] + px * S[i, j]
                v[j] += dt * a
            u += dt * vu
            for j in range(m):
                q[j] += dt * v[j]
        if i >= 0:
            out[i, 0], out[i, 1], out[i, 2], out[i, 3] = -Hx, -Hz, R, w


def play(arm, h, kx, kz, ks, zeta=0.02):
    """Hinge load (on the pin, x and z), stop load, per us, for one run's pushes; hits more than 2 ms apart are played apart."""
    us, fx, fz, x, z = (np.array(h[k], float) for k in ("us", "forward_N", "up_N", "x_mm", "z_mm"))
    Pz, Ps = arm.row(0.0)
    Tz, _ = arm.row(STOP_X - PIVOT[0])
    zh = -arm.zc * 1e-3                                                 # hinge above the axis
    wmax = math.sqrt(max(arm.w2[-1], 1.5 * (kx + kz + ks) * float(Tz @ Tz + Pz @ Pz)))
    sub = max(1, int(math.ceil(1e-6 * wmax / 0.5)))
    res = []
    for w in np.split(np.arange(len(us)), np.flatnonzero(np.diff(us) > 2000) + 1):
        i = (us[w] - us[w[0]]).astype(int)
        n = i[-1] + 1500
        FX, FZ, B, S = np.zeros(n), np.zeros(n), np.zeros((n, len(arm.w2))), np.zeros((n, len(arm.w2)))
        for a, j in zip(i, w):
            X = min(max(x[j] - PIVOT[0], -3.0), 51.2)
            b, s = arm.row(X)
            dz = (z[j] - PIVOT[1] - arm.zc) * 1e-3
            FX[a], FZ[a], B[a], S[a] = fx[j], fz[j], b, -dz * s
        out = np.zeros((n, 4))
        _run(FX, FZ, B, S, Pz, Ps, Tz, arm.w2, arm.mass, kx, kz, ks, zh, zeta, 1e-6 / sub, sub, out)
        res.append((us[w[0]], out))
    return res


def worst(arm, hits, kx, kz, ks, **kw):
    rows = []
    for name, h in hits.items():
        for t0, o in play(arm, h, kx, kz, ks, **kw):
            f = np.hypot(o[:, 0], o[:, 1])
            i = int(f.argmax())
            rows.append(dict(run=name, ms=round((t0 + i) / 1e3, 2), hinge_N=float(f[i]), x_N=float(o[i, 0]), z_N=float(o[i, 1]), stop_N=float(o[:, 2].max()),
                             push_N=float(np.hypot(h["forward_N"], h["up_N"]).max()), over_half_us=int((f > f[i] / 2).sum())))
    return sorted(rows, key=lambda r: -r["hinge_N"])


def load():
    return json.loads((HERE / "hits.json").read_text(encoding="utf-8"))


def check():
    """A still push must come out as the lever law says, and a very short one as its kick."""
    a = Arm()
    n = 30000
    still = dict(us=list(range(n)), forward_N=[0.0] * n, up_N=[-20.0] * n, x_mm=[-190.0] * n, z_mm=[37.5] * n)
    _, o = play(a, still, 1.5e6, 1.5e6, 1.2e7, zeta=0.3)[0]
    stop = (20.0 * 16.0 + 66.0) / 6.5
    kick = dict(us=[0, 1], forward_N=[-500.0] * 2, up_N=[0.0] * 2, x_mm=[-160.0] * 2, z_mm=[35.5 + a.zc] * 2)       # along the axis: 1 mN s on 1.8 g
    _, k = play(a, kick, 1.5e6, 1.5e6, 1.2e7, zeta=0.0)[0]
    return dict(still_stop_N=[float(o[n - 1, 2]), stop], still_hinge_up_N=[float(o[n - 1, 1]), stop - 20.0], kick_hinge_N=[float(np.abs(k[:, 0]).max()), 1e-3 * math.sqrt(1.5e6 / a.mass)], arm_mass_g=[a.mass * 1e3, 624.681 * RHO * 1e-6])
