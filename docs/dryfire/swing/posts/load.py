"""POST-SWING: from the runs to the u of each part the limb's root holds. Writes load.json.

    python -m docs.dryfire.swing.posts.load collect     once after the runs: pulls.json from the histories in scratch (loads together at each pull's peak, riser stress over time)
    python -m docs.dryfire.swing.posts.load

Two kinds of peak, never together: the string's pull runs along the limb (`along`, `root_P`), and between two pulls the limb whips past straight or bent the other way
from its rest, which presses post, cushion and rear holder (`post`...). Riser: riser.py's four unit solves added up at every instant (tensors, linear).
10 mm pin's hole, in the holder and in the riser: HOLDER-PINHOLE's contact solve; what friction and screws carried there stays the same, all that is added goes to the pin. riser.py's own
reading of that hole (pin as a smooth push on the wall) is half again higher at the same load: kept beside it as the most it can be.
Riser and rear holder get the push at the limb's root (`root_P`), not the limb end's load: between the two the limb's own weight adds to it. `rings`: gives.py, the riser on its own spring.
Also writes effort_src.json, the two points behind the Effort rows of the riser and the rear holder, in the form of docs/cad/CAD-RESYNC-MOUNT/effort_src.json.
Per limb, N. Simulated on assumed inputs."""
from __future__ import annotations

import json
import sys

import numpy as np

from docs.dryfire.swing.posts.push import GRID, HERE, KEYS, SCR, table

REPO = HERE.parents[3]
Y6, Y7 = 276.0, 460.0
J = lambda p: json.loads((REPO / p).read_text(encoding="utf-8"))  # noqa: E731
PUSHES = ("along", "post", "rear", "cushion")
MESHES = "ab"
FINE = "b"
MEANS = {"peak": 1, "20 us": 10, "50 us": 25, "100 us": 50}


def spread(v) -> dict:
    v = np.asarray(v, float)
    b = np.percentile(np.random.default_rng(1).choice(v, (4000, len(v))), 90, axis=1)
    f = lambda x: float(f"{x:.4g}")  # noqa: E731
    return dict(n=len(v), median=f(np.median(v)), p90=f(np.percentile(v, 90)), high=f(v.max()), p90_known_to=[f(x) for x in np.percentile(b, (5, 95))])


def riser_spots(mesh: str) -> dict[str, np.ndarray]:
    """Tensors per N of each push (4, nodes, 6) near the spots that can govern; the neighbour window's corner from the mesh made fine there (c beside a, d beside b)."""
    from docs.dryfire.swing.posts.riser import OTHER, SPOTS

    near = lambda c: lambda X: np.linalg.norm(X - np.array(c), axis=1) < 1.8  # noqa: E731
    pin5 = lambda X: np.linalg.norm(X[:, :2] - [-263.07, 73.82], axis=1) < 3.2  # noqa: E731
    return one_mesh(mesh, {k: near(c) for k, c in SPOTS.items()} | {"front 5 mm pin hole": pin5}) | one_mesh({"a": "c", "b": "d"}[mesh], {k: near(c) for k, c in OTHER.items()})


def one_mesh(mesh: str, pick: dict) -> dict[str, np.ndarray]:
    from docs.dryfire.swing.posts.riser import OUT, UNIT
    from tools.fe.case import settings
    from tools.fe.twin import interpolate

    db, S, X = json.loads(OUT.read_text(encoding="utf-8")), [], None
    for p in PUSHES:      # the mesher does not repeat itself node for node: the other three are read at the first one's nodes
        z = np.load(settings()["cache"] / db[f"{p}_{mesh}"]["key"] / "fields.npz")
        if X is None:
            X = z["nodes"]
            sets = {k: np.flatnonzero(f(X)) for k, f in pick.items()}
            S.append({k: z["stress"][i] / UNIT for k, i in sets.items()})
            continue
        q = {}
        for k, i in sets.items():
            v, d = interpolate(z["nodes"], z["tets"], z["stress"], X[i])
            assert d.max() < 0.02, (p, k, d.max())
            q[k] = v / UNIT
        S.append(q)
    return {k: np.array([q[k] for q in S]) for k in S[0]}


