"""GUIDE-LUG: the bolt guide's front lug with larger rounds at its ends, read with PLATE-CAD's and GUIDE-GLUE's own method. -> strength.json

    python -m docs.cad.GUIDE-LUG.strength push [workers]            PLATE-CAD's 30 runs x 3 plays x 2 spring fits replayed once: bar bending near the front lug
                                                                    and the lug's push, every moment -> scratch/gl/push_*.npz
    python -m docs.cad.GUIDE-LUG.strength solve <shape> [scale ...] [case ...]   the four FE cases (CalculiX) of a shape, or those named
    python -m docs.cad.GUIDE-LUG.strength take <foot...> <step>     a guide's STEP as solid <foot...>, frame B -> scratch/pc, solids.json
    python -m docs.cad.GUIDE-LUG.strength read [shape ...]          u of every solved shape, or of those named

Needs GUIDE-HOLD's code as GUIDE-GLUE used it: git archive fd99c1e7 docs/dryfire/guide_hold | tar -x -C scratch/gh_branch; and PLATE-CAD's guide_*.brep in scratch/pc.
The replay does not depend on the lug's shape (its spring is rigid there), so only this spot can change.
Two readings, each 0.2 mm off the sharp edge between lug top and bar:
  sum     the rule behind PLATE-CAD's 0.86 to 0.87: highest bending stress plus highest lug stress, wherever each is (on the high side)
  nodes   added node by node and moment by moment, as the rear lug and the pockets are read: even bending through the lug (from the bar's moment beside
          and over the lug) and the lug's push
And the step just ahead of the lug, where the bar's top flats end (part x 147.6, the foot of a 20 degree slope, round Fillet2), its own spot:
  step    node by node and moment by moment too, over x -31.5 to -21.5 above z 23, with the bar's moment at each mm. The shapes foot<R> have the saved lug and the
          round R there, with a mesh that is fine at the step (0.2 mm x scale). The other shapes' mesh is 1.1 mm there at any scale: their step is not read.
Typical / 9 in 10 / worst of 30. Simulated on assumed inputs, elastic."""
from __future__ import annotations

import hashlib
import importlib
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
import docs.dryfire  # noqa: E402

docs.dryfire.__path__.insert(0, str(REPO / "scratch/gh_branch/docs/dryfire"))
P = importlib.import_module("docs.cad.PLATE-CAD.strength")
F, L, S = P.F, P.L, P.S
TMP = REPO / "scratch/gl"
ME = "docs.cad.GUIDE-LUG.strength"
OLD = "guide_06a1a9e11da3.brep"  # PLATE-CAD's saved guide
MID = sum(S.LUGS["front"]) / 2  # the lug's middle stays: the strips' and the bar's push points with it
EVEN = 1400.0  # N mm
W_BAR = 12.27  # mm3, the bar beside the lug (hold.guide_section at x -42 to -27.5; its own columns at the old lug's reliefs, now filled, are lower)
PLAYS = (0.05, 0.10, 0.15)
# name: (round R, lug length L); "cad": the saved CAD part, solid named in solids.json with its R and L
SHAPES = {"today": (2.0, 8.0), "R3": (3.0, 8.0), "R4_L7": (4.0, 7.0), "R6": (6.0, 8.0), "R6_L65": (6.0, 6.5)}


def reach(r: float) -> float:
    """How far the round runs along the bow, from the lug's end to the bar's side."""
    return math.sqrt(r * r - (r - (S.LUG_Y - S.BAR_Y))**2)


def guide(gmsh, r: float, l: float) -> None:
    """The saved guide with its front lug drawn again."""
    occ = gmsh.model.occ
    v = occ.importShapes(str(REPO / "scratch/pc" / OLD))
    v, _ = occ.cut(v, [(3, occ.addBox(-41, min(s * S.BAR_Y, s * 6), 19, 16, 6 - S.BAR_Y, 3.5)) for s in (1, -1)])
    k, a, b = reach(r), MID - l / 2, MID + l / 2
    z = [S.z_under(x) - S.DEEPER for x in (a - k, b + k)]
    # one slab right across the bar, drawn too deep and cut back level: no zero-angle sliver of face where a round runs out into the bar's side
    slab = S._prism(occ, [(a - k, z[0] - 0.5), (b + k, z[1] - 0.5), (b + k, z[1] + 1.7), (a - k, z[0] + 1.7)], -S.LUG_Y, S.LUG_Y)
    t, _ = occ.cut([slab], [(3, occ.addCylinder(x, s * (S.BAR_Y + r), 18, 0, 0, 8, r)) for x in (a - k, b + k) for s in (1, -1)])
    v, _ = occ.fuse(v, t)
    e = [(x, S.z_under(x) - S.DEEPER + 0.002) for x in (-175, -8)]  # the whole underside in one cut, 0.002 mm up: no steps of 1e-5 for the mesh to trip on
    occ.cut(v, [S._prism(occ, [(e[0][0], 18), (e[1][0], 18), e[1], e[0]], -6, 6)])


