"""GUIDE-HOLD: the bolt guide screwed down to the plates' top strips, as two beams tied together at the screws, for the string model of
docs/dryfire/swing (`gives`) and for replaying a run's pushes.

guide   his CAD's own section (docs/dryfire/hits/parts.py `section`), with a deeper underside if asked.
strips  the two MidPlateV2 strips above the upper slot (z 19.1 to 23) as one beam: held behind x -181.6, on a spring at their front end, where only the
        1.3 mm web beside the carriage's notch carries on. Spring and web stress come from solid FE of the plate (plate_fe.py, fit.py).
screws  one pair at each place, K_TIE N/m up and down. lugs: the guide's four lugs on their pockets' floors, which push up only.
Units m, N in here; x in mm in the arguments. Simulated load on assumed inputs, hand beams."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from docs.dryfire.guide_hold.shapes import UNDER, z_under
from docs.dryfire.hits import behind, parts

X0, X1, NB = -172.0, -11.8, 84  # the guide's beam, as hits/parts.py has it
S0, S1 = -181.6, -11.8
K_TIE = 5e7
N_WEB = 4  # pieces of beam that stand for the web, x -11.8 to -4.2
# The runs were made with the fit to the first plate mesh; the final one (fit.json: 203.6, 0.24; 1.205, 756) gives the web's stress within 5 % of it.
FRONT = (2e8, 2 * 225.46, 0.226)  # the strips' front end, both plates: N/m, N m/rad, and the web's bending stiffness over the strip's
WEB = (0.937, 790.2)  # MPa on the web's sharp edge per N and per N m at the strips' front end, one plate
HERE = Path(__file__).resolve().parent


def factors() -> dict:
    """FE's stress at the spots the beams do not see. Guide at each pair of screws (rear, front): MPa per N of the pair when the guide wants up (screws press on the
    metal under them) and down, and how much the holes add to plain bending. MidPlateV2 at its lug pockets: FE over beam, and MPa per N on that plate's lug; `thread`: the same at its screw holes, per N of one screw."""
    fit = json.loads((HERE / "fit.json").read_text(encoding="utf-8"))
    p, e = fit["guide_holes_MPa_per_N_of_the_pair"], ("rear", "front")
    return dict(up=[p[n]["up"] for n in e], down=[p[n]["down"] for n in e], bend=[fit["guide_holes_fe_over_beam"][n] for n in e], pocket=fit["pockets"], thread=[fit["screw_holes"][n] for n in e])


@dataclass(frozen=True)
class Shape:
    screws: tuple = ()  # mm: a pair of screws from the plates into the guide's sides, holding up and down
    lugs: tuple = (-166.1, -34.7)  # mm: the lugs stand on their pockets' floors, which push up only
    under: float = 0.0  # z, mm, of a new level underside between |y| 3.4 and x -171 to -13; 0: today's
    front: tuple = FRONT
    web: tuple = WEB


_SEC: dict = {}


def sections():
    if not _SEC:
        sc = behind.scene()
        g, p = behind.part(sc, "BoltGuide#1"), behind.part(sc, "SliderBody_MidPlateV2#1")
        xg = np.linspace(X0, X1, NB + 1)
        dx = xg[1] - xg[0]
        n0 = int(np.ceil((X0 - S0) / dx))
        xs = X0 + dx * np.arange(-n0, NB + 1 + N_WEB)
        mid = np.minimum((xs[1:] + xs[:-1]) / 2, X1 - dx / 2)
        _SEC.update(xg=xg, xs=xs, g=_deep(g, (xg[1:] + xg[:-1]) / 2), p=np.array([parts.section(p, float(q) + 0.013) for q in mid]), n0=n0)
    return _SEC


def _deep(m, xs):
    """Per x: heights above the underside, m, and width there, m, of the guide's cut."""
    import shapely

    out = []
    for x in xs:
        s = m.section([1, 0, 0], [float(x) + 0.013, 0, 0])
        g = shapely.Polygon()
        for loop in s.discrete:
            if len(loop) > 3:
                g = g.symmetric_difference(shapely.Polygon(loop[:, [1, 2]]).buffer(0))
        g = max(shapely.get_parts(g), key=lambda q: q.area)
        lo, hi = g.bounds[1], g.bounds[3]
        e = np.linspace(lo, hi, 301)
        z = (e[1:] + e[:-1]) / 2
        w = shapely.length(shapely.intersection(g, [shapely.LineString([(-3.4, q), (3.4, q)]) for q in z]))  # the bar, without its lugs
        out.append((z - lo, w, (hi - lo) / 300))
    return out


