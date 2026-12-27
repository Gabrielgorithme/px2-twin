"""LEVER-LAND: the cocking lever lands on the body: a transient model in the plates' plane. Simulated.

One side of the bow (the other is its mirror): mid plate (4 mm), outer plate (2 mm), front spacer (3), half the front block (3.5), each a plane-stress
layer cut from the CAD, joined at the two front screws, held at the rear holes. The lever is TOY-STOP's own beam (half of it), its top edge lands on
both plates' lower edges through one-way springs, with the 0.45 deg wedge between the two straight edges.
Units N, mm, tonne, s."""
import functools
import json
import math
import sys
from pathlib import Path

import numpy as np
import scipy.linalg as sl
import scipy.sparse as sp
import scipy.sparse.linalg as spl

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(REPO), str(HERE), str(REPO / "docs/toy_stop")]
import layers as L  # noqa: E402

E, NU, RHO = 71700.0, 0.33, 2.81e-9
OVER = 0.45                                                                  # deg past folded at first touch
XT = -6.3                                                                    # the lever's straight top edge ends here
PIV = -229.89
REAR = ((-229.9, 6.0), (-215.9, 6.0), (-195.4, 9.6), (-186.0, 16.0))
FMAX = 600e3
YIELD, FATIGUE = 460.0, 338.0

GP = np.array([[1 / 6, 1 / 6], [2 / 3, 1 / 6], [1 / 6, 2 / 3]])


def shape(a, b):
    c = 1 - a - b
    N = np.array([c * (2 * c - 1), a * (2 * a - 1), b * (2 * b - 1), 4 * c * a, 4 * a * b, 4 * b * c])
    d = np.array([[1 - 4 * c, 1 - 4 * c], [4 * a - 1, 0], [0, 4 * b - 1], [4 * (c - a), -4 * a], [4 * b, 4 * a], [-4 * b, 4 * (c - b)]])
    return N, d


def bmat(X, T, a, b):
    _, d = shape(a, b)
    J = np.einsum("nk,enj->ekj", d, X[T])                                    # dxj/dxi_k
    det = np.linalg.det(J)
    G = np.einsum("ekj,nj->enk", np.linalg.inv(J), d)                        # dN/dx
    B = np.zeros((len(T), 3, 12))
    B[:, 0, 0::2], B[:, 1, 1::2] = G[:, :, 0], G[:, :, 1]
    B[:, 2, 0::2], B[:, 2, 1::2] = G[:, :, 1], G[:, :, 0]
    return B, np.abs(det)


D = E / (1 - NU**2) * np.array([[1, NU, 0], [NU, 1, 0], [0, 0, (1 - NU) / 2]])


def matrices(X, T, t):
    n = 2 * len(X)
    dof = np.stack([2 * T, 2 * T + 1], 2).reshape(len(T), 12)
    Ke, Me = 0.0, 0.0
    for a, b in GP:
        B, det = bmat(X, T, a, b)
        Ke = Ke + np.einsum("eki,kl,elj,e->eij", B, D, B, det * t / 6)
    g6 = [(0.091576213509771, 0.109951743655322), (0.445948490915965, 0.223381589678011)]
    for q, w in g6:
        for a, b in ((q, q), (1 - 2 * q, q), (q, 1 - 2 * q)):
            N, _ = shape(a, b)
            _, det = bmat(X, T, a, b)
            P = np.zeros((2, 12))
            P[0, 0::2], P[1, 1::2] = N, N
            Me = Me + (P.T @ P)[None] * (det * w / 2 * RHO * t)[:, None, None]
    i, j = np.repeat(dof, 12, 1).ravel(), np.tile(dof, (1, 12)).ravel()
    return sp.csr_matrix((Ke.ravel(), (i, j)), (n, n)), sp.csr_matrix((Me.ravel(), (i, j)), (n, n))


@functools.lru_cache(None)
def layer(name, fine=0.35):
    if name == "mid":
        return L.mesh(L.MID, 5.5, fine=fine)
    if name == "out":
        return L.mesh(L.OUT, 11.5, fine=fine)
    return L.mesh(L.loops(*{"spacer": ("FrontSpacer#1", 9.0), "block": ("FrontLock#1", 1.0)}[name]), 0.0, fine=1.0)


