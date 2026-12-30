"""SHOT-RING: counting the swings of one shot, and the parts loaded through the limbs' root (riser, rear holder, posts).

    python -m docs.ballistics.shot_ring.count        after push.py -> root.json

One shot -> one number. Rainflow over the whole 50 ms, unloaded before the shot and after it. Each swing from lo to hi becomes a pull from 0 to L that does the same harm, L = sqrt(hi x (hi - lo))
(Smith-Watson-Topper, the mean stress in it); all of a shot's swings add up by Miner's rule on the project's slope, b 0.143 (docs/dryfire/swing/shot/load.py `one_pull`; 7075 and 6061 alike, assumed for 6061).
That one pull is held against the limit for 25 000 pulls from 0 to max: 338 MPa in 7075, 264 in 6061 (5000 shots x 5). u as the Effort rows state it.
Pressed metal is counted as if it were pulled: safe side, as the rows do by using the von Mises stress.
Riser: four unit solves (his R6 corner, RISER-CORNER-CAD's; and the R3 before it, POST-SWING's; tools/fe cache), added up at every instant; at each node the stress across the plane that is pulled or pressed hardest at the peak,
brought to the von Mises value there. Rear holder: holder.py.
Simulated on assumed inputs; no shot has been measured."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from docs.dryfire.count.life import rainflow
from docs.dryfire.swing.posts.load import mises, spread
from docs.dryfire.swing.shot.study import turns

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SCR = REPO / "scratch/settle/shot_ring"
KEYS = ("riser_gets", "limb_pushes", "limb_end", "post", "cushion", "rear", "cable", "cable_cam", "string", "axle")
B, F75, F61 = 0.143, 338.0, 264.0
# docs/cad/RISER-CORNER-CAD/fe.json (branch run2/RISER-CORNER-CAD): 1000 N per limb, one push at a time
KEY = {"R6": json.loads((HERE / "riser_keys.json").read_text(encoding="utf-8"))["solves"], "R3": json.loads((REPO / "docs/dryfire/swing/posts/riser.json").read_text(encoding="utf-8"))}      # R3: the shape the twin still shows (POST-SWING's solves)
PUSH = dict(along="riser_gets", post="post", rear="rear", cushion="cushion")
SPOTS = {"window corner by the body": ((-287.0, 26.0), 5.5), "neighbour window's corner": ((-278.4, 23.6), 2.6), "10 mm pin's hole (smooth push, reads high)": ((-330.19, 65.05), 5.5), "front 5 mm pin's hole": ((-263.07, 73.82), 3.2)}
MESH = {"a": tuple(SPOTS), "b": ("window corner by the body",), "d": ("neighbour window's corner",)}


def swings(x: np.ndarray, least: float) -> list[tuple[float, float, float]]:
    """(lo, hi, how many) of one shot, unloaded before and after; swings under `least` left out."""
    x = np.r_[0.0, x, 0.0]
    x = x[turns(x, least)]
    x[-1] = 0.0
    return [(float(x[lo]), float(x[hi]), n) for lo, hi, n in rainflow(x)]


def one_pull(x: np.ndarray, least: float | None = None) -> float:
    """The pull from 0 that does one shot's harm, in the unit of x."""
    top = float(x.max())
    if top <= 0:
        return 0.0
    return float(sum(n * (hi * (hi - lo)) ** (0.5 / B) for lo, hi, n in swings(x, least or 0.02 * top) if hi > 0) ** B)


def runs(case: str, crowd: str) -> dict[str, dict]:
    out = {}
    for f in sorted(SCR.glob(f"{case}_{crowd}_[0-9][0-9].npz")):
        z = np.load(f)
        y = z["y"].astype(float)
        out[f.stem.split("_", 1)[1]] = {"t": z["t"].astype(float)} | {k: y[:, j] for j, k in enumerate(KEYS)}
    return out


def along_worst(S: np.ndarray, x: np.ndarray, i: int) -> tuple[np.ndarray, float]:
    """S (k, 6): one node's stress per unit of each of k loads; x (k, t). -> the signed stress over time across the worst plane at instant i, brought to von Mises there (positive at i), and that von Mises."""
    s = S.T @ x[:, i]
    a, b, c, d, e, f = s
    w, v = np.linalg.eigh(np.array([[a, d, f], [d, b, e], [f, e, c]]))
    j = int(np.argmax(np.abs(w)))
    n = v[:, j]
    m = np.array([n[0]**2, n[1]**2, n[2]**2, 2 * n[0] * n[1], 2 * n[1] * n[2], 2 * n[2] * n[0]])
    vm = float(mises(s))
    return (S @ m) @ x * vm / w[j], vm


