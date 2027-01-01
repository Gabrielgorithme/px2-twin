"""HANDLE-KEY-STATE: every place the key can settle in with the handle down, found with rigid outlines. simulated (rigid parts, springy touch, no friction); it finds the states, the 3D solves (steps.py) give stresses.
Outlines: the solve's own bodies (downK_left_050.brep, his saved parts) cut at y 0.05 (hook lip and key) and y +-6 (key and both slots), sampled every 0.01 mm.
Four movements: the key's x, z and turn; the handle on its two links (exact four-bar). Energy = touch (k x depth^2 / 2 per mm of outline) + the key's rod held along x by the handle - work of the load.
Run: python docs/fe/handle_key_state/planar.py -> planar.json"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BREP = ROOT / "scratch/key_seat_keep_cad0101/downK_left_050.brep"
B0, B, A0, A = (np.array(q) for q in ((-346.2, -6.5), (-328.4, -33.7), (-334.2, -14.3), (-344.8, -31.5)))      # pins: bow piece and grip, long link and short link
ROD = np.array([-293.19, -41.18])
F = np.array([-375.877, -136.808])                                 # 400 N knock at the toe (assumed)


def outlines():
    f = ROOT / "scratch/key_state/outlines.npz"
    if f.exists():
        return dict(np.load(f))
    import gmsh
    o = {}
    gmsh.initialize(["g", "-nopopup"])
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    for name, i, y in (("key0", 2, 0.05), ("lip", 6, 0.05), ("keyL", 2, 6.0), ("keyR", 2, -6.0), ("slotL", 0, 6.0), ("slotR", 3, -6.0)):
        gmsh.clear()
        b = [e for e in occ.importShapes(str(BREP)) if e[0] == 3]
        p = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(*q) for q in (lambda c: zip(c, c[1:] + c[:1]))([occ.addPoint(x, y, z) for x, z in ((-312, -44), (-290, -44), (-290, -20), (-312, -20))])])])
        s = [e for e in occ.intersect([(2, p)], [b[i]], removeTool=False)[0] if e[0] == 2]
        occ.synchronize()
        pts = []
        for e in s:
            for _, c in gmsh.model.getBoundary([e], oriented=False):
                lo, hi = (v[0] for v in gmsh.model.getParametrizationBounds(1, c))
                n = max(8, int(occ.getMass(1, c) / 0.01))
                t = np.linspace(lo, hi, n + 1)
                t = (t[1:] + t[:-1]) / 2
                X = np.array(gmsh.model.getValue(1, c, t)).reshape(-1, 3)[:, [0, 2]]
                D = np.array(gmsh.model.getDerivative(1, c, t)).reshape(-1, 3)[:, [0, 2]]
                N = np.c_[D[:, 1], -D[:, 0]] / np.linalg.norm(D, axis=1)[:, None]
                q = X[len(X) // 2] + 1e-3 * N[len(X) // 2]         # out of the metal
                if gmsh.model.isInside(3, b[i][1], [q[0], y, q[1]]):
                    N = -N
                m = (X[:, 0] > -311.9) & (X[:, 0] < -290.1) & (X[:, 1] > -43.9) & (X[:, 1] < -20.1)
                pts.append(np.c_[X, N, np.full(len(X), occ.getMass(1, c) / n)][m])
        o[name] = np.concatenate(pts)
    gmsh.finalize()
    np.savez(f, **o)
    return o


def turn(a):
    return np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])


def grip(p):
    """the grip's turn a and the move of its pin B when the long link turns by p (the short link keeps its length)"""
    b = B0 + turn(p) @ (B - B0)
    a = 0.0
    for _ in range(12):
        q = b + turn(a) @ (A - B) - A0
        g = q @ q - (A - A0) @ (A - A0)
        a -= g / (2 * q @ (turn(a) @ np.array([-(A - B)[1], (A - B)[0]])))
    return a, b - B


