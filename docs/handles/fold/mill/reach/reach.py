"""MILL-REACH: how deep his small cutters can go in aluminium -> reach.json beside this file. Units: mm, N, MPa, s. Everything is `simulated` from the sourced or assumed inputs in IN (REACH.md lists the links).
Cutting force: Ft = Ktc h + Kte, Fr = Krc h + Kre per mm of edge. Cutter: stepped carbide beam in a collet that can tilt, on a machine that gives way sideways. Chatter: zero-order stability limit at the worst speed, with process damping.
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/mill/reach/reach.py"""
import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RPM, E, RHO = 24000, 585000.0, 14.5e-9                             # his spindle; carbide MPa, t/mm3
IN = {                                                             # nominal, kind side, hard side
    "ktc_6061": (820, 660, 870), "krc_6061": (375, 100, 420), "kte_6061": (9, 6, 21), "kre_6061": (9, 6, 23),
    "ktc_7075": (900, 796, 970), "krc_7075": (250, 169, 420), "kte_7075": (14, 7, 28), "kre_7075": (16, 8, 31),
    "k_machine": (1500, 4000, 600),                                # N/mm sideways, whole machine at the collet
    "k_tilt": (4.0e6, 1.0e7, 2.0e6),                               # N mm/rad, collet and spindle nose
    "d_stiff": (0.76, 0.80, 0.70),                                 # fluted part bends like a plain rod of this x D
    "zeta": (0.02, 0.03, 0.01),
    "c_pd": (140.0, 170.0, 50.0),                                  # process damping, N/mm (1.4e5 N/m)
}
D_CORE, TRS, S_WORK, P_MAX, RUNOUT = 0.55, 2500.0, 800.0, 300.0, 0.015
FLUTES = 3
NOM = {k: v[0] for k, v in IN.items()}
KIND, HARD = ({k: v[i] for k, v in IN.items()} for i in (1, 2))


class Tool:
    """kind 'tip': flutes 2.75 D long, neck 0.95 D up to the collet (the 4 mm ones as sold); 'long': flutes as long as the reach up to 6.5 D, then a plain shank of D"""

    def __init__(self, D, L, kind, p):
        self.D, self.L, self.kind = D, L, kind
        self.flute = min(L - 2, 2.75 * D if kind == "tip" else 6.5 * D)
        s = self.s = np.linspace(0, L, 241)
        self.d = np.where(s <= self.flute, p["d_stiff"] * D, 0.95 * D if kind == "tip" else D)
        self.ei = E * math.pi * self.d ** 4 / 64
        self.tilt = p["k_tilt"]
        self.k = 1 / self.G(np.array([0.0]), np.array([0.0]))[0, 0]
        psi = self.G(s, np.array([0.0]))[:, 0] * self.k
        self.psi = psi
        w2 = self.k / np.trapezoid(RHO * math.pi * (self.d ** 2) / 4 * psi ** 2, s)
        self.f = math.sqrt(w2) / 2 / math.pi

    def G(self, z, q):
        """sideways give at height z above the tip for 1 N at height q, cutter and collet"""
        s = self.s
        a = np.clip(s[None] - z[:, None], 0, None)
        b = np.clip(s[None] - q[:, None], 0, None)
        w = np.gradient(s)
        w[[0, -1]] = (s[1] - s[0]) / 2
        return (a * (w / self.ei)) @ b.T + np.outer(self.L - z, self.L - q) / self.tilt


tool = lru_cache(None)(lambda D, L, kind, key: Tool(D, L, kind, dict(key)))
K = lambda p, m: [p[f"{n}_{m}"] for n in ("ktc", "krc", "kte", "kre")]


