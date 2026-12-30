"""POST-SWING: from the runs to the u of each part the limb's root holds. Writes load.json.

    python -m docs.dryfire.swing.posts.load collect     once after the runs: pulls.json from the histories in scratch (loads together at each pull's peak, riser stress over time)
    python -m docs.dryfire.swing.posts.load

Two kinds of peak, never together: the string's pull runs along the limb (`along`, `root_P`), and between two pulls the limb whips past straight or bent the other way
from its rest, which presses post, cushion and rear holder (`post`...). Riser: riser.py's four unit solves added up at every instant (tensors, linear).
Rear holder's pin hole: HOLDER-PINHOLE's contact solve; what friction and screws carried there stays the same, all that is added goes to the pin.
Per limb, N. Simulated on assumed inputs."""
from __future__ import annotations

import json
import sys

import numpy as np

from docs.dryfire.swing.posts.push import HERE, KEYS, SCR, hardest

REPO = HERE.parents[3]
Y6, Y7 = 276.0, 460.0
J = lambda p: json.loads((REPO / p).read_text(encoding="utf-8"))  # noqa: E731
PUSHES = ("along", "post", "rear", "cushion")
MEANS = {"peak": 1, "20 us": 10, "50 us": 25, "100 us": 50}


def spread(v) -> dict:
    v = np.asarray(v, float)
    b = np.percentile(np.random.default_rng(1).choice(v, (4000, len(v))), 90, axis=1)
    f = lambda x: float(f"{x:.4g}")  # noqa: E731
    return dict(n=len(v), median=f(np.median(v)), p90=f(np.percentile(v, 90)), high=f(v.max()), p90_known_to=[f(x) for x in np.percentile(b, (5, 95))])


def riser_spots(mesh: str) -> dict[str, np.ndarray]:
    """Tensors per N of each push (4, nodes, 6) near the spots that can govern."""
    from docs.dryfire.swing.posts.riser import OUT, SPOTS, UNIT
    from tools.fe.case import settings

    db, S = json.loads(OUT.read_text(encoding="utf-8")), []
    for p in PUSHES:
        z = np.load(settings()["cache"] / db[f"{p}_{mesh}"]["key"] / "fields.npz")
        if S:
            assert np.array_equal(z["nodes"], X), "the four cases must share one mesh"
        X = z["nodes"]
        S.append(z["stress"] / UNIT)
    S = np.array(S)
    near = lambda c, r: np.linalg.norm(X - c, axis=1) < r  # noqa: E731
    out = {k: S[:, near(np.array(c), 1.8)] for k, c in SPOTS.items()}
    out["front 5 mm pin hole"] = S[:, np.linalg.norm(X[:, :2] - [-263.07, 73.82], axis=1) < 3.2]
    return out


def mises(s: np.ndarray) -> np.ndarray:
    a, b, c, d, e, f = np.moveaxis(s, -1, 0)
    return np.sqrt(0.5 * ((a - b)**2 + (b - c)**2 + (c - a)**2) + 3 * (d * d + e * e + f * f))


