"""MID-WEB: MidPlateV2's thin web beside the carriage's notch, as drawn and with a rounded front end of the stow groove. -> fe.json, fit_<shape>.json

    python -m docs.dryfire.mid_web.web take            MidPlateV2 out of his CAD's export into scratch/mw/mid.brep, checked against the twin's mesh
    python -m docs.dryfire.mid_web.web solve <shape> [mesh scale ...]
    python -m docs.dryfire.mid_web.web fit <shape>     the shape's own front spring and web stiffness (GUIDE-HOLD's fit), for loads.py

The new end: u is the distance ahead of today's front wall of the groove, e runs along that wall from the curved slot (0) to the notch (about 1.7).
The new shape's flat floors stop at u = flat (0.5 mm short of today's wall);
from there a round of radius R climbs to a straight wall at u = flat + R (1.5 mm ahead of today's), the same on the groove's floor and both steps'.
Same loads and holds as GUIDE-HOLD's
plate_fe.py: 100 N down on the front lug's pocket (front) and on the strip's middle (middle). Simulated, still loads, elastic."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
STEP = Path("C:/PX2work/wt2/w2/data/cad_exports/2026-12-25_CAD-RESYNC-LAST_raw/PX2_2026-12-25.STEP")
BREP = REPO / "scratch/mw/mid.brep"
O = np.array([1.27, 9.78])  # x, z where today's wall meets the slot
C1 = (-23.55969, -3.67457)  # centre x, z of the three arcs: both steps' sides and the notch's wall
S1 = ((0.37963, 13.18444), (1.80063, 11.16664), 29.28)  # today: straight piece of the first step's side (|y| 6.2 to 6.4), radius of the arc behind it
S2 = ((0.82249, 13.4239), (1.86853, 11.844), 29.78)  # the second step's (6.4 to 6.75)
WALL = ((0.159235, 14.757645), (2.811605, 10.512966), 30.0389)  # the notch's wall, through
RC = 1.1  # the notch's lower front corner, and all inside corners seen along y
TAIL = ((-27.15003, -16.45), 39.54, (-12.00002, 20.07244), (-12.38317, 19.14876), (-11.44846, 18.79336))  # the groove's rear end: arc centre and radius, end round's points
SLOT = (-15.209735, 0.0, 19.166048)  # the curved slot's front flank: centre x, z, radius
N = (np.array(S1[1]) - np.array(S1[0])) / math.dist(*S1[:2])  # ahead, along the first step's side
E = np.array([-N[1], N[0]])  # along the new wall, slot to notch
U0 = -0.9  # u where the new end takes over
# R: round at the front end; flat: u where the flat floors stop; up: mm all three floors come nearer to the carriage; s1, s2: mm the steps' sides move towards
# the notch; arc, low: mm the notch's wall moves out along its arc, and at its lower end; down: mm its lower front corner goes further down;
# rear: round between floor and wall round the groove's rear end; tail: mm that wall moves out
SHAPES = {"today": None,
          "new": dict(R=2.0, flat=-0.5, up=0.05, s1=0.27, s2=0.12, arc=0.0611, low=0.30, down=1.5, rear=0.4, tail=0.05)}


def take() -> None:
    import gmsh

    from docs.dryfire.hits import behind

    BREP.parent.mkdir(parents=True, exist_ok=True)
    for n, to in (("SliderBody_MidPlateV2", BREP), ("SliderBody_OutPlateV2", BREP.with_name("out.brep"))):
        gmsh.initialize(interruptible=False)
        gmsh.option.setNumber("General.Terminal", 0)
        v = gmsh.model.occ.importShapes(str(STEP), highestDimOnly=True)
        gmsh.model.occ.synchronize()
        gmsh.model.occ.remove([q for q in v if gmsh.model.getEntityName(*q).split("/")[-1] != n], recursive=True)
        gmsh.model.occ.synchronize()
        (one,) = gmsh.model.getEntities(3)
        print(n, "volume, export and twin mesh:", gmsh.model.occ.getMass(*one), behind.part(behind.scene(), n + "#1").volume)
        gmsh.write(str(to))
        gmsh.finalize()


def ramp(gmsh, R: float, flat: float, floor: float, e0: float, e1: float = 2.2, u0: float = U0) -> tuple:
    """What the cutter takes at the front end: flat floor up to u = flat, then the round, then a straight wall; y from inside the plate's inner face."""
    occ = gmsh.model.occ

    def p(u, y):
        q = O + u * N + e0 * E
        return occ.addPoint(q[0], y, q[1])
    a, b, c, m, d, f = p(u0, 3.0), p(u0, floor), p(flat, floor), p(flat, floor - R), p(flat + R, floor - R), p(flat + R, 3.0)
    s = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(a, b), occ.addLine(b, c), occ.addCircleArc(c, m, d), occ.addLine(d, f), occ.addLine(f, a)])])
    k = (e1 - e0) * E
    return next(q for q in occ.extrude([(2, s)], k[0], 0, k[1]) if q[0] == 3)


