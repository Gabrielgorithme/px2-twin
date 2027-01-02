"""TENS-TOPO: a new shape of the Tensioner judged as today's bar was: pulled slowly with knob and screw in contact, ringing in 29 dry fires, 30 ordinary shots. Simulated on assumed loads.

The solves are knob_b's (model.py: contact; ring.py: glued joint, 30 natural shapes, riser's lip); only the bar is another STEP, and the whole bar is read, not today's known spots.
Needs the histories in scratch/settle (shot_swing, shot_ring), as docs/dryfire/knob_look/ring.py and shotcount.py say.

    python -m docs.tens_topo.judge plain <shape> ...            quick, linear: post and plain forces (simple.py), for choosing
    python -m docs.tens_topo.judge contact <shape>[_fine | _wall | _spot] ...   5050 N, knob and screw in contact
    python -m docs.tens_topo.judge edge <solved contact>:<mm>[:<deg from the pull>] ...   the hole's upper edge cut out of that solve, meshed at <mm> (knob_mesh/edge.py); hangs on its driver here, use tip
    python -m docs.tens_topo.judge tip [<shape>@]<solved contact>:<mm>[:<deg from the pull>] ...   arm cut 16.5 mm behind the knob, knob, screw and 5050 N whole, the hole's upper edge meshed at <mm>
    python -m docs.tens_topo.judge ring <shape>[_fine] ...      solve; then ringpost and shot with the same names
-> judge.json. <shape>: a name in SHAPES"""
from __future__ import annotations

import hashlib
import json
import sys

import numpy as np

from docs.tens_topo import build as B
from docs.tens_topo import simple as P

OUT = B.HERE / "judge.json"
REPO, S = B.G.REPO, B.S
SHAPES = {"today": "docs/dryfire/knob_b/Tensioner_B.step", "slim": "docs/tens_topo/result/Tensioner_slim.step"}
SHAPES |= {p.stem.removeprefix("Tensioner_"): p.relative_to(REPO).as_posix() for p in sorted((B.HERE / "result").glob("Tensioner_*.step"))}
SHAPES |= {p.stem.removeprefix("Tensioner_"): p.relative_to(REPO).as_posix() for p in sorted((REPO / "scratch/tens_topo/smooth").glob("*/Tensioner_*.step")) if p.stem.removeprefix("Tensioner_") not in SHAPES}      # trials
# where the mesh is refined beside today's spots: (x, y, z), radius, size coarse, size fine
HOT: dict[str, list] = {"tie": [((-218.56, 13.07, 17.48), 1.5, 0.35, 0.22), ((-219.5, 12.0, 17.2), 1.5, 0.35, 0.22), ((-222.6, 10.1, 16.8), 1.2, 0.35, 0.22), ((-218.9, 11.6, 22.9), 2.0, 0.5, 0.3), ((-218.2, 13.4, 21.5), 1.5, 0.5, 0.3),
                                       ((-205.1, 5.2, 18.5), 1.5, 0.4, 0.25), ((-202.6, 9.0, 18.5), 1.5, 0.4, 0.25), ((-202.6, 12.9, 18.5), 1.5, 0.4, 0.25), ((-211.35, 4.5, 17.9), 1.5, 0.4, 0.25), ((-206.0, 30.7, 19.4), 2.5, 0.6, 0.35)],
                         "blend": [((-222.6, 9.5, 16.0), 1.5, 0.35, 0.22), ((-219.4, 12.2, 17.0), 1.5, 0.35, 0.22), ((-218.2, 13.5, 21.8), 1.5, 0.5, 0.3), ((-202.6, 9.0, 18.5), 1.5, 0.4, 0.25), ((-202.6, 11.5, 18.5), 1.5, 0.4, 0.25), ((-205.1, 5.2, 18.5), 1.5, 0.4, 0.25), ((-205.5, 30.2, 19.2), 2.5, 0.6, 0.35)],
                         "tipb": [((-219.5, 10.7, 17.3), 1.5, 0.35, 0.22), ((-217.5, 13.4, 22.6), 1.5, 0.5, 0.3), ((-217.2, 13.7, 18.9), 1.5, 0.5, 0.3), ((-222.6, 10.1, 22.0), 1.2, 0.35, 0.22), ((-204.4, 11.0, 18.5), 1.5, 0.4, 0.25), ((-209.5, 6.5, 17.9), 1.5, 0.4, 0.25), ((-201.4, 11.0, 18.5), 1.5, 0.4, 0.25)],
                         "today": [], "slim": [((-222.6, 10.1, 16.8), 1.2, 0.35, 0.2), ((-218.6, 11.9, 17.3), 1.2, 0.35, 0.22), ((-219.3, 12.4, 17.0), 1.5, 0.35, 0.22), ((-222.0, 10.3, 15.8), 1.5, 0.35, 0.22), ((-219.3, 13.0, 15.4), 1.5, 0.35, 0.22), ((-215.0, 12.8, 17.6), 1.2, 0.5, 0.3), ((-206.5, 33.5, 19.5), 2.5, 0.6, 0.35),
                                              ((-192.0, 21.5, 19.7), 2.5, 0.6, 0.35), ((-220.0, 12.2, 22.3), 2.0, 0.6, 0.35), ((-223.0, 9.5, 22.5), 1.5, 0.6, 0.35)]}


