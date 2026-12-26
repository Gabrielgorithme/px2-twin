"""DRYFIRE-HITS step 1 and 2: the parts that take the string's hits, as beams under each run's pushes. -> parts.json

    python -m docs.dryfire.hits.parts        reads study.py's runs in scratch/settle/hits

rails   the strip of a plate above its upper slot (z 19.1 to 23), 168 mm between its ends: OutPlateV2 (2 mm thick) under the pushes at |y| 11.5,
        MidPlateV2 (4 mm) under those at |y| 4.5. Held at both ends; section at every 1 mm cut from the CAD export.
guide   the bolt guide on the floors of its four lugs, free to lift off them (as docs/dryfire/swing/guide.py), with the CAD's own section.
arm     BoltHoldArm on its hinge, bent by the pushes at the arm: free to turn when pushed up, held by its stop when pushed down. `screw`: the hinge
        screw M2x10 as a 3.5 mm stub out of the bracket's ear (core 1.57 mm), the arm's 1.8 g thrown on it by the pushes along the bow.
These read the runs `draws`, where the parts do not move; the runs `gives`, where guide and strip bend in the string's way, carry their own stress:
`gives` in parts.json, with when and how fast the guide leaves its pockets (its lugs stand 2.2 to 2.6 mm deep in them, nothing holds it down).
Elastic, 1 % damping, 1 us steps; largest bending stress along the beam at any time, MPa. The string was pushed off a part that does not give, so
the pushes are on the high side. Simulated load, hand beam."""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np

from docs.dryfire.hits import behind

HERE = Path(__file__).resolve().parent
RUNS = HERE.parents[2] / "scratch" / "settle" / "hits"
AL7, AL6 = dict(E=71.7e9, rho=2810.0, Sy=460.0), dict(E=68.9e9, rho=2700.0, Sy=276.0)


def section(m, x: float) -> tuple[float, float, float]:
    """Area, I, I / far fibre (m) of the topmost piece of the cut at x (mm), bending in z."""
    import shapely

    s = m.section([1, 0, 0], [x, 0, 0])
    g = shapely.Polygon()
    for loop in s.discrete:
        if len(loop) > 3:
            g = g.symmetric_difference(shapely.Polygon(loop[:, [1, 2]]).buffer(0))
    g = max(shapely.get_parts(g), key=lambda q: q.bounds[3])
    lo, hi = g.bounds[1], g.bounds[3]
    e = np.linspace(lo, hi, 301)
    z, dz = (e[1:] + e[:-1]) / 2, e[1] - e[0]
    w = shapely.length(shapely.intersection(g, [shapely.LineString([(-50, q), (50, q)]) for q in z]))
    A = (w * dz).sum()
    c = (w * z).sum() * dz / A
    I = (w * (z - c)**2).sum() * dz
    return A * 1e-6, I * 1e-12, I / max(hi - c, c - lo) * 1e-9