def cut(t, p, mat, ap, ae, fz, helix=40, nt=120):
    """one steady pass, climb: wall error (the wall is where the tooth leaves), forces, stress, power. ae = D is a slot"""
    D, N = t.D, FLUTES
    ktc, krc, kte, kre = K(p, mat)
    slot = ae >= D
    fe = math.pi if slot else math.acos(1 - 2 * ae / D)
    nz = max(6, int(ap / 0.4) + 1)
    z = (np.arange(nz) + 0.5) * ap / nz
    dz = ap / nz
    lag = z * 2 * math.tan(math.radians(helix)) / D
    th = np.arange(nt) / nt * 2 * math.pi / N
    fx, fy, ft_, m = (np.zeros((nt, nz)) for _ in range(4))
    for j in range(N):
        ph = np.mod(th[:, None] + j * 2 * math.pi / N - lag[None], 2 * math.pi)
        on = (ph >= math.pi - fe) & (ph <= math.pi)
        h = fz * np.sin(ph)
        Ft, Fr = (ktc * h + kte) * dz * on, (krc * h + kre) * dz * on
        fx += -Ft * np.cos(ph) - Fr * np.sin(ph)
        fy += Ft * np.sin(ph) - Fr * np.cos(ph)
        ft_ += Ft
        m += on
    G = t.G(z, z)
    u = fy @ G.T                                                   # cutter and collet, slow
    U = np.fft.rfft(u, axis=0)
    mean = fy.sum(1).mean()
    r = np.arange(U.shape[0]) * N * RPM / 60 / t.f
    worst = np.zeros(nz)
    for q in (0.9, 0.95, 1.0):                                     # a speed a little lower must not be worse
        uu = np.fft.irfft(U / (1 - (r[:, None] * q) ** 2 + 0.1j * r[:, None] * q), nt, axis=0)
        # the tooth at height z leaves the wall when its angle is pi (a slot's other wall: 0)
        for ang in ((math.pi, 0.0) if slot else (math.pi,)):
            i = np.round(np.mod(ang + lag, 2 * math.pi / N) / (2 * math.pi / N) * nt).astype(int) % nt
            e = uu[i, np.arange(nz)] + mean / p["k_machine"]
            worst = np.where(np.abs(e) > np.abs(worst), e, worst)
    # stress: one tooth takes the run-out on top
    big = 1 + (0 if fz <= 0 else ktc * RUNOUT * math.sin(min(fe, math.pi / 2)) / (ktc * fz * math.sin(min(fe, math.pi / 2)) + kte))
    F = np.hypot(fx, fy)
    dyn = np.abs(1 / (1 - (r[1] ** 2) + 0.1j * r[1])) if r[1] < 1 else 3.0
    dyn = min(3.0, max(1.0, dyn))
    s_fl = max((F * np.clip(t.flute - z, 0, None)).sum(1)) * 32 / math.pi / (D_CORE * D) ** 3
    d0 = t.d[-1] if t.flute < t.L - 0.5 else D_CORE * D
    s_col = max((F * (t.L - z)).sum(1)) * 32 / math.pi / d0 ** 3
    v = math.pi * D * RPM / 60
    return {"err": float(np.max(np.abs(worst))), "slope": float(np.ptp(worst)), "mean": abs(mean), "peak": float(F.sum(1).max() * big), "stress": float(max(s_fl, s_col) * big * dyn),
            "power": float(ft_.sum(1).mean() * v / 1000), "mrr": ap * ae * fz * N * RPM / 1000, "feed": fz * N * RPM}


def limit(kx, ky, f, zx, zy, ktc, kr, fe, D, speeds=None):
    """zero-order limit (mm of tip depth): lowest over all speeds, or lowest inside a speed window"""
    a0, a1 = math.pi - fe, math.pi
    I = lambda g: 0.5 * (g(a1) - g(a0))
    axx = I(lambda q: math.cos(2 * q) - 2 * kr * q + kr * math.sin(2 * q))
    axy = I(lambda q: -math.sin(2 * q) - 2 * q + kr * math.cos(2 * q))
    ayx = I(lambda q: -math.sin(2 * q) + 2 * q + kr * math.cos(2 * q))
    ayy = I(lambda q: -math.cos(2 * q) - 2 * kr * q - kr * math.sin(2 * q))
    r = np.linspace(0.6, 1.9, 1500)
    H = lambda k, z: 1 / k / (1 - r ** 2 + 2j * z * r)
    gx, gy = H(kx, zx), H(ky, zy)
    A, B = gx * gy * (axx * ayy - axy * ayx), axx * gx + ayy * gy
    best = 1e9
    for s in (1, -1):
        L = -(B + s * np.sqrt(B * B - 4 * A)) / (2 * A) if fe > 0 else 0
        q = L.imag / L.real
        a = -2 * math.pi * L.real / (FLUTES * ktc) * (1 + q * q)
        ok = (a > 0) & np.isfinite(a)
        if speeds:
            eps = math.pi - 2 * np.arctan(q)
            hit = np.zeros_like(ok)
            for k in range(0, 40):
                n = 60 / (FLUTES * (eps + 2 * k * math.pi) / (2 * math.pi * f * r))
                hit |= (n > speeds[0]) & (n < speeds[1])
            ok &= hit
        if ok.any():
            best = min(best, float(a[ok].min()))
    return best