NAMED = ("open", "drop", "facet", "horn", "swell", "own")


def split(name):
    return name.removesuffix("_fine"), name.endswith("_fine")


def sha(shape):
    return hashlib.sha256((REPO / SHAPES[shape]).read_bytes()).hexdigest()[:16]


def half(gmsh, shape):
    """The +y half, frame B, its hole as drawn."""
    occ = gmsh.model.occ
    w = [e for e in occ.importShapes(str(REPO / SHAPES[shape])) if e[0] == 3]
    occ.affineTransform(w, B.AFFINE)
    w = occ.intersect(w, [(3, occ.addBox(-260, B.YM, 0, 100, 65, 40))])[0]
    if len(w) != 1:
        raise RuntimeError(f"{shape}: {len(w)} pieces")
    return w


def spots(shape, f):
    return [dict(at=list(a), r=r, h=h1 if f else h0) for a, r, h0, h1 in HOT[shape if shape in HOT else "blend" if shape.startswith("blend") else "slim" if shape.startswith("slim") else "tie" if shape in NAMED else "tipb"]]


def save(kind, name, v):
    d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"label": "simulated on assumed loads; MPa; u against 460 in a dry fire, 338 in shots"}
    d.setdefault(kind, {})[name] = v
    OUT.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


def peaks(X, v, mask, n=8, apart=4.0):
    """The n highest places, `apart` mm from each other."""
    i, o = np.flatnonzero(mask), []
    i = i[np.argsort(-v[i])]
    for k in i[:20000]:
        if all(np.linalg.norm(X[k] - q) > apart for _, q in o):
            o.append((v[k], X[k]))
            if len(o) == n:
                break
    return [[round(float(a), 1), q.round(1).tolist()] for a, q in o]


def places(X):
    """The bar in regions, without the faces the mount is held by (behind x -228) and split at the knob."""
    x, y, z = X.T
    r = np.hypot(x - S[0], y - S[1])
    far, corner = r > 13.5, (x > -228) & (x < -213.5) & (y > 8) & (y < 24)
    low = z < 18.6
    return {"corner, low": corner & low, "corner, top": corner & ~low & (x > -226), "middle": far & ~corner & (x > -228) & (y < 15),
            "arm, low": far & ~corner & (y >= 15) & (z < 14), "arm, top": far & ~corner & (y >= 15) & (z >= 14), "round the knob": ~far}


# ---- plain: the post and plain forces of simple.py
def plain_geometry(gmsh, shape, sha=""):
    occ = gmsh.model.occ
    w = occ.fuse(half(gmsh, shape), B.keep_knob(occ, 1))[0]
    occ.synchronize()
    P.M.one(w, "bar")


def plain_case(name, pull, up):
    shape, f = split(name)
    c = P.case(f"post_side_{pull}_{up}" + ("_fine" if f else ""))
    c["name"] = f"TTJ_{name}_{pull}_{'m' if up < 0 else ''}{abs(up)}"
    c["geometry"] = {"py": "docs.tens_topo.judge:plain_geometry", "cache_tag": "j1", "args": dict(shape=shape, sha=sha(shape))}
    c["h"], c["refine"] = (1.6 if f else 2.0), [b for b in c["refine"] if b["h"] > 0.45 or f] + spots(shape, f)
    return c


def plain(name):
    from tools import fe
    from tools.fe.case import settings
    row = {}
    for what, pull, up in (("dry fire, level", 5050, 0), ("arm swings up", 5050, 160), ("arm swings down", 5050, -60), ("shot", 1520, 140)):
        c = plain_case(name, pull, up)
        r = fe.solve(c, where="winder", timeout_s=1500, quiet=True)
        f = np.load(settings()["cache"] / r["key"] / "fields.npz")
        X, v = f["nodes"], P.vm(f["stress"])
        knob = (np.hypot(*(X[:, :2] - S).T) < 8.4) & (X[:, 2] > 19.5)
        ok = (X[:, 0] > -228) & ~((abs(X[:, 1] - 10.5) < 0.6) & (X[:, 0] < -224)) & ~((np.hypot(*(X[:, :2] - S).T) < 9.6) & (X[:, 2] > 18.9))
        row[what] = dict(sink_mm=round(float(-f["disp"][knob][:, 2].mean()), 3), move_mm=f["disp"][knob].mean(0).round(3).tolist(), nodes=len(X), key=r["key"], highest=peaks(X, v, ok))
        print(name, what, row[what], flush=True)
    save("plain", name, row)