class Beam:
    """Bernoulli beam along x, `hold`: x of points held (both deflection and slope), or floors at `lugs` that only push up."""

    def __init__(self, m, x0: float, x1: float, mat: dict, hold=(), lugs=(), pin=(), n: int = 84, modes: int = 24):
        self.x = x = np.linspace(x0, x1, n + 1) * 1e-3
        h = x[1] - x[0]
        sec = np.array([section(m, float(q) * 1e3 + 0.013) for q in (x[1:] + x[:-1]) / 2])
        N = 2 * (n + 1)
        K, M, B = np.zeros((N, N)), np.zeros((N, N)), np.zeros((n, N))
        for e, (A, I, W) in enumerate(sec):
            s = slice(2 * e, 2 * e + 4)
            K[s, s] += mat["E"] * I / h**3 * np.array([[12, 6 * h, -12, 6 * h], [6 * h, 4 * h * h, -6 * h, 2 * h * h], [-12, -6 * h, 12, -6 * h], [6 * h, 2 * h * h, -6 * h, 4 * h * h]])
            M[s, s] += mat["rho"] * A * h / 420 * np.array([[156, 22 * h, 54, -13 * h], [22 * h, 4 * h * h, 13 * h, -3 * h * h], [54, 13 * h, 156, -22 * h], [-13 * h, -3 * h * h, -22 * h, 4 * h * h]])
            B[e, s] = np.array([0, -1, 0, 1]) / h * mat["E"] * I / W  # at the piece's middle
        free = np.setdiff1d(np.arange(N), [2 * int(np.abs(x - q * 1e-3).argmin()) + k for q in hold for k in (0, 1)] + [2 * int(np.abs(x - q * 1e-3).argmin()) for q in pin])
        L = np.linalg.cholesky(M[np.ix_(free, free)])
        w2, V = np.linalg.eigh(np.linalg.solve(L, np.linalg.solve(L, K[np.ix_(free, free)]).T))
        self.V = np.zeros((N, min(modes, len(free))))
        self.V[free] = np.linalg.solve(L.T, V[:, :self.V.shape[1]])
        self.w2 = np.clip(w2[:self.V.shape[1]], 0, None)
        if lugs:
            self.w2[:2] = 0.0
        up = np.zeros(N)
        up[::2] = 1.0
        self.weight = -9.81 * self.V.T @ (M @ up) * bool(lugs)
        self.lug = [2 * int(np.abs(x - q * 1e-3).argmin()) for q in lugs]
        self.B, self.Sy, self.sec = B @ self.V, mat["Sy"], sec

    def run(self, at: np.ndarray, f: np.ndarray, dt: float = 1e-6, k_lug: float = 5e7) -> dict:
        """at: place of the push (m), f: push up +, one per step."""
        q, v, top = np.zeros(len(self.w2)), np.zeros(len(self.w2)), (0.0, 0, 0)
        c, L, Z, down = 0.02 * np.sqrt(self.w2), self.V[self.lug], self.V[::2], 0.0
        node = 2 * np.clip(np.round((at - self.x[0]) / (self.x[1] - self.x[0])).astype(int), 0, len(self.x) - 1)
        sub = max(1, int(np.ceil(dt * np.sqrt(self.w2[-1]) / 0.8)))
        for i in range(len(f)):
            g = self.V[node[i]] * f[i]
            for _ in range(sub):
                a = g - self.w2 * q - c * v
                if self.lug:
                    a = a + L.T @ (k_lug * np.clip(-(L @ q), 0, None))
                v += a * dt / sub
                q += v * dt / sub
            if i % 4 == 0:
                s = np.abs(self.B @ q)
                j = int(s.argmax())
                if s[j] > top[0]:
                    top = (float(s[j]), j, i)
                down = max(down, float(np.abs(Z @ q).max()))
        return dict(MPa=top[0] * 1e-6, x_mm=float((self.x[top[1]] + self.x[top[1] + 1]) / 2 * 1e3), step=top[2], moves_mm=down * 1e3)


def flex():
    """Guide and OutPlateV2's top strip for swing/model.py with `gives`: they bend while the string pushes them."""
    sc = behind.scene()
    b = [Beam(behind.part(sc, "BoltGuide#1"), -172, -11.8, AL6, lugs=(-166.1, -34.7)), Beam(behind.part(sc, "SliderBody_OutPlateV2#1"), -182, 2, AL7, hold=(-182, 2))]
    fa = np.array([[q.x[0], q.x[1] - q.x[0], share, count] for q, share, count in zip(b, (2.0, 1.0), (1.0, 2.0))])  # one guide, two plates in a half model
    lug = np.zeros((2, 2, b[0].V.shape[1]))
    lug[0] = b[0].V[b[0].lug]
    return fa, np.stack([q.V[::2] for q in b]), np.stack([q.w2 for q in b]), np.stack([q.weight for q in b]), lug, np.stack([q.B for q in b])


def pushes(z, st: int, x_from: float = -1e3, x_to: float = 1e3) -> list[tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]]:
    """Per group of hits less than 2 ms apart: step, place x, force on the part up and forward, both sides together."""
    r, h = z["rows"], z["hits"][:, st]
    k = (h[:, 2] > 0.5) & (h[:, 3] * 1e3 > x_from) & (h[:, 3] * 1e3 < x_to)
    r, h = r[k], h[k]
    out = []
    for w in np.split(np.arange(len(r)), np.flatnonzero(np.diff(r) > 2000) + 1) if len(r) else []:
        n = r[w[-1]] - r[w[0]] + 1000
        at, fz, fx = np.full(n, h[w[0], 3], float), np.zeros(n), np.zeros(n)
        i = r[w] - r[w[0]]
        at[i], fz[i], fx[i] = h[w, 3], -h[w, 1], -h[w, 0]
        for a, b in zip(i[:-1], i[1:]):
            at[a + 1:b] = at[a]
        out.append((r[w[0]], at, fz, fx))
    return out