@lru_cache(None)
def chatter(D, L, kind, key, mat, ae):
    """longest axial cut without chatter at the worst speed, bending shape and process damping included; fixed point upwards"""
    p = dict(key)
    t = tool(D, L, kind, key)
    ktc, krc, _, _ = K(p, mat)
    fe = math.pi if ae >= D else math.acos(1 - 2 * ae / D)
    v = math.pi * D * RPM / 60                                      # mm/s
    n2 = FLUTES / 2 / math.pi * (fe / 2 + math.sin(2 * fe) / 4)     # share of time x cos^2, square to the wall
    t2 = FLUTES / 2 / math.pi * (fe / 2 - math.sin(2 * fe) / 4)
    wk = 2 * math.pi * t.f / 2 / t.k
    good = 0.0
    for ap in np.concatenate([np.arange(0.05, 1, 0.05), np.arange(1, t.flute + 0.01, 0.5)]):
        w = np.interp(np.linspace(0, ap, 40), t.s, t.psi) ** 2
        a_tip = float(np.trapezoid(w, np.linspace(0, ap, 40)))
        z = lambda q: p["zeta"] + p["c_pd"] * a_tip / v * q * wk
        if a_tip > limit(t.k, t.k, t.f, z(t2), z(n2), ktc, krc / ktc, fe, D):
            break
        good = float(ap)
    return good


APS = [0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.7, 1, 1.5, 2, 3, 4, 6, 8, 11, 14, 17, 20, 23, 26]
FZ = (0.0035, 0.005, 0.007)                                        # x D: 1000, 1440, 2000 mm/min for 4 mm


def best(D, L, kind, p, mat, aes, emax, margin=0.7):
    """most metal per minute with the wall inside emax, 0.7 of the chatter limit, a third of the breaking stress, 300 W"""
    key = tuple(sorted(p.items()))
    t, out = tool(D, L, kind, key), None
    for ae in aes:
        lim = chatter(D, L, kind, key, mat, ae) * margin
        for ap in APS:
            if ap > t.flute or ap > lim:
                break
            for f in FZ:
                if out and ap * ae * f * D * FLUTES * RPM / 1000 <= out["mrr"]:
                    continue
                c = cut(t, p, mat, ap, ae, f * D)
                if c["err"] <= emax and c["stress"] <= S_WORK and c["power"] <= P_MAX:
                    out = dict(c, ap=ap, ae=ae)
    return out


def finish(D, L, kind, p, mat, band, stock=0.1, passes=2):
    """finishing the wall in bands: first pass takes the stock, the next ones what the give left standing"""
    key = tuple(sorted(p.items()))
    t = tool(D, L, kind, key)
    if band > t.flute:
        return None
    e, res = 0.0, []
    for i in range(passes):
        have, new = (stock if i == 0 else e), 0.0
        for _ in range(40):
            new = 0.5 * new + 0.5 * min(have, cut(t, p, mat, band, max(have - new, 1e-4), 0.0035 * D)["err"])
        e = new
        res.append(round(e, 4))
    return {"band": band, "left_after_pass": res, "chatter_ok": bool(chatter(D, L, kind, key, mat, stock) * 0.7 >= band)}


def ball(D, L, p, mat, step=0.15, stock=0.1):
    """a ball mill's finishing pass: contact arc about step + 2 x stock, all of its push counted against the wall"""
    t = tool(D, L, "tip", tuple(sorted(p.items())))
    _, krc, _, kre = K(p, mat)
    F = (kre + krc * 0.005 * D) * (step + 2 * stock)
    return {"peak_N": round(F, 1), "err": round(F * (1 / t.k + 1 / p["k_machine"]), 4), "ridge": round(step ** 2 / 4 / D, 4)}


