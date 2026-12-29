"""BOW-FINER-CHECKS: a clearly finer mesh at the governing spots of the knob screw, the cable knob and the rear limb holder. Same models, loads and supports as the solves
behind the Effort rows; only element sizes change.
  knob    docs/dryfire/parts/knob_edge.py "dry" (7.8 kN, 5050 N), largest (D20.4) and CAD's (D18) knob: whole loaded bore 1.6 -> 0.5 -> 0.32 mm
  screw   the one-piece screw, nut and washer of takeup.py "hole_small" (9.2 kN, 5050 N), cut out and driven by that solve; read at the same place as before
  groove  the D18 knob's highest point in the same solve (rope groove's floor, 280 MPa), cut out the same way
  holder  docs/dryfire/holder_pinhole/run.py "shot:2600:p10fin:...": rear rim 0.70 / 0.62 -> 0.25 mm
    python docs/fe/BOW-FINER-CHECKS/spots.py "knob big 0.5"|screw|groove|holder ...      -> spots.json"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT)]
OUT = HERE / "spots.json"
GLOBAL = "18813fd2e50ce555"                                      # takeup.py hole_small


def save(k, v):
    d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    d[k] = v
    OUT.write_text(json.dumps(d, indent=1, default=lambda q: float(f"{float(q):.5g}")) + "\n", encoding="utf-8", newline="\n")
    print(k, json.dumps(v, default=float), flush=True)


def size_at(X, T, i):
    c = X[T[(T == i).any(1)][:, :4]]
    return round(float(np.mean([np.linalg.norm(c[:, a] - c[:, b], axis=1).mean() for a in range(4) for b in range(a)])), 3)


def top(X, T, v, ids, n=4, apart=0.8):
    ids, out = ids[np.argsort(-v[ids])], []
    for i in ids:
        if all(np.linalg.norm(X[i] - X[j]) > apart for j in out):
            out.append(i)
            if len(out) == n:
                break
    return [dict(value=round(float(v[i]), 4), at=X[i].round(2).tolist(), element_mm=size_at(X, T, i)) for i in out]


def knob_case(size="big", h=0.5, hg=0.8):
    """h: element size over the whole loaded (rear) half of the knob's bore and the shoulder in it. The first solves had 1.3 to 1.8 there: the flat sides of such elements
    stand 0.05 to 0.08 mm off the round, more than the 0.025 mm of play. hg: the rope groove's floor."""
    from docs.dryfire.parts import knob_edge as KE
    from docs.dryfire.parts import tens as TN
    from docs.dryfire.parts import drawn as DR
    kw = dict(KE.CASES["dry"], h_ring=0.8)                       # the arm's edge is not judged here
    if size == "small":
        kw.update(knob_r=9.0, foot_r=8.0)
    name = f"dry_bore_{size}_{int(100 * h)}"
    c = KE.case(name, **kw)
    S = DR.ENDS["hole"] + TN.GAP * TN.D
    x, y = S
    r = f"Sqrt((x-({x}))^2+(y-({y}))^2)"
    front = f"Max(0,(x-({x}))*{TN.D[0]:.5f}+(y-({y}))*{TN.D[1]:.5f}-0.5)"
    c["fields"].append(f"{h}+0.45*Max(0,Abs({r}-5.0)-0.35)+0.6*Max(0,19.7-z)+0.6*Max(0,z-23.8)+0.6*{front}")
    c["fields"].append(f"{hg}+0.45*Max(0,Sqrt(({r}-{kw['knob_r'] - 1.5})^2+(z-21)^2)-0.4)+0.6*{front}")
    c["fields"].append(f"0.5+0.5*Max(0,Sqrt(({r}-3.23)^2+(z-6.3)^2)-0.5)")
    return c, kw


KNOBS = {"big 0.5": ("big", 0.5, 0.8), "big 0.32": ("big", 0.32, 0.6), "small 0.5": ("small", 0.5, 0.8), "small 0.32": ("small", 0.32, 0.6)}