def guide_section(under: float) -> np.ndarray:
    """A, I, W per piece, m."""
    r = []
    xg = sections()["xg"]
    for x, (z, w, d) in zip((xg[1:] + xg[:-1]) / 2, sections()["g"]):
        deeper = max(z_under(float(x)) - under, 0.0) if under and -171 < x < -13 else 0.0
        n = int(round(deeper / 0.02))
        z2, w2, d2 = np.r_[-(np.arange(n) + 0.5) * 0.02, z], np.r_[np.full(n, 6.8), w], np.r_[np.full(n, 0.02), np.full(len(z), d)]
        A = (w2 * d2).sum()
        c = (w2 * d2 * z2).sum() / A
        I = (w2 * d2 * (z2 - c)**2).sum()
        r.append((A * 1e-6, I * 1e-12, I / max(z[-1] - c, c + deeper) * 1e-9))
    return np.array(r)


def _km(sec, h, mat):
    n = len(sec)
    N = 2 * (n + 1)
    K, M, B = np.zeros((N, N)), np.zeros((N, N)), np.zeros((n, N))
    for e, (A, I, W) in enumerate(sec):
        s = slice(2 * e, 2 * e + 4)
        K[s, s] += mat["E"] * I / h**3 * np.array([[12, 6 * h, -12, 6 * h], [6 * h, 4 * h * h, -6 * h, 2 * h * h], [-12, -6 * h, 12, -6 * h], [6 * h, 2 * h * h, -6 * h, 4 * h * h]])
        M[s, s] += mat["rho"] * A * h / 420 * np.array([[156, 22 * h, 54, -13 * h], [22 * h, 4 * h * h, 13 * h, -3 * h * h], [54, 13 * h, 156, -22 * h], [-13 * h, -3 * h * h, -22 * h, 4 * h * h]])
        B[e, s] = np.array([0, -1, 0, 1]) / h * mat["E"] * I / W
    return K, M, B