# ---- contact: knob_b/model.py with this bar
def contact_geometry(gmsh, shape, sha="", **g):
    from docs.dryfire.knob_b import model as K
    old, K.M.bar = K.M.bar, lambda q: half(q, shape)
    try:
        K.knob(gmsh, **g)
    finally:
        K.M.bar = old


def contact(name):
    from docs.dryfire.knob_b import model as K
    from tools import fe
    wall = name.endswith("_wall")                                # fine round the knob as _fine, coarse at the arm's corner and middle: _fine of `bridge` asks for more than the 13.2 GB a solve may take
    spot = name.endswith("_spot")                                # third density: coarse, but 0.4 at the two highest places beside the hole (0.8 coarse, 0.6 fine)
    shape, f = split(name.removesuffix("_wall").removesuffix("_spot"))
    c = K.case("P_fine" if f or wall else "P")
    if wall:
        c["refine"] = [dict(q, h=max(q["h"], 1.1)) if q["h"] > 0.5 else q for q in c["refine"]]
    if spot:
        c["refine"] = c["refine"] + [dict(at=a, r=2.5, h=0.4) for a in ((-185.4, 34.3, 18.0), (-194.4, 43.7, 18.0))]
    a = dict(c["geometry"]["args"], shape=shape, sha=sha(shape))
    c["name"], c["geometry"] = f"TTC_{name}", {"py": "docs.tens_topo.judge:contact_geometry", "cache_tag": "j1", "args": a}
    c["refine"] = c["refine"] + spots(shape, f)
    r = fe.solve(c, where="winder", timeout_s=5400, quiet=True)
    t, q = K.T.sc.increments(r)[-1]
    X, v = q["nodes"], q["vm"]
    on = [np.isin(np.arange(len(X)), np.unique(q["tets"][q["body"] == b])) for b in range(3)]
    ok = on[0] & ~((abs(X[:, 1] - 10.5) < 0.6) & (X[:, 0] < -224)) & (X[:, 0] > -228)
    row = dict(key=r["key"], load_fraction=t, nodes=len(X), equilibrium_error_pct=r["reaction_audit"].get("equilibrium_error_pct"), warnings=r["warnings"],
               knob_moves_mm=q["disp"][on[1]].mean(0).round(3).tolist(), places={k: peaks(X, v, ok & m, 3) for k, m in places(X).items()},
               element_mean_round_the_knob=K.edge(q, 0, 460), knob=peaks(X, v, on[1], 2), screw=peaks(X, v, on[2] & ~on[1], 2))
    save("contact", name, row)
    print(name, json.dumps(row, default=float), flush=True)


# ---- the hole's upper edge, where a whole solve's figure climbs with the mesh: knob_mesh/edge.py's cut-out with this bar
def edge_geometry(gmsh, shape, sha="", **g):
    from docs.dryfire.knob_b import model as K
    from docs.dryfire.knob_mesh import edge as E
    old, K.M.bar = K.M.bar, lambda q: half(q, shape)
    try:
        E.build(gmsh, **g)
    finally:
        K.M.bar = old


def edge(spec):
    from docs.dryfire.knob_mesh import edge as E
    from tools import fe
    name, h, *at = spec.split(":")
    shape = name.removesuffix("_fine").removesuffix("_wall").removesuffix("_spot")
    E.TH.DRIVERS["tt_" + name] = (json.loads(OUT.read_text(encoding="utf-8"))["contact"][name]["key"], {})
    c = E.case("tt_" + name, float(h), float(at[0]) if at else None)
    c["geometry"] = {"py": "docs.tens_topo.judge:edge_geometry", "cache_tag": "e1", "args": dict(c["geometry"]["args"], shape=shape, sha=sha(shape))}
    r = fe.solve(c, where="local", timeout_s=3000, quiet=True)
    row = dict(key=r["key"], driver=E.TH.DRIVERS["tt_" + name][0], nodes=r["n_nodes"], warnings=r["warnings"], **E.read(r["key"]))
    save("edge", spec, row)
    print(spec, json.dumps(row, default=float), flush=True)


