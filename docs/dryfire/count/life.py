"""DRYFIRE-COUNT step 2: dry fires to a crack, by strain-life with the mean stress in it. Reads ring.json, cam_cycle.json, life_in.json; writes life.json.

    python -m docs.dryfire.count.life spots fine fine:cyc:1     once: stress per newton of string and cable at the cam's spots (linear solves in the FE cache) -> life_in.json
    python -m docs.dryfire.count.life            needs only the JSON files in this folder

Method. After the first dry fire the cam answers elastically (cam_cycle.json), so its stress is: what stays at no load + string x a + cable x b.
Every turning point of the 60 ms ringing goes through it. Two readings per spot:
  plane   normal stress and strain on 400 plane directions, rainflow, the worst direction (tension opens a crack)
  signed  von Mises of the swing, peak taken as tension even where it is compression: pessimistic
Damage is added by Miner's rule. Curves (all 7075-T6 unless said), SWT and Morrow on the first two:
  MC      Meggiolaro & Castro 2004, table 2, measured 7075-T6: E 71.9 GPa, sf' 709, b -0.056, ef' 0.12, c -0.75 (cyclic yield 494, K' 787, n' 0.07)
  median  same paper, table 3, medians of 81 aluminium alloys: sf' 1.9 Su, b -0.11, ef' 0.28, c -0.66 (Su 576)
  NASA    CR-2586, table 6, 137 tests of 7075-T6 bar: N = 9.03e-8 e^-5 + 8.21e-37 e^-16, e = (2 ea)^0.4 (smax/E)^0.6; scatter 0.383 in log10(N)
Machined surface: Shigley's ka = 4.51 Su^-0.265 = 0.837 at 1e6 cycles, nothing at half a cycle, put in the elastic slope b (assumed for aluminium).
Safe count: 2 standard deviations of that scatter, a factor of 5.8."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
E, NU, SU = 71900.0, 0.33, 576.0
KA = 4.51 * SU**-0.265
DB = math.log10(KA) / math.log10(2e6)
SAFE = 10 ** (2 * 0.383)
CURVE = {"MC": (709.0, -0.056, 0.12, -0.75), "median": (1.9 * SU, -0.11, 0.28, -0.66)}


def load(n):
    return json.loads((HERE / n).read_text(encoding="utf-8"))


def life(ea: float, smax: float, rule: str, curve: str, machined: bool = True, su: float = SU, e: float = E) -> float:
    """Cycles to a crack for one strain amplitude and peak stress."""
    if smax <= 0 or ea <= 1e-5:
        return math.inf
    k = KA if machined else 1.0
    if curve == "NASA":
        q = (2 * ea) ** 0.4 * (smax / e) ** 0.6
        n = 9.03e-8 * q**-5 + 8.21e-37 * q**-16
        return n * k ** (5 * math.log10(max(n, 1)) / 6)           # the same surface factor, on this curve's slope
    sf, b, ef, c = CURVE[curve]
    sf, b = sf * su / SU if curve == "median" else sf, b + (DB if machined else 0)
    sm = smax - ea * e                                            # elastic swing after the first fire
    lo, hi = -0.5, 14.0

    def f(x):
        n2 = 2 * 10**x
        if rule == "SWT":
            return sf**2 / e * n2 ** (2 * b) + sf * ef * n2 ** (b + c) - smax * ea
        return (sf - sm) / e * n2**b + ef * n2**c - ea
    if f(lo) < 0:
        return 10**lo
    if f(hi) > 0:
        return math.inf
    for _ in range(60):
        m = 0.5 * (lo + hi)
        lo, hi = (m, hi) if f(m) > 0 else (lo, m)
    return 10**lo


def rainflow(x: np.ndarray) -> list[tuple[int, int, float]]:
    """(index of the low point, of the high point, 1 or 0.5 cycle); ASTM E1049 three-point rule."""
    tp = [0]
    for i in range(1, len(x)):
        if len(tp) > 1 and (x[tp[-1]] - x[tp[-2]]) * (x[i] - x[tp[-1]]) >= 0:
            tp[-1] = i
        elif x[i] != x[tp[-1]]:
            tp.append(i)
    st, out = [], []
    pair = lambda a, b, n: out.append((a, b, n) if x[a] < x[b] else (b, a, n))  # noqa: E731
    for i in tp:
        st.append(i)
        while len(st) >= 3:
            r1, r2 = abs(x[st[-1]] - x[st[-2]]), abs(x[st[-2]] - x[st[-3]])
            if r1 < r2:
                break
            if len(st) == 3:
                pair(st[0], st[1], 0.5)
                st.pop(0)
            else:
                pair(st[-3], st[-2], 1.0)
                del st[-3:-1]
    for a, b in zip(st, st[1:]):
        pair(a, b, 0.5)
    return out


def vm(s):
    s = np.asarray(s, float)
    return np.sqrt(0.5 * ((s[..., 0] - s[..., 1])**2 + (s[..., 1] - s[..., 2])**2 + (s[..., 2] - s[..., 0])**2) + 3 * (s[..., 3:]**2).sum(-1))


def voigt_n(n):
    return np.stack([n[:, 0]**2, n[:, 1]**2, n[:, 2]**2, 2 * n[:, 0] * n[:, 1], 2 * n[:, 1] * n[:, 2], 2 * n[:, 2] * n[:, 0]])


def dirs(n=400):
    i = np.arange(n) + 0.5
    z = i / n
    f = np.pi * (1 + 5**0.5) * i
    r = np.sqrt(1 - z * z)
    return np.stack([r * np.cos(f), r * np.sin(f), z], 1)


def history(rec: dict) -> np.ndarray:
    """All turning points of cable and string of one run: t, cable, string, axle."""
    a = np.array(sorted({tuple(x) for k in ("cable", "string") for x in rec[k]}))
    return np.vstack([a, [a[-1, 0] + 1, 0, 0, 0]])


ALL = [("SWT", "MC"), ("Morrow", "MC"), ("SWT", "median"), ("Morrow", "median"), ("Walker", "NASA")]


def damage(S: np.ndarray, how: str, machined=True) -> dict:
    """Damage of one event from its stress history (n, 6), per curve."""
    if how == "signed":
        j = int(np.argmax(vm(S)))
        w = S - S[0]
        ref = S[j]
        x = np.array([vm(q) for q in w]) * np.sign((w * ref * [1, 1, 1, 2, 2, 2]).sum(1))
        x = x - x[j] + vm(S[j])
        X, G = x[:, None], x[:, None] / E
    else:
        D = voigt_n(dirs())
        X = S @ D
        tr = S[:, :3].sum(1)
        G = ((1 + NU) * X - NU * tr[:, None]) / E
    d = {f"{r}, {c}": np.zeros(X.shape[1]) for r, c in ALL}
    big = np.ptp(G, 0) > 0.35 * np.ptp(G, 0).max()
    for k in np.nonzero(big)[0]:
        for lo, hi, n in rainflow(G[:, k]):
            ea, sm = 0.5 * (G[hi, k] - G[lo, k]), max(X[lo, k], X[hi, k])
            if ea * E < 40:
                continue
            for r, c in ALL:
                d[f"{r}, {c}"][k] += n / life(ea, sm, r, c, machined)
    return {k: float(v.max()) for k, v in d.items()}


def scalar(smax: float, smin: float, rel: np.ndarray, **k) -> dict:
    """Damage of one dry fire where the stress follows one load; smax at the load's peak, smin at no load."""
    x = smin + (smax - smin) * rel
    out = {}
    for r, c in ALL:
        if k.get("only_median") and c != "median":
            continue
        q = {a: b for a, b in k.items() if a in ("su", "e")}
        e = q.get("e", E)
        out[f"{r}, {c}"] = sum(n / life(0.5 * (x[h] - x[lo]) / e, x[h], r, c, **q) for lo, h, n in rainflow(x) if x[h] - x[lo] > 80)
    return out


