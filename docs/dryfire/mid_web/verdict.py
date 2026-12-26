"""MID-WEB: the web's highest stress in every run, from two still FE solves (web.py) and the runs' forces and moments (loads.py). -> verdict.json

    python -m docs.dryfire.mid_web.verdict <shape>[@<shape whose loads to use>] ...

The front and the middle solve give two different mixes of force and moment at the strips' front end, so any mix is their sum; the rear one checks it.
Per node the highest von Mises stress over a run's hull is exact (a convex function peaks at a corner). The web: x -13 to 7, z 8 to 23. Typical, 9 in 10, worst of 150 replays.
corner: within 1.3 mm of the groove's front end; rear: round the groove's rear end; rest: the web between. Yield 460 MPa (7075-T6). Simulated on assumed inputs, elastic."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
Y7 = 460.0


def vm(S: np.ndarray) -> np.ndarray:
    a, b, c, d, e, f = np.moveaxis(S, -1, 0)
    return np.sqrt(((a - b)**2 + (b - c)**2 + (c - a)**2) / 2 + 3 * (d * d + e * e + f * f))


def web(shape: str, k: str, loads: str | None = None) -> dict:
    from tools import fe

    from docs.dryfire.mid_web.web import E, N, O

    db = json.loads((HERE / "fe.json").read_text(encoding="utf-8"))["cases"]
    fit = json.loads((HERE / f"fit_{shape}.json").read_text(encoding="utf-8"))["front_force_N_moment_Nm"]
    runs = json.loads((HERE / f"loads_{loads or shape}.json").read_text(encoding="utf-8"))["runs"]
    X, S = [], []
    for n in ("front", "middle"):
        f = fe.load(db[f"{shape}_{k}_{n}"]["fe_key"]).fields()
        X.append(np.asarray(f["nodes"]))
        S.append(np.asarray(f["stress"]))
    if len(X[0]) != len(X[1]) or np.abs(X[0] - X[1]).max() > 1e-6:  # each solve meshes by itself: nearest node of the other mesh, same surface
        from scipy.spatial import cKDTree

        d, i = cKDTree(X[1]).query(X[0])
        S[1] = S[1][i]
        far = d
    else:
        far = np.zeros(len(X[0]))
    X = X[0]
    m = (X[:, 0] > -13) & (X[:, 0] < 7) & (X[:, 2] > 8) & (X[:, 2] < 23)
    X, S, far = X[m], [q[m] for q in S], far[m]
    A = np.linalg.inv(np.array([fit["front"], fit["middle"]]).T)  # (N, N m) -> weights of the two solves
    big = np.max([vm(a * S[0] + b * S[1]) for a, b in np.array([[100, 1], [100, -1], [100, 0], [0, 1]]) @ A.T], axis=0)
    m = (big > 0.45 * big.max()) | ((X[:, 0] < -10.5) & (big > 0.3 * big.max()))  # the others are never near the highest
    X, S = X[m], [q[m] for q in S]
    r = X[:, [0, 2]] - O
    u, e = r @ N, r @ E
    corner = (np.abs(u - 0.2) < 1.5) & (e > -0.5) & (e < 2.3)
    rear = X[:, 0] < -10.5
    zones = dict(corner=corner, rest=~corner & ~rear, rear=rear)
    out = {}
    for case in ("today", "held", "held_play"):
        top, at = {n: [] for n in zones}, {}
        for run in runs.values():
            if case not in run:
                continue
            w = np.array(run[case]["hull_N_Nm"]) @ A.T
            v = np.max([vm(a * S[0] + b * S[1]) for a, b in w], axis=0)
            for n, kk in zones.items():
                i = np.flatnonzero(kk)[v[kk].argmax()]
                if not top[n] or v[i] > max(top[n]):
                    at[n] = X[i].round(2).tolist()
                top[n].append(float(v[i]))
        out[case] = {n: dict(MPa=[round(float(np.quantile(q, p))) for p in (0.5, 0.9, 1.0)], u=[round(float(np.quantile(q, p)) / Y7, 3) for p in (0.5, 0.9, 1.0)], over_yield=int(sum(x > Y7 for x in q)), worst_at=at[n]) for n, q in top.items()}
    c = np.linalg.inv(np.array([fit["front"], fit["middle"]]).T) @ np.array(fit["rear"])
    out["mesh"] = dict(nodes=db[f"{shape}_{k}_front"]["nodes"], nearest_node_mm=round(float(far.max()), 3), rear_solve_MPa=dict(sum=round(float(vm(c[0] * S[0] + c[1] * S[1]).max()), 1), fe=db[f"{shape}_1_rear"]["peak_MPa"]))
    return out


def main() -> None:
    p = HERE / "verdict.json"
    db = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else dict(label="simulated on assumed inputs, elastic; typical, 9 in 10, worst of 150 replays (30 sets of inputs, 5 stiffnesses)", shapes={})
    have = json.loads((HERE / "fe.json").read_text(encoding="utf-8"))["cases"]
    for a in sys.argv[1:]:
        shape, _, loads = a.partition("@")
        for k in sorted({n.split("_")[1] for n in have if n.startswith(shape + "_") and n.endswith("middle")}, reverse=True):
            db["shapes"].setdefault(a, {})[k] = r = web(shape, k, loads or None)
            print(a, "mesh", k, r["mesh"])
            for case in ("today", "held", "held_play"):
                print("  ", case, {n: (q["u"], q["over_yield"], q["worst_at"]) for n, q in r[case].items()})
    p.write_text(json.dumps(db, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