def guide_strip():
    x, z = np.linspace(*GUIDE["x"], 161), np.linspace(*GUIDE["z"], 9)
    X = np.stack(np.meshgrid(x, z, indexing="ij"), 2).reshape(-1, 2)
    q = lambda i, j: i * 9 + j                                               # noqa: E731
    T = []
    for i in range(0, 160, 2):
        for j in range(0, 8, 2):
            T += [[q(i, j), q(i + 2, j), q(i + 2, j + 2), q(i + 1, j), q(i + 2, j + 1), q(i + 1, j + 1)],
                  [q(i, j), q(i + 2, j + 2), q(i, j + 2), q(i + 1, j + 1), q(i + 1, j + 2), q(i, j + 1)]]
    return X, np.array(T)


THICK = dict(mid=4.0, out=2.0, spacer=3.0, block=3.5)


# what rides on the front of one side, g (volumes of the twin's 12-27 set x density; each half of the shared parts):
#   rear pin: half of (D5 dowel 6.1, a third of the mid arm pair 15, pads, half the carriage plates); front pin: half of (D3 dowel 2.2, spacer, screw, the rest of the plates); M3 screws
RIDERS = {(-19.18, 6.0): 12.5, (1.35, -4.1): 3.0, **{c: 1.0 for c in L.PINS}}
GUIDE = dict(t=2.1, z=(19.9, 25.5), x=(-172.1, -11.6), lugs=(-163.5, -33.0))   # bolt guide: 3749 mm3 of 7075 over both sides, as a strip of equal section; glued by its two lugs