def solid(occ, path: list, y0: float, y1: float) -> tuple:
    """A prism from y0 to y1 on an outline of points; a pair (middle, end) instead of a point is an arc through both."""
    q = [occ.addPoint(float(path[0][0]), y0, float(path[0][1]))]
    a = []
    for t in path[1:]:
        if np.ndim(t) == 2:
            m, e = (occ.addPoint(float(v[0]), y0, float(v[1])) for v in t)
            a.append(occ.addCircleArc(q[-1], m, e, center=False))
        else:
            e = occ.addPoint(float(t[0]), y0, float(t[1]))
            a.append(occ.addLine(q[-1], e))
        q.append(e)
    a.append(occ.addLine(q[-1], q[0]))
    return next(v for v in occ.extrude([(2, occ.addPlaneSurface([occ.addCurveLoop(a)]))], 0, y1 - y0, 0) if v[0] == 3)


def side(line: tuple, out: float, low: float | None = None, z_top: float = 23.6) -> list:
    """A side from the plate's top down: point, arc (middle, end), end of its straight piece; moved out towards the notch by `out` (at its lower end `low`)."""
    p, q, r = np.array(line[0]), np.array(line[1]), line[2] + out
    w = (q - p) / np.hypot(*(q - p))
    n = np.array([-w[1], w[0]])
    c = np.array(C1)
    a1 = math.atan2(p[1] - c[1], p[0] - c[0])
    a0 = math.asin((z_top - c[1]) / r)
    at = lambda a: c + r * np.array([math.cos(a), math.sin(a)])  # noqa: E731
    return [at(a0), (at((a0 + a1) / 2), at(a1)), q + (out if low is None else low) * n]