class Held:
    """Guide and strips together, in their own shapes; the lugs' floors come on top as one-way springs (`replay`, and `flug` in the string model).
    screws_play: the screws' play is a one-way spring too, then, instead of a tie."""

    def __init__(self, s: Shape, modes: int = 44, screws_play: bool = False):
        c = sections()
        self.s, self.x, self.xs, self.play = s, c["xg"] * 1e-3, c["xs"] * 1e-3, screws_play
        h = self.x[1] - self.x[0]
        sg, sp = guide_section(s.under), c["p"] * 2.0
        sp[-N_WEB:, 1:] *= s.front[2]
        Kg, Mg, Bg = _km(sg, h, parts.AL6)
        Kp, Mp, Bp = _km(sp, h, parts.AL7)
        ng = len(Kg)
        N = ng + len(Kp)
        K, M = np.zeros((N, N)), np.zeros((N, N))
        K[:ng, :ng], M[:ng, :ng], K[ng:, ng:], M[ng:, ng:] = Kg, Mg, Kp, Mp
        K[-2, -2] += s.front[0]
        K[-1, -1] += s.front[1]

        def rows(xx):
            o = np.zeros((len(xx), N))
            for r, t in zip(o, xx):
                r[2 * int(np.abs(self.x - t * 1e-3).argmin())], r[ng + 2 * int(np.abs(self.xs - t * 1e-3).argmin())] = 1.0, -1.0
            return o
        S, F = rows(s.screws), rows(s.lugs)
        if not screws_play:
            K += K_TIE * S.T @ S
        free = np.setdiff1d(np.arange(N), [ng, ng + 1])  # the strips' rear end is held
        L = np.linalg.cholesky(M[np.ix_(free, free)])
        w2, V = np.linalg.eigh(np.linalg.solve(L, np.linalg.solve(L, K[np.ix_(free, free)]).T))
        self.V = np.zeros((N, modes))
        self.V[free] = np.linalg.solve(L.T, V[:, :modes])
        self.w2 = np.clip(w2[:modes], 0, None)
        up = np.zeros(N)
        up[:ng:2] = 1
        self.weight = -9.81 * self.V.T @ (M @ up)
        self.G, self.P = self.V[:ng:2], self.V[ng::2]
        self.Bg, self.Bp = Bg @ self.V[:ng], Bp @ self.V[ng:]
        self.S, self.F = S @ self.V, F @ self.V  # guide less strip at the screws and at the lugs
        f, m = s.front[0] * self.V[-2] / 2, s.front[1] * self.V[-1] / 2  # one plate's front end
        self.W = np.stack([s.web[0] * -f + s.web[1] * m, f])
        self.mass_g = float(sg[:, 0].sum() * h * parts.AL6["rho"] * 1e3)

    def replay(self, groups: list, play_mm: float = 0.0, dt: float = 1e-6, tail: int = 4000) -> dict:
        """The highest of everything under one run's pushes (`pushes`), group after group, place and speed carried over. Forces are per pair, both plates."""
        gap = play_mm * 1e-3 if self.play else 0.0
        w2, c = self.w2, 0.02 * np.sqrt(self.w2)
        q, v = np.zeros(len(w2)), np.zeros(len(w2))
        nS = len(self.S)
        L = np.vstack([self.S, self.F])
        o = dict(guide_MPa=0.0, guide_at_x=0.0, strip_MPa=0.0, web_MPa=0.0, web_N=0.0, guide_front_end_up_mm=0.0, guide_down_mm=0.0)
        hold, floor = np.zeros((2, nS)), np.zeros(len(self.F))
        mid = (self.x[1:] + self.x[:-1]) / 2
        near = [np.abs(mid - t * 1e-3) < 2.2e-3 for t in self.s.screws]
        o |= {f"guide_at_screws_{i}_MPa": 0.0 for i in range(nS)} | dict(strip_front_pocket_MPa=0.0, strip_rear_pocket_MPa=0.0) | {f"strip_at_screws_{i}_MPa": 0.0 for i in range(nS)}
        k, ms = factors(), (self.xs[1:] + self.xs[:-1]) / 2 * 1e3
        pocket = [np.abs(ms - t) < 2.9 for t in self.s.lugs]
        for _, p in groups:
            n = len(p[0][1])
            ig = np.clip(np.round((p[0][0] - self.x[0]) / (self.x[1] - self.x[0])).astype(int), 0, len(self.x) - 1)
            ip = np.clip(np.round((p[1][0] - self.xs[0]) / (self.xs[1] - self.xs[0])).astype(int), 0, len(self.xs) - 1)
            Q, R = np.zeros((n + tail, len(w2))), np.zeros((n + tail, len(L)))
            for i in range(n + tail):
                a = self.weight - w2 * q - c * v
                if i < n:
                    if p[0][1][i]:
                        a = a + self.G[ig[i]] * p[0][1][i]
                    if p[1][1][i]:
                        a = a + self.P[ip[i]] * p[1][1][i]
                u = L @ q
                r = np.zeros(len(L))  # push on the guide, up +
                r[nS:] = K_TIE * np.maximum(-u[nS:], 0)
                if self.play:
                    r[:nS] = -K_TIE * (np.maximum(u[:nS] - gap, 0) - np.maximum(-u[:nS] - gap, 0))
                v = v + (a + r @ L) * dt
                q = q + v * dt
                Q[i], R[i] = q, r
                floor = np.maximum(floor, r[nS:])
                if self.play:
                    hold[0], hold[1] = np.maximum(hold[0], -r[:nS]), np.maximum(hold[1], r[:nS])
            Q, R = Q[::2], R[::2]
            s = np.abs(Q @ self.Bg.T).max(0) * 1e-6
            if s.max() > o["guide_MPa"]:
                o["guide_MPa"], o["guide_at_x"] = float(s.max()), float((self.x[s.argmax()] + self.x[s.argmax() + 1]) / 2 * 1e3)
            if not self.play and nS:
                t = K_TIE * Q @ self.S.T
                R[:, :nS] = -t
                hold[0], hold[1] = np.maximum(hold[0], t.max(0)), np.maximum(hold[1], -t.min(0))
            for i, near_i in enumerate(near):  # bending there, times what the holes add, plus the screws' own push, at the same moment
                o[f"guide_at_screws_{i}_MPa"] = max(o[f"guide_at_screws_{i}_MPa"], float((k["bend"][i] * 1e-6 * np.abs(Q @ self.Bg[near_i].T).max(1) + np.where(R[:, i] < 0, -k["up"][i], k["down"][i]) * R[:, i]).max()))
                a, b = k["thread"][i]
                o[f"strip_at_screws_{i}_MPa"] = max(o[f"strip_at_screws_{i}_MPa"], float((a * 1e-6 * np.abs(Q @ self.Bp[np.abs(ms - self.s.screws[i]) < 2.2].T).max(1) + b * np.abs(R[:, i]) / 2).max()))
            for i, e in enumerate(("rear", "front")):  # one plate takes half the lugs' push
                a, b = k["pocket"][e]
                o[f"strip_{e}_pocket_MPa"] = max(o[f"strip_{e}_pocket_MPa"], float((a * 1e-6 * np.abs(Q @ self.Bp[pocket[i]].T).max(1) + b * R[:, nS + i] / 2).max()))
            w, z = np.abs(Q @ self.W.T).max(0), Q @ self.G.T
            for n_, e in (("strip_MPa", np.abs(Q @ self.Bp[:-N_WEB].T).max() * 1e-6), ("web_MPa", w[0]), ("web_N", w[1]), ("guide_front_end_up_mm", z[:, -1].max() * 1e3), ("guide_down_mm", -z.min() * 1e3)):
                o[n_] = max(o[n_], float(e))
        for i in range(nS):
            o[f"screws_{i}_pull_N"], o[f"screws_{i}_push_N"] = float(hold[0, i]), float(hold[1, i])
        for i, e in enumerate(("rear", "front")[:len(self.F)]):
            o[f"lugs_{e}_push_N"] = float(floor[i])
        return o