def spot(S: np.ndarray, x: np.ndarray, nodes: int = 4) -> tuple[float, float, int]:
    """S (k, nodes, 6), x (k, t): highest von Mises over nodes and time, and the counted one pull there (worst of the few highest nodes). -> peak, one pull, node."""
    from scipy.spatial import ConvexHull

    i = ConvexHull(x.T).vertices if len(x) > 1 else np.array([int(np.argmax(np.abs(x[0])))])
    V = mises(np.tensordot(x[:, i].T, S, 1))      # instants, nodes
    best, peak = (0.0, 0), float(V.max())
    for n in np.argsort(-V.max(0))[:nodes]:
        s, _ = along_worst(S[:, n], x, int(i[V[:, n].argmax()]))
        best = max(best, (one_pull(s), int(n)))
    return peak, best[0], best[1]


def riser_units(shape: str, mesh: str) -> tuple[dict, dict]:
    from tools.fe.case import settings
    from tools.fe.twin import interpolate

    X, S = None, []
    for p in PUSH:
        z = np.load(settings()["cache"] / KEY[shape][f"{p}_{mesh}"]["key"] / "fields.npz")
        if X is None:
            X = z["nodes"]
            held = ((X[:, 1] < 19.6) & (np.abs(X[:, 2] - 23) < 0.6) & (X[:, 0] > -309)) | ((X[:, 1] < 20.5) & (np.abs(X[:, 2] - 27) < 0.6) & (X[:, 0] > -309))      # held seats' edges, as read_u.py
            sets = {k: np.flatnonzero((np.linalg.norm(X[:, :2] - np.array(SPOTS[k][0]), axis=1) < SPOTS[k][1]) & ~held) for k in MESH[mesh]}
            S.append({k: z["stress"][i] / 1000 for k, i in sets.items()})
            continue
        q = {}
        for k, i in sets.items():
            v, d = interpolate(z["nodes"], z["tets"], z["stress"], X[i])
            assert d.max() < 0.05, (p, k, d.max())
            q[k] = v / 1000
        S.append(q)
    out, at = {}, {}
    for k, i in sets.items():      # only nodes that can govern: the highest under each push and under a pull's mix
        T = np.array([q[k] for q in S])
        m = np.max([mises(T[0]), mises(np.tensordot([800.0, 650.0, 80.0, 610.0], T, 1)) / 800, mises(np.tensordot([800.0, 0, 0, 610.0], T, 1)) / 800, mises(T[1])], axis=0)
        j = np.argsort(-m)[:300]
        out[k], at[k] = T[:, j], X[i[j]]
    return out, at


def main() -> None:
    out = dict(label="simulated on assumed inputs; per limb, N, MPa; limb E 37 GPa; 50 ms of each shot", crowds={}, riser={})
    U = {f"{sh}, mesh {m}": riser_units(sh, m) for sh in KEY for m in MESH}
    for crowd in ("190stiff", "190", "250"):
        for case in ("still", "2", "5"):
            R = runs(case, crowd)
            if not R:
                continue
            name = f"{crowd}, {case}"
            o = out["crowds"][name] = {k: dict(peak=spread([r[k].max() for r in R.values()]), one_pull=spread([one_pull(r[k]) for r in R.values()])) for k in KEYS}
            g = out["riser"][name] = {}
            for m, (S, at) in U.items():
                for k, s in S.items():
                    v = [spot(s, np.array([r[p] for p in PUSH.values()])) for r in R.values()]
                    pk, op = spread([a[0] for a in v]), spread([a[1] for a in v])
                    g[f"{k}, {m}"] = dict(peak_MPa=pk, one_pull_MPa=op, u_peak=round(pk["p90"] / F75, 3), u_counted=round(op["p90"] / F75, 3), u_counted_high=round(op["high"] / F75, 3), at=at[k][int(np.median([a[2] for a in v]))].round(2).tolist())
            print(name, len(R), {k: (o[k]["peak"]["median"], o[k]["peak"]["p90"], o[k]["peak"]["high"], "one pull", o[k]["one_pull"]["p90"]) for k in ("riser_gets", "limb_end", "post", "cushion", "cable", "axle")}, flush=True)
            for k, v in g.items():
                print("   ", k, v["peak_MPa"]["p90"], v["one_pull_MPa"]["p90"], v["u_peak"], v["u_counted"], v["at"], flush=True)
            (HERE / "root.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
