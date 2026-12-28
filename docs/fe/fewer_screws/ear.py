"""EAR-AND-NECK: the bolt hold bracket with its ear bent up from a wider strip and two screws. x -5: bent along the whole side, no slot (chosen);
any other x: a 3 mm milled slot (R1.5 end) beside the bend.

    python -m docs.fe.fewer_screws.ear <x of the ear's rear edge>:<y of the front screw>:<mid|arm>[-free]:<h>[:<low>:<tall>] ...     -> ear_results.json
Drawn from numbers (part frame, mm). Sheet 2.5, bend inside radius 2.5 as today (the true bend radius).
mid: 280 N straight up in the middle of the ear, as FEWER-SCREWS. arm: the same 280 N where the arm really sits, 6.25 beside the ear's middle: the hinge
screw then also twists the ear (a stub in the hinge hole stands for the screw). -head: the front screw is a steel body whose cone only pushes on
the countersink (friction 0.1), in place of a rigid hold on it: what the metal beside the head really sees. -free: no block under the plate, a linear solve in seconds to compare shapes. Same block, contact and screw holds as bracket.py. Elastic, simulated; load simulated on assumed inputs.
"""
import json
import sys
from pathlib import Path

import numpy as np

from tools import fe

HERE = Path(__file__).resolve().parent
OUT = HERE / "ear_results.json"
SY, HINGE, SPRING, FRONT, TOP, X2, TALL, LOW = 193.0, (15.147, 12.5), (15.147, 8.5), 18.15, 17.5, 8.66, 10.25, 9.0


def shape(gmsh, x0, y2, slot=3.0, low=LOW, tall=TALL):
    """The bracket: ear and bend from x0 to the front edge, front screw at (8.66, y2). low: top of the ear's low part; tall: rear edge of its tall part."""
    o = gmsh.model.occ
    box = lambda a, b: (3, o.addBox(*a, *(q - p for p, q in zip(a, b))))  # noqa: E731
    corner = lambda x, y, sx, sy, r: o.cut([box((min(x, x + sx * r), min(y, y + sy * r), 0), (max(x, x + sx * r), max(y, y + sy * r), 2.5))],  # noqa: E731
                                           [(3, o.addCylinder(x + sx * r, y + sy * r, -1, 0, 0, 5, r))])[0]
    base = box((-5, -10, 0), (FRONT, 10, 2.5))
    tongue = [box((18.0, -2, 0), (24.15, 4, 2.5))]
    tongue, _ = o.cut(tongue, corner(24.15, -2, -1, 1, 1.0) + corner(24.15, 4, -1, -1, 1.0))
    b, _ = o.cut([base], corner(-5, -10, 1, 1, 2.5) + corner(-5, 10, 1, -1, 2.5) + [box((x0 - slot, -11, -1), (FRONT + 1, -2.5, 4))])
    b, _ = o.fuse(b, tongue)
    # the slot ends in a half round whose tip stands on the bend line
    if x0 > -5:                                                      # -5: bent over the whole length, no slot at all
        b, _ = o.fuse(b, [box((x0 - slot, -2.5 - slot / 2, 0), (x0, -2.5, 2.5))])
        b, _ = o.cut(b, [(3, o.addCylinder(x0 - slot / 2, -2.5 - slot / 2, -1, 0, 0, 5, slot / 2))])
    ring = o.cut([(3, o.addCylinder(x0, -2.5, 5, FRONT - x0, 0, 0, 5.0))], [(3, o.addCylinder(x0 - 1, -2.5, 5, FRONT - x0 + 2, 0, 0, 2.5))])[0]
    ring, _ = o.intersect(ring, [box((x0 - 1, -8, -1), (FRONT + 1, -2.5, 5))])
    b, _ = o.fuse(b, ring + [box((x0, -7.5, 5), (FRONT, -5, low)), box((max(x0, tall), -7.5, low), (FRONT, -5, TOP))])
    if x0 < tall:                                                   # the low part's step up to the tall part, R3 (a 6 mm cutter)
        b, _ = o.fuse(b, o.cut([box((tall - 3, -7.5, low), (tall, -5, low + 3))], [(3, o.addCylinder(tall - 3, -8, low + 3, 0, 4, 0, 3.0))])[0])
    cut = [(3, o.addCylinder(HINGE[0], -9, HINGE[1], 0, 5, 0, 0.8)), (3, o.addCylinder(SPRING[0], -9, SPRING[1], 0, 5, 0, 0.6)), (3, o.addCylinder(21.65, 1.0, -1, 0, 0, 5, 1.25))]
    for x, y in ((0.0, 0.0), (X2, y2)):
        cut += [(3, o.addCylinder(x, y, -1, 0, 0, 5, 1.55)), (3, o.addCone(x, y, 0.85, 0, 0, 1.65, 1.55, 3.2))]
    b, _ = o.cut(b, cut)
    return b