def mises(s: np.ndarray) -> np.ndarray:
    a, b, c, d, e, f = np.moveaxis(s, -1, 0)
    return np.sqrt(0.5 * ((a - b)**2 + (b - c)**2 + (c - a)**2) + 3 * (d * d + e * e + f * f))


def riser_highest(spots: dict, F: np.ndarray) -> dict[str, tuple[float, int]]:
    """F: (instants, 4 pushes) -> highest stress of each spot and its instant. The von Mises stress of a linear part is a convex function of the four pushes, so its highest
    value over a run is at a corner of the convex hull of the instants: only those are added up."""
    from scipy.spatial import ConvexHull

    i = ConvexHull(F).vertices if len(F) > 20 else np.arange(len(F))
    out = {}
    for k, S in spots.items():
        v = np.concatenate([mises(np.tensordot(q, S, 1)).max(1) for q in np.array_split(F[i], max(1, len(i) // 50))])
        out[k] = (float(v.max()), int(i[v.argmax()]))
    return out


def collect() -> None:
    db = json.loads((HERE / "runs.json").read_text(encoding="utf-8"))
    from scipy.interpolate import RegularGridInterpolator

    from docs.dryfire.swing.shot.study import case

    R = RegularGridInterpolator(GRID, table(float(case()[0]["ft"]["limb"]["ei"])), bounds_error=False, fill_value=None)
    spots, out = {m: riser_spots(m) for m in MESHES}, {"label": "simulated; per limb, N, MPa, ms"}
    for n in (k for k in db if k.startswith("dry ")):
        z = np.load(SCR / (n.replace(" ", "_") + ".npz"))
        t, M, y = z["t"].astype(float), z["J"].astype(float), z["y"].astype(float)
        P = y[:, 4]
        i = int(P.argmax())
        # where the limb is nearly straight (M over -15 000 N mm) the root's contact search finds nothing: the table is carried on in a straight line
        F3 = np.clip(R(np.c_[np.minimum(M[:, 0], 0.0), M[:, 1:]]), 0.0, None)      # post, cushion, rear
        at = F3[i]
        F = np.c_[P, F3[:, 0], F3[:, 2], F3[:, 1]]      # over time, every 2 us
        r = {}
        for m, s in spots.items():
            r[m] = {k: [round(v, 1), round(float(t[j]), 2)] for k, (v, j) in riser_highest(s, F).items()}
            r[m]["window end, only along"] = round(riser_highest({"w": s["window end"]}, np.array([[P[i], 0, 0, 0.0]]))["w"][0], 1)
        out[n] = dict(pull_peak=dict(t_ms=round(float(t[i]), 2), along=round(float(P[i]), 1), limb_end=round(float(y[i, 3]), 1), post=round(float(at[0]), 1), cushion=round(float(at[1]), 1), rear=round(float(at[2]), 1)),
                      along_means={k: round(float(np.convolve(P, np.ones(w) / w, "same").max()), 1) for k, w in MEANS.items()}, first_pull=round(float(P[t < 10].max()), 1), riser_MPa=r)
        print(n, out[n]["pull_peak"], r[MESHES[-1]], flush=True)
    (HERE / "pulls.json").write_text(json.dumps(out).replace('}, "dry', '},\n "dry') + "\n", encoding="utf-8", newline="\n")


def src(out: dict, hole: float) -> None:
    """The Effort rows' points: stress at the nine-in-ten push at the root, set against the design dry fire's limb end load, which is what the page has."""
    clamp = J("docs/cad/CAD-RESYNC-LAST/effort_src.json")["loads_N"]["dry_fire"]["clamp"]
    w = max(out["riser_MPa"][k]["window end"]["p90"] for k in out["riser_MPa"])
    d = dict(label="simulated on assumed inputs", note="POST-SWING: nine dry fires in ten push the limbs' root with less than root_push_N (per side), at a limb end load of dry_clamp_N; docs/dryfire/swing/posts/load.py",
             riser=dict(dry_clamp_N=clamp, root_push_N=round(2 * out["runs"]["root_P"]["p90"]), window_MPa=round(w, 1)), holder=dict(dry_clamp_N=clamp, dry_MPa=round(hole, 1)),
             table=dict(riser=dict(dry_fire=round(w / Y7, 3)), rear_holder=dict(dry_fire=round(hole / Y7, 3))))
    (HERE / "effort_src.json").write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")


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
    out["riser_MPa"] = {m: {k: spread([p["riser_MPa"][m][k][0] for p in pulls]) for k in pulls[0]["riser_MPa"][m] if "only" not in k} for m in pulls[0]["riser_MPa"]}

    # the four pushes together at the pull's peak, along = nine in ten; the others as they are then, median of the 30 runs
    x = np.array([[p["pull_peak"][k] for k in ("along", "post", "cushion", "rear")] for p in pulls])
    out["pull_nine_in_ten"] = {"along": out["runs"]["root_P"]["p90"]} | {k: round(float(np.median(x[:, i])), 0) for i, k in enumerate(("post", "cushion", "rear"), 1)}
    judged, L = J("docs/cad/CAD-RESYNC-BOW/limb_root.json")["loads"]["dry"], out["runs"]
    out["judged_before"] = {k: judged[k] for k in ("post", "cushion", "rear", "limb_end")}
    pts = {w: [(1143.0, 0), (1308.0, 0), (1540.0, 0)] for w in ("Top", "Bottom")}
    for w in pts:
        pts[w] = [(n, J(f"data/fe_fields/{w}CylLimbRetainer/{f}_pins.json")["governing_peak"]["fe_vm_MPa"]) for n, f in ((1143.0, "latched_1143N"), (1308.0, "shot_1308N"), (1540.0, "dry_1540N"))]

    def post(w, n):      # straight lines through the three solves; beyond the last, its slope
        x, s = np.array(pts[w]).T
        return float(s[-1] + (n - x[-1]) * (s[-1] - s[-2]) / (x[-1] - x[-2])) if n > x[-1] else float(np.interp(n, x, s))
    pin = J("docs/dryfire/holder_pinhole/results.json")["dry:2600:p10fin:60LR20B30:mu50:snug:7075"]["steps"]["fire"]["dowels"]["dowel middle"]
    on_pin = lambda n: 1 + (2 * n - 3920.0) / pin["carries_N"]  # noqa: E731
    parts = {"upper post, mouth of the loaded pin hole": (0.77, lambda q: post("Top", L["post"][q]) / Y6),
             "lower post, same": (0.74, lambda q: post("Bottom", L["post"][q]) / Y6),
             "front holder, edge of the M4 hole": (0.84, lambda q: 0.843 * L["cushion"][q] / 765.0),
             "rear holder, 10 mm pin's hole": (0.58, lambda q: pin["hole_vm"] * on_pin(L["root_P"][q]) / Y7),
             "riser, window end": (0.67, lambda q: out["riser_MPa"][FINE]["window end"][q] / Y7),
             "riser, neighbour window's corner, in tension": (None, lambda q: out["riser_MPa"][FINE]["neighbour window's corner"][q] / Y7),
             "riser, 10 mm pin's hole": (0.48, lambda q: pin["riser_vm"] * on_pin(L["root_P"][q]) / Y7),
             "same, at most": (None, lambda q: max(out["riser_MPa"][FINE][k][q] for k in ("10 mm hole", "10 mm hole, other end")) / Y7),
             "riser, front 5 mm pin's hole": (None, lambda q: out["riser_MPa"][FINE]["front 5 mm pin hole"][q] / Y7)}
    out["parts_u"] = {k: dict(before=b, median=round(f("median"), 2), nine_in_ten=round(f("p90"), 2), highest=round(f("high"), 2)) for k, (b, f) in parts.items()}
    out["post_push_at_u_0_85"] = {w: round(1540 + (0.85 * Y6 - pts[w][-1][1]) * (pts[w][-1][0] - pts[w][-2][0]) / (pts[w][-1][1] - pts[w][-2][1])) for w in pts}
    if (HERE / "gives.json").is_file():
        g = json.loads((HERE / "gives.json").read_text(encoding="utf-8"))
        out["rings"] = {}
        for c, rs in g.items():
            top = lambda k, rs=rs: spread([max(p[0] for p in v[k] if p) for v in rs.values()])  # noqa: E731
            w = spread([v["riser_MPa"]["window end"][0] for v in rs.values()])
            o_ = spread([v["riser_MPa"]["neighbour window's corner"][0] for v in rs.values()])
            out["rings"][c] = dict(riser_gets_N=top("riser_gets"), limb_pushes_N=top("limb_pushes"), post_N=top("post"), window_MPa=w, neighbour_MPa=o_,
                                   neighbour_u={k: round(o_[k] / Y7, 2) for k in ("median", "p90", "high")}, window_u={k: round(w[k] / Y7, 2) for k in ("median", "p90", "high")}, rear_holder_u={k: round(pin["hole_vm"] * on_pin(top("riser_gets")[k]) / Y7, 2) for k in ("median", "p90", "high")},
                                   riser_10mm_hole_u={k: round(pin["riser_vm"] * on_pin(top("riser_gets")[k]) / Y7, 2) for k in ("median", "p90", "high")},
                                   valid_to_ms_least=min(v["valid_to_ms"] for v in rs.values()), energy_off_J_most=max(v["energy_off_J"] for v in rs.values()))
    cure = J("docs/dryfire/swing/posts/riser.json").get("cure", {})
    if "R3a" in cure and "rings" in out:
        # all at riser.AT, one load. The corner itself: each radius against R3 drawn the same way. The neighbour's corner, same shape in all: against today's riser on the same mesh
        from docs.dryfire.swing.posts.riser import AT

        spot, F = "neighbour window's corner", np.array([[AT[p] for p in PUSHES]])
        now = {"c": riser_highest(riser_spots("a"), F)[spot][0], "d": riser_highest(riser_spots("b"), F)[spot][0]}
        out["cure"] = {"today_neighbour_MPa": {k: round(v, 1) for k, v in now.items()}}
        for n, c in cure.items():
            w = "neighbour" if n[-1] in now else "window"
            q = c["peak_vm_MPa"] / (now[n[-1]] if w == "neighbour" else cure["R3a"]["peak_vm_MPa"])
            p = out["riser_MPa"][FINE][{"window": "window end", "neighbour": spot}[w]]
            out["cure"][n] = dict(spot=w, MPa=c["peak_vm_MPa"], of_today=round(q, 3), u=dict(nine_in_ten=round(p["p90"] / Y7 * q, 2), highest=round(p["high"] / Y7 * q, 2),
                                  **{f"rings, {k}, nine_in_ten": round(out["rings"][k][w + "_MPa"]["p90"] / Y7 * q, 2) for k in ("riser", "free") if k in out["rings"]}))
    src(out, pin["hole_vm"] * on_pin(L["root_P"]["p90"]))
    (HERE / "load.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    if sys.argv[1:] == ["collect"]:
        collect()
    o = main()
    for k in KEYS:
        print(k, o["runs"][k], "again", o["again"][k])
    for k in ("latched", "post_vs_limb_end_correlation", "along_the_root_means", "riser_MPa", "parts_u", "rings", "cure", "post_push_at_u_0_85"):
        print(k, json.dumps(o[k], indent=0) if k in ("parts_u", "rings", "cure") else o[k])
