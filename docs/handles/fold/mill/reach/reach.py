"""MILL-REACH: how deep his small cutters can go in aluminium -> reach.json beside this file. Units: mm, N, MPa, s. Everything is `simulated` from the sourced or assumed inputs in IN (REACH.md lists the links).
Cutting force: Ft = Ktc h + Kte, Fr = Krc h + Kre per mm of edge. Cutter: stepped carbide beam in a collet that can tilt, on a machine that gives way sideways. Bending, wall and chatter come from a simulation in time (chatter_sim.py); the zero-order chatter limit stands beside it as a check only: without helix and edge force it is too low for tall side cuts and too high for slots. Needs numba (python -m pip install --no-deps --target scratch/pylib numba llvmlite, PYTHONPATH=scratch/pylib).
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/mill/reach/reach.py"""
import hashlib
import json
import math
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np

from chatter_sim import mill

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
    """kind 'tip': flutes 2.75 D long, neck 0.95 D up to the collet (the 4 mm ones as sold); 'long': flutes as long as the reach up to 6.5 D, then a plain shank of D; 'long16': the same with 16 mm of flutes"""

    def __init__(self, D, L, kind, p):
        self.D, self.L, self.kind = D, L, kind
        self.flute = min(L - 2, 2.75 * D if kind == "tip" else float(kind[4:] or 6.5 * D))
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


def cut(t, p, mat, ap, ae, fz):
    """one steady pass, climb, 24000 rpm, in time (chatter_sim.py). ae = D is a slot. The machine only follows the mean push. A cut that runs away: ok False, no numbers"""
    D = t.D
    ktc, krc, kte, kre = K(p, mat)
    nz = max(3, math.ceil(ap / 0.1))
    z = (np.arange(nz) + 0.5) * ap / nz
    o = {"ap": float(ap), "ae": float(ae), "mrr": ap * ae * fz * FLUTES * RPM / 1000, "feed": fz * FLUTES * RPM}
    left, over, sc, big, push, tang, m1, m2 = mill(t.k, t.f, p["zeta"], float(D), FLUTES, math.radians(40), float(ap), np.interp(z, t.s, t.psi), np.clip(t.flute - z, 0, None), t.L - z, float(ae), fz, float(RPM), ktc, krc, kte, kre, p["c_pd"])
    if left < 0:
        return dict(o, ok=False, err=9.0, over=9.0, scatter=9.0, peak=9e9, stress=9e9, push=None, power=0.0)
    # stress: the larger of the tip's bend as a tip load and the moment of the cut itself; one tooth takes the run-out on top
    s1 = min(1.0, 2 * math.sqrt(ae / D * (1 - ae / D))) if ae < D / 2 else 1.0
    more = 1 + ktc * RUNOUT * s1 / (ktc * fz * s1 + kte)
    F = big * t.k
    neck = t.d[-1] if t.flute < t.L - 0.5 else D_CORE * D
    stress = more * 32 / math.pi * max(max(F * t.flute, m1) / (D_CORE * D) ** 3, max(F * t.L, m2) / neck ** 3)
    v = math.pi * D * RPM / 60 / 1000
    give = abs(push) / p["k_machine"]
    return dict(o, ok=True, err=max(left + give, over), left=left + give, over=over, scatter=sc, peak=F * more, stress=stress, push=abs(push), power=tang * v)


def limit(kx, ky, f, zx, zy, ktc, kr, fe, D):
    """zero-order limit (mm of tip depth), lowest over all speeds"""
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


APS = [0.1, 0.2, 0.3, 0.5, 0.7, 1, 1.5, 2, 3, 4, 6, 8, 11, 15, 20, 26]
FZ_SIDE, FZ_SLOT = 0.007, 0.0035                                   # x D: 2000 and 1000 mm/min for 4 mm, his own feeds
SCATTER = 0.003                                                    # mm, over this it chatters