def build(gmsh, x0, y2, load, low=LOW, tall=TALL):
    o = gmsh.model.occ
    b = shape(gmsh, x0, y2, low=low, tall=tall)
    if load.startswith("arm"):
        b, _ = o.fuse(b, [(3, o.addCylinder(HINGE[0], -7.5, HINGE[1], 0, 9.0, 0, 0.8))])
    if not load.endswith("free"):
        block = [(3, o.addBox(-8, -13, -3, 26.15, 26, 3.0 + 0.0005))]
        if load.endswith("head"):                                       # its shank stands free in the block down to z -3, where it is held
            o.cut(block, [(3, o.addCylinder(X2, y2, -4, 0, 0, 5, 1.8))])
            o.fuse([(3, o.addCone(X2, y2, 0.8505, 0, 0, 1.65, 1.55, 3.2))], [(3, o.addCylinder(X2, y2, -3, 0, 0, 4.5, 1.25))])
    o.synchronize()


def case(x0, y2, load, h, low=LOW, tall=TALL):
    at = ((0.0, 0.0), (X2, y2))
    hold = [fe.fix({"box": [[x - 3.25, y - 3.25, 0.84], [x + 3.25, y + 3.25, 2.49]], "body": 0, "cyl": [[x, y, 0], [0, 0, 1], 2.4], "tol": 0.82}, "xyz") for x, y in at]
    free, head = load.endswith("free"), load.endswith("head")
    seat = lambda b: {"box": [[X2 - 3.3, y2 - 3.3, 0.87], [X2 + 3.3, y2 + 3.3, 2.48]], "body": b, "centroid": True, "cyl": [[X2, y2, 0], [0, 0, 1], 2.4], "tol": 0.84}  # noqa: E731
    if head:
        hold = hold[:1]
    if load.startswith("mid"):
        push = fe.bearing({"cyl": [[HINGE[0], 0, HINGE[1]], [0, 1, 0], 0.8], "tol": 0.06, "body": 0}, [0, 0, 280.0])
    else:
        push = fe.force({"box": [[HINGE[0] - 1, -1.5, HINGE[1] - 1], [HINGE[0] + 1, 1.52, HINGE[1] + 1]], "body": 0, "centroid": True}, [0, 0, 280.0])
    xs = np.arange(x0 + 0.5, FRONT, 2.5)
    return dict(name=f"EAR_{x0:g}_{y2:g}_{load}_{low:g}_{tall:g}".replace(".", "p").replace("-", "_"), geometry={"py": "docs.fe.fewer_screws.ear:build", "args": {"x0": x0, "y2": y2, "load": load} | ({"low": low, "tall": tall} if (low, tall) != (LOW, TALL) else {}), "cache_tag": "v2"},
                material=[dict(name="5052-H32", E=70300.0, nu=0.33, Sy=SY), "steel", "steel"][: 1 if free else 3 if head else 2], nlgeom=False, h=1.6, curvature=10, converge=False, high_order_optimize=0, straighten_bad=True,
                fix=hold + ([] if free else [fe.fix(fe.plane("z", -3.0), "xyz")]), loads=[push],
                contacts=[] if free else [fe.contact({"plane": ["z", 0.0], "tol": 0.002, "body": 0}, {"plane": ["z", 0.0005], "tol": 0.0004, "body": 1}, 0.0, 1e5)]
                + ([fe.contact(seat(0), seat(2), 0.1, 1e5)] if head else []),
                refine=[dict(at=[x, y, 1.5], r=4.0, h=h) for x, y in at] + [dict(at=[x, -4.5, 2.5], r=3.5, h=h) for x in xs]
                + [dict(at=[x, -6.2, z], r=2.5, h=h) for x in xs for z in (6.5, 9.0)] + [dict(at=[x0 - 1.0, -3.0, 1.2], r=2.0, h=h * 0.7)])


def main(args):
    for a in args:
        x0, y2, load, h, *more = a.split(":")
        r = fe.solve(case(float(x0), float(y2), load, float(h), *map(float, more)), where="local", quiet=True, timeout_s=2700)
        f = r.fields()
        X, vm = f["nodes"], f["vm"]
        n = np.unique(f["tets"][f["body"] == 0])
        d = np.min([np.hypot(X[n, 0] - x, X[n, 1] - y) for x, y in ((0, 0), (X2, float(y2)))], 0)
        hinge = np.hypot(X[n, 0] - HINGE[0], X[n, 2] - HINGE[1])
        ok = (d > 3.7) | (X[n, 2] > 2.6)
        zones = {"plate, 0.5 off the screw heads": ok & (X[n, 2] < 2.51) & (X[n, 1] > -2.5), "bend and slot end": (d > 3.7) & (X[n, 1] <= -2.5) & (X[n, 2] < 5.0),
                 "beside a screw head, 0.1 to 0.5 off its rim": (d > 3.3) & (d <= 3.7) & (X[n, 2] < 5.0),
                 "ear, 1 off the hinge thread": (X[n, 1] < -4.99) & (X[n, 2] >= 5.0) & (hinge > 1.8)}
        row = dict(key=r["key"], label="simulated", nodes=int(len(X)), volume_mm3=None)
        for w, m in zones.items():
            i = n[m][np.argmax(vm[n[m]])]
            row[w] = dict(MPa=round(float(vm[i]), 1), u=round(float(vm[i] / SY), 2), at=X[i].round(2).tolist())
        row.pop("volume_mm3")
        row["screw_pull_N"] = [round(abs(v[2])) for v in list(r["reactions"].values())[:2]]
        out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
        out[a] = row
        OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(a, row, r["warnings"][:2], flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
