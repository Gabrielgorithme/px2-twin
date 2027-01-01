"""KNOB-B-CHECK: STEP files of the final shapes: whole bar with both hands in the frame of his Tensioner part, smallest and largest knob on their own axis (foot at 0). Volumes, grams and read-back -> export.json.

    python -m docs.dryfire.knob_b.export"""
import json

import gmsh

from docs.dryfire.knob_b import model as B
from docs.dryfire.knob_look import export as E

M = B.M


def start(geo):
    M.CORE = 2.5                                                 # the tap hole as he cuts it, D5.0; the solves carry the thread at its stress diameter, 5.06
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    B.knob(gmsh, **dict(B.PICK, **geo))
    return gmsh.model.occ, [q for _, q in gmsh.model.getEntities(3)]


def read(path):
    """The saved file again: volume, box, and every round face as (kind, radius or none, z from, z to)."""
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    v = occ.importShapes(str(path))
    occ.synchronize()
    o = dict(bodies=len(v), mm3=round(sum(occ.getMass(3, t) for _, t in v), 1), box=[round(q, 2) for q in occ.getBoundingBox(*v[0])])
    if "Knob" in path.name:
        rows = set()
        for _, f in gmsh.model.getEntities(2):
            b = gmsh.model.getBoundingBox(2, f)
            rows.add((round(b[2], 2), round(b[5], 2), gmsh.model.getType(2, f), round(2 * max(b[3], b[4]), 2)))
        o["faces: z from, z to, kind, largest diameter"] = sorted(rows)
    gmsh.finalize()
    return o


def main():
    out = dict(label="computed from the shapes; 7075 2.81 g/cm3; screw without its socket about 2.8 g")
    for name, floor in (("smallest_D16.6", 16.6), ("largest_D19.0", 19.0)):
        occ, ids = start(dict(floor=floor))
        occ.remove([(3, ids[0]), (3, ids[2])], recursive=True)
        occ.translate([(3, ids[1])], -M.S[0], -M.S[1], -B.Z1)
        occ.synchronize()
        p = B.HERE / f"CableKnob_{name}.step"
        gmsh.write(str(p))
        gmsh.finalize()
        out[p.name] = read(p)
        out[p.name]["g"] = round(out[p.name]["mm3"] * E.RHO, 2)
    occ, ids = start({})
    occ.remove([(3, ids[1]), (3, ids[2])], recursive=True)
    E.whole(occ, ids[0])
    occ.synchronize()
    p = B.HERE / "Tensioner_B.step"
    gmsh.write(str(p))
    gmsh.finalize()
    out[p.name] = read(p)
    out[p.name]["g"] = round(out[p.name]["mm3"] * E.RHO, 2)
    (B.HERE / "export.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out))


if __name__ == "__main__":
    main()