def knob_row(q, kw):
    from docs.dryfire.parts import drawn as DR
    from docs.dryfire.parts import knob_edge as KE
    from docs.dryfire.parts import takeup  # noqa: F401
    from docs.dryfire.parts import tens as TN
    f = q.fields()
    X, T, b, vm = f["nodes"], f["tets"], f["body"], f["vm"]
    k, s = np.unique(T[b == 1]), np.unique(T[b == 2])
    K = DR.ENDS["hole"] + (TN.GAP + 0.025) * TN.D
    r, p = np.hypot(*(X[k, :2] - K).T), KE.post(f, kw)
    return dict(key=q["key"], nodes=len(X), knob=top(X, T, vm, k, 5), groove=top(X, T, vm, k[(r > 6.2) & (abs(X[k, 2] - 21) < 1.45)], 2), foot_rim_and_outside=top(X, T, vm, k[r > 6.2], 2),
                screw_core=top(X, T, vm, s[X[s, 2] < 11.7], 3), screw_core_0p6_above_the_corner=top(X, T, vm, s[(X[s, 2] < 11.7) & (X[s, 2] > 6.44)], 2),
                pull_N=round(p["screw_pull_thread_N"]), solve_s=round(q["solve_s"]))


def knob(n):
    from tools import fe
    c, kw = knob_case(*KNOBS[n])
    save("knob " + n, dict(label="simulated", load="5050 N of cable, about 7.8 kN of clamp", **knob_row(fe.solve(c, timeout_s=7200, quiet=True), kw)))


def screw_build(gmsh):
    """tens.py's one-piece steel below z 11: thread core r 3.23, nut z 2 to 7, r 5.843. The washer is cut off at the nut's top face."""
    from docs.dryfire.parts import drawn as DR
    from docs.dryfire.parts import tens as TN
    import docs.dryfire.parts.takeup  # noqa: F401
    x, y = DR.ENDS["hole"] + TN.GAP * TN.D
    o = gmsh.model.occ
    v, _ = o.fuse([(3, o.addCylinder(x, y, 2.0, 0, 0, 9.0, 3.23))], [(3, o.addCylinder(x, y, 2.0, 0, 0, 5.0, 5.843))])
    ring, _ = o.cut([(2, o.addDisk(x, y, 7.0, 4.043, 4.043))], [(2, o.addDisk(x, y, 7.0, 3.23, 3.23))])      # the washer's bore: outside it the nut's face was one metal with the washer
    o.fragment(v, ring)
    o.synchronize()
    assert len(gmsh.model.getEntities(3)) == 1


def screw():
    from docs.dryfire.parts import takeup  # noqa: F401  (its import adds the hole to drawn.ENDS)
    from docs.dryfire.parts import drawn as DR
    from docs.dryfire.parts import tens as TN
    from tools import fe
    sys.path.insert(0, str(HERE))
    S = DR.ENDS["hole"] + TN.GAP * TN.D
    g = fe.load(GLOBAL).fields()

    def section(f, body, z0=7.6, z1=8.9, rr=3.23):
        X, T = f["nodes"], f["tets"][f["body"] == body]
        P = X[T[:, :4]]
        q, vol, sg = P.mean(1), np.abs(np.linalg.det(P[:, 1:] - P[:, :1])) / 6, f["stress"][T[:, :4]].mean(1)
        m = (q[:, 2] > z0) & (q[:, 2] < z1) & (np.hypot(*(q[:, :2] - S).T) < rr)
        v, A = vol[m] / vol[m].sum(), np.pi * rr**2
        N, d = float(v @ sg[m, 2] * A), q[m][:, :2] - S
        M = float(np.hypot(*[(v * sg[m, 2]) @ d[:, i] * A for i in (0, 1)]))
        return dict(tension_N=round(N), moment_Nmm=round(M), tension_plus_bending_MPa=round(N / A + M / (np.pi * rr**3 / 4), 1))

    def row(f, body):
        X, T, vm = f["nodes"], f["tets"], f["vm"]
        i = np.unique(T[f["body"] == body])
        i = i[(X[i, 2] < 10.0) & (np.hypot(*(X[i, :2] - S).T) < 3.29)]
        o = {"0.6 mm or more above the corner (the Effort row's reading)": top(X, T, vm, i[X[i, 2] >= 7.58], 2), "corner": top(X, T, vm, i[X[i, 2] < 7.58], 2)}
        for a in (0.6, 0.9, 1.2, 1.6):
            o[f"highest {a} mm above, +- 0.1"] = round(float(vm[i[abs(X[i, 2] - 7 - a) < 0.1]].max(initial=0)), 1)
        return {**o, "section": section(f, body)}
    out = {"label": "simulated", "load": "5050 N of cable, 9.2 kN of clamp, one-piece nut and washer", "coarse, whole joint": dict(key=GLOBAL, **row(g, 2))}
    for h in (0.5, 0.25, 0.12):
        r3, up = f"Sqrt((Sqrt((x-({S[0]}))^2+(y-({S[1]}))^2)-3.23)^2+(z-7.3)^2)", {"plane": ["z", 11.0]}
        c = dict(name=f"BFC_screw_{int(100 * h)}", geometry={"py": "spots:screw_build", "cache_tag": "s2"}, material={"name": "steel", "E": 210000.0, "nu": 0.30, "Sy": 1080.0}, h=1.2, curvature=0,
                 fields=[f"{h}+0.4*Max(0,{r3}-0.6)"], converge=False, second_order_linear=1, high_order_optimize=0, loads=[],
                 fix=[fe.fix_field(up, GLOBAL, body=2), fe.fix_field(washer_face(S), GLOBAL, body=2)])
        r = fe.solve(c, timeout_s=1800, quiet=True)
        out[f"cut out, {h} mm"] = dict(key=r["key"], nodes=r["n_nodes"], **row(r.fields(), 0))
    save("screw", out)


