"""TENSIONER-CHAMFER: strength of the Tensioner with Gabriel's edges back (chamfer_geom.py), dry fire 5050 N of cable.

    python -m docs.dryfire.parts.chamfer arm <shape> ...     the arm alone, linear, quick: ranks shapes against `now`
    python -m docs.dryfire.parts.chamfer held <shape> ...    the same, the handle's grip ending 2 mm earlier: the line where the grip begins
    python -m docs.dryfire.parts.chamfer down <shape> ...    the same with the whole solves' own cable, 30 N down
    python -m docs.dryfire.parts.chamfer whole <case> ...    whole joint in contact (takeup.py's hole_small / hole_big, the new part)
    python -m docs.dryfire.parts.chamfer grip <case> ...     beside the handle's grip, by distance from the held face
    python -m docs.dryfire.parts.chamfer sub <case> ...      the governing spots meshed finer, two densities, driven by the whole solve
        cases named cad_*: the part as drawn in SolidWorks (Tensioner_cad.step), same joint and spots
    python -m docs.dryfire.parts.chamfer clear new           room round the filled pocket (slot_nose/clearance.py on the two STEPs)
-> chamfer.json"""
from __future__ import annotations

import contextlib
import hashlib
import json
import sys

import numpy as np
from matplotlib.path import Path as Poly

from docs.dryfire.parts import chamfer_geom as H
from docs.dryfire.parts import drawn as DR
from docs.dryfire.parts import drawn_sub as DS
from docs.dryfire.parts import geom as G
from docs.dryfire.parts import takeup as TU
from docs.dryfire.parts import tens as T

OUT = DR.HERE / "chamfer.json"
S = np.array([57.0 - 247.4868, 38.5])                            # the hole
NOW = dict(chain=0, wide_t=0, wide_b=0)
SHAPES = {"now": NOW, "chain": dict(wide_t=0, wide_b=0), "full": {}, "full_p10": dict(pocket_r=1.0), "full_p15": dict(pocket_r=1.5), "full_nopocket": dict(filled=True), "now_nopocket": dict(NOW, filled=True)}
SPOTS = {"rear": [-219.3, 12.7, 22.7], "pocket": [-202.5, 3.25, 18.9], "front": [-191.1, 21.95, 19.0]}
MESH_SET = "px2_2026-12-27"
WHERE = "local"                                                  # 1.3 GB, 50 000 nodes, linear (measured on takeup.py's places)
MORE = {"rear edge, narrow end": [-214.8, 25.5, 18.6], "front edge, narrow end": [-189.3, 23.6, 18.6], "root, rear": [-216.0, 20.5, 20.3]}


def load():
    return json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}


def save(kind, name, v):
    d = load()
    d.setdefault(kind, {})[name] = v
    OUT.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


def sha(p):
    return hashlib.sha256((json.dumps(p, sort_keys=True) + (DR.HERE / "chamfer_geom.py").read_text(encoding="utf-8")).encode() + H.HOLE.read_bytes() + (_cad(p["step"]).read_bytes() if "step" in p else b"")).hexdigest()[:16]


def _cad(rel):
    return G.REPO / rel


def half(gmsh, shape):
    """The +y half: made by chamfer_geom.py, or (step) read from the part SolidWorks drew."""
    return H.wing(gmsh, **(dict(shape, step=_cad(shape["step"])) if "step" in shape else shape))


def wing_build(gmsh, shape=None, sha=""):
    H.wing(gmsh, **(shape or {}))


def flat(w):
    """The arm's flat face inside a chamfer w wide."""
    seg, _ = H.path(max(w, 1e-6), w0=0.0 if not w else 1.0)
    p = []
    for s in seg:
        if s[0] == "line":
            p += [s[1], s[2]]
        else:
            c, a, b = s[2], s[1] - s[2], s[3] - s[2]
            t0, t1 = np.arctan2(*a[::-1]), np.arctan2(*b[::-1])
            d = (t1 - t0 + np.pi) % (2 * np.pi) - np.pi
            p += [c + np.hypot(*a) * np.array([np.cos(t0 + d * k), np.sin(t0 + d * k)]) for k in np.linspace(0, 1, 30)]
    return Poly(np.array(p))