def cad(gmsh, brep: str) -> None:
    gmsh.model.occ.importShapes(str(REPO / "scratch/pc" / brep))


def take(name: str, step: str) -> None:
    """PLATE-CAD's take() for the guide alone."""
    import gmsh

    c, s = math.cos(S.TILT), math.sin(S.TILT)
    h = hashlib.sha256(Path(step).read_bytes()).hexdigest()[:12]
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    v = [q for q in gmsh.model.occ.importShapes(step, highestDimOnly=True) if q[0] == 3]
    P.src.place(gmsh.model.occ, v, [c, 0, -s, -173.10, 0, 1, 0, 0, s, 0, c, S.z_under(-173.10) + 2.68 * c])
    gmsh.model.occ.synchronize()
    (one,) = gmsh.model.getEntities(3)
    gmsh.write(str(REPO / f"scratch/pc/guide_{h}.brep"))
    f = HERE / "solids.json"
    d = json.loads(f.read_text(encoding="utf-8"))
    d.setdefault("feet", {})[name] = dict(brep=f"guide_{h}.brep", step_sha256_12=h, volume_mm3=round(gmsh.model.occ.getMass(*one), 3), box=[round(q, 3) for q in gmsh.model.getBoundingBox(*one)])
    gmsh.finalize()
    f.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(name, d["feet"][name])


def dims(shape: str) -> tuple:
    if shape in SHAPES:
        return SHAPES[shape]
    d = json.loads((HERE / "solids.json").read_text(encoding="utf-8"))
    return d["R"], d["L"]


def cases(shape: str, q: float) -> dict:
    r, l = dims(shape)
    if shape.startswith("foot"):
        g = {"py": f"{ME}:cad", "args": {"brep": json.loads((HERE / "solids.json").read_text(encoding="utf-8"))["feet"][shape]["brep"]}, "cache_tag": "gl3"}
    elif shape == "cad":
        g = {"py": f"{ME}:cad", "args": {"brep": json.loads((HERE / "solids.json").read_text(encoding="utf-8"))["guide"]["brep"]}, "cache_tag": "gl3"}
    else:
        g = {"py": f"{ME}:guide", "args": {"r": r, "l": l}, "cache_tag": "gl4"}
    keep = S.LUGS
    S.LUGS = dict(keep, front=(MID - l / 2, MID + l / 2))  # the seats' boxes
    try:
        c = {n: v for n, v in F.cases(q).items() if n in ("guide_bend", "guide_down_front", "guide_up_front")}
    finally:
        S.LUGS = keep
    from tools import fe

    def under(x0, x1, N):
        z = [S.z_under(x) - S.DEEPER for x in (x0, x1)]
        return fe.force({"box": [[x0, -3.5, z[0] - 0.05], [x1, 3.5, z[1] + 0.05]], "normal": [0, 0, -1], "tol": 0.1, "centroid": True}, [0, 0, N])
    # even bending through the lug, no push on it: a couple of forces on the bar's underside each side
    c["guide_even"] = dict(c["guide_bend"], loads=[under(-61, -59, 100.0), under(-47, -45, -100.0), under(-20, -18, -100.0 * EVEN / 600), under(-14, -12, 100.0 * EVEN / 600)])
    half = l / 2 + reach(r) - 0.3
    f = ["1.1", f"{0.35 * q}+0.5*Max(0, Sqrt(Max(0,Abs(x-({MID}))-{half})^2+Max(0, 2.6-Abs(y))^2)-0.3)"]
    if shape.startswith("foot"):
        f.append(f"{0.2 * q}+0.4*Max(0, Sqrt(Max(0,Abs(x+26.5)-4.5)^2+Max(0, 23.3-z)^2)-0.2)")
    return {n: dict(v, geometry=g, fields=f, converge=False, name=f"gl_{shape}_{n}") for n, v in c.items()}


def solve(shape: str, scales: list, only: list) -> None:
    from tools import fe

    t = HERE / "fe.json"
    for q in scales:
        for n, c in cases(shape, q).items():
            if only and n not in only:
                continue
            r = fe.solve(c, quiet=True)
            db = json.loads(t.read_text(encoding="utf-8")) if t.is_file() else {}
            db.setdefault(f"{shape}, mesh {q:g}", {})[n] = dict(fe_key=r.key, nodes=len(r.fields()["nodes"]), equilibrium=bool(r.reaction_audit.get("equilibrium_ok", True)), warnings=[str(w)[:160] for w in r.warnings][:2])
            t.write_text(json.dumps(db, indent=1) + "\n", encoding="utf-8", newline="\n")
            print(shape, q, n, r.key, flush=True)