def washer_face(S):
    """The nut's top face outside the washer's bore: boxes round the core."""
    q = []
    for t in np.radians(np.arange(0, 360, 10)):
        p = S + 5.0 * np.array([np.cos(t), np.sin(t)])
        q.append({"plane": ["z", 7.0], "tol": 0.002, "ball": [float(p[0]), float(p[1]), 7.0, 0.95], "centroid": True})
    return q


GROOVE, AZ = (-194.651, 44.740, 21.112), 25.0                   # highest point of the D18 knob in takeup.py "hole_small", floor of the rope's groove; half width of the cut-out, deg


def groove_build(gmsh):
    """A piece of the D18 knob round that point: r 6 to 9 from its axis, z 19.7 to 23.3 (no contact face on it), +- AZ."""
    from docs.dryfire.parts import drawn as DR
    from docs.dryfire.parts import knob_edge as KE
    from docs.dryfire.parts import takeup as TU
    from docs.dryfire.parts import tens as TN
    q, o = TU.HOLES["hole_small"], gmsh.model.occ
    with DR.at("hole"):
        k, s = TN.joint(gmsh, q["zt"], KE.ZB, 0.0, zs=19.0, **{n: q[n] for n in ("knob_r", "bore", "kc", "ls", "zg", "m8", "kr", "foot_r", "wash")})
        o.remove(s, recursive=True)
        k = DR.edges03(gmsh, k, DR.G.F + TN.GAP * TN.D, q["zt"], 19.0, q["knob_r"], q["foot_r"], q["bore"])
    K = DR.ENDS["hole"] + (TN.GAP + 0.025) * TN.D
    a0 = np.arctan2(GROOVE[1] - K[1], GROOVE[0] - K[0])
    tool = [(3, o.addCylinder(K[0], K[1], 19.7, 0, 0, 3.6, 12.0, angle=2 * np.radians(AZ)))]
    o.rotate(tool, K[0], K[1], 0, 0, 0, 1, a0 - np.radians(AZ))
    tool, _ = o.cut(tool, [(3, o.addCylinder(K[0], K[1], 19.0, 0, 0, 5.0, 6.0))])
    o.intersect(k, tool)
    o.synchronize()
    assert len(gmsh.model.getEntities(3)) == 1


