"""STRING-SWING steps 1 and 3: where the string goes, and what its hits do to the bolt guide.

    python -m docs.dryfire.swing.guide        reads study.py's runs in scratch/settle/swing -> guide.json

where    every string node of the likely run, every 0.02 ms, against every CAD part that stands still (surface points 0.3 mm apart, part poses of
         his CAD's Load: bow latched, lever stowed) other than the guide and the deck, which the run itself pushes back from.
         The nut and the sear are left out: they turn when the bow is fired. First entry into the guide's place, with its speed.
bend     the guide bar as a beam (6061-T6, 4 lugs; zone A 12.3 mm4, 2.8 mm high; front cradle 27.4 mm4; docs/handoffs/BOLT-G.md 3.5) that rests on its
         lugs' floors and can lift off them, hit by the push of each run at the place where the string is. Largest bending stress, 276 MPa yield.
lugs     the push along the bow over the bearing face of one pair of lugs (0.5 x 2.1 mm each), the other pair taken as not touching.
Simulated on assumed loads; hand sections."""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
RUNS = REPO / "scratch" / "settle" / "swing"
E6061, YIELD, RHO = 68.9e9, 276.0, 2700.0
LUG = (-166.1e-3, -34.7e-3)
IA, IB, CA, CB = 12.3e-12, 27.4e-12, 1.6e-3, 2.6e-3  # m4; far fibre, m
AREA = 8.478e-3 / RHO / 160.5e-3  # his part's mass spread evenly


def slug(n: str) -> str:
    return re.sub(r"[^A-Za-z0-9.+-]+", "_", n)


def where(name: str = "likely") -> dict:
    import trimesh
    from scipy.spatial import cKDTree

    z = np.load(RUNS / f"{slug(name)}.npz")
    ns = int(z["ns"])
    P = np.stack([z["snap"][:, :ns], z["snap_y"][:, :ns], z["snap_z"][:, :ns]], -1) * 1e3
    P = np.concatenate([P[:, :-1] * (1 - a) + P[:, 1:] * a for a in (0.0, 0.25, 0.5, 0.75)], 1)
    t = np.arange(len(P)) * 0.02
    pm = json.loads((REPO / "px2_twin/web/3d/twin/partmap_px2_2026-12-25.json").read_text(encoding="utf-8"))
    skip = {b["node"] for b in pm["string"]["bodies"] if b.get("node")} | set(pm["limbs"]["nodes"])
    for k in ("cam_left", "cam_right", "limb_tip_left", "limb_tip_right", "nut", "sear"):
        skip |= set(pm["parts"][k]["nodes"])
    skip |= {"BoltGuide#1", "SliderBody_MidPlateV2#1", "MirrorSliderBody_MidPlateV2#1", "SliderBody_OutPlateV2#1", "MirrorSliderBody_OutPlateV2#1", "IgliCoating#1", "IgliCoating#2",
             "FrontLock#1", "FrontSpacer#1", "FrontSpacer#2", "PlateSliderV3#1", "PlateSliderV3_M#1"}
    sc = trimesh.load(REPO / "data/meshes/px2_2026-12-25/px2.glb", force="scene")
    m = t > 5.0
    Q, T = P[m].reshape(-1, 3), np.repeat(t[m], P.shape[1])
    lo, hi = Q.min(0) - 5, Q.max(0) + 5
    rows = []
    for n in sc.graph.nodes_geometry:
        if n in skip or re.match(r"Bolt_B\d+|BoltFletch", n):
            continue
        M, g = sc.graph[n]
        q = sc.geometry[g].copy()
        q.apply_transform(M)
        if (q.bounds[1] < lo).any() or (q.bounds[0] > hi).any():
            continue
        s = np.vstack([trimesh.sample.sample_surface_even(q, int(q.area / 0.09), seed=1)[0], q.vertices])
        near = np.all((Q > q.bounds[0] - 5) & (Q < q.bounds[1] + 5), axis=1)
        if near.any():
            d = cKDTree(s).query(Q[near])[0]
            i = int(d.argmin())
            rows.append(dict(part=n, gap_mm=round(float(d[i] - 1.3365), 2), t_ms=round(float(T[near][i]), 2), at_B=Q[near][i].round(1).tolist()))
    rows.sort(key=lambda r: r["gap_mm"])
    h, g = z["h"], z["g"]
    th, x, zz = h[:, 0] * 1e3, g[:, 9] * 1e3, g[:, 10] * 1e3
    i = np.flatnonzero((x > -25.1) & (th > 1.0))[0]
    return dict(run=name, note="gap from the served string's skin; 5 mm is the search range", closest_parts=rows[:6], first_over_the_cradle=dict(t_ms=round(float(th[i]), 2), z_mm=round(float(zz[i]), 2),
                speed_mps=round(float((x[i] - x[i - 20]) / (th[i] - th[i - 20])), 1)), farthest_back_mm=round(float(x[8000:].min()), 1), farthest_forward_mm=round(float(x.max()), 1))


