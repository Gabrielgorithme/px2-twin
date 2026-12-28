"""Metal left round the pin holes, mm, measured on the solved shape (drawn sizes). python -m docs.retainer_flat.walls [px py depth]"""
import sys

import gmsh

from docs.retainer_flat import post

px, py, dep = map(float, sys.argv[1:4]) if len(sys.argv) > 3 else (7.5, 2.0, 4.6)      # px 7.0: the moved hole, read on the +s side (the post is symmetric)
gmsh.initialize(interruptible=False)
gmsh.option.setNumber("General.Terminal", 0)
try:
    post.build(gmsh, db=3.0, px=px, py=py, pr=2.5, dep=dep, cham=0.3, pe=post.WEB + dep - 0.3, fr=0.5, pround=0.3)
    occ = gmsh.model.occ
    vols = [v[1] for v in gmsh.model.getEntities(3)]
    body = max(vols, key=lambda v: gmsh.model.getBoundingBox(3, v)[5])
    out = {}
    hole, rest = [], []
    for _, f in gmsh.model.getBoundary([(3, body)], oriented=False):
        b = gmsh.model.getBoundingBox(2, f)
        inside = b[0] > px - 2.85 and b[3] < px + 2.85 and b[1] > py - 2.85 and b[4] < py + 2.85 and b[5] < post.WEB + dep + 0.01
        (hole if inside else rest).append((f, b))
    for f, b in rest:
        if b[5] - b[2] < 1e-3 and abs(b[2] - post.WEB) < 0.01:
            continue                                    # the underside, where the hole opens
        c = [round((b[k] + b[k + 3]) / 2, 1) for k in range(3)]
        d = min(occ.getDistance(2, h, 2, f) for h, hb in hole if hb[5] > post.WEB + 0.35)
        out[f"{gmsh.model.getType(2, f)} centre {c} z {b[2]:.1f} to {b[5]:.1f}"] = (round(d[0], 2), [round(v, 1) for v in d[4:7]])
    for k, v in sorted(out.items(), key=lambda kv: kv[1][0])[:9]:
        print(v[0], "mm to", k, "nearest at", v[1])
finally:
    gmsh.finalize()