r3 = lambda x: float(f"{x:.3g}")
row = lambda c: c and {"ap": c["ap"], "ae": c["ae"], "feed": round(c["feed"], -1), "cm3_min": r3(c["mrr"]), "wall_err": r3(c["err"]), "peak_N": r3(c["peak"]), "stress_MPa": r3(c["stress"]), "power_W": r3(c["power"])}
SIDE = lambda D: [round(x * D, 3) for x in (0.0125, 0.025, 0.05, 0.075, 0.1)]


def table():
    out = {}
    for D in (4, 3, 2):
        for kind in ("tip", "long"):
            for L in range(10, 46, 5):
                if L < 2.75 * D + 1 and kind == "tip" and D == 4 and L < 13:
                    pass
                t = tool(D, L, kind, tuple(sorted(NOM.items())))
                o = {"k_tip_N_mm": r3(t.k), "f1_Hz": r3(t.f), "flute": round(t.flute, 1)}
                for mat in ("7075", "6061"):
                    q = {}
                    for nm, aes in (("side", SIDE(D)), ("slot", [D])):
                        for e in (0.05, 0.02):
                            q[f"{nm}_{e}"] = row(best(D, L, kind, NOM, mat, aes, e))
                        q[f"{nm}_0.05_hard"] = row(best(D, L, kind, HARD, mat, aes, 0.05))
                        q[f"{nm}_0.05_kind"] = row(best(D, L, kind, KIND, mat, aes, 0.05))
                    q["finish"] = [f for b in (D / 2, D, 2 * D, 11 if kind == "tip" else 6 * D) if (f := finish(D, L, kind, NOM, mat, b))]
                    q["finish_hard"] = [f for b in (D / 2, D, 2 * D) if (f := finish(D, L, kind, HARD, mat, b))]
                    o[mat] = q
                if D == 4 and kind == "tip":
                    o["ball"] = {m: {"nominal": ball(D, L, NOM, m), "hard": ball(D, L, HARD, m)} for m in ("7075", "6061")}
                out[f"D{D}_{kind}_{L}"] = o
                print(D, kind, L, o["k_tip_N_mm"], o["f1_Hz"], *[(q := o["7075"][n]) and (q["ap"], q["ae"], q["feed"], q["cm3_min"]) for n in ("side_0.05", "side_0.02", "side_0.05_hard", "slot_0.05", "slot_0.05_hard")], [f["left_after_pass"] for f in o["7075"]["finish"]], flush=True)
    return out


def checks():
    """his own two proven cuts, on a 4 mm cutter: 0.2 side at 2000 with the flutes' length, 0.7 deep full width at 1000"""
    o = {}
    for L in (15, 20, 25):
        for nm, p in (("nominal", NOM), ("hard", HARD), ("kind", KIND)):
            key = tuple(sorted(p.items()))
            t = tool(4, L, "long", key)
            a = cut(t, p, "6061", min(12, t.flute), 0.2, 0.0278)
            b = cut(t, p, "6061", 0.7, 4, 0.0139)
            o[f"{L}_{nm}"] = {"side": row(dict(a, ap=min(12, t.flute), ae=0.2)), "side_chatter_ap": chatter(4, L, "long", key, "6061", 0.2), "slot": row(dict(b, ap=0.7, ae=4)), "slot_chatter_ap": chatter(4, L, "long", key, "6061", 4)}
    return o


if __name__ == "__main__":
    c = checks()
    for k, v in c.items():
        print(k, v["side"]["wall_err"], v["side"]["power_W"], v["side"]["stress_MPa"], "chatter ap", v["side_chatter_ap"], "| slot", v["slot"]["wall_err"], v["slot"]["stress_MPa"], v["slot_chatter_ap"])
    data = {"inputs": IN, "fixed": {"rpm": RPM, "E_carbide": E, "core_x_D": D_CORE, "breaking_MPa": TRS, "work_MPa": S_WORK, "power_W": P_MAX, "runout": RUNOUT, "flutes": FLUTES}, "his_cuts": c, "table": table()}
    (HERE / "reach.json").write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8", newline="\n")