def summary(d: dict) -> dict:
    v = sorted(d.values())
    N = lambda q: float(f"{1 / q:.3g}") if q > 0 else None  # noqa: E731
    return dict(by_curve={k: N(q) for k, q in d.items()}, worst_curve=N(v[-1]), middle=N(v[len(v) // 2]), best_curve=N(v[0]), worst_curve_safe=N(v[-1] * SAFE))


LINEAR = {"fine": ("982b4a09a30d6b90", "4f11495e9c61171b"), "mid": ("f6859821b779bdd3", "6d19173ddbddb65d")}


def spots(mesh: str, run: str) -> None:
    from docs.dryfire.count.cam_cycle import R, SPOT

    c, s = (np.load(f"C:/PX2work/fe_cache/{k}/fields.npz") for k in LINEAR[mesh])
    X = R.B_to_part(c["nodes"])
    A = np.linalg.inv(np.array([[150.0, 5050.0], [2500.0, 2000.0]]))
    a, b = (A[i, 0] * c["stress"] + A[i, 1] * s["stress"] for i in (0, 1))
    cyc = load("cam_cycle.json")[run]
    out = {"what": f"cam t5, {mesh} mesh, residual stress from cam_cycle {run}, frame B: stress (xx yy zz xy yz zx, MPa) per N of string (a) and of cable (b); linear solves {LINEAR[mesh]}",
           "spots": {}}
    pick = {k: v[0] for k, v in cyc["spot_nodes"].items()}
    # the places in highest tension when the cable, or the string, pulls
    for nm, S in (("highest tension, cable peak", 150 * a + 5050 * b), ("highest tension, string peak", 2630 * a + 2170 * b), ("highest tension, second swing", 3130 * a + 130 * b)):
        T = np.empty((len(S), 3, 3))
        for i, j, q in ((0, 0, 0), (1, 1, 1), (2, 2, 2), (0, 1, 3), (1, 2, 4), (0, 2, 5)):
            T[:, i, j] = T[:, j, i] = S[:, q]
        pick[nm] = int(np.linalg.eigvalsh(T)[:, 2].argmax())
    fr = cyc["fields"]
    z = np.load(Path("C:/PX2work/fe_cache") / cyc["folder"] / fr)
    for k, j in pick.items():
        out["spots"][k] = dict(node=int(j), at_part=X[j].round(3).tolist(), a=(a[j]).tolist(), b=(b[j]).tolist(), stays_MPa=z["stress"][-1][j].round(2).tolist(),
                               ep_states_MPa=z["stress"][-5:, j].round(1).tolist(), total_plastic_pct=round(100 * float(z["peeq"][-1][j]), 4))
    (HERE / "life_in.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


def main() -> None:
    ring, inp = load("ring.json"), load("life_in.json")
    out = {"label": "simulated stresses on assumed loads; sourced curves, no test on his part", "safe_factor": round(SAFE, 2), "surface_factor_at_1e6": round(KA, 3), "cam": {}, "parts": {}}
    for k, s in inp["spots"].items():
        a, b, r0 = (np.array(s[q]) for q in ("a", "b", "stays_MPa"))
        row = dict(at_part=s["at_part"])
        for run in [n for n in ring if n.startswith("dry fire")] + ["shot 190 gr"]:
            h = history(ring[run])
            S = r0 + h[:, 2:3] * a + h[:, 1:2] * b
            for how in ("plane", "signed"):
                row[f"{run} | {how}"] = summary(damage(S, how))
            if run == "dry fire, likely":
                row["dry fire, likely, polished | plane"] = summary(damage(S, "plane", False))
                p = [q for q in ring[run]["cable"] + ring[run]["string"] if q[0] < 9.0]
                S1 = r0 + np.array([[q[2] for q in sorted(p)]]).T * a + np.array([[q[1] for q in sorted(p)]]).T * b
                row["dry fire, likely, first swing only | plane"] = summary(damage(np.vstack([r0, S1, r0]), "plane"))
        out["cam"][k] = row
    # share of the design peak through the ringing; the high corner's share goes above 1
    share = {k: (lambda h: dict(cable=h[:, 1] / 5050.0, axle=h[:, 3] / 4750.0))(history(ring[k])) for k in ("dry fire, likely", "dry fire, high corner")}
    for k, v in PARTS.items():
        q = {a: v[a] for a in ("su", "e", "only_median") if a in v}
        out["parts"][k] = dict(v, **{k2: summary(scalar(v["smax"], v["smin"], g[v["follows"]], **q)) for k2, g in share.items()})
    (HERE / "life.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    for k, r in out["cam"].items():
        print(k, r["at_part"])
        for n, v in r.items():
            if isinstance(v, dict):
                print("   ", n, v["worst_curve"], v["middle"], v["best_curve"], "| safe", v["worst_curve_safe"])
    for k, r in out["parts"].items():
        print(k, {q: (r[q]["worst_curve_safe"], r[q]["worst_curve"], r[q]["middle"], r[q]["best_curve"]) for q in share})


# spots whose stress follows one load. smax: elastic or, over yield, the solved elastic-plastic value; smin = smax - elastic swing
PARTS = {
    "Cable mount w13, slot edge": dict(smax=362.0, smin=0.0, follows="cable", source="docs/dryfire/parts/tens.json w13"),
    "Cable mount w13, rear corner": dict(smax=347.0, smin=0.0, follows="cable", source="same"),
    "Cable knob w13, foot's edge": dict(smax=363.0, smin=0.0, follows="cable", source="same, w13_fine, one node still climbing"),
    "Limb clamp, slot face over the bore": dict(smax=484.0, smin=484.0 - 529.0, follows="axle", source="settle/parts_fe.json clamp_s; swing u 1.15 x 460"),
    "Limb clamp, cap's bore mouth": dict(smax=507.0, smin=507.0 - 556.0, follows="axle", source="settle/parts_fe.json clamp_s; swing: SHOT-CORD 0.70 x 338 at 2020 N, x 4750 / 2020"),
    "Riser, window end": dict(smax=359.0, smin=0.0, follows="axle", source="settle/parts.md u 0.78 x 460"),
    "Rear limb holder (6061), inner corner": dict(smax=229.0, smin=0.0, follows="axle", su=310.0, e=68900.0, only_median=True, source="settle/parts.md u 0.83 x 276; Su 310 assumed"),
}

if __name__ == "__main__":
    spots(*sys.argv[2:4]) if sys.argv[1:2] == ["spots"] else main()
