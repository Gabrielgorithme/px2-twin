"""GUIDE-GLUE: guide with its lugs in closed pockets, every run's pushes replayed on GUIDE-HOLD's two beams, with play at the lugs. -> loads.json

    python -m docs.dryfire.guide_glue.loads [workers]

Runs: study.py `closed` (no play there). Replay: 0.05 mm of play (as drawn) and 0.15 mm (worn, or cut badly), both ways, up and down.
Stress at a spot, moment by moment = FE's factor on the beam's own bending there + FE's local stress per N of lug force (fe.json); both taken at their
highest place and added, so on the high side. Typical / 9 in 10 / worst of the 30. Simulated on assumed inputs, elastic."""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from docs.dryfire.guide_glue import shapes as S
from docs.dryfire.guide_glue.branch import REPO
from docs.dryfire.guide_glue.glue import halve  # noqa: F401
from docs.dryfire.guide_hold import hold
from docs.dryfire.hits import parts

HERE = REPO / "docs/dryfire/guide_glue"
LUG_X = tuple(sum(q) / 2 for q in S.LUGS.values())
ENDS = {"rear": (-169.2, -160.0), "front": (-39.5, -27.5)}
SEAT = {"rear": 6.4 * 0.4, "front": 8.0 * 0.4}  # mm2, one lug
SY6, SY7 = parts.AL6["Sy"] * 1e-6 if parts.AL6["Sy"] > 1e6 else parts.AL6["Sy"], parts.AL7["Sy"]


def held() -> hold.Held:
    return hold.Held(hold.Shape(screws=LUG_X, lugs=(), deeper=S.DEEPER), screws_play=True)


def factors(h) -> dict:
    """FE over beam, and what is left for the lug's own push, MPa per N."""
    fe = {k: v["spots"] for k, v in json.loads((HERE / "fe.json").read_text(encoding="utf-8"))["cases"].items()}
    mid = (h.xs[1:] + h.xs[:-1]) / 2 * 1e3

    def strip(x, N):  # still push down on both strips: beam stress at the pockets, MPa
        q = h.P[int(np.abs(h.xs * 1e3 - x).argmin())] * -N / np.where(h.w2 > 1, h.w2, 1)
        s = np.abs(h.Bp @ q) * 1e-6
        return {n: float(s[(mid > a - 2) & (mid < b + 2)].max()) for n, (a, b) in S.LUGS.items()}
    o = {}
    m = strip(-100, 200)
    for n in S.LUGS:
        o["pocket bend " + n] = max(1.0, fe["middle"][n]["MPa"] / m[n]) if n == "rear" else 1.8
        loc = max(fe[f"{w}_{n}"][n]["MPa"] for w in ("up", "down"))
        o["pocket local " + n] = max(loc - o["pocket bend " + n] * strip(LUG_X[0 if n == "rear" else 1], 200)[n], 0.5 * loc) / 100
        for w, k in (("up", "held down"), ("down", "carries")):
            o[f"lug local {n}, {k}"] = fe[f"guide_{w}_{n}"][n]["MPa"] / 100  # per N of the pair
    # guide_bend: 50 N up at each pair; the beam's stress at the lugs' ends by hand
    x, A = (h.x[1:] + h.x[:-1]) / 2 * 1e3, hold.guide_section(S.DEEPER)
    for n, (a, b) in S.LUGS.items():
        e = ENDS[n][1] if n == "rear" else ENDS[n][0]
        W = A[int(np.abs(x - e).argmin()), 2] * 1e9
        o["lug bend " + n] = fe["guide_bend"][n]["MPa"] / (50 * abs(e - LUG_X[0 if n == "rear" else 1]) / W)
    return o


def replay(h, groups, play_mm, K, dt=1e-6, tail=2000) -> dict:
    gap, w2, c = play_mm * 1e-3, h.w2, 0.02 * np.sqrt(h.w2)
    q, v = np.zeros(len(w2)), np.zeros(len(w2))
    gx, sx = (h.x[1:] + h.x[:-1]) / 2 * 1e3, (h.xs[1:] + h.xs[:-1]) / 2 * 1e3
    ends = {n: [int(np.abs(gx - e).argmin()) for e in ENDS[n]] for n in ENDS}
    pock = {n: (sx > a - 2) & (sx < b + 2) for n, (a, b) in S.LUGS.items()}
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
            Q[i], R[i] = q, r
        Q, R = Q[::2], R[::2]
        bg, bp = np.abs(Q @ h.Bg.T) * 1e-6, np.abs(Q @ h.Bp[:-hold.N_WEB].T) * 1e-6
        top("guide bending, MPa", bg)
        top("strip bending, MPa", bp)
        top("web as GUIDE-HOLD reads it, MPa", np.abs(Q @ h.W.T)[:, 0])
        top("guide's front end lifts, mm", Q @ h.G[-1] * 1e3)
        top("guide at a lug over its strip, mm", Q @ h.S.T * 1e3)
        top("guide sinks, mm", -(Q @ h.G.T) * 1e3)
        for j, m in enumerate(S.LUGS):
            f = np.abs(R[:, j])
            top(f"pair {m}, holds down N", -R[:, j])
            top(f"pair {m}, carries N", R[:, j])
            top(f"lug {m}, MPa", K["lug bend " + m] * bg[:, ends[m]].max(1) + np.maximum(-R[:, j] * K[f"lug local {m}, held down"], R[:, j] * K[f"lug local {m}, carries"]))
            top(f"pocket {m}, MPa", K["pocket bend " + m] * bp[:, pock[m][:bp.shape[1]]].max(1) + K["pocket local " + m] * f / 2)
            top(f"seat {m}, MPa", f / 2 / SEAT[m])
    return o


def one(i: int) -> dict:
    f = np.load(REPO / f"scratch/settle/guide_glue/draw_{i:02d}_closed.npz")
    z = {k: v for k, v in f.items() if k in ("rows", "hits")}
    b = f["bend"]
    h = held()
    K, g = factors(h), hold.pushes(z, h)
    own = {"guide bending in the string run, MPa": b[:, 0, 0].max() * 1e-6, "OutPlateV2 strip bending in the string run, MPa": b[:, 1, 0].max() * 1e-6, "string push on the guide, N": z["hits"][:, 0, 2].max(), "string push along the bow, N": np.abs(z["hits"][:, 0, 0]).max(), "string at the cam, N": f["h"][:, 1].max()}
    return {f"play {p}": {k: float(f"{v:.3g}") for k, v in (replay(h, g, p, K) | own).items()} for p in (0.05, 0.15)}


def main() -> None:
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 3) as ex:
        r = list(ex.map(one, range(30)))
    s = {p: {k: [float(f"{np.quantile([q[p][k] for q in r], a):.3g}") for a in (0.5, 0.9, 1.0)] for k in r[0][p]} for p in r[0]}
    out = dict(label="simulated on assumed inputs, elastic beams with FE factors; typical, 9 in 10, worst of 30", factors={k: round(v, 3) for k, v in factors(held()).items()}, limits_MPa={"6061-T6": SY6, "7075-T6": SY7}, summary=s, runs=r)
    (HERE / "loads.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out["factors"]), json.dumps(s, indent=0))


if __name__ == "__main__":
    main()