def mid(gmsh, brep: str, shape: str) -> None:
    """MidPlateV2 with its groove, both steps and the notch's wall filled up beside the curved slot, then cut again to the new outlines."""
    occ = gmsh.model.occ
    v = occ.importShapes(str(REPO / brep))
    if SHAPES[shape] is None:
        return
    d = SHAPES[shape]
    gmsh.option.setNumber("Geometry.ToleranceBoolean", 1e-4)
    wall = side(WALL, d["arc"], d["low"], 23.0)
    top, end = wall[1][1], wall[2]
    w = (end - top) / math.dist(top, end)  # the notch's straight wall, downwards, and the direction into the notch
    n = np.array([-w[1], w[0]])
    y0 = 6.15 - d["up"] - d["rear"]  # just over the top of the rear end's round
    in_slot = [(0.5, 8.5), (-5.0, 13.0), (-9.0, 16.0), (-12.5, 18.0)]
    slot = lambda: (3, occ.addCylinder(SLOT[0], 2.0, SLOT[1], 0, 7.0, 0, SLOT[2]))  # noqa: E731
    fill = [solid(occ, [*wall, end + 1.2 * w, O + 1.3 * N - 0.4 * E, *in_slot, (-13.0, 19.6), (-20.0, 21.5), (-26.0, 22.5), (-26.0, 23.0)], y0, 7.5),
            solid(occ, [O + (U0 - 0.3) * N - 0.4 * E, O + 1.3 * N - 0.4 * E, end + 1.2 * w, end - 0.8 * w], 3.5, y0 + 0.1)]
    b, _ = occ.fuse(fill[:1], fill[1:])
    b, _ = occ.cut(b, [slot()])

    def tools():
        o, p1, c, g = np.array(TAIL[0]), np.array(TAIL[2]), np.array(TAIL[3]), d["tail"]
        r = TAIL[1] - g
        x0 = o[0] + math.sqrt(r * r - (23.0 - o[1])**2)
        p1 = o + (p1 - o) * r / TAIL[1]
        a = math.atan2(*(p1 - c)[::-1])
        m, p2 = (c + (1.0 - g) * np.array([math.cos(t), math.sin(t)]) for t in ((a - 0.56) / 2, -0.56))  # past the slot's flank
        bow = (o[0] + math.sqrt(r * r - (21.9 - o[1])**2), 21.9)
        far = O + U0 * N + 3.0 * E
        t = [solid(occ, [(x0, 23.6), (x0, 23.0), (bow, p1), (m, p2), *in_slot[::-1], O + U0 * N - 1.5 * E, far, (1.5, 23.6)], 3.0, 6.2 - d["up"]), ramp(gmsh, d["R"], d["flat"], 6.2 - d["up"], -1.5)]
        # the rear end's round, on the cutter's body
        occ.synchronize()
        y = 6.2 - d["up"]
        rim = [q for _, q in gmsh.model.getBoundary([t[0]], combined=False, oriented=False, recursive=False)]
        edges = set()
        for f in rim:
            for _, q in gmsh.model.getBoundary([(2, f)], oriented=False):
                b = gmsh.model.getBoundingBox(1, q)
                if abs(b[1] - y) < 1e-3 and abs(b[4] - y) < 1e-3 and b[2] > 17.9 and b[3] < -11.3:
                    edges.add(q)
        t[0] = occ.fillet([t[0][1]], sorted(edges), [d["rear"]])[0]
        for s0, out, y in ((S1, d["s1"], 6.4), (S2, d["s2"], 6.75)):
            k = side(s0, out)
            u, e = (k[2] - O) @ N, (k[2] - O) @ E
            t += [solid(occ, [*k, O + u * N + 3.0 * E, (1.5, 23.6)], 3.0, y - d["up"]), ramp(gmsh, d["R"], d["flat"], y - d["up"], e, u0=u)]
        return t
    v, _ = occ.cut(v, tools())
    b, _ = occ.cut(b, tools())
    v, _ = occ.fuse(v, b)
    c = end + d["down"] * w + RC * n  # the notch's lower front corner, with a cutter of its own radius
    a = end - 0.5 * w
    occ.cut(v, [solid(occ, [a, c - RC * n, c + RC * n, a + 2 * RC * n], 3.0, 8.0), (3, occ.addCylinder(c[0], 3.0, c[1], 0, 5.0, 0, RC))])
    occ.synchronize()


def pair(gmsh, brep: str, out: str, shape: str) -> None:
    mid(gmsh, brep, shape)
    gmsh.model.occ.importShapes(str(REPO / out))


def normal(shape: str) -> dict:
    """What the web carries when all goes well, MidPlateV2 screwed to OutPlateV2 in front as MID-BR has it. cock: MID-BR's highest point of the cocking stroke
    (limbs at E 40), the pins 150 N and 11.7 N down on their slots; shot and latch are below it. fold: 100 N of thumb on the front pin against the curved slot, 25 deg
    from the top, all on this plate (MID-BR L4's upper bound)."""
    from tools import fe

    rear = [{"cyl": [[x, 0.0, z], [0.0, 1.0, 0.0], 1.513], "tol": 0.12, "centroid": True} for x, z in ((-229.9, 6.0), (-215.9, 6.0), (-195.4, 9.6), (-186.0, 16.0))]
    hole = [[{"cyl": [[x, 0.0, z], [0.0, 1.0, 0.0], 1.58], "tol": 0.15, "body": b, "centroid": True} for x, z in ((10.29, 18.0), (9.5, 0.99))] for b in (0, 1)]
    flat = lambda x, z: {"box": [[x - 1.5, 3.0, z - 0.7], [x + 1.5, 8.0, z + 0.7]], "normal": [0, 0, 1.0], "tol": 0.02, "centroid": True, "body": 0}  # noqa: E731
    a = math.radians(25.0)
    x, z = SLOT[0] + SLOT[2] * math.sin(a), SLOT[2] * math.cos(a)
    near = cases(shape)["front"]["fields"][:2]
    c = dict(geometry={"py": "docs.dryfire.mid_web.web:pair", "args": {"brep": "scratch/mw/mid.brep", "out": "scratch/mw/out.brep", "shape": shape}, "cache_tag": "mw20"},
             material=["7075-T6", "7075-T6"], h=3.0, fields=near + [f"0.5+0.25*Max(0, Sqrt((x-({p}))^2+(z-({q}))^2)-2.5)" for p, q in ((10.29, 18.0), (9.5, 0.99), (-107.343, 14.9), (-127.343, 2.9))],
             second_order_linear=1, high_order_optimize=0, mesh_threads=1, converge=False, peak_in={"box": [[-16, 3, 8], [7, 8, 23.6]], "body": 0},
             fix=[fe.fix(rear), fe.fix(hole[0] + hole[1], "y")], ties=[fe.tie(hole[0][i], hole[1][i], "xz") for i in (0, 1)])
    return {"cock": c | dict(name=f"mw_{shape}_cock", loads=[fe.force(flat(-107.343, 14.9), [-15.032, 0, -75.162]), fe.force(flat(-127.343, 2.9), [-1.173, 0, -5.865])]),
            "fold": c | dict(name=f"mw_{shape}_fold", loads=[fe.force({"box": [[x - 1.0, 3.0, z - 1.0], [x + 1.0, 8.0, z + 1.0]], "normal": [-math.sin(a), 0, -math.cos(a)], "tol": 0.03, "centroid": True, "body": 0},
                                                                      [100 * math.sin(a), 0, 100 * math.cos(a)])])}