class Model:
    def __init__(self, k=1.0e5, gap=0.05, shift=0.0, load=0.0, slide=0.0, tip=None, width=(1.0, 1.0)):
        """gap: the right slot higher (mm), shift: slots and key apart, both flanks (+ more play), load: knock's line off by this much (mm, along its normal), slide: the key rests this much farther out (+) or in (-) along x than drawn; friction keeps it there, as the 3D model's hold does, tip: hold the key at this tilt against the grip (degrees, + as the accepted solves) and read the couple it takes"""
        self.o, self.k, self.slide, self.load, self.tip, self.w = outlines(), k, slide, load, tip, width
        n = np.array([0.2079, 0.9781])
        s = {"slotL": 0.0, "slotR": gap - 0.05}                    # the file has the 0.05 in it
        for q, g in s.items():
            P = self.o[q].copy()
            P[:, :2] += g * n
            P[:, :2] -= 0.5 * shift * P[:, 2:4] * (abs(P[:, 2:4] @ n) > 0.9)[:, None]
            self.o[q] = P
        near = {"key0": ("lip",), "lip": ("key0",), "keyL": ("slotL",), "keyR": ("slotR",), "slotL": ("keyL",), "slotR": ("keyR",)}
        raw = dict(self.o)
        for q in near:                                             # only what can ever touch (1.5 mm), every second point of the key
            d = cKDTree(raw[near[q][0]][:, :2]).query(raw[q][:, :2])[0]
            self.o[q] = raw[q][d < 1.5][:: 3 if q[:3] == "key" else 1] * ([1, 1, 1, 1, 3.0] if q[:3] == "key" else 1.0)
        self.t = {q: cKDTree(v[:, :2]) for q, v in self.o.items()}

    def depth(self, P, other, N):
        """how deep points P stand in the body of outline `other`; None where not near"""
        d, i = self.t[other].query(P, distance_upper_bound=0.6)
        ok = np.isfinite(d)
        q = self.o[other][np.where(ok, i, 0)]
        s = np.einsum("ij,ij->i", q[:, :2] - P, q[:, 2:4])
        return np.where(ok & (s > 0), s, 0.0)

    def place(self, v):
        a, m = grip(v[3] * 1e-2)
        return v[:2], v[2] * 1e-2, a, m

    def touch(self, v):
        t, th, a, m = self.place(v)
        c = np.array([-301.5, -30.0])
        R, G = turn(th), turn(a)
        out = {}
        K = lambda n: ((self.o[n][:, :2] - c) @ R.T + c + t, self.o[n][:, 2:4] @ R.T, self.o[n][:, 4])
        P, N, w = K("key0")
        out["lip"] = (P, self.depth(P, "lip", N), w, self.w[0], N)
        for s in "LR":
            P, N, w = K("key" + s)
            Q = (P - B - m) @ G + B                                 # in the grip's own axes
            out[s] = (P, self.depth(Q, "slot" + s, N), w, self.w[1], N)
        return out

    def work(self, v):
        t, th, a, m = self.place(v)
        n = np.array([-F[1], F[0]]) / np.linalg.norm(F)
        p = TOE + self.load * n
        return F @ (B + m + turn(a) @ (p - B) - p)

    def energy(self, v, f=1.0, touch=True):
        e = sum(0.5 * self.k * W * (d * d * w).sum() for _, d, w, W, _ in self.touch(v).values()) if touch else 0.0
        t, th, a, m = self.place(v)
        c = np.array([-301.5, -30.0])
        rk = c + t + turn(th) @ (ROD - c) - ROD
        rg = B + m + turn(a) @ (ROD - B) - ROD
        e += 0.5 * 2.0e4 * ((rk - rg)[0] - self.slide) ** 2
        if self.tip is not None:
            e += 0.5 * 2.0e7 * (th - a + np.radians(self.tip)) ** 2
        return e - f * self.work(v)

    def slope(self, v, f):
        """the energy's slope and (Gauss-Newton) stiffness, each point's partner on the other outline kept while v moves a hair: one search per call"""
        h, E4 = 1e-4, np.eye(4)
        g, H = np.zeros(4), np.zeros((4, 4))
        c = np.array([-301.5, -30.0])
        for n, other, W in (("key0", "lip", self.w[0]), ("keyL", "slotL", self.w[1]), ("keyR", "slotR", self.w[1])):
            X, w = self.o[n][:, :2], self.o[n][:, 4]

            def moved(v, X=X, n=n):
                t, th, a, m = self.place(v)
                P = (X - c) @ turn(th).T + c + t
                return P if n == "key0" else (P - B - m) @ turn(a) + B
            P = moved(v)
            d, i = self.t[other].query(P, distance_upper_bound=0.6)
            i = np.where(np.isfinite(d), i, 0)
            q = self.o[other][i]
            s = np.einsum("ij,ij->i", q[:, :2] - P, q[:, 2:4])
            k = np.isfinite(d) & (s > 0)
            if k.any():
                J = np.stack([-np.einsum("ij,ij->i", moved(v + h * e, X[k]) - moved(v - h * e, X[k]), q[k, 2:4]) / (2 * h) for e in E4], 1)
                kw = self.k * W * w[k]
                g += J.T @ (kw * s[k])
                H += J.T @ (kw[:, None] * J)
        rest = lambda v: self.energy(v, f, touch=False)
        r0, rp, rm = rest(v), [rest(v + h * e) for e in E4], [rest(v - h * e) for e in E4]
        g += (np.array(rp) - rm) / (2 * h)
        H += np.diag((np.array(rp) + rm - 2 * r0) / h ** 2)
        return g, H

    def settle(self, v, steps=(0.02, 0.1, 0.3, 0.6, 1.0), turns=500):
        """downhill from v, the load in steps: short moves (0.05 mm, 0.3 degrees at most) that always lower the energy, so it stays in the valley it starts in. `stiff`: true stiffness there, all positive = it stays"""
        v = np.array(v, float)
        for f in steps:
            for _ in range(turns):
                g, H = self.slope(v, f)
                w, Q = np.linalg.eigh(H)
                d = -Q @ ((Q.T @ g) / np.maximum(w, 20.0))
                d *= min(1.0, 0.05 / max(abs(d[:2]).max(), 1e-12), 0.5 / max(abs(d[2:]).max(), 1e-12))
                e0, s = self.energy(v, f), 1.0
                while s > 1e-3 and self.energy(v + s * d, f) > e0 - 1e-4 * s * abs(g @ d):
                    s /= 2
                v = v + s * d
                if abs(s * d).max() < 2e-6 or s <= 1e-3:
                    break
        H = np.array([(self.slope(v + 2e-3 * e, f)[0] - self.slope(v - 2e-3 * e, f)[0]) / 4e-3 for e in np.eye(4)])
        self.stiff = np.linalg.eigvalsh((H + H.T) / 2).round(1)
        self.slope_left = float(abs(self.slope(v, f)[0]).max())
        return v