def held(name):
    """Where the block's side leaves the handle's grip (x -229.58): `arm` holds the face rigidly up to that line, a corner no mesh converges on.
    Held 2 mm short of it (x -231.6), the line itself can be read."""
    arm(name, back=2.0)


def down(name):
    """The whole solves' cable is level, 30 N down at the arm's end; his CAD's climbs, 9 N up (`arm`). The ratio of the two is the real pull's."""
    arm(name, up=-29.9)


def arm(name, up=9.0, Ts=5050.0, h=0.4, back=0.0):
    """drawn_sub.arm_alone's load at the hole: the cable's pull in shear on the two clamped faces, its couple as two opposed pushes."""
    from tools import fe
    shape = SHAPES[name]
    D, rng = np.asarray(T.D, float), np.random.default_rng(0)
    loads, at = [], {}
    for z, r0, r, w in ((19.0, 5.5, 5.0, shape.get("wide_t", 2.0) or shape.get("chain", 1.0)), (9.0, 7.5, 5.5, shape.get("wide_b", 2.0) or 1.0)):
        face = flat(w)
        for s in (1, -1):
            q = S + s * r0 * D
            p = q + rng.uniform(-r, r, (200000, 2))
            p = p[(np.linalg.norm(p - q, axis=1) < r) & (np.linalg.norm(p - S, axis=1) > 5.55) & face.contains_points(p)]
            at[z, s] = (p.mean(0) - S) @ D
            loads.append([z, s, q, r])
    push = (Ts * (21 - 14) + up * 8.5) / sum(at[z, 1] - at[z, -1] for z in (19.0, 9.0))
    ls = [fe.force(fe.plane("z", z, body=0, ball=[float(q[0]), float(q[1]), z, r], centroid=True), [*(Ts / 4 * D), -s * push + up / 4]) for z, s, q, r in loads]
    c = T.case("x", **DR.CASES["drawn"])
    line = [-229.58, 10.5, 23.0 if shape is NOW else 22.0]
    if back:
        c["fix"][1] = fe.fix({"plane": ["y", 10.5], "box": [[-251, 10.4, 13.0], [line[0] - back, 10.6, 23.5]], "body": 0}, label="handle clamp")
    r = fe.solve(dict(name=f"TCH_{'held' if back else 'arm' if up > 0 else 'down'}_{name}", material=c["material"][0], fix=c["fix"], loads=ls, h=2.0,
                      refine=[dict(at=a, r=2.5, h=h) for a in SPOTS.values()] + [dict(at=a, r=2.0, h=0.6) for a in MORE.values()] + [dict(at=[*map(float, S), 14.0], r=13.0, h=1.4)] + ([dict(at=line, r=1.2, h=0.3)] if back else []),
                      curvature=0, converge=False, second_order_linear=1, high_order_optimize=0, peak_in={"box": [[-230, 0, 9], [-185, 25, 24]]},
                      geometry={"py": "docs.dryfire.parts.chamfer:wing_build", "cache_tag": "c1", "args": {"shape": shape, "sha": sha(shape)}}), where=WHERE, timeout_s=1800, quiet=True)
    f = np.load(DS.CACHE / r["key"] / "fields.npz")
    X, vm = f["nodes"], f["vm"]
    row = {"shape": shape, "key": r["key"], "n_nodes": r["n_nodes"], "label": "simulated, arm alone, one density",
           **{s: T.top(X, vm, np.linalg.norm(X - a, axis=1) < 2.5, 1)[0] for s, a in SPOTS.items()},
           "all": T.top(X, vm, (np.linalg.norm(X[:, :2] - S, axis=1) > 12.5) & ~((abs(X[:, 1] - 10.5) < 0.6) & (X[:, 0] < -224)), 10, 2.0)}
    if back:
        row["line"] = T.top(X, vm, np.linalg.norm(X - line, axis=1) < 1.2, 1)[0]
    save("held" if back else "arm" if up > 0 else "down", name, row)
    print(name, json.dumps(row, default=float), flush=True)