def bending(x: np.ndarray, b: np.ndarray, at) -> np.ndarray:
    """The bar's bending at the places `at`, one column each, linear between the replay's columns."""
    return np.stack([b[:, j - 1] + (b[:, j] - b[:, j - 1]) * (e - x[j - 1]) / (x[j] - x[j - 1]) for e in at for j in [int(np.searchsorted(x, e))]], 1)


class Tap:
    """Stands where replay() multiplies the movement Q by the web's matrix: keeps the bar's bending round the lug and the lug's push."""

    def __init__(self, h, gap):
        from docs.dryfire.guide_hold import hold

        x = (h.x[1:] + h.x[:-1]) / 2 * 1e3
        self.k = np.flatnonzero((x > -46) & (x < -20))
        self.x, self.B, self.S, self.gap, self.tie, self.o, self.n = x[self.k], h.Bg[self.k], h.S, gap, hold.K_TIE, [], len(h.W)
        self.T = self

    __array_ufunc__ = None

    def __rmatmul__(self, Q):
        u = Q @ self.S[1]
        f = -self.tie * (np.maximum(u - self.gap, 0) - np.maximum(-u - self.gap, 0))
        self.o.append(np.c_[f, Q @ self.B.T * 1e-6].astype(np.float32))
        return np.zeros((len(Q), max(self.n, 1)))


def push_one(a: tuple) -> str:
    from docs.dryfire.guide_hold import hold

    i, play, fit = a
    out = TMP / f"push_{fit}_{play}_{i:02d}.npz"
    if out.is_file():
        return out.name
    q = json.loads((P.OUT / f"fit_{fit}.json").read_text(encoding="utf-8"))
    L.HERE, L.spot = P.OUT, lambda *_: 0.0
    f = np.load(P.src.RUNS / f"draw_{i:02d}_closed.npz")
    z = {k: v for k, v in f.items() if k in ("rows", "hits")}
    h = hold.Held(hold.Shape(screws=L.LUG_X, lugs=(), deeper=S.DEEPER, front=(2e8, 2 * q["turning_spring_Nm_per_rad"], q["web_over_strip_stiffness"])), screws_play=True)
    K = L.fields(h)
    g = hold.pushes(z, h)
    h.W = Tap(h, play * 1e-3)
    r = L.replay(h, g, play, K)
    np.savez(out, x=h.W.x, d=np.concatenate(h.W.o), lug_front=r["lug front, MPa"])
    return out.name


def shape_fields(shape: str, q: float) -> dict:
    """bend: MPa per MPa of the bar's own bending just outside the round; the rest per 100 N."""
    from scipy.spatial import cKDTree

    from tools import fe

    r, l = dims(shape)
    out = l / 2 + reach(r) + 0.57  # PLATE-CAD read at 39.5: 0.57 outside its round
    db = json.loads((HERE / "fe.json").read_text(encoding="utf-8"))[f"{shape}, mesh {q:g}"]

    def field(n):
        f = fe.load(db[n]["fe_key"]).fields()
        X, s = np.asarray(f["nodes"], float), np.asarray(f["stress"], float)
        k = (np.abs(X[:, 0] - MID) < out) & (np.hypot(np.abs(X[:, 1]) - S.BAR_Y, X[:, 2] - S.LUG_TOP) > 0.2)
        k &= (X[:, 0] < -26.4) | (X[:, 2] < 23)  # beyond it the step, a spot of its own: step_fields
        return X[k], s[k]
    f = {n: field(n) for n in db}
    vm, onto = L.vm, lambda n: f[n][1][cKDTree(f[n][0]).query(f["guide_even"][0])[1]]
    X = f["guide_even"][0]
    peak = lambda n: f[n][0][vm(f[n][1]).argmax()].round(2).tolist()  # noqa: E731
    all_ = dict(m=f["guide_even"][1], sm=EVEN / W_BAR, s1=0.0, up=onto("guide_up_front"), down=onto("guide_down_front"))
    lug = np.abs(X[:, 0] - MID) < l / 2
    return dict(sum=dict(bend=vm(f["guide_bend"][1]).max() / (50 * out / W_BAR), up=vm(f["guide_up_front"][1]).max() / 100, down=vm(f["guide_down_front"][1]).max() / 100,
                         even=vm(all_["m"]).max() / all_["sm"]), at={n: peak(n) for n in db}, nodes=all_, lug={k: v[lug] if np.ndim(v) else v for k, v in all_.items()},
                ends=(MID - out, MID + l / 2 + reach(r)))


