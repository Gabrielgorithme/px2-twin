"""GUIDE-GLUE: guide with its lugs in closed pockets, every run's pushes replayed on GUIDE-HOLD's two beams, with play at the lugs. -> loads.json

    python -m docs.dryfire.guide_glue.loads [workers]

Runs: study.py `closed` (no play there). Replay: 0.05 mm of play (as drawn) and 0.15 mm (worn, or cut badly), both ways, up and down.
Stress round a lug and its pocket: the FE fields of 100 N (fe_lugs.py), scaled and added node by node, at every moment, by the beam's own bending there and by
the lug's force (front lug: bending and lug force each at their highest place, on the high side). Read 0.2 mm away from the sharp inside edges, which the
cutter's corner radius (r 0.2) rounds: on the edge itself the mesh does not settle. Typical / 9 in 10 / worst of the 30. Simulated on assumed inputs, elastic."""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from docs.dryfire.guide_glue import shapes as S
from docs.dryfire.guide_glue.branch import REPO
from docs.dryfire.guide_hold import hold
from tools import fe

HERE = REPO / "docs/dryfire/guide_glue"
LUG_X = tuple(sum(q) / 2 for q in S.LUGS.values())
AT = {"rear": (-160.0,), "front": (-39.5, -27.5)}  # mm: where the guide's bending at a lug counts; the rear lug's front relief, the front lug's two rounds
POCK = {"rear": -168.2, "front": -38.3}  # the pockets' corner reliefs
SEAT = {"rear": 6.4 * 0.9, "front": 8.0 * 0.9}  # mm2, one lug


def held() -> hold.Held:
    return hold.Held(hold.Shape(screws=LUG_X, lugs=(), deeper=S.DEEPER), screws_play=True)


def vm(s):
    x, y, z, a, b, c = np.moveaxis(s, -1, 0)
    return np.sqrt(0.5 * ((x - y)**2 + (y - z)**2 + (z - x)**2) + 3 * (a * a + b * b + c * c))


def field(case: str, lug: str, guide: bool):
    """Stress of one FE case near one lug, on its own mesh, without the 0.2 mm next to sharp inside edges."""
    f = fe.load(json.loads((HERE / "fe.json").read_text(encoding="utf-8"))["cases"][case]["fe_key"]).fields()
    X, s = np.asarray(f["nodes"], float), np.asarray(f["stress"], float)
    a, b = S.LUGS[lug]
    k = (X[:, 0] > a - 2.3) & (X[:, 0] < b + 2.3) & (X[:, 2] > 19.05)
    X, s = X[k], s[k]
    y, zf = np.abs(X[:, 1]), S.z_under(X[:, 0]) - S.DEEPER
    edge = np.hypot(y - S.BAR_Y, X[:, 2] - S.LUG_TOP) if guide else np.minimum(np.hypot(y - S.POCKET_Y, X[:, 2] - zf), np.hypot(y - S.POCKET_Y, X[:, 2] - S.ROOF))
    k = edge > 0.2
    return X[k], s[k]


def fields(h) -> dict:
    """What each spot's stress is made of."""
    from scipy.spatial import cKDTree

    mid, W = (h.xs[1:] + h.xs[:-1]) / 2 * 1e3, hold.guide_section(S.DEEPER)[:, 2] * 1e9
    gx = (h.x[1:] + h.x[:-1]) / 2 * 1e3

    def strip(x, at):  # one plate, still 100 N down at x: the beam's stress at `at`, MPa
        q = h.P[int(np.abs(h.xs * 1e3 - x).argmin())] * -200 / np.where(h.w2 > 1, h.w2, 1)
        return float((h.Bp @ q)[int(np.abs(mid - at).argmin())] * 1e-6)

    def onto(X, c):  # another case's stress at these nodes
        Y, s = c
        return s[cKDTree(Y).query(X)[1]]
    o: dict = {}
    X, m = field("middle", "rear", False)
    o["pocket rear"] = dict(m=m, sm=strip(-100, POCK["rear"]), s1=strip(LUG_X[0], POCK["rear"]), up=onto(X, field("up_rear", "rear", False)), down=onto(X, field("down_rear", "rear", False)))
    X, m = field("guide_bend", "rear", True)
    o["lug rear"] = dict(m=m, sm=50 * abs(AT["rear"][0] - LUG_X[0]) / W[int(np.abs(gx - AT["rear"][0]).argmin())], s1=0.0, up=onto(X, field("guide_up_rear", "rear", True)), down=onto(X, field("guide_down_rear", "rear", True)))
    X, d = field("down_front", "front", False)  # half the difference of the two cases is the strip's bending, half the sum the squeeze of floor or roof alone
    u = onto(X, field("up_front", "front", False))
    o["pocket front"] = dict(m=(d - u) / 2, sm=strip(LUG_X[1], POCK["front"]), s1=0.0, up=(d + u) / 2, down=(d + u) / 2)
    o["lug front"] = dict(bend=vm(field("guide_bend", "front", True)[1]).max() / (50 * abs(AT["front"][0] - LUG_X[1]) / W[int(np.abs(gx - AT["front"][0]).argmin())]),
                          up=vm(field("guide_up_front", "front", True)[1]).max() / 100, down=vm(field("guide_down_front", "front", True)[1]).max() / 100)
    return o