def riser_over_time(spots: dict, F: np.ndarray) -> dict[str, np.ndarray]:
    """F: (instants, 4 pushes) -> highest stress of each spot at each instant."""
    return {k: np.concatenate([mises(np.tensordot(q, S, 1)).max(1) for q in np.array_split(F, max(1, len(F) // 200))]) for k, S in spots.items()}


def collect() -> None:
    db = json.loads((HERE / "runs.json").read_text(encoding="utf-8"))
    from docs.dryfire.swing.shot.study import case

    f, spots, out = hardest(float(case()[0]["ft"]["limb"]["ei"])), {m: riser_spots(m) for m in "ab"}, {"label": "simulated; per limb, N, MPa, ms"}
    for n in (k for k in db if k.startswith("dry ")):
        z = np.load(SCR / (n.replace(" ", "_") + ".npz"))
        t, M, y = z["t"].astype(float), z["J"].astype(float), z["y"].astype(float)
        P = y[:, 4]
        i = int(P.argmax())
        try:
            at = f(tuple(M[i]))
        except ValueError:
            at = f(tuple(M[i] * [1.003, 1, 1]))
        # over time, thinned to 4 us; where the limb is nearly straight the table gives nothing and the posts' push is taken as at the pull's peak
        F = np.c_[P, y[:, 0], y[:, 2], y[:, 1]]
        F[y[:, 0] == 0, 1:] = [at[0], at[2], at[1]]
        r = {}
        for m, s in spots.items():
            top = riser_over_time(s, F[::2])
            r[m] = {k: [round(float(v.max()), 1), round(float(t[::2][v.argmax()]), 2)] for k, v in top.items()}
            r[m]["window end, only along"] = round(float(riser_over_time({"w": s["window end"]}, np.array([[P[i], 0, 0, 0.0]]))["w"][0]), 1)
        out[n] = dict(pull_peak=dict(t_ms=round(float(t[i]), 2), along=round(float(P[i]), 1), limb_end=round(float(y[i, 3]), 1), post=round(float(at[0]), 1), cushion=round(float(at[1]), 1), rear=round(float(at[2]), 1)),
                      along_means={k: round(float(np.convolve(P, np.ones(w) / w, "same").max()), 1) for k, w in MEANS.items()}, first_pull=round(float(P[t < 10].max()), 1), riser_MPa=r)
        print(n, out[n]["pull_peak"], r["b"], flush=True)
    (HERE / "pulls.json").write_text(json.dumps(out).replace('}, "dry', '},\n "dry') + "\n", encoding="utf-8", newline="\n")


def main() -> dict:
    runs = {g: [v for k, v in json.loads((HERE / f).read_text(encoding="utf-8")).items() if k.startswith("dry ")] for g, f in (("runs", "runs.json"), ("again", "runs_again.json"))}
    pulls = [v for k, v in json.loads((HERE / "pulls.json").read_text(encoding="utf-8")).items() if k.startswith("dry ")]
    out = dict(label="simulated on assumed inputs; per limb, N; cushion 100 MPa; 30 dry fires, all swings")
    side = lambda k: "whip" if k in KEYS[:3] else "pull"  # noqa: E731
    for g, rs in runs.items():
        o = out[g] = {k: spread([max(s[k][0] for s in r[side(k)]) for r in rs]) for k in KEYS}
        o["per_swing"] = []
        for i in range(6):
            q = {}
            for k in KEYS:
                v = [r[side(k)][i][k] for r in rs if len(r[side(k)]) > i]
                if len(v) >= 5:
                    q[k] = spread([x[0] for x in v]) | dict(at_ms=round(float(np.median([x[1] for x in v])), 1))
            o["per_swing"].append(q)
    out["latched"] = runs["runs"][0]["latched"]
    a = [max(s["post"][0] for s in r["whip"]) for r in runs["runs"]]
    out["post_vs_limb_end_correlation"] = round(float(np.corrcoef(a, [max(s["along"][0] for s in r["pull"]) for r in runs["runs"]])[0, 1]), 2)
    out["along_the_root_means"] = {k: spread([p["along_means"][k] for p in pulls]) for k in MEANS}
    out["riser_MPa"] = {m: {k: spread([p["riser_MPa"][m][k][0] for p in pulls]) for k in pulls[0]["riser_MPa"][m] if "only" not in k} for m in "ab"}

    judged, L = J("docs/cad/CAD-RESYNC-BOW/limb_root.json")["loads"]["dry"], out["runs"]
    out["judged_before"] = {k: judged[k] for k in ("post", "cushion", "rear", "limb_end")}
    pts = {w: [(1143.0, 0), (1308.0, 0), (1540.0, 0)] for w in ("Top", "Bottom")}
    for w in pts:
        pts[w] = [(n, J(f"data/fe_fields/{w}CylLimbRetainer/{f}_pins.json")["governing_peak"]["fe_vm_MPa"]) for n, f in ((1143.0, "latched_1143N"), (1308.0, "shot_1308N"), (1540.0, "dry_1540N"))]

    def post(w, n):      # straight lines through the three solves; beyond the last, its slope
        x, s = np.array(pts[w]).T
        return float(s[-1] + (n - x[-1]) * (s[-1] - s[-2]) / (x[-1] - x[-2])) if n > x[-1] else float(np.interp(n, x, s))
    pin = J("docs/dryfire/holder_pinhole/results.json")["dry:2600:p10fin:60LR20B30:mu50:snug:7075"]["steps"]["fire"]["dowels"]["dowel middle"]
    parts = {"upper post, mouth of the loaded pin hole": (0.77, lambda q: post("Top", L["post"][q]) / Y6),
             "lower post, same": (0.74, lambda q: post("Bottom", L["post"][q]) / Y6),
             "front holder, edge of the M4 hole": (0.84, lambda q: 0.843 * L["cushion"][q] / 765.0),
             "rear holder, 10 mm pin's hole": (0.58, lambda q: pin["hole_vm"] * (1 + (2 * L["root_P"][q] - 3920.0) / pin["carries_N"]) / Y7),
             "riser, window end": (0.67, lambda q: out["riser_MPa"]["b"]["window end"][q] / Y7),
             "riser, 10 mm pin's hole": (0.48, lambda q: max(out["riser_MPa"]["b"][k][q] for k in ("10 mm hole", "10 mm hole, other end")) / Y7),
             "riser, front 5 mm pin's hole": (None, lambda q: out["riser_MPa"]["b"]["front 5 mm pin hole"][q] / Y7)}
    out["parts_u"] = {k: dict(before=b, median=round(f("median"), 2), nine_in_ten=round(f("p90"), 2), highest=round(f("high"), 2)) for k, (b, f) in parts.items()}
    out["post_push_at_u_0_85"] = {w: round(1540 + (0.85 * Y6 - pts[w][-1][1]) * (pts[w][-1][0] - pts[w][-2][0]) / (pts[w][-1][1] - pts[w][-2][1])) for w in pts}
    (HERE / "load.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    if sys.argv[1:] == ["collect"]:
        collect()
    o = main()
    for k in KEYS:
        print(k, o["runs"][k], "again", o["again"][k])
    for k in ("latched", "post_vs_limb_end_correlation", "along_the_root_means", "riser_MPa", "parts_u", "post_push_at_u_0_85"):
        print(k, json.dumps(o[k], indent=0) if k == "parts_u" else o[k])
