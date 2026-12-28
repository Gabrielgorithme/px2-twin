"""The hole's wall under the loaded pin's rounded end, on a block cut out of a finished solve of post.py and meshed far finer (submodel).
The cut faces move as in the global solve, each body from its own side of the contact; everything else is the same shape and load.
python -m docs.retainer_flat.edge solve H K [pround] [plastic]   one load, elastic unless plastic; H: element size at the edge, K: contact stiffness N/mm3
python -m docs.retainer_flat.edge steps H K SHIFT PUSH,PUSH,...  a row of pushes (N; 0: unloaded), yielding, the block's push matched to the global's by SHIFT (um, see steps)
python -m docs.retainer_flat.edge hole=5.05:KEY solve ...   another hole size, cut out of its own global solve KEY (POST-ONE-KIND)
Labels: simulated; the yield curve is assumed (276 MPa, 310 at 8 %)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from docs.retainer_flat import post, run_post  # noqa: F401  (run_post declares each solve's measured time to the queue)
from docs.retainer_flat.cycle import blocks, nodes_tets
from tools import fe
from tools.fe import ccx
from tools.fe.mesh import finish

GLOBAL = "310b142c2d356bcd"                     # the final shape, worst pin, 1540 N
GEO = dict(kind="new", db=3.0, px=7.5, py=2.0, pr=2.5, cham=0.3, dep=4.6, fr=0.5, slack=0.0135, pround=0.3, pe=6.6)
LO, HI = (5.4, 3.0, 4.9), (9.2, 6.4, 7.8)       # the block
GRIP, ARC = 6.3, (80, 118)                      # where the pin's straight side ends; the fine band along it, degrees round the hole
OUT = Path(__file__).with_name("edge_results.json")
NAME = ""


def use(hole):
    """hole: SIZE:KEY, the hole's size in mm on the smallest pin (5.004) and its global solve."""
    global GLOBAL, NAME
    size, GLOBAL = hole.split(":")
    GEO["slack"] = round((float(size) - 5.004) / 2 + 0.0005, 4)
    NAME = f"hole {size}, "


def build(gmsh, **geo):
    occ = gmsh.model.occ
    post.build(gmsh, **geo)
    keep, drop = {}, []
    for v in gmsh.model.getEntities(3):
        b = gmsh.model.getBoundingBox(*v)
        k = "post" if b[5] > 20 else "pin" if b[0] > 3 and b[5] < 10 else None
        if k:
            keep[k] = v
        else:
            drop.append(v)
    occ.remove(drop, recursive=True)
    for k in ("post", "pin"):                   # in this order: body 0 the post, body 1 the pin
        box = occ.addBox(*LO, *(h - l for h, l in zip(HI, LO)))
        keep[k], _ = occ.intersect([keep[k]], [(3, box)])
    occ.synchronize()


def case(h, K, plastic=False, h_far=0.45):
    x, y, r, e = GEO["px"], GEO["py"], GEO["pr"], 0.03
    cut = [{"plane": [a, v], "tol": 1e-4} for i, a in enumerate("xyz") for v in (LO[i], HI[i])]
    mid, half = np.radians((ARC[0] + ARC[1]) / 2), np.radians((ARC[1] - ARC[0]) / 2)
    tube = f"Sqrt((Sqrt((x-{x})^2+(y-{y})^2)-{r})^2+(z-{GRIP - e})^2)"
    past = f"{r}*Max(0,Acos(Min(1,((x-{x})*({np.cos(mid):.6f})+(y-{y})*({np.sin(mid):.6f}))/Sqrt((x-{x})^2+(y-{y})^2+0.000001)))-{half:.4f})"
    al = {**post.AL6061, "name": "6061-T6 ep", "plastic": [[276.0, 0.0], [310.0, 0.08]]} if plastic else post.AL6061
    b = [[x - 3, y, 0], [x + 3, y + 3, GEO["pe"] - 0.01]]
    return dict(name="retflat_edge", geometry={"py": "docs.retainer_flat.edge:build", "args": GEO, "cache_tag": "e1"}, material=[al, post.STEEL],
                h=h_far, curvature=8, high_order_optimize=0, straighten_bad=True, first_inc=0.5, converge=False,
                fields=[f"{h}+0.35*Max(0,{tube}-0.09)+0.5*{past}"], refine=[{"at": [x, y + r, GRIP], "r": 0.02, "h": h}],
                fix=[fe.fix_field([{**c, "body": i} for c in cut if not (i == 1 and c["plane"] in (["y", HI[1]], ["z", HI[2]]))], GLOBAL, body=g) for i, g in ((0, 0), (1, 2))],
                contacts=[fe.contact({"cyl": [[x, y - GEO["slack"], 0], [0, 0, 1], r - post.TIGHT + GEO["slack"]], "tol": 0.003, "body": 0, "box": [b[0], [*b[1][:2], 6.61]]},
                                     {"body": 1, "box": b, "normal": [0, 1, 0]}, 0.0, K)],
                peak_in={"box": [[5.9, 3.5, 5.4], [8.7, 5.5, 6.62]]})