def solve_normal(shape: str) -> None:
    from tools import fe

    p = HERE / "normal.json"
    for n, c in normal(shape).items():
        r = fe.solve(c, where="local", quiet=True)
        f = r.fields()  # the web only: ahead of the curved slot, not the island behind it nor the spot under the thumb's pin
        X, v = np.asarray(f["nodes"]), np.asarray(f["vm"])
        k = (np.hypot(X[:, 0] - SLOT[0], X[:, 2]) > 19.1) & (X[:, 0] > -13) & (X[:, 0] < 5) & (X[:, 2] > 8.4) & (X[:, 1] < 7.6)
        i = np.flatnonzero(k)[v[k].argmax()]
        db = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else dict(label="simulated, one density, still loads, elastic; MPa in the web", cases={})
        db["cases"][f"{shape}_{n}"] = dict(fe_key=r.key, nodes=int(r["n_nodes"]), web_MPa=round(float(v[i]), 1), at=X[i].round(2).tolist())
        p.write_text(json.dumps(db, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(shape, n, db["cases"][f"{shape}_{n}"], flush=True)


def cases(shape: str, k: float = 1.0) -> dict:
    from tools import fe

    x, z = O + 0.2 * N + 1.0 * E
    near = f"{0.13 * k} + 0.16*Max(0, Sqrt((x-({x:.3f}))^2+(y-6.3)^2+(z-({z:.3f}))^2)-1.0)"
    web = f"{0.42 * k} + 0.25*Max(0, Abs(x+5)-9) + 0.25*Max(0, 9-z)"
    tail = f"{0.14 * k} + 0.2*Max(0, Sqrt((x+11.6)^2+(y-6.05)^2+(z-19.2)^2)-0.7)"
    rest = ["0.6+0.25*Max(0, Sqrt((x+179.6)^2+(z-19)^2)-2.5)"] + [f"0.7+0.25*Max(0, Sqrt((x-({q}))^2+(z-21)^2)-3)" for q in (-166.1, -34.7)]
    hold = [fe.fix(fe.box([-270, 3, -12], [-184, 13, 26])), fe.fix(fe.box([8, 3, -12], [15, 13, 26]))]
    c = dict(geometry={"py": "docs.dryfire.mid_web.web:mid", "args": {"brep": "scratch/mw/mid.brep", "shape": shape}, "cache_tag": "mw15" if SHAPES[shape] else "mw1"}, material="7075-T6", fix=hold, h=3.0,
             second_order_linear=1, high_order_optimize=0, mesh_threads=1,  # straight mid-edges (the round meets the floor in a cusp), one mesh for both loads
             fields=[near, web] + ([tail] if shape == "new" else []) + rest, converge=False, peak_in={"box": [[-16, 3, 8], [7, 8, 23.6]]})
    pocket = {"box": [[-37.3, 3.3, 19.8], [-32.1, 4.2, 21.3]], "normal": [0, 0, 1], "centroid": True}
    top = {"box": [[-104, 3.4, 22.9], [-96, 7.6, 23.1]], "normal": [0, 0, 1], "centroid": True}
    rear = {"box": [[-168.7, 3.3, 19.8], [-163.5, 4.2, 21.3]], "normal": [0, 0, 1], "centroid": True}
    return {n: c | dict(name=f"mw_{shape}_{n}", loads=[fe.force(s, [0, 0, -100.0])]) for n, s in (("front", pocket), ("middle", top), ("rear", rear))}


XS = (-170, -160, -140, -120, -100, -80, -60, -45, -35, -25, -18, -12.5)


def solve(shape: str, ks: list[float]) -> None:
    from tools import fe

    p = HERE / "fe.json"
    for k in ks:
        for n, c in cases(shape, k).items():
            if n == "rear" and k != ks[0]:
                continue
            r = fe.solve(c, where="local", quiet=True)
            f = r.fields()
            X, U = np.asarray(f["nodes"]), np.asarray(f["disp"])
            y = (X[:, 2] > 19) & (np.abs(X[:, 1] - 5.5) < 2.1)
            down = {str(x): round(float(-U[y & (np.abs(X[:, 0] - x) < 1.2), 2].mean() * 1e3), 2) for x in XS if (y & (np.abs(X[:, 0] - x) < 1.2)).any()}
            db = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else dict(label="simulated, still 100 N down on one plate, elastic", cases={})
            db["cases"][f"{shape}_{k:g}_{n}"] = dict(fe_key=r.key, nodes=len(X), peak_MPa=round(float(r.peak_vm), 1), at=[round(float(q), 2) for q in r.peak_at], strip_down_um_per_100N=down)
            p.write_text(json.dumps(db, indent=1) + "\n", encoding="utf-8", newline="\n")
            print(shape, k, n, len(X), "peak", round(float(r.peak_vm), 1), np.round(r.peak_at, 2), r.key, flush=True)


def still(x: float, kt: float, web: float) -> tuple:
    """GUIDE-HOLD's strip beam under a still 100 N at x: places, sink in um, force N and moment N m at the front end (fit.py there)."""
    from docs.dryfire.mid_web.loads import H
    from docs.dryfire.hits import parts

    s = H.sections()
    xs = s["xs"]
    sp = s["p"].copy()
    sp[-H.N_WEB:, 1:] *= web
    K, _, _ = H._km(sp, (xs[1] - xs[0]) * 1e-3, parts.AL7)
    K[-2, -2] += 1e8
    K[-1, -1] += kt
    F, q = np.zeros(len(K)), np.zeros(len(K))
    F[2 * int(np.abs(xs - x).argmin())] = -100.0
    q[2:] = np.linalg.solve(K[2:, 2:], F[2:])
    return xs, -q[::2] * 1e6, np.array([-1e8 * q[-2], kt * q[-1]])


AT = {"front": -34.7, "middle": -100.0, "rear": -166.1}


def fit(shape: str) -> None:
    from scipy.optimize import minimize

    db = json.loads((HERE / "fe.json").read_text(encoding="utf-8"))["cases"]
    d = {n: np.array([[float(a), b] for a, b in db[f"{shape}_1_{n}"]["strip_down_um_per_100N"].items()]) for n in AT}

    def miss(p):
        o = 0.0
        for n, x in AT.items():
            xs, w, _ = still(x, *np.exp(p))
            o += ((np.interp(d[n][:, 0], xs, w) - d[n][:, 1])**2).sum() / (d[n][:, 1]**2).sum()
        return o
    b = minimize(miss, np.log([200.0, 0.3]), method="Nelder-Mead")
    kt, web = (float(v) for v in np.exp(b.x))
    o = dict(label="simulated, one plate, still loads", turning_spring_Nm_per_rad=round(kt, 2), web_over_strip_stiffness=round(web, 4), miss=round(math.sqrt(b.fun / 3), 4),
             front_force_N_moment_Nm={n: still(x, kt, web)[2].round(4).tolist() for n, x in AT.items()})
    (HERE / f"fit_{shape}.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(o))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "take":
        take()
    elif a[0] == "normal":
        solve_normal(a[1])
    elif a[0] == "fit":
        fit(a[1])
    else:
        solve(a[1], [float(q) for q in a[2:]] or [1.0])