def spot(c: dict, bend, f) -> float:
    """Highest von Mises near a lug: bend, the beam's stress there (MPa, signed); f, N/100 of the FE case, + the lug pushes its floor down."""
    from scipy.spatial import ConvexHull

    top = 0.0
    for k, one_ in ((f >= 0, "down"), (f < 0, "up")):
        p = np.c_[bend[k], f[k]]
        if len(p) > 50:
            p = p[ConvexHull(p, qhull_options="QJ").vertices]
        for b, n in p:
            a = (b - n * c["s1"]) / c["sm"]
            top = max(top, float(vm(a * c["m"] + abs(n) * c[one_]).max()))
    return top


def replay(h, groups, play_mm, K, dt=1e-6, tail=2000) -> dict:
    gap, w2, c = play_mm * 1e-3, h.w2, 0.02 * np.sqrt(h.w2)
    q, v = np.zeros(len(w2)), np.zeros(len(w2))
    gx, sx = (h.x[1:] + h.x[:-1]) / 2 * 1e3, (h.xs[1:] + h.xs[:-1]) / 2 * 1e3
    ig_ = {n: [int(np.abs(gx - e).argmin()) for e in AT[n]] for n in AT}
    ip_ = {n: int(np.abs(sx - POCK[n]).argmin()) for n in POCK}
    o: dict = {}

    def top(k, a):
        o[k] = max(o.get(k, 0.0), float(np.max(a)))
    for _, p in groups:
        n = len(p[0][1])
        ig = np.clip(np.round((p[0][0] - h.x[0]) / (h.x[1] - h.x[0])).astype(int), 0, len(h.x) - 1)
        ip = np.clip(np.round((p[1][0] - h.xs[0]) / (h.xs[1] - h.xs[0])).astype(int), 0, len(h.xs) - 1)
        Q, R = np.zeros((n + tail, len(w2))), np.zeros((n + tail, 2))
        for i in range(n + tail):
            a = h.weight - w2 * q - c * v
            if i < n:
                if p[0][1][i]:
                    a = a + h.G[ig[i]] * p[0][1][i]
                if p[1][1][i]:
                    a = a + h.P[ip[i]] * p[1][1][i]
            u = h.S @ q
            r = -hold.K_TIE * (np.maximum(u - gap, 0) - np.maximum(-u - gap, 0))
            v = v + (a + r @ h.S) * dt
            q = q + v * dt
            Q[i], R[i] = q, r  # R: push on the guide by the pair's pockets, up +
        Q, R = Q[::2], R[::2]
        bg, bp = Q @ h.Bg.T * 1e-6, Q @ h.Bp[:-hold.N_WEB].T * 1e-6
        top("guide bending, MPa", np.abs(bg))
        top("strip bending, MPa", np.abs(bp))
        top("web as GUIDE-HOLD reads it, MPa", np.abs(Q @ h.W.T)[:, 0])
        top("guide's front end lifts, mm", Q @ h.G[-1] * 1e3)
        top("guide sinks, mm", -(Q @ h.G.T) * 1e3)
        for j, m in enumerate(S.LUGS):
            f = R[:, j]
            top(f"pair {m}, holds down N", -f)
            top(f"pair {m}, carries N", f)
            top(f"seat {m}, MPa", np.abs(f) / 2 / SEAT[m])
        f = R[:, 0]
        top("pocket rear, MPa", spot(K["pocket rear"], bp[:, ip_["rear"]], f / 200))
        top("lug rear, MPa", spot(K["lug rear"], bg[:, ig_["rear"][0]], f / 100))
        f = R[:, 1]
        top("pocket front, MPa", spot(K["pocket front"], bp[:, ip_["front"]], f / 200))
        k = K["lug front"]
        top("lug front, MPa", k["bend"] * np.abs(bg[:, ig_["front"]]).max(1) + np.maximum(-f * k["up"], f * k["down"]))
    return o


def one(i: int) -> dict:
    f = np.load(REPO / f"scratch/settle/guide_glue/draw_{i:02d}_closed.npz")
    z = {k: v for k, v in f.items() if k in ("rows", "hits")}
    b = f["bend"]
    h = held()
    K, g = fields(h), hold.pushes(z, h)
    own = {"guide bending in the string run, MPa": b[:, 0, 0].max() * 1e-6, "OutPlateV2 strip bending in the string run, MPa": b[:, 1, 0].max() * 1e-6, "string push on the guide, N": z["hits"][:, 0, 2].max(), "string push along the bow, N": np.abs(z["hits"][:, 0, 0]).max(), "string at the cam, N": f["h"][:, 1].max()}
    return {f"play {p}": {k: float(f"{v:.3g}") for k, v in (replay(h, g, p, K) | own).items()} for p in (0.05, 0.15)}


def main() -> None:
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 3) as ex:
        r = list(ex.map(one, range(30)))
    s = {p: {k: [float(f"{np.quantile([q[p][k] for q in r], a):.3g}") for a in (0.5, 0.9, 1.0)] for k in r[0][p]} for p in r[0]}
    out = dict(label="simulated on assumed inputs, elastic beams with FE factors; typical, 9 in 10, worst of 30", factors={k: {q: round(float(w), 3) for q, w in v.items() if np.ndim(w) == 0} for k, v in fields(held()).items()}, limits_MPa={"6061-T6": 276, "7075-T6": 460}, summary=s, runs=r)
    (HERE / "loads.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out["factors"]), json.dumps(s, indent=0))


if __name__ == "__main__":
    main()