def toe():
    """a point on the knock's line, from the 3D deck's own four forces on the cut (z -104)"""
    f = [(-93.96926207859084, -683.411200795653, -287.207), (-93.96926207859084, 615.0071721305194, -305.504), (-93.96926207859084, -683.4069652232666, -287.210), (-93.96926207859084, 615.002936558133, -305.483)]
    M = sum((x + 300.0) * fz - (-104.0 + 30.0) * fx for fx, fz, x in f)      # about (-300, -30)
    return np.array([-300.0, -30.0]) + M * np.array([F[1], -F[0]]) / (F @ F) * 1.0


TOE = toe()


def report(m, v):
    o = {"grip_deg": -np.degrees(grip(v[3] * 1e-2)[0]), "key_deg": -np.degrees(v[2] * 1e-2), "stiff": m.stiff.tolist(), "left_over": m.slope_left}      # signs as in the 3D tables (about +y)
    o["tip_deg"] = o["key_deg"] - o["grip_deg"]
    c = np.array([-301.5, -30.0])
    t, th, a, mv = m.place(v)
    o["rod_hold_N"] = 2.0e4 * ((c + t + turn(th) @ (ROD - c) - B - mv - turn(a) @ (ROD - B))[0] - m.slide)      # what friction (and the springs) must give along x
    if m.tip is not None:
        o["couple_Nmm"] = -2.0e7 * (th - a + np.radians(m.tip))        # + = it takes a push the odd way to hold the key here: let go, it goes back to the accepted side
    for n, (X, d, w, W, N) in m.touch(v).items():
        for s, nm in ((N[:, 1] > 0, "top"), (N[:, 1] < 0, "under")):
            j = s & (d > 0)
            if j.any():
                o[f"{n}_{nm}"] = [round(float(m.k * W * (d * w)[j].sum())), round(float(np.average(X[j, 0], weights=d[j])), 2)]
    return {k: round(q, 3) if isinstance(q, float) else q for k, q in o.items()}