def hinge(z) -> dict:
    """The hold-down arm's hinge screw under the pushes along the bow."""
    m_arm, k_screw = behind.arm_numbers()["mass_g"] * 1e-3, 3 * 205e9 * np.pi * 1.57e-3**4 / 64 / 3.5e-3**3
    x = v = top = 0.0
    for t0, at, fz, fx in pushes(z, 3):
        for f1 in np.r_[fx, np.zeros(1000)]:
            v += (f1 - k_screw * x) / m_arm * 1e-6
            x += v * 1e-6
            top = max(top, abs(x) * k_screw)
    return dict(screw=dict(N=float(f"{top:.3g}"), MPa=float(f"{top * 3.5e-3 / (np.pi * 1.57e-3**3 / 32) * 1e-6:.3g}")))


def strongest(z) -> dict:
    """Strongest push per place and stretch of x, both sides, with its direction."""
    rec = {}
    for st, y in enumerate(z["ys"]):
        for tag, lo, hi in (("", -1e3, -10), (" notch", -10, 2.4), (" horn", 2.4, 60)) if st in (1, 2) else (("", -1e3, 1e3),):
            h = z["hits"][:, st]
            k = np.flatnonzero((h[:, 2] > 0) & (h[:, 3] * 1e3 > lo) & (h[:, 3] * 1e3 <= hi))
            if len(k):
                i = k[h[k, 2].argmax()]
                q = int(z["rows"][i]) // 20
                q = min(q, len(z["snap"]) - 1)
                X, Y = z["snap"][q], z["snap_y"][q]
                j = int(np.argmax(Y > max(y * 1e3, 0.8)))
                ang = abs(np.degrees(np.arctan2(Y[j] - Y[max(j - 1, 0)], X[j] - X[max(j - 1, 0)])))
                rec[f"place {st}{tag}"] = dict(y_mm=round(float(y) * 1e3, 2), push_N=round(float(h[i, 2])), forward_N=round(-float(h[i, 0])), up_N=round(-float(h[i, 1])), x_mm=round(float(h[i, 3]) * 1e3, 1),
                                               z_mm=round(float(h[i, 4]) * 1e3, 1), t_ms=round(float(z["rows"][i]) / 1000, 2), cord_to_bow_deg=round(float(min(ang, 180 - ang))))
    return rec