# ---- the same edge on the whole tip: one cut through the arm, so that the pull through the hole is the real one whatever the driver's mesh
YC, PADZ = 22.0, 9.03                                         # a filling that starts on the bottom face itself does not join


def tip_geometry(gmsh, shape, sha="", mouth=0.0, flare=0.0, pad=0.0, **g):
    """mouth: radius of a round on the hole's upper edge, instead of the 0.6 bevel, starting `flare` under the top (its own radius if not said; less: a flare); pad: the hollows underneath filled this far from the hole's axis, up to z 16."""
    from docs.dryfire.knob_b import model as K
    occ = gmsh.model.occ

    def bar(q):
        w = occ.intersect(half(q, shape), [(3, occ.addBox(-260, YC, 0, 100, 60, 40))])[0]
        if pad:
            w = occ.fuse(w, [(3, occ.addCylinder(*K.S, PADZ, 0, 0, 16 - PADZ, pad))])[0]
        if mouth:
            r, z = K.PICK["spig"] + K.PICK["gap"] + mouth, K.Z1 - (flare or mouth)
            at = lambda q: r - np.sqrt(max(mouth**2 - min(q - z, mouth) ** 2, 0))  # noqa: E731
            w = occ.cut(w, occ.cut([(3, occ.addCylinder(*K.S, z, 0, 0, K.Z1 - z + 0.2, at(K.Z1 + 0.2)))], [(3, occ.addTorus(*K.S, z, r, mouth))])[0])[0]
        return K.M.one(w, "tip")
    old, K.M.bar = K.M.bar, bar
    try:
        K.knob(gmsh, **g)
    finally:
        K.M.bar = old


def mouth_peak(key):
    """Highest node of the bar in the upper half of the hole's wall and its mouth, wherever it sits: [MPa, x, y, z]."""
    f = np.load(__import__("tools.fe.case", fromlist=["settings"]).settings()["cache"] / key / "fields.npz")
    X, v, on = f["nodes"], P.vm(f["stress"]), np.zeros(len(f["nodes"]), bool)
    on[np.unique(f["tets"][f["body"] == 0])] = True
    on &= (np.hypot(*(X[:, :2] - S).T) < 9) & (X[:, 2] > 14)
    k = np.flatnonzero(on)[v[on].argmax()]
    return [round(float(v[k]), 1), *X[k].round(2).tolist()]


def tip(spec):
    from docs.dryfire.knob_b import model as K
    from docs.dryfire.knob_mesh import edge as E
    from tools import fe
    name, h, *at = spec.split(":")
    shape, _, name = name.rpartition("@")                       # a trial that differs only round the knob may hang on the finished shape's solve
    shape, _, mouth = shape.partition("~r")                     # ~r1.2, ~r6h2.5 or ~p10.9: a trial change drawn here, not in the STEP
    mouth, _, deep = mouth.partition("h")
    shape, _, pad = shape.partition("~p")
    h, shape = float(h), shape or name.removesuffix("_fine").removesuffix("_wall").removesuffix("_spot")
    key = json.loads(K.OUT.read_text(encoding="utf-8"))["P"]["key"] if name == "today" else json.loads(OUT.read_text(encoding="utf-8"))["contact"][name]["key"]
    old, E.ZE = E.ZE, K.Z1 - float(deep or mouth) if mouth else E.ZE     # fine where the hole's wall ends
    try:
        c, e = K.case("P"), E.case("small_dry", h, float(at[0]) if at else None)
    finally:
        E.ZE = old
    c["name"] = f"TTT_{shape}{mouth and '_r' + (mouth + 'h' * bool(deep) + deep).replace('.', 'p')}{pad and '_p' + pad.replace('.', 'p')}_{name}_{int(h * 1000)}" + (f"_a{at[0]}" if at else "")
    c["geometry"] = {"py": "docs.tens_topo.judge:tip_geometry", "cache_tag": "t1", "args": dict(c["geometry"]["args"], shape=shape, sha=sha(shape), **({"mouth": float(mouth)} if mouth else {}), **({"flare": float(deep)} if deep else {}), **({"pad": float(pad)} if pad else {}))}
    c["fix"] = [fe.fix_field(fe.plane("y", YC, body=0), key, body=0)]
    c["fields"], c["refine"] = c["fields"] + e["fields"], e["refine"]
    r = fe.solve(c, where="winder", timeout_s=3000, quiet=True)
    row = dict(key=r["key"], driver=key, nodes=r["n_nodes"], equilibrium_error_pct=r["reaction_audit"].get("equilibrium_error_pct"), warnings=r["warnings"], **({} if mouth else E.read(r["key"])), whole_mouth=mouth_peak(r["key"]))      # E.read samples round the sharp edge: gone with a round
    save("tip", spec, row)
    print(spec, json.dumps(row, default=float), flush=True)