def body(meshes=None, front="screwed", nmodes=140, thick=None, fine=0.35, rear_hold=REAR, riders=RIDERS, guide=True):
    """the body reduced to its slowest modes plus the static push of every touch node"""
    thick = {**THICK, **(thick or {})}
    M_ = {k: (meshes or {}).get(k) or layer(k, fine) for k in THICK}
    if front == "none":
        M_ = {k: M_[k] for k in ("mid", "out")}
    Ks, Ms, off, n = [], [], {}, 0
    for k, (X, T) in M_.items():
        a, b = matrices(X, T, thick[k])
        Ks.append(a)
        Ms.append(b)
        off[k] = n
        n += len(X)
    if guide:
        X, T = guide_strip()
        a, b = matrices(X, T, GUIDE["t"])
        Ks.append(a)
        Ms.append(b)
        og, n = n, n + len(X)
    K, M = sp.block_diag(Ks, "csr"), sp.block_diag(Ms, "csr")
    if guide:                                                                # each lug, 10 mm long: two points of the strip's lower edge follow the mid plate's top chord
        rows = []
        Xm = M_["mid"][0]
        for c in GUIDE["lugs"]:
            for x in (c - 4, c + 4):
                g = np.flatnonzero((np.abs(X[:, 0] - x) < 1.0) & (X[:, 1] < 22.5)) + og
                h = np.flatnonzero((np.abs(Xm[:, 0] - x) < 1.0) & (Xm[:, 1] > 19.1)) + off["mid"]
                for d in (0, 1):
                    r = np.zeros(2 * n)
                    r[2 * g + d] = 1 / len(g)
                    r[2 * h + d] = -1 / len(h)
                    rows.append(r)
        C = sp.csr_matrix(np.array(rows))
        K = K + C.T @ C * 1e5
    for c, g in (riders or {}).items():                                      # a rider's mass follows the mean of both plates' edge round it
        i = np.concatenate([np.flatnonzero(np.hypot(*(M_[k][0] - c).T) < 3.6) + off[k] for k in ("mid", "out")])
        for d in (0, 1):
            r = sp.csr_matrix((np.full(len(i), 1 / len(i)), (np.zeros(len(i), int), 2 * i + d)), (1, 2 * n))
            M = M + r.T @ r * (g * 1e-6)
    if front != "none":                                                      # each screw: all layers' holes move together (stiff spring on the holes' mean)
        rows = []
        for c in L.PINS:
            hole = {k: np.flatnonzero(np.abs(np.hypot(*(X - c).T) - 1.58) < 0.12) + off[k] for k, (X, _) in M_.items()}
            assert all(len(h) > 5 for h in hole.values()), {k: len(h) for k, h in hole.items()}
            for k in ("mid", "spacer", "out"):
                for d in (0, 1):
                    r = np.zeros(2 * n)
                    r[2 * hole[k] + d] += 1 / len(hole[k])
                    r[2 * hole["block"] + d] -= 1 / len(hole["block"])
                    rows.append(r)
        C = sp.csr_matrix(np.array(rows))
        K = K + C.T @ C * 3e5
    fix = []
    for k in ("mid", "out"):
        X = M_[k][0]
        for c in rear_hold:
            h = np.flatnonzero(np.hypot(*(X - c).T) < 1.75) + off[k]
            assert len(h) > 5, (k, c)
            fix += [2 * h, 2 * h + 1]
    free = np.setdiff1d(np.arange(2 * n), np.concatenate(fix))
    Kf, Mf = K[free][:, free].tocsc(), M[free][:, free].tocsc()
    lu = spl.splu(Kf)
    op = spl.LinearOperator(Kf.shape, lu.solve)
    w2, V = spl.eigsh(Kf, nmodes, Mf, sigma=0, OPinv=op)
    at = -np.ones(2 * n, int)
    at[free] = np.arange(len(free))
    touch = {}
    for k in ("mid", "out"):
        X = M_[k][0]
        i = np.flatnonzero((np.abs(X[:, 1]) < 0.02) & (X[:, 0] > -40) & (X[:, 0] < -5.0))
        i = i[np.argsort(X[i, 0])]
        x = X[i, 0]
        wt = np.gradient(x)
        touch[k] = (i + off[k], x, wt)
    td = np.concatenate([at[2 * touch[k][0] + 1] for k in touch])
    F = np.zeros((len(free), len(td)))
    F[td, np.arange(len(td))] = 1
    R = lu.solve(F)
    R -= V @ (V.T @ (Mf @ R))
    R /= np.sqrt(np.einsum("ij,ij->j", R, Mf @ R))
    u, s, _ = np.linalg.svd(R.T @ (Mf @ R))
    R = R @ u[:, s > 1e-8] / np.sqrt(s[s > 1e-8])
    P = np.hstack([V, R])
    kr, mr = P.T @ (Kf @ P), P.T @ (Mf @ P)
    w2, Q = sl.eigh((kr + kr.T) / 2, (mr + mr.T) / 2)
    low = w2 < (2 * np.pi * FMAX) ** 2                                       # above this only the squash right at one mesh point is left; kc stands for it
    w2, P = w2[low], P @ Q[:, low]
    full = np.zeros((2 * n, P.shape[1]))
    full[free] = P
    # where the folded chain (crank, mid arm, rear pin) pushes on the body: noses in the rear slot's front cap for x, both walls at the pin for z
    chain = np.zeros(full.shape[1])
    be = math.atan2(6.0 + 4.5, -19.18 + 144.1)
    for k, t in (("mid", 4 / 6), ("out", 2 / 6)):
        X = M_[k][0]
        cap = np.flatnonzero((np.abs(np.hypot(X[:, 0] + 16.75, X[:, 1] - 6.0) - 3.1) < 0.1) & (X[:, 0] > -15.2)) + off[k]
        wall = np.flatnonzero(np.hypot(X[:, 0] + 19.18, X[:, 1] - 6.0) < 3.6) + off[k]
        assert len(cap) > 3 and len(wall) > 3
        chain += t * (math.cos(be) * full[2 * cap].mean(0) + math.sin(be) * full[2 * wall + 1].mean(0))
    return dict(chain=chain, M_=M_, off=off, P=full, w2=w2, touch=touch, lu=lu, free=free, at=at, n=n, mass=float(M.sum() / 2), K=K)


def stress_modes(B, k):
    """nodal stress (xx, zz, xz) of layer k for each reduced shape: averaged corner values; and midsides from the element ends"""
    X, T = B["M_"][k]
    o = B["off"][k]
    dof = np.stack([2 * (T + o), 2 * (T + o) + 1], 2).reshape(len(T), 12)
    S, c = np.zeros((len(X), 3, B["P"].shape[1])), np.zeros(len(X))
    for j, (a, b) in enumerate(((0, 0), (1, 0), (0, 1), (.5, 0), (.5, .5), (0, .5))):
        Bm, _ = bmat(X, T, a, b)
        for lo in range(0, len(T), 4000):
            q = slice(lo, lo + 4000)
            np.add.at(S, T[q, j], np.einsum("kl,elj,ejm->ekm", D, Bm[q], B["P"][dof[q]]))
        np.add.at(c, T[:, j], 1)
    return S / c[:, None, None]


def static(B, loads):
    """nodal movement under forces {(layer, x, dir): N per point list}; for the check against the 3D solve"""
    f = np.zeros(2 * B["n"])
    for k, F in loads.items():
        i, x, wt = B["touch"][k]
        j = (x > -7.71) & (x < -6.29)
        f[2 * i[j] + 1] += F * wt[j] / wt[j].sum()
    u = np.zeros(2 * B["n"])
    u[B["free"]] = B["lu"].solve(f[B["free"]])
    return u