FINAL = SHAPES["full_nopocket"]                                  # his edges, 2.0 out wide on both faces, no pocket under the middle
WHOLE = {"new_5050": dict(TU.HOLES["hole_small"]), "new_5350": dict(TU.HOLES["hole_small"], Ts=5350.0)}
LIGHT = dict(TU.HOLES["hole_small"], h=1.25, hk=2.0, hr=1.2, hm=0.0, hc=1.5)      # coarser at the knob, for this PC: it only has to carry the load to the submodels
CAD = dict(NOW, step="docs/cad/TENSIONER-CHAMFER/Tensioner_cad.step")      # as SolidWorks draws it (TENSIONER-CHAMFER-CAD): the root's four climbs wider than in FINAL
WHOLE |= {"cad_light": LIGHT, "cad_light_5350": dict(LIGHT, Ts=5350.0)}
WHOLE |= {"now_light": LIGHT, "new_light": LIGHT, "new_light_5350": dict(LIGHT, Ts=5350.0)}
SUB = {"rear": ([-219.2, 12.86, 22.0], [-224.3, 6.0, -213.0, 19.0]), "root_rear": ([-215.2, 21.16, 19.36], [-221.5, 15.5, -208.0, 27.0]),
       "front": ([-192.9, 21.49, 19.2], [-198.5, 15.5, -185.9, 25.5]), "old_pocket": ([-202.4, 4.5, 17.9], [-208.5, G.Y_SYM, -196.5, 9.0])}

SUB_NOW = {"rear": DS.SPOTS["rear"], "pocket": DS.SPOTS["pocket"]}      # takeup.py's own two, to compare the light solve with its fine one


@contextlib.contextmanager
def new_wing(shape):
    old = DR.wing
    DR.wing = lambda gmsh, **_: half(gmsh, shape)
    try:
        yield
    finally:
        DR.wing = old


def whole_build(gmsh, shape=None, sha_new="", **p):
    with new_wing(shape or {}):
        TU.hole_build(gmsh, **p)


def shape_of(name):
    return NOW if name.startswith("now") else CAD if name.startswith("cad") else FINAL


def whole_case(name):
    """takeup.py's hole_small, the same joint, cable and clamp, with the new arm (now_: today's)."""
    kw, FINAL = WHOLE[name], shape_of(name)  # noqa: N806
    with TU.part(TU.HOLE):
        c = DR.case("TCH_" + name, **kw)
    a = dict(c["geometry"]["args"], shape=FINAL, sha_new=sha(FINAL))
    c["geometry"] = {"py": "docs.dryfire.parts.chamfer:whole_build", "cache_tag": "c1", "args": a}
    c["refine"] += [dict(at=at, r=2.0, h=0.4) for at, _ in SUB.values()] + [dict(at=at, r=2.0, h=0.6) for k, at in MORE.items() if "end" in k]
    if "light" in name:
        c["refine"] = [dict(b, h=max(b["h"], 1.1)) for b in c["refine"]]
        c["h"] = 3.0
    return c


def whole(name):
    from tools import fe
    kw = WHOLE[name]
    r = fe.solve(whole_case(name), where="local" if "light" in name else "winder", timeout_s=7200, quiet=True)
    t, g = T.sc.increments(r)[-1]
    X, vm = g["nodes"], g["vm"]
    nb = np.isin(np.arange(len(X)), np.unique(g["tets"][g["body"] == 0]))
    row = dict(Ts_N=kw.get("Ts", 5050.0), key=r["key"], label="simulated", load_fraction=t, equilibrium_error_pct=r["reaction_audit"].get("equilibrium_error_pct"), n_nodes=r["n_nodes"], solve_s=r["solve_s"], warnings=r["warnings"],
               spots={k: T.top(X, vm, nb & (np.linalg.norm(X - at, axis=1) < 2.5), 1)[0] for k, (at, _) in SUB.items()},
               ends={k: T.top(X, vm, nb & (np.linalg.norm(X - at, axis=1) < 2.5), 1)[0] for k, at in MORE.items()},
               away_from_joint=T.top(X, vm, nb & (np.linalg.norm(X[:, :2] - S, axis=1) > 13), 10, 2.0), joint=T.top(X, vm, nb & (np.linalg.norm(X[:, :2] - S, axis=1) <= 13), 4, 2.0))
    save("whole", name, row)
    print(name, json.dumps(row, default=float), flush=True)