def places(X, r=None):
    """Distance under the wall (mm) and the angle round the hole."""
    c = np.array([GEO["px"], GEO["py"] - GEO["slack"]])
    d = X[:, :2] - c
    return np.hypot(*d.T) - (GEO["pr"] - post.TIGHT + GEO["slack"]), np.degrees(np.arctan2(d[:, 1], d[:, 0]))


def summary(X, T, B, S, cp=None):
    p = np.unique(T[B == 0])
    depth, ang = places(X)
    p = p[(X[p, 2] > 5.4) & (X[p, 2] < 6.65) & (ang[p] > 82) & (ang[p] < 116)]      # inside the fine band, away from the cuts
    vm = ccx.von_mises(S)
    edge = np.hypot(depth[p], X[p, 2] - GRIP)
    i = p[vm[p].argmax()]
    n = T[B == 0][(T[B == 0] == i).any(1)][:, :4]
    out = dict(peak=round(float(vm[i]), 1), at=X[i].round(3).tolist(), under_wall_mm=round(float(depth[i]), 3),
               element_mm=round(float(np.linalg.norm(X[n[:, 0]] - X[n[:, 1]], axis=1).mean()), 3))
    for d in (0.05, 0.1, 0.2, 0.4):
        out[f"over {d} mm away"] = round(float(vm[p[edge > d]].max()), 1)
    if cp is not None:
        out["pressure"] = round(float(np.nanmax(cp[p])), 0)
    return out