@functools.lru_cache(None)
def lever(Emod=E):
    import stop_study as TS
    J, sec = (json.load(open(REPO / f"docs/toy_stop/{f}.json")) for f in ("stop_study", "cad_sections"))
    S = TS.setup(J["lever"], sec, ne=45)
    b = S["beam"]
    n = len(b["x"])
    ic = int(np.argmin(abs(b["x"] - S["r"])))
    K, M = b["K"] * Emod / 68900.0, b["M"].copy()
    M[2 * ic, 2 * ic] += S["m_crank_t"]
    fr = np.r_[1:2 * n]
    return dict(x=b["x"], K=K[np.ix_(fr, fr)] / 2, M=M[np.ix_(fr, fr)] / 2, ic=2 * ic - 1, kt=S["k_t"] / 2, cb=S["R"]["c_beta"], I=S["I_stow"] / 2, L=b["L"])


def hermite(xs, s):
    e = min(np.searchsorted(xs, s) - 1, len(xs) - 2)
    l = xs[e + 1] - xs[e]
    q = (s - xs[e]) / l
    r = np.zeros(2 * len(xs))
    r[2 * e:2 * e + 4] = [1 - 3 * q**2 + 2 * q**3, l * (q - 2 * q**2 + q**3), 3 * q**2 - 2 * q**3, l * (q**3 - q**2)]
    return r


def land(B, energy=1.25, kc=200e3, zeta=0.0, T=4.0e-3, every=2e-6, shares=None, over=OVER, pad=None):
    """energy (J) in the whole lever at the touch. kc: stiffness of the lever's edge itself, N/mm for one side over 1.4 mm of length."""
    lv = lever()
    xs = lv["x"]
    w0 = math.sqrt(2 * energy / (2 * lv["I"]))
    u, v = np.zeros(2 * len(xs)), np.zeros(2 * len(xs))
    v[0::2], v[1::2] = w0 * xs, w0
    u, v = u[1:], v[1:]
    # reduce the lever to its own modes too (pinned; the first is the rigid swing)
    w2l, Vl = sl.eigh(lv["K"], lv["M"])
    keep = w2l < (2 * np.pi * 150e3) ** 2
    w2l, Vl = np.maximum(w2l[keep], 0), Vl[:, keep]
    ql, vl = Vl.T @ lv["M"] @ u, Vl.T @ lv["M"] @ v
    G, Hb, kn = [], [], []
    tot = {"mid": 3.0, "out": 2.0}                                           # width of lever over each plate
    names = []
    for k in B["touch"]:
        i, x, wt = B["touch"][k]
        j = x < XT + 1e-6
        for a, xx, ww in zip(i[j], x[j], wt[j]):
            G.append(hermite(xs, xx - PIV)[1:] @ Vl)
            Hb.append(B["P"][2 * a + 1])
            kn.append(kc * ww / 1.4 * tot[k] / 5.0)
            names.append(k)
    G, Hb, kn = map(np.array, (G, Hb, kn))
    names = np.array(names)
    # folded, the lever's edge is parallel to the plates' lower edges: one gap for all points, and the swing closes it at the front end first
    zg = (XT - PIV) * math.radians(over)
    gap = np.full(len(kn), zg)
    cp = 0.0
    if pad:                                                                  # pad on the touch: thickness t, stiffness k (one side, N/mm), loss factor at 1 kHz as a dashpot
        gap = gap - pad["t"]
        kn = 1 / (1 / kn + len(kn) / pad["k"])
        cp = kn * pad["loss"] / (2 * np.pi * 1e3)
    crank = Vl[lv["ic"]]
    hc = B["chain"] / lv["cb"]                                               # the chain shortens by cb x (crank's move) - (body's move along the mid arm)
    q, vq = np.zeros(len(B["w2"])), np.zeros(len(B["w2"]))
    wb, wl = np.sqrt(B["w2"]), np.sqrt(w2l)
    wm = max(math.sqrt((kn[:, None] * Hb**2).sum()), math.sqrt((kn[:, None] * G**2).sum()), math.sqrt(lv["kt"] * (crank**2).sum()))
    dt = min(0.25e-6, 0.2 / wm)
    # exact free vibration of both reduced bodies + contact as an impulse each half step (Strang split)
    cb, sb, cl, sL = np.cos(wb * dt), np.sin(wb * dt), np.cos(wl * dt), np.sin(wl * dt)
    wlx = np.where(wl > 1.0, wl, 1.0)
    rigid = wl <= 50.0
    dec = np.exp(-zeta * wb * dt)
    e0 = float(0.5 * vl @ vl)
    n = int(T / dt)                                                          # from the folded place on: the chain starts to push back before the lever touches the body
    step = max(1, int(every / dt))
    out = dict(t=[], q=[], F=[], w=[])

    def force(q, ql, vq, vl):
        p = G @ ql - Hb @ q - gap
        f = np.where(p > 0, kn * p, 0.0)
        if pad:
            f = np.where(p > 0, np.maximum(f + cp * (G @ vl - Hb @ vq), 0.0), 0.0)
        wc = crank @ ql - hc @ q
        return f, (-lv["kt"] * wc if wc > 0 else 0.0)

    f, fc = force(q, ql, vq, vl)
    imp = 0.0
    for i in range(n):
        vq += 0.5 * dt * (Hb.T @ f - hc * fc)
        vl += 0.5 * dt * (-G.T @ f + crank * fc)
        q, vq = cb * q + sb * vq / wb, (-wb * sb * q + cb * vq) * dec
        ql, vl = np.where(rigid, ql + dt * vl, cl * ql + sL * vl / wlx), np.where(rigid, vl, -wl * sL * ql + cl * vl)
        f, fc = force(q, ql, vq, vl)
        vq += 0.5 * dt * (Hb.T @ f - hc * fc)
        vl += 0.5 * dt * (-G.T @ f + crank * fc)
        imp += f.sum() * dt
        if i % step == 0:
            out["t"].append(i * dt)
            out["q"].append(q.copy())
            out["F"].append([-fc / lv["cb"], f[names == "mid"].sum(), f[names == "out"].sum()])
    out = {k: np.array(v) for k, v in out.items() if k != "w"}
    out["energy_end"] = [float(0.5 * (vq @ vq + (wb * q) @ (wb * q))), float(0.5 * (vl @ vl + (wl * ql) @ (wl * ql)))]
    out["impulse"], out["dt"], out["energy_start"] = imp, dt, e0
    return out


