"""PLATE-FIX: does the RearLimbHolder bear on FE-RISER's singular 'riser rear corner' (-342.2, 56.75, z 18.46 / 28.34)?

Reads FE-RISER's own part STEPs (frame B, cut from the assembly, docs/fe/inputs/riser/) and measures, at the two
corner points: the riser faces and holder faces there, their normals and gaps, and the contact patch (the riser's rear
face intersected with the holder's lip face). Geometry only, measured on the CAD; no FE.

    python docs/fe/platefix/riser_contact.py   -> docs/fe/platefix/riser_contact.json
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
IN = REPO / "docs" / "fe" / "inputs" / "riser"
OUT = Path(__file__).resolve().parent / "riser_contact.json"
CORNERS = [(-342.2, 56.75, 28.34), (-342.2, 56.75, 18.46)]


def main() -> dict:
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    R = [x for x in occ.importShapes(str(IN / "RiserLeft_1.step")) if x[0] == 3]
    H = [x for x in occ.importShapes(str(IN / "RearLimbHolder_1.step")) if x[0] == 3]
    occ.synchronize()

    def faces(vols):
        return [t for v in vols for _, t in gmsh.model.getBoundary([v], oriented=False)]

    def near(tags, c, lim):
        rows = []
        for t in tags:
            cp = np.array(gmsh.model.getClosestPoint(2, t, list(c))[0])
            d = float(np.linalg.norm(cp - c))
            if d < lim:
                n = gmsh.model.getNormal(t, gmsh.model.getParametrization(2, t, list(cp)))
                rows.append(dict(face=t, type=gmsh.model.getType(2, t), dist_mm=round(d, 4),
                                 normal=[round(float(x), 3) for x in n],
                                 box=[round(x, 3) for x in gmsh.model.getBoundingBox(2, t)],
                                 area_mm2=round(occ.getMass(2, t), 3)))
        return rows

    out = dict(task="PLATE-FIX", label="measured on the CAD (FE-RISER's part STEPs, frame B)", corners=[])
    for c in CORNERS:
        out["corners"].append(dict(point=c, riser=near(faces(R), np.array(c), 0.3),
                                   holder=near(faces(H), np.array(c), 0.3)))
    o, _ = occ.intersect([(2, 55)], [(2, 272)], removeObject=False, removeTool=False)
    occ.synchronize()
    out["patch"] = dict(riser_face=55, holder_face=272, area_mm2=round(sum(occ.getMass(*x) for x in o), 2),
                        box=[[round(v, 3) for v in gmsh.model.getBoundingBox(*x)] for x in o],
                        riser_face_area_mm2=round(occ.getMass(2, 55), 2))
    out["min_distance_riser_holder_mm"] = round(occ.getDistance(*R[0], *H[0])[0], 4)
    gmsh.finalize()
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(out["patch"]), out["min_distance_riser_holder_mm"])
    return out


if __name__ == "__main__":
    main()