def groove():
    from docs.dryfire.parts import drawn as DR
    from docs.dryfire.parts import takeup as TU
    from docs.dryfire.parts import tens as TN
    from tools import fe
    q = TU.HOLES["hole_small"]
    K = DR.ENDS["hole"] + (TN.GAP + 0.025) * TN.D
    a0 = np.arctan2(GROOVE[1] - K[1], GROOVE[0] - K[0])
    load = TN.rope(K, q["knob_r"], q["zg"], q.get("Ts", 5050.0), q["foot_r"])
    keep = []
    for s in load["on"]:
        d = np.arctan2(s["ball"][1] - K[1], s["ball"][0] - K[0]) - a0
        if abs((d + np.pi) % (2 * np.pi) - np.pi) < np.radians(AZ - 1):
            keep.append({**s, "body": 0})
    load = {**load, "on": keep}
    side = []
    for s in (-1, 1):
        a = a0 + s * np.radians(AZ)
        side.append({"point": [float(K[0]), float(K[1]), 21.0], "n": [float(-s * np.sin(a)), float(s * np.cos(a)), 0.0]})
    out = dict(label="simulated", load="5050 N of cable, 9.2 kN of clamp, D18 knob on the whole arm", )
    g = fe.load(GLOBAL).fields()
    i = np.unique(g["tets"][g["body"] == 1])
    i = i[np.linalg.norm(g["nodes"][i] - np.array(GROOVE), axis=1) < 1.6]
    out["coarse, whole joint"] = dict(key=GLOBAL, groove=top(g["nodes"], g["tets"], g["vm"], i, 2))
    cutfaces = [{"plane": ["z", 19.7]}, {"plane": ["z", 23.3]}, fe.cyl([float(K[0]), float(K[1]), 0], [0, 0, 1], 6.0, tol=0.01)]
    for c0 in side:                                              # the two radial cut faces, picked by balls strung over them
        n = np.array(c0["n"])
        u = np.array([n[1], -n[0], 0.0])
        u = u if u[:2] @ np.array([np.cos(a0), np.sin(a0)]) > 0 else -u
        cutfaces.append({"normal": n.tolist(), "box": [[-260, 0, 19.7], [-170, 60, 23.3]], "ball": [float(v) for v in (*(K + 7.5 * u[:2]), 21.5)] + [2.6]})
    for h in (0.5, 0.25):
        c = dict(name=f"BFC_groove_{int(100 * h)}", geometry={"py": "spots:groove_build", "cache_tag": "g1"}, material={"name": "7075-T6", "E": 71700.0, "nu": 0.33, "Sy": 460.0}, h=1.0, curvature=0,
                 refine=[dict(at=list(GROOVE), r=1.2, h=h)], converge=False, second_order_linear=1, high_order_optimize=0, loads=[load], fix=[fe.fix_field(cutfaces, GLOBAL, body=1)])
        r = fe.solve(c, timeout_s=1800, quiet=True)
        f = r.fields()
        i = np.unique(f["tets"])
        i = i[np.linalg.norm(f["nodes"][i] - np.array(GROOVE), axis=1) < 1.6]
        out[f"cut out, {h} mm"] = dict(key=r["key"], nodes=r["n_nodes"], groove=top(f["nodes"], f["tets"], f["vm"], i, 2))
    save("groove", out)


def holder():
    from docs.dryfire.clamp_bore.cycle import steps
    from docs.dryfire.holder import model as M
    from docs.dryfire.holder_pinhole import run as R
    from tools.fe import ccx
    from tools.fe.case import settings
    base, solve0 = "shot:2600:p10fin:100LR30:mu50:snug:7075", M.solve
    tmp = HERE.parents[2] / "scratch/bfc/holder.json"

    def finer(c, mu, alpha, **k):
        k["balls"] = list(k.get("balls") or []) + [dict(at=[-58.25, 8.5, 0.3], r=1.0, h=0.25)]
        return solve0({**c, "name": "BFC_holder_rim"}, mu, alpha, **k)
    M.solve, R.OUT, argv = finer, tmp, sys.argv
    if not tmp.exists():
        sys.argv = ["run", base]
        R.main()
        sys.argv = argv
    old = json.loads((ROOT / "docs/dryfire/holder_pinhole/results.json").read_text(encoding="utf-8"))
    out = dict(label="simulated", load="shot 1608 N, screws 2.69 kN; Effort's 0.65 is this u x 1720 / 1608")
    for n, r in (("100LR30", old[base]), ("60LR20", old[base.replace("100LR30", "60LR20")]), ("rim 0.25", json.loads(tmp.read_text(encoding="utf-8"))[base])):
        d = settings()["cache"] / r["folder"]
        z = np.load(d / "mesh.npz")
        X, T, B = z["nodes"], z["tets"], z["body"]
        fr = [s["STRESS"] for s in steps(next(d.glob("*.frd")), len(X))]
        i = np.unique(T[B == 0])
        u = ccx.von_mises(fr[1] - fr[2]) / 2 / (169 / (1 - 169 / 529)) + ccx.von_mises((fr[1] + fr[2]) / 2) / 529      # shots.py's rule
        w = top(X, T, u, i, 5)
        out[n] = dict(folder=r["folder"], nodes=len(X), fatigue_u=w, at_the_effort_load=round(w[0]["value"] * 1720 / 1608, 3), peak_MPa=top(X, T, ccx.von_mises(fr[1]), i, 3))
    save("holder", out)


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    for a in sys.argv[1:]:
        knob(a[5:]) if a.startswith("knob ") else {"screw": screw, "groove": groove, "holder": holder}[a]()