ZONES = {
    "front slot, bottom end": lambda X: (X[:, 1] < -3) & (X[:, 0] > -1.8) & (X[:, 0] < 4.2),
    "bowl, outer edge": lambda X: (X[:, 1] < -8) | ((X[:, 1] < 0.5) & (X[:, 0] < -2.0) & (X[:, 0] > -5.2)),
    "closer slot, lower end": lambda X: (np.hypot(X[:, 0] + 6.4, X[:, 1] - 6.7) < 2.4),
    "rear slot, front end": lambda X: (X[:, 0] > -18) & (X[:, 0] < -13.4) & (X[:, 1] > 2.7) & (X[:, 1] < 9.4),
    "touch": lambda X: (X[:, 1] < 0.4) & (X[:, 1] > -0.1) & (X[:, 0] > -16) & (X[:, 0] < -5.3),
    "long chords": lambda X: (X[:, 0] < -18) & (X[:, 0] > -170),
    "slots, rear ends": lambda X: (X[:, 0] <= -170) & (X[:, 0] > -184.2),
}


def peaks(B, o, Sm=None):
    """largest von Mises in each zone over the whole landing, and the swing (max - min) of the largest principal-signed stress"""
    res = {}
    for k in ("mid", "out"):
        S = (Sm or {}).get(k)
        if S is None:
            S = stress_modes(B, k)
        X = B["M_"][k][0]
        flat = S.reshape(-1, S.shape[2]).T
        vm = np.zeros(len(X))
        tm = np.zeros(len(X), int)
        for lo in range(0, len(o["q"]), 100):
            s = (o["q"][lo:lo + 100] @ flat).reshape(-1, len(X), 3)
            v = np.sqrt(s[..., 0]**2 + s[..., 1]**2 - s[..., 0] * s[..., 1] + 3 * s[..., 2]**2)
            a = v.argmax(0)
            m = v[a, np.arange(len(X))]
            u = m > vm
            vm[u], tm[u] = m[u], a[u] + lo
        for z, f in ZONES.items():
            i = np.flatnonzero(f(X))
            j = i[vm[i].argmax()]
            res[f"{k}: {z}"] = [round(float(vm[j]), 1), X[j].round(2).tolist(), round(float(o["t"][tm[j]] * 1e3), 3)]
    return res