def sweep(t, p, mat):
    """every width and depth; what each goal allows, by metal per minute"""
    D, got = t.D, []
    for ae in (*(round(x * D, 3) for x in (0.0125, 0.025, 0.05, 0.1)), D):
        for ap in APS:
            if ap > t.flute + 1e-6:
                break
            c = cut(t, p, mat, ap, ae, (FZ_SLOT if ae == D else FZ_SIDE) * D)
            got.append(c)
            if c["stress"] > 2 * S_WORK or c["err"] > 0.4 or c["power"] > P_MAX:
                break
    safe = [c for c in got if c["stress"] <= S_WORK and c["power"] <= P_MAX]
    out = {}
    for nm, f in (("side", lambda c: c["ae"] < D), ("slot", lambda c: c["ae"] == D)):
        for lab, e, quiet in (("rough", 0.15, False), ("0.05", 0.05, True), ("0.02", 0.02, True)):
            q = [c for c in safe if f(c) and c["err"] + 3 * (c["scatter"] if not quiet else 0) <= e and (c["scatter"] < SCATTER or not quiet)]
            out[f"{nm}_{lab}"] = row(max(q, key=lambda c: (round(c["mrr"], 4), -c["err"]))) if q else None
    return out


def finish(t, p, mat, band, stock=0.1, passes=3):
    """finishing the wall in a band this high: the first pass takes the stock, the next ones what the give left standing (root of: left = give at what is really cut). sings: chatter over 3 um in the pass that takes the stock; over: the deepest a pass cut under the wall's line"""
    if band > t.flute:
        return None
    have, res, sc, over = stock, [], [], 0.0
    for _ in range(passes):
        a, b = 0.0, have
        for _ in range(7):
            m = (a + b) / 2
            c = cut(t, p, mat, band, max(have - m, 5e-4), FZ_SIDE * t.D)
            if not c["ok"]:
                return {"band": band, "left_after_pass": None, "sings": True, "runs_away": True}
            a, b = (m, b) if c["left"] > m else (a, m)
        have, over = b, max(over, c["over"])
        res.append(round(have, 3))
        sc.append(round(c["scatter"], 4))
    return {"band": band, "left_after_pass": res, "scatter": sc, "over": round(over, 3), "sings": bool(sc[0] >= SCATTER)}


def ball(D, L, p, mat, step=0.15, stock=0.1):
    """a ball mill's finishing pass: contact arc about step + 2 x stock, all of its push counted against the wall"""
    t = tool(D, L, "tip", tuple(sorted(p.items())))
    _, krc, _, kre = K(p, mat)
    F = (kre + krc * 0.005 * D) * (step + 2 * stock)
    return {"peak_N": round(F, 1), "err": round(F * (1 / t.k + 1 / p["k_machine"]), 4), "ridge": round(step ** 2 / 4 / D, 4)}


r3 = lambda x: float(f"{x:.3g}")
row = lambda c: {"ap": c["ap"], "ae": c["ae"], "feed": round(c["feed"], -1), "cm3_min": r3(c["mrr"]), "wall_err": r3(c["err"]), "over": r3(c["over"]), "scatter": r3(c["scatter"]), "peak_N": r3(c["peak"]), "stress_MPa": r3(c["stress"]), "power_W": r3(c["power"])}
SETS = {"nominal": NOM, "hard": HARD, "kind": KIND}