def pushes(z, h: Held) -> list:
    """The groups of hits of one run (docs/dryfire/hits npz), less than 2 ms apart: guide and mid strips on one clock, up +, both sides together."""
    r, H = z["rows"], z["hits"]
    kg = H[:, 0, 2] > 0.5
    km = (H[:, 1, 2] > 0.5) & (H[:, 1, 3] < -11.8e-3) & (H[:, 1, 3] > -181.6e-3)
    k = kg | km
    out = []
    ix = np.flatnonzero(k)
    for w in np.split(ix, np.flatnonzero(np.diff(r[ix]) > 2000) + 1) if len(ix) else []:
        n = int(r[w[-1]] - r[w[0]]) + 2
        a = {}
        i = (r[w] - r[w[0]]).astype(int)
        for st, kk in ((0, kg), (1, km)):
            at, f = np.full(n, -0.1), np.zeros(n)
            m = kk[w]
            at[i[m]], f[i[m]] = H[w[m], st, 3], -H[w[m], st, 1]
            a[st] = (at, f)
        out.append((int(r[w[0]]), a))
    return out


SHAPES = {"today": Shape(), "held": Shape(screws=(-150.0, -27.5), under=UNDER),
          "again": Shape(screws=(-150.0, -27.5), under=UNDER + 0.01)}  # the same but for 0.01 mm: the string's later hits fall elsewhere, a second set of 30


def flex(name: str, modes: int = 44):
    """For swing/model.py: the guide with both MidPlateV2 strips behind it in one row of places, and OutPlateV2's strip; the shift from x to a strip's place."""
    g, o = Held(SHAPES[name], modes), parts.Beam(behind.part(behind.scene(), "SliderBody_OutPlateV2#1"), -182, 2, parts.AL7, hold=(-182, 2), modes=modes)
    phi = np.vstack([g.G, np.zeros((3, modes)), g.P])
    far = np.zeros((len(phi) - len(o.x), modes))  # the string never gets there: past its own end nothing gives
    h = g.x[1] - g.x[0]
    fa = np.array([[g.x[0], h, 2.0, 1.0], [o.x[0], o.x[1] - o.x[0], 1.0, 2.0]])
    fl = (fa, np.stack([phi, np.vstack([o.V[::2], far])]), np.stack([g.w2, o.w2]), np.stack([g.weight, o.weight]), np.stack([g.F, 0 * g.F]), np.stack([g.Bg, o.B]))
    return fl, (g.x[0] + (len(g.x) + 3) * h) - g.xs[0]


def outplate_distance(x0: float, z0: float, shape: tuple, step: float) -> np.ndarray:
    """Distance to OutPlateV2's and its liner's side outline, m, negative inside, on swing/model.py's grid. Kept in scratch."""
    from pathlib import Path

    from px2_twin import cad_outline
    from px2_twin.sims.bolt import guide_real

    keep = Path(__file__).resolve().parents[3] / "scratch" / "settle" / f"distance_out_{guide_real.MESH_SET}.npy"
    if keep.exists():
        return np.load(keep)
    import shapely
    from scipy.spatial import cKDTree

    g = shapely.union_all([shapely.Polygon(cad_outline.silhouette(guide_real.MESH_SET, [n]) * 1e-3).buffer(0) for n in ("SliderBody_OutPlateV2#1", "IgliCoating#1")])
    X, Z = (a.ravel() for a in np.meshgrid(x0 + step * np.arange(shape[0]), z0 + step * np.arange(shape[1]), indexing="ij"))
    edge = np.vstack([shapely.get_coordinates(b.segmentize(1e-5)) for b in shapely.get_parts(g.boundary)])
    shapely.prepare(g)
    d = cKDTree(edge).query(np.c_[X, Z], workers=4)[0]
    d[shapely.contains_xy(g, X, Z)] *= -1.0
    np.save(keep, d.reshape(shape))
    return d.reshape(shape)
