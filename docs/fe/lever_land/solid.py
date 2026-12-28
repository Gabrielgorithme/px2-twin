"""LEVER-LAND: the same body in 3D (CalculiX through tools/fe), to check the flat model: 60 N up on the mid plate and 40 N on the outer one at the touch,
rear holes held, both plates and the spacer joined to the front block at the two screws. python docs/fe/lever_land/solid.py [shape] [mesh scale ...]  -> solid.json"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE), str(HERE.parents[2] / "docs/cad/LEVER-MAGNET")]
import layers as L  # noqa: E402

REAR = ((-229.9, 6.0), (-215.9, 6.0), (-195.4, 9.6), (-186.0, 16.0))


def geo(gmsh, block, spacer, edit=None, pocket=True):
    """bodies: 0 mid plate, 1 outer plate, 2 half the front block, 3 front spacer"""
    import shape as S
    occ = gmsh.model.occ
    gmsh.option.setNumber("Geometry.ToleranceBoolean", 1e-4)
    vols = []
    for path, y in ((L.MID, (4.5, 7.5)), (L.OUT, (10.5, 12.5))):
        v = [q for q in occ.importShapes(str(path)) if q[0] == 3]
        occ.synchronize()
        if y[0] < 5 and pocket:
            v, _ = occ.cut(v, [S.pocket(gmsh, 0.1)])
        if edit:
            import edits
            v = getattr(edits, edit)(gmsh, v)
        z = 0.0 if y[0] < 5 else -0.0012
        occ.fragment(v, [(2, occ.addRectangle(-7.7, y[0], z, 1.4, y[1] - y[0]))])
        occ.synchronize()
    for loops, y0, t in ((block, 0.0, 3.5), (spacer, 7.5, 3.0)):
        w = []
        for q in loops:
            p = [occ.addPoint(a, y0, b) for a, b in q]
            w.append(occ.addCurveLoop([occ.addLine(p[i], p[(i + 1) % len(p)]) for i in range(len(p))]))
        occ.extrude([(2, occ.addPlaneSurface(w))], 0, t, 0)
        occ.synchronize()
    occ.remove([q for q in gmsh.model.getEntities(2) if not gmsh.model.getAdjacencies(*q)[0].size], recursive=True)
    occ.synchronize()
    vols = gmsh.model.getEntities(3)
    assert len(vols) == 4, vols
    print([[round(c, 1) for c in gmsh.model.getBoundingBox(*q)] for q in vols], flush=True)


SPOTS = ((-15.3, 8.8, .3, 1.0), (-15.5, 3.1, .3, 1.0), (2.4, -7.0, .3, 1.0), (-3.4, -1.2, .35, 1.0), (-6.5, 4.6, .3, 1.0), (-180.4, 15.04, .3, 1.0), (-165.8, 15.06, .3, 1.0), (-184.5, 3.0, .35, 1.0), (-184.1, 9.0, .35, 1.0))


def case(k=1.0, edit=None, pocket=True, spots=SPOTS):
    from tools import fe
    loops = [[np.round(q, 4).tolist() for q in L.loops(*a)] for a in (("FrontLock#1", 1.0), ("FrontSpacer#1", 9.0))]
    f = [f"{1.9 * k}"]
    f += [f"{h * k}+0.4*Max(0,Sqrt((x-({x}))^2+(z-({z}))^2)-{r})" for x, z, h, r in spots]
    hole = lambda c, r, b: {"cyl": [[c[0], 0.0, c[1]], [0.0, 1.0, 0.0], r], "tol": 0.12, "centroid": True, "body": b}  # noqa: E731
    touch = lambda b, y0, y1: {"box": [[-7.72, y0 - .01, -.02], [-6.28, y1 + .01, .02]], "normal": [0, 0, -1.0], "tol": 0.02, "centroid": True, "body": b}  # noqa: E731
    return dict(name=f"lland_{edit or 'today'}_{k:g}".replace(".", "p"), material="7075-T6", h=3.0, curvature=8, fields=f, converge=False, mesh_threads=2, second_order_linear=1, high_order_optimize=0,
                geometry={"py": "solid:geo", "args": dict(block=loops[0], spacer=loops[1], edit=edit, pocket=pocket), "cache_tag": f"ll1_{edit}"},
                fix=[fe.fix([hole(c, 1.513, b) for c in REAR for b in (0, 1)]), fe.fix({**fe.plane("y", 0), "body": 2}, "y")],
                loads=[fe.force(touch(0, 4.5, 7.5), [0, 0, 60.0]), fe.force(touch(1, 10.5, 12.5), [0, 0, 40.0])],
                ties=[fe.tie(hole(c, 1.58, b), hole(c, 1.58, 2), by_area=True) for c in L.PINS for b in (0, 1, 3)],
                peak_in={"box": [[-16.5, 3, 7], [-14, 8, 9.5]]})


def zones(r):
    import land
    f = r.fields()
    X, v, b = (np.asarray(f[k]) for k in ("nodes", "vm", "body"))
    T = np.asarray(f["tets"])
    out = {}
    for k, name in enumerate(("mid", "out")):
        n = np.unique(T[b == k])
        P = X[n][:, [0, 2]]
        for z, g in land.ZONES.items():
            i = n[g(P)]
            j = i[v[i].argmax()]
            out[f"{name}: {z}"] = [round(float(v[j]), 1), X[j].round(2).tolist()]
        i = n[(np.abs(P[:, 1]) < .02) & (np.abs(P[:, 0] + 7) < .8)]
        out[f"{name}: rise at the touch, mm"] = round(float(np.asarray(f["disp"])[i, 2].mean()), 3)
    return out


if __name__ == "__main__":
    from tools import fe
    edit = None if sys.argv[1] == "today" else sys.argv[1]
    for k in map(float, sys.argv[2:]):
        r = fe.solve(case(k, edit), quiet=True, timeout_s=5400)
        p = HERE / "solid.json"
        d = json.loads(p.read_text()) if p.is_file() else {"label": "simulated, MPa per 100 N on one side"}
        d[f"{sys.argv[1]}, mesh {k:g}"] = dict(key=r["key"], nodes=r["n_nodes"], balance=r["reaction_audit"].get("equilibrium_error_pct"), warnings=[w[:200] for w in r.get("warnings") or []], zones=zones(r))
        p.write_text(json.dumps(d, indent=1) + "\n", newline="\n")
        print(json.dumps(d[f"{sys.argv[1]}, mesh {k:g}"], indent=1), flush=True)