def main() -> None:
    sc = behind.scene()
    P = {n: behind.part(sc, n) for n in ("SliderBody_OutPlateV2#1", "SliderBody_MidPlateV2#1", "BoltGuide#1", "BoltHoldArm#1")}
    beams = {"out_rail": (Beam(P["SliderBody_OutPlateV2#1"], -182, 2, AL7, hold=(-182, 2)), 2, 0.5, (-182, 2)),
             "mid_rail": (Beam(P["SliderBody_MidPlateV2#1"], -183, -10, AL7, hold=(-183, -10)), 1, 0.5, (-183, -10)),
             "guide": (Beam(P["BoltGuide#1"], -172, -11.8, AL6, lugs=(-166.1, -34.7)), 0, 1.0, (-1e3, 1e3)),
             "arm": (Beam(P["BoltHoldArm#1"], -206, -154.9, AL7, hold=(-206,), modes=10), 3, 1.0, (-1e3, 1e3))}
    arm_up = Beam(P["BoltHoldArm#1"], -206, -154.9, AL7, pin=(-206,), modes=10)
    out = {}
    for f in sorted(RUNS.glob("*.npz")):
        name = f.stem
        if name.endswith("gives"):
            continue
        z = np.load(f)
        rec = {}
        for b, (beam, st, share, lim) in beams.items():
            best = dict(MPa=0.0)
            for t0, at, fz, _ in pushes(z, st, *lim):
                r = beam.run(at, fz * share) if b != "arm" else max(beam.run(at, np.minimum(fz, 0)), arm_up.run(at, np.maximum(fz, 0)), key=lambda q: q["MPa"])
                if r["MPa"] > best["MPa"]:
                    best = r | dict(t_ms=(t0 + r.pop("step")) / 1000, u=r["MPa"] / beam.Sy, push_N=float(np.abs(fz).max()))
                    best.pop("step", None)
            rec[b] = {k: float(f"{v:.3g}") for k, v in best.items()}
        rec |= hinge(z) | strongest(z)
        out[re.sub("_", " ", name)] = rec
        print(name, {b: (rec[b]["MPa"], rec[b].get("x_mm")) for b in beams}, flush=True)
    for f in sorted(RUNS.glob("*_gives.npz")):
        z = np.load(f)
        b, name = z["bend"], f.stem[:-6].replace("_", " ")
        mv = b[:, 0, 2] * 1e3
        o = np.flatnonzero(mv > 2.6)
        k = int(o[0]) if len(o) else len(b)
        j = min(k + 125, len(b) - 1)
        push = {k: v["push_N"] for k, v in strongest(z).items()}
        arm = max((max(q.run(at, g(fz, 0))["MPa"] for q, g in ((beams["arm"][0], np.minimum), (arm_up, np.maximum))) for _, at, fz, _ in pushes(z, 3)), default=0.0)
        out[name]["gives"] = dict(arm_MPa=round(arm), screw_MPa=hinge(z)["screw"]["MPa"], horn_N=max(push.get("place 1 horn", 0), 0), notch_N=push.get("place 1 notch", 0), stop_sleeve_N=push.get("place 4", 0), guide_seated_MPa=round(float(b[:k, 0, 0].max()) * 1e-6), guide_any_MPa=round(float(b[:, 0, 0].max()) * 1e-6), guide_out_at_ms=round(k * 0.004, 1) if len(o) else None,
                                  guide_up_mps=round(float((mv[j] - mv[k]) / ((j - k) * 0.004)), 1) if len(o) else 0.0, guide_highest_mm=round(float(mv.max())), strip_MPa=round(float(b[:, 1, 0].max()) * 1e-6),
                                  strip_moves_mm=round(float(np.abs(b[:, 1, 2]).max()) * 1e3, 2), guide_push_N=round(float(z["hits"][:, 0, 2].max())), strip_push_N=round(float(z["hits"][:, 2, 2].max())))
    d = [r for n, r in out.items() if n.startswith("draw")]
    keys = sorted({k for r in d for k in r} - {"gives"})
    summ = {}
    for k in ("guide_seated_MPa", "guide_any_MPa", "strip_MPa", "strip_moves_mm", "guide_push_N", "strip_push_N", "guide_up_mps", "guide_highest_mm", "arm_MPa", "screw_MPa", "horn_N", "notch_N", "stop_sleeve_N"):
        v = np.array([r["gives"][k] for r in d if "gives" in r], float)
        summ["gives " + k] = dict(draws=len(v), typical=float(f"{np.median(v):.3g}"), nine_in_ten=float(f"{np.percentile(v, 90):.3g}"), worst=float(f"{v.max():.3g}"))
    summ["gives, guide leaves its pockets"] = dict(draws=len(v), left=sum(r["gives"]["guide_out_at_ms"] is not None for r in d if "gives" in r))
    for k in keys:
        v = np.array([r.get(k, {}).get("MPa", r.get(k, {}).get("push_N", 0.0)) for r in d], float)
        summ[k] = dict(of="MPa" if k in beams or k == "screw" else "N, both sides", draws=len(d), hit_in=int((v > 0).sum()), typical=float(f"{np.median(v):.3g}"), nine_in_ten=float(f"{np.percentile(v, 90):.3g}"), worst=float(f"{v.max():.3g}"))
    (HERE / "parts.json").write_text(json.dumps(dict(label="simulated load on assumed inputs, elastic hand beams", summary=summ, runs=out), indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(summ, indent=0))


if __name__ == "__main__":
    main()