def one(a):
    D, kind, L = a
    done = HERE.parents[4] / "scratch/reach" / f"row_{D}_{kind}_{L}_{hashlib.sha256((HERE / 'reach.py').read_bytes() + (HERE / 'chatter_sim.py').read_bytes()).hexdigest()[:10]}.json"
    if done.exists():
        return f"D{D}_{kind}_{L}", json.loads(done.read_text(encoding="utf-8"))
    o = {}
    for nm, p in SETS.items():
        t = tool(D, L, kind, tuple(sorted(p.items())))
        o[nm] = {"k_tip_N_mm": r3(t.k), "f1_Hz": r3(t.f), "flute": round(t.flute, 1)}
        for mat in ("7075", "6061"):
            o[nm][mat] = sweep(t, p, mat)
            o[nm][mat]["finish"] = [f for b in (D, 2.75 * D, 5 * D) if (f := finish(t, p, mat, b))]
        if D == 4 and kind == "tip":
            o[nm]["ball"] = {m: ball(D, L, p, m) for m in ("7075", "6061")}
    done.parent.mkdir(parents=True, exist_ok=True)
    done.write_text(json.dumps(o), encoding="utf-8", newline="\n")
    return f"D{D}_{kind}_{L}", o


def sensitivity(L=30):
    """one input at a time to its bad and good end: 4 mm, relieved neck, 7075"""
    o = {}
    for n in ["none", *[k for k in IN if not k.endswith("6061")]]:
        for i, lab in ((1, "kind"), (2, "hard")):
            p = dict(NOM)
            if n != "none":
                p[n] = IN[n][i]
            t = tool(4, L, "tip", tuple(sorted(p.items())))
            q = sweep(t, p, "7075")
            f = finish(t, p, "7075", 11)
            o[f"{n}_{lab}"] = {"rough_cm3_min": (q["side_rough"] or {}).get("cm3_min"), "quiet_0.05_cm3_min": (q["side_0.05"] or {}).get("cm3_min"), "finish_left": f["left_after_pass"]}
    return o


def checks():
    """his own two proven cuts, on a 4 mm cutter: 0.2 side at 2000 with the flutes' length, 0.7 deep full width at 1000; and the zero-order limit beside the simulation"""
    o = {}
    for L in (12, 15, 20, 25):
        for nm, p in SETS.items():
            key = tuple(sorted(p.items()))
            t = tool(4, L, "long", key)
            ap = min(12, t.flute)
            o[f"{L}_{nm}"] = {"side": row(cut(t, p, "6061", ap, 0.2, 0.028)), "slot": row(cut(t, p, "6061", 0.7, 4, 0.014)), "zero_order_side_ap": r3(chatter(4, L, "long", key, "6061", 0.2)), "zero_order_slot_ap": r3(chatter(4, L, "long", key, "6061", 4))}
    return o


if __name__ == "__main__":
    c = checks()
    for k, v in c.items():
        print(k, *[(n, v[n]["wall_err"], v[n]["scatter"], v[n]["stress_MPa"], v[n]["power_W"]) for n in ("side", "slot")], v["zero_order_side_ap"], v["zero_order_slot_ap"], flush=True)
    sens = sensitivity()
    for k, v in sens.items():
        print(k, v, flush=True)
    jobs = [(D, k, L) for D in (4, 3, 2) for k in (("tip", "long") if D == 4 else ("tip",)) for L in range(10, 46, 5)]
    tab = {}
    with ProcessPoolExecutor(4) as ex:
        for n, o in ex.map(one, jobs):
            tab[n] = o
            print(n, *[f"{s}:" + " ".join(str((q := o[s]["7075"][g]) and (q["ap"], q["ae"], q["cm3_min"])) for g in ("side_rough", "side_0.05", "side_0.02", "slot_rough", "slot_0.05")) for s in SETS], [(f["band"], f["left_after_pass"], f["sings"]) for s in ("nominal", "hard") for f in o[s]["7075"]["finish"]], flush=True)
    data = {"inputs_nominal_kind_hard": IN, "fixed": {"rpm": RPM, "E_carbide": E, "core_x_D": D_CORE, "breaking_MPa": TRS, "work_MPa": S_WORK, "power_W": P_MAX, "runout": RUNOUT, "flutes": FLUTES}, "his_cuts": c, "one_at_a_time_30mm": sens, "table": {n: tab[n] for n in (f"D{D}_{k}_{L}" for D, k, L in jobs)}}
    (HERE / "reach.json").write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8", newline="\n")