# ---- ringing and shots: knob_b/ring.py with this bar
def ring_module():
    from docs.dryfire.knob_b import ring as R
    return R


def ring(name):
    import gmsh
    K = ring_module()
    R, M = K.R, K.B.M
    shape, f = split(name)
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 4)
    try:
        contact_geometry(gmsh, shape, **K.geo("B"))
        X, T, b = R.Mo.grab(gmsh, 3.2, [(a, 2.0, 1.6) for a, _ in M.SPOTS.values()] + [(p, 1.7, 0.2 if f else 0.35) for p in R.LOWEDGE] + [(R.TOP, 2.0, 0.5), ((-201.1, 12.2, 18.9), 1.5, 0.5), ([*S, 20.0], 10.0, 1.1), ([*S, 12.0], 7.0, 1.0)]
                            + [(q["at"], q["r"], q["h"]) for q in spots(shape, f)])
    finally:
        gmsh.finalize()
    vol = np.abs(np.linalg.det(X[T[:, 1:4]] - X[T[:, :1]])) / 6
    n = "TT_" + name
    np.savez(R.HERE + f"mesh_{n}.npz", nodes=X, tets=T, body=b, hl=0.2 if f else 0.35)
    print(n, "nodes", len(X), "bar, g a side", round(vol[b == 0].sum() * 2.81e-3, 2), flush=True)
    K.deck(n)
    from pathlib import Path
    Path(R.CACHE + n + f"_lip/{n}_lip.frd.npz").unlink(missing_ok=True)      # ring.py's reader keeps the last shape of this name
    R.run(n + "_lip")


def ring_case(name, shift=1.0, make=None):
    c = (make or ring_module().R.Case)(name if name.startswith("Bown") else "TT_" + name, "lip")
    c.w, c.fr, c.G = c.w * shift, c.fr * shift, c.G * shift**2    # the static share of each natural shape, G / w^2, stays
    c.Z = {k: m & c.arm for k, m in places(c.X).items()}
    return c


def ringpost(name):
    R = ring_module().R
    row = {}
    for s in (1.0, 0.97, 1.03):
        c = ring_case(name, s)
        for what, z, d in (("2 %, level", .02, 0), ("2 %, 0.5 deg down", .02, .0087), ("2 %, 0.5 deg up", .02, -.0087), ("5 %, level", .05, 0)):
            if s != 1 and z != .02:
                continue
            row[k := what + (f", frequencies x{s:g}" if s != 1 else "")] = R.ringing(c, z, d)
            print(name, k, {p: (v["u"], v["at"]) for p, v in row[k].items()}, flush=True)
        if s == 1:
            row["Hz"], row["nodes"], row["knob_z_per_kN"] = c.fr[:5].round().tolist(), len(c.X), [round(float(c.Us[k][c.kn, 2].mean() * 1000), 4) for k in (0, 1)]
    row["worst u"] = {t: max((v["u"], k, p) for k, q in row.items() if isinstance(q, dict) and ("x0" in k or "x1" in k) == (t != "as solved") for p, v in q.items() if isinstance(v, dict)) for t in ("as solved", "3 % off")}
    print(name, row["worst u"], flush=True)
    save("ring", name, row)


def shot(name):
    from docs.dryfire.knob_look import shotcount as SC
    row = {}
    part = REPO / f"scratch/tens_topo/shot_{name}.json"
    for where in ("the bar", "round the knob"):
        for s in (1.0, 0.97, 1.03) if where == "the bar" else (1.0,):
            old = SC.R.Case

            def case(_, hold, s=s, where=where, old=old):
                c = ring_case(name, s, old)
                near = c.Z["round the knob"]
                c.Z = {"corner_low": near if where != "the bar" else np.logical_or.reduce(list(c.Z.values())) & ~near}
                return c
            SC.R.Case = case                                     # its count, on these nodes
            SC.OUT = part
            part.unlink(missing_ok=True)
            try:
                SC.main([name])
            finally:
                SC.R.Case = old
            row[where + (f", frequencies x{s:g}" if s != 1 else "")] = json.loads(part.read_text(encoding="utf-8"))[name]
            print(name, where, s, row[where + (f", frequencies x{s:g}" if s != 1 else "")], flush=True)
    save("shot", name, row)


if __name__ == "__main__":
    for q in sys.argv[2:]:
        globals()[sys.argv[1]](q)