ODD = [-0.226, 0.005, 1.018, -0.36]                                  # the odd 3D solve: the key tipped 1.0 degree the other way against the grip, grip 0.40 closed


def job(a):
    kw, start = a
    m = Model(**kw)
    return kw, start, report(m, m.settle(start[:4], steps=(1.0,) if start[4] else (0.02, 0.1, 0.3, 0.6, 1.0)))


# key's x, z (mm), turn (0.01 rad), grip, 1 = the whole load at once. 1.7 degrees each way is past its free play; the last three start in the odd place under the whole load, at 1.0, 2 and 3 degrees
STARTS = [[-0.3, 0.06, -3.0, 0.0, 0], [0.3, -0.1, 3.0, 0.0, 0]] + [[*ODD[:2], t, ODD[3], 1] for t in (ODD[2], 2.5, 4.3)]


def main():
    from multiprocessing import Pool
    K = (5e3, 2e4, 1e5)                                            # 5e3 gives the 3D solves' turns and places; the others: stiffer parts
    cases = [dict(k=k) for k in K]
    if "--all" in sys.argv:
        cases += [dict(k=k, gap=g, shift=s) for k in K[:2] for g in (0.0, 0.05, 0.10) for s in (-0.05, 0.0, 0.10) if (g, s) != (0.05, 0.0)]      # 0.10: both faces of slot and key at their worst
        cases += [dict(k=k, shift=s, slide=q) for k in K[:2] for s in (0.0, 0.10) for q in (-0.5, 0.5)] + [dict(k=k, shift=s, load=q) for k in K[:2] for s in (0.0, 0.10) for q in (-20.0, 20.0)]
    jobs = [(c, s) for c in cases for s in STARTS]
    with Pool(4) as p:
        got = []
        for q in p.imap(job, jobs):
            got.append(q)
            print(len(got), "of", len(jobs), json.dumps(q[0]), q[2]["tip_deg"], q[2]["left_over"], flush=True)
    out = []
    for c in cases:
        states = []
        for kw, s, r in got:
            if kw != c:
                continue
            same = next((q for q in states if abs(q["tip_deg"] - r["tip_deg"]) < 0.05 and abs(q["grip_deg"] - r["grip_deg"]) < 0.05), None)
            states.append(r | {"starts": 1}) if same is None else same.update(starts=same["starts"] + 1)
        out.append({"case": c, "states": states})
        print(json.dumps(c), *[json.dumps(q) for q in states], sep="\n    ", flush=True)
    f = HERE / "planar.json"
    curve = []
    if "--all" in sys.argv:                                        # the couple that holds the key at each tilt
        cs = [dict(k=k, shift=s, tip=t) for k in (5e3, 2e4) for s in (0.0, 0.10) for t in (-3.0, -2.5, -2.0, -1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0)]
        with Pool(4) as p:
            for c, _, r in p.imap(job, [(c, [0, 0, 0, 0, 0]) for c in cs]):
                curve.append(c | {q: r[q] for q in ("couple_Nmm", "grip_deg", "left_over")})
                print(json.dumps(curve[-1]), flush=True)
    f.write_text(json.dumps({"label": "simulated, rigid outlines with springy touch: finds the states, not stresses", "starts_per_case": len(STARTS), "rows": out, "held_at_a_tilt": curve}, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
