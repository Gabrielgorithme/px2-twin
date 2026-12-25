"""DRYFIRE-COUNT step 1b: does the mark creep on over 50 dry fires? One point with a rule that can ratchet (the FE's straight kinematic rule cannot).

Chaboche, three back-stresses, constants of 7075-T6 fitted on +-1.8 % cycles (Agius et al. 2018, table 1; their small fourth term left out):
yield 376 MPa, C 330000 / 8050 / 2849 MPa, g 2505 / 202 / 15. The elastic metal around the spot is a spring: stress = elastic stress - Kc x plastic
strain, Kc read from the FE (cam_cycle.json, `soft` run at the spot, first loading). Kc / 4 and 0 are run too; 0 is a bar with nothing around it.
Uniaxial, von Mises size, elastic stress with the whole ringing of ring.json.
    python -m docs.dryfire.count.point      -> point.json"""
from __future__ import annotations

import json

import numpy as np

from docs.dryfire.count.life import HERE, history, load, vm

E, SY = 71700.0, 376.0
C, G = np.array([330000.0, 8050.0, 2849.0]), np.array([2505.0, 202.0, 15.0])


def run(path, kc: float, n: int) -> list[float]:
    ep, x, out = 0.0, np.zeros(3), []
    for _ in range(n):
        for a, b in zip(path[:-1], path[1:]):
            m = max(1, int(abs(b - a) / 2.0))
            for se in np.linspace(a, b, m + 1)[1:]:
                for _ in range(200):
                    s = se - kc * ep - x.sum()
                    if abs(s) <= SY + 1e-6:
                        break
                    d = np.sign(s)
                    dp = min((abs(s) - SY) / (kc + (C - G * x * d).sum()) if kc + (C - G * x * d).sum() > 1 else 1e-5, 2e-5)
                    ep += dp * d
                    x += C * dp * d - G * x * dp
                if abs(ep) > 0.05:
                    return out + [100 * ep]
        out.append(100 * ep)
    return out


def main() -> None:
    inp, ring, cyc = load("life_in.json")["spots"], load("ring.json"), load("cam_cycle.json")
    out = {"label": "simulated, one point, constants of Agius 2018", "spots": {}}
    for name, st in (("string post neck", "string peak"), ("hub foot, by the cable groove", "cable peak")):
        s = inp[name]
        a, b = np.array(s["a"]), np.array(s["b"])
        soft = next(r for r in cyc["mid:soft:2"]["steps"] if r["state"] == st)["spots"][name]
        tp, ts = (2630, 2170) if st == "string peak" else (150, 5050)
        se = float(vm(a * tp + b * ts))
        kc = (se - float(vm(np.array(soft["stress_B_MPa"])))) / (soft["total_pct"] / 100)
        row = {"elastic_MPa": round(se), "Kc_MPa": round(kc)}
        ref = a * tp + b * ts
        for ev in ("dry fire, likely", "dry fire, high corner"):
            h = history(ring[ev])
            S = h[:, 2:3] * a + h[:, 1:2] * b
            x = vm(S) * np.sign((S * ref * [1, 1, 1, 2, 2, 2]).sum(1))
            keep = np.r_[True, np.abs(np.diff(x)) > 20]
            path = np.r_[0.0, x[keep], 0.0]
            for f in (1.0, 0.25, 0.0):
                e = run(path, f * kc, 50)
                row[f"{ev}, Kc x {f:g}"] = {"plastic strain after 1, 2, 5, 10, 50 fires, %": [round(e[min(i, len(e) - 1)], 4) for i in (0, 1, 4, 9, 49)], "fires run": len(e)}
        out["spots"][name] = row
    (HERE / "point.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