def step_fields(shape: str, q: float) -> list:
    """The step's zone in slices of 1 mm along the bow: (x, fields as spot() wants them, x y z of its nodes)."""
    from scipy.spatial import cKDTree

    from tools import fe

    db = json.loads((HERE / "fe.json").read_text(encoding="utf-8"))[f"{shape}, mesh {q:g}"]
    f = {n: fe.load(db[n]["fe_key"]).fields() for n in ("guide_even", "guide_up_front", "guide_down_front")}
    f = {n: (np.asarray(v["nodes"], float), np.asarray(v["stress"], float)) for n, v in f.items()}
    X, s = f["guide_even"]
    o = []
    for x in np.arange(-31, -21):
        k = (np.abs(X[:, 0] - x) <= 0.5) & (X[:, 2] >= 23)
        up, down = (f[n][1][cKDTree(f[n][0]).query(X[k])[1]] for n in ("guide_up_front", "guide_down_front"))
        o.append((float(x), dict(m=s[k], sm=EVEN / W_BAR, s1=0.0, up=up, down=down), X[k]))
    return o


def read(only: list) -> None:
    o = json.loads((HERE / "strength.json").read_text(encoding="utf-8")) if (HERE / "strength.json").is_file() else {}
    o["label"] = "simulated on assumed inputs, elastic; typical, 9 in 10, worst of 30 (worst of the two spring fits is the one to quote); limit 276 MPa (6061-T6)"
    from docs.dryfire.guide_glue.loads import spot

    from docs.dryfire.guide_hold import hold

    x = np.load(next(TMP.glob("push_*.npz")))["x"]
    xs = hold.sections()["xg"]
    own = hold.guide_section(S.DEEPER)[:, 2][[int(np.abs((xs[1:] + xs[:-1]) / 2 - q).argmin()) for q in x]] * 1e9  # the model's own section, column by column
    print("section, mm3", own.round(2))
    fe_ = json.loads((HERE / "fe.json").read_text(encoding="utf-8"))
    for name in fe_:
        if len(fe_[name]) < 4 or (only and name.split(",")[0] not in only):
            continue
        shape, q = name.split(", mesh ")
        c = shape_fields(shape, float(q))
        step = step_fields(shape, float(q)) if shape.startswith("foot") else []
        row = dict(R_mm=dims(shape)[0], L_mm=dims(shape)[1], factors={k: round(float(v), 4) for k, v in c["sum"].items()}, at=c["at"], u={})
        for fit in ("cad", "mw"):
            for p in PLAYS:
                v = {"sum": [], "nodes": []} | ({"step": []} if step else {})
                for i in range(30):
                    d = np.load(TMP / f"push_{fit}_{p}_{i:02d}.npz")
                    x, f, b = d["x"], d["d"][:, 0].astype(float), d["d"][:, 1:] * (own / W_BAR)
                    if step:
                        v["step"].append(max(spot(w[1], m, f / 100) for w, m in zip(step, bending(x, b, [w[0] for w in step]).T)))
                    b = bending(x, b, (*c["ends"], MID))
                    v["sum"].append((c["sum"]["bend"] * np.abs(b[:, :2]).max(1) + np.maximum(-f * c["sum"]["up"], f * c["sum"]["down"])).max())
                    v["nodes"].append(max(spot(c[n], b[:, j], f / 100) for j, n in enumerate(("nodes", "nodes", "lug"))))
                row["u"][f"{fit}, play {p}"] = {k: [round(float(np.quantile(w, a)) / 276, 3) for a in (0.5, 0.9, 1.0)] for k, w in v.items()}
        if step:
            e, c_, X = max(step, key=lambda w: L.vm(w[1]["m"]).max())
            i = L.vm(c_["m"]).argmax()
            row["step"] = dict(bend=round(float(L.vm(c_["m"])[i] / c_["sm"]), 3), at=X[i].round(2).tolist())
            print(name, "step", row["step"])
        o.setdefault("shapes", {})[name] = row
        print(name, json.dumps(row["factors"]), row["at"])
        for k, w in row["u"].items():
            print("   ", k, w, flush=True)
    (HERE / "strength.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")


def main() -> None:
    a = sys.argv[1:]
    TMP.mkdir(parents=True, exist_ok=True)
    if a[0] == "push":
        with ProcessPoolExecutor(int(a[1]) if a[1:] else 3) as ex:
            for n in ex.map(push_one, [(i, p, f) for p in PLAYS for f in ("cad", "mw") for i in range(30)]):
                print(n, flush=True)
    elif a[0] == "solve":
        solve(a[1], [float(q) for q in a[2:] if q[0] != "g"] or [1.0], [n for n in a[2:] if n[0] == "g"])
    elif a[0] == "read":
        read(a[1:])
    elif a[0] == "take":
        take(a[1], a[2])


if __name__ == "__main__":
    main()