def grip(name):
    """The block's side beside the handle, read at growing distance from the rigidly held face y 10.5: a held edge has no finite stress."""
    f = np.load(DS.CACHE / load()["whole"][name]["key"] / "fields.npz")
    X, vm = f["nodes"], f["vm"]
    m = np.isin(np.arange(len(X)), np.unique(f["tets"][f["body"] == 0])) & (X[:, 0] < -224) & (X[:, 2] > 18)
    row = {f"{r} mm in": T.top(X, vm, m & (10.5 - X[:, 1] >= r - 1e-6), 1)[0] for r in (0, 0.3, 0.6, 1.0, 1.5)}
    save("grip", name, row)
    print(name, row, flush=True)


def sub_build(gmsh, box, shape=None, sha=""):
    with new_wing(shape or {}):
        DS.build(gmsh, box)


def sub(name):
    from tools import fe
    key, shape = load()["whole"][name]["key"], shape_of(name)
    for s, (at, box) in (SUB_NOW if shape is NOW else SUB).items():
        with new_wing(shape):
            planes = DS.cuts(box)
        fix = [fe.fix(fe.plane(a, v), "y") if abs(v - G.Y_SYM) < 1e-9 else fe.fix_field(fe.plane(a, v), key) for a, v in planes]
        row = {}
        for h in (0.25, 0.12):
            r = fe.solve(dict(name=f"TCH_sub_{name}_{s}_{int(h * 100)}", material=T.case("x", **DR.BASE)["material"][0], fix=fix, loads=[], h=1.2, refine=[dict(at=at, r=1.5, h=h)], curvature=0,
                              peak_in={"ball": [*at, 2.5]}, converge=False, second_order_linear=1, high_order_optimize=0,
                              geometry={"py": "docs.dryfire.parts.chamfer:sub_build", "cache_tag": "c1", "args": {"box": box, "shape": shape, "sha": sha(shape)}}), where=WHERE, timeout_s=1800, quiet=True)
            f = np.load(DS.CACHE / r["key"] / "fields.npz")
            row[f"h {h}"] = [*T.top(f["nodes"], f["vm"], np.linalg.norm(f["nodes"] - at, axis=1) < 2.5, 1)[0], r["key"], r["n_nodes"]]
        d = load().get("sub", {}).get(name, {})
        save("sub", name, dict(d, **{s: row}))
        print(name, s, row, flush=True)


def clear(name):
    """Room round the metal the new part adds, at two point spacings; `today`: today's own surface within 3 mm of it, same parts and cycle."""
    from docs.tens_resolve.slot_nose import clearance as C
    old, new = H.HOLE, G.REPO / "docs/cad/TENSIONER-CHAMFER/Tensioner_chamfer.step"
    row = {"steps": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (old, new)}, "mesh_set": MESH_SET}
    for t, h in ((1.0, 0.6), (0.5, 0.3)):
        row[f"added, {t} mm"] = C.main(old, new, MESH_SET, t, h, out={})
        save("clear", name, row)
    lo, hi = np.array(row["added, 0.5 mm"]["added_metal"]["box_B"])
    row["today, 0.5 mm"] = C.main(old, new, MESH_SET, 0.5, near=(lo - 3, hi + 3), out={})
    save("clear", name, row)


if __name__ == "__main__":
    for a in sys.argv[2:]:
        globals()[sys.argv[1]](a)