class Bar:
    def __init__(self, n: int = 80):
        self.x = x = np.linspace(-172.1e-3, -11.7e-3, n + 1)
        N = 2 * (n + 1)
        K, M = np.zeros((N, N)), np.zeros((N, N))
        self.EI = np.where(0.5 * (x[1:] + x[:-1]) > -23e-3, IB, IA) * E6061
        self.c = np.where(0.5 * (x[1:] + x[:-1]) > -23e-3, CB, CA)
        for e in range(n):
            h = x[e + 1] - x[e]
            s = slice(2 * e, 2 * e + 4)
            self.k = np.array([[12, 6 * h, -12, 6 * h], [6 * h, 4 * h * h, -6 * h, 2 * h * h], [-12, -6 * h, 12, -6 * h], [6 * h, 2 * h * h, -6 * h, 4 * h * h]]) / h**3
            K[s, s] += self.EI[e] * self.k
            M[s, s] += RHO * AREA * h / 420 * np.array([[156, 22 * h, 54, -13 * h], [22 * h, 4 * h * h, 13 * h, -3 * h * h], [54, 13 * h, 156, -22 * h], [-13 * h, -3 * h * h, -22 * h, 4 * h * h]])
        w, V = np.linalg.eigh(np.linalg.solve(np.linalg.cholesky(M), np.linalg.solve(np.linalg.cholesky(M), K).T))
        self.V = np.linalg.solve(np.linalg.cholesky(M).T, V)[:, :16]  # two rigid and 14 bending shapes
        self.w2 = np.clip(w[:16], 0, None)
        self.w2[:2] = 0.0
        self.lug = [2 * int(np.abs(x - q).argmin()) for q in LUG]
        h = np.diff(x)[0]
        B = np.zeros((n, N))
        for e in range(n):
            B[e, 2 * e:2 * e + 4] = np.array([-6 / h, -4, 6 / h, -2]) / h * E6061 * self.c[e]
        self.B = B @ self.V

    def run(self, x: np.ndarray, fz: np.ndarray, dt: float = 1e-6, k_lug: float = 5e7) -> float:
        """Largest bending stress, MPa. fz: force on the bar, up positive. The lugs' floors push up only (two each, 5e7 N/m assumed); 1 % damping."""
        q, v, top = np.zeros(16), np.zeros(16), 0.0
        L = self.V[self.lug]
        node = 2 * np.clip(np.round((x * 1.0 - self.x[0]) / (self.x[1] - self.x[0])).astype(int), 0, len(self.x) - 1)
        c = 2 * 0.01 * np.sqrt(self.w2)
        sub = 2
        for i in range(len(fz)):
            f = self.V[node[i]] * fz[i]
            for _ in range(sub):
                u = L @ q
                a = f - self.w2 * q - c * v + L.T @ (k_lug * np.clip(-u, 0, None))
                v += a * dt / sub
                q += v * dt / sub
            if i % 5 == 0:
                top = max(top, float(np.abs(self.B @ q).max()))
        return top * 1e-6


def bend() -> dict:
    db = json.loads((HERE / "runs.json").read_text(encoding="utf-8"))
    bar, out = Bar(), {}
    for n, r in db.items():
        p = RUNS / f"{slug(n)}.npz"
        if not isinstance(r, dict) or r.get("guide_push_N", 0) < 1 or not p.exists():
            continue
        g = np.load(p)["g"]
        on = np.flatnonzero(g[:, 2] > 0.5)
        big = []
        for w in np.split(on, np.flatnonzero(np.diff(on) > 2000) + 1):  # hits less than 2 ms apart ring together
            s = slice(max(w[0] - 5, 0), w[-1] + 1000)
            big.append(bar.run(g[s, 9].astype(float), -g[s, 1].astype(float)))
        fx = float(np.abs(np.convolve(g[:, 0], np.ones(20) / 20, "same")).max())
        out[n] = dict(push_N=round(r["guide_push_N"], 0), bending_MPa=round(max(big), 0), u=round(max(big) / YIELD, 2), along_the_bow_N=round(fx, 0), lug_bearing_MPa=round(fx / (2 * 0.5 * 2.1), 0))
    return out


if __name__ == "__main__":
    d = dict(label="simulated on assumed loads, hand sections", where=where(), bend=bend())
    (HERE / "guide.json").write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(d["where"], indent=1))
    for n, r in sorted(d["bend"].items(), key=lambda q: -q[1]["bending_MPa"])[:15]:
        print(n, r)