def record(name, row):
    D = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    name = NAME + name
    D[name] = row
    OUT.write_text(json.dumps(D, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(name, json.dumps(row), flush=True)


def solve(h, K, plastic=False):
    r = fe.solve(case(h, K, plastic), quiet=True, timeout_s=2400)
    f = r.fields()
    row = dict(key=r.key, nodes=len(f["nodes"]), **summary(f["nodes"], f["tets"], f["body"], f["stress"], f.get("cpress")),
               cut_faces_N=[x.get("reaction_N", x.get("R")) for x in r.reaction_audit.get("fixes", [])], warnings=r.warnings[:3])
    if "peeq" in f:
        row["strain"] = strip(f["nodes"], f["tets"], f["body"], np.nan_to_num(f["peeq"]).ravel())
    record(f"h {h:g}, K {K:g}{', yielding' if plastic else ''}", row)
    return r.key


def strip(X, T, B, pe):
    p = np.unique(T[B == 0])
    depth, ang = places(X)
    p = p[(X[p, 2] > 5.4) & (X[p, 2] < 6.65) & (ang[p] > 82) & (ang[p] < 116)]
    out = dict(largest=float(f"{pe[p].max():.2e}"))
    for lim in (1e-5, 1e-3):
        k = p[pe[p] > lim]
        if len(k):
            out[f"over {lim:g}"] = dict(deep_mm=round(float(depth[k].max()), 3), z=[round(float(v), 2) for v in (X[k, 2].min(), X[k, 2].max())], deg=[round(float(v)) for v in (ang[k].min(), ang[k].max())])
    return out


def wall_push(X, T, B, cp):
    """Contact force on the block's wall (N, against the limb's push): all of it, and the last 0.4 mm at the pin's end."""
    m = finish(X, T, B)
    sel = m.body[m.bf_elem] == 0
    F, A, n = m.bfaces[sel], m.bf_area[sel], m.bf_normal[sel]
    c = X[F[:, :3]].mean(1)
    depth, _ = places(c)
    ok = (np.abs(depth) < 0.03) & (c[:, 0] > LO[0]) & (c[:, 0] < HI[0]) & (c[:, 1] > LO[1]) & (c[:, 2] > LO[2]) & (c[:, 2] < 6.55)
    f = np.nan_to_num(cp)[F].mean(1) * A * -n[:, 1]
    return [round(float(f[ok].sum()), 1), round(float(f[ok & (c[:, 2] > 6.1)].sum()), 1)]


def steps(h, K, pushes, shift, plastic=True, lane=None):
    """The block under a row of pushes (N): the cut faces' movement in proportion to 1540 N (assumed linear), the pin's own cut faces drawn back
    by `shift` um x push / 1540. The global solve's contact is softer (3e5) and its two sides overlap by push / stiffness; without the
    shift the stiffer block turns that overlap into 40 % too much push. shift is chosen so that the block carries the global's push."""
    c = case(h, K, plastic)
    key = fe.case_key(c)
    src = Path(ccx.settings()["cache"]) / key
    if not any(src.glob("*.inp")):
        raise SystemExit(f"run `solve {h} {K:g}{' plastic' if plastic else ''}` first ({key})")
    inp0 = next(src.glob("*.inp"))
    L = inp0.read_text(encoding="ascii").split("\n")
    a = next(i for i, l in enumerate(L) if l.startswith("*STEP"))
    b = next(i for i, l in enumerate(L) if i > a and l.startswith("*BOUNDARY"))
    e = next(i for i, l in enumerate(L) if i > b and l.startswith("*"))
    z = next(i for i, l in enumerate(L) if i > e and l.startswith("*END STEP"))
    X, T, B = nodes_tets(inp0)
    pin = set((np.unique(T[B == 1]) + 1).tolist())
    mid = np.radians((ARC[0] + ARC[1]) / 2)
    back = {1: -np.cos(mid) * shift / 1000, 2: -np.sin(mid) * shift / 1000, 3: 0.0}
    held = [(int(w[0]), int(w[1]), float(w[3])) for w in (l.split(",") for l in L[b + 1:e])]
    out = L[:a]
    for q in pushes:
        out += [*L[a:b + 1], *(f"{n},{d},{d},{q / 1540 * (v + (back[d] if n in pin else 0.0)):.9g}" for n, d, v in held), *L[e:z + 1]]
    name = "_".join([key, *(f"{q:g}" for q in pushes), f"s{shift:g}"]).replace(".", "p")
    d = src.with_name(name)
    d.mkdir(exist_ok=True)
    inp = d / "retflat_edge.inp"
    inp.write_text("\n".join([*out, ""]), encoding="ascii", newline="\n")
    if not inp.with_suffix(".frd").exists():      # run_post's own hint is for one step of the whole joint: declare this one's (measured 62 s a step at 11 000 nodes, 2 threads)
        print(run_post._run(inp, "winder", 7200.0, {"n_nodes": len(X), "nonlinear": True, "expect_s": len(pushes) * 62.0 * (len(X) / 1.1e4) ** 1.5, "peak_gb": len(X) / 1.1e4}), flush=True)
    last = ccx.read_frd(inp.with_suffix(".frd"), len(X))
    row = dict(key=name, nodes=len(X), last_push_N=pushes[-1], **summary(X, T, B, last["STRESS"], last["CONTACT"][:, 3]), wall_push_N=wall_push(X, T, B, last["CONTACT"][:, 3]))
    if plastic:
        R = blocks(inp.with_suffix(".frd"), len(X))
        row["steps"] = [dict(push_N=q, **strip(X, T, B, R[i + 1]["PEEQ"][:, 0])) for i, q in enumerate(pushes)]
    record(f"h {h:g}, K {K:g}{', yielding' if plastic else ''}, pin back {shift:g} um, pushes {' '.join(f'{q:g}' for q in pushes)}", row)


if __name__ == "__main__":
    if sys.argv[1].startswith("hole="):
        use(sys.argv.pop(1)[5:])
    cmd, h, K = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    if cmd == "mesh":
        from tools.fe import mesh
        from tools.fe.case import normalise
        c = normalise(case(h, K))
        m, _ = mesh.build_mesh(c, c["h"], c["refine"])
        ct = c["contacts"][0]
        print(len(m.nodes), [int((m.body == b).sum()) for b in range(m.n_bodies)], len(mesh.faces_or_fail(m, ct["slave"], "s")), len(mesh.faces_or_fail(m, ct["master"], "m")))
        for b in range(m.n_bodies):
            q = m.nodes[np.unique(m.tets[m.body == b])]
            print(b, q.min(0).round(3), q.max(0).round(3))
        n = m.nodes[m.tets[m.body == 0][:, 0]]
        ed, an = places(n)
        near = np.nonzero((np.hypot(ed, n[:, 2] - GRIP) < 0.08) & (an > 85) & (an < 112))[0]
        t = m.tets[m.body == 0][near]
        print("elements in the band", len(near), "mean edge", np.linalg.norm(m.nodes[t[:, 0]] - m.nodes[t[:, 1]], axis=1).mean())
    elif cmd == "push":                                             # push 0 0: what the global solve puts on the block's part of the wall
        f = run_post.fields(GLOBAL)
        X, T, B = f["nodes"], f["tets"], f["body"]
        print(wall_push(X, T, B, f["cpress"]))
    elif cmd == "steps":                                            # steps H K SHIFT PUSH,PUSH,... [elastic]
        steps(h, K, [float(v) for v in sys.argv[5].split(",")], float(sys.argv[4]), "elastic" not in sys.argv)
    else:
        solve(h, K, "plastic" in sys.argv)
