"""BOW-FIELDS: today's shapes for the solves, frame B, from the SolidWorks exports of 12-29 (docs/cad/CAD-RESYNC-BOW/steps), each put where the CAD read of 12-29 has it.

The right arm and the right middle arm have no export of their own: each is the left one's export mirrored about y 0, with the right part's own screw holes cut
(radii and centres from the CAD read's cylinders, depths from the twin's mesh of the same read). check() compares them with the CAD's volume and with the twin's surface.
    python -m docs.fe.bow_fields.geom        -> geom.json
"""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STEPS, READ = "docs/cad/CAD-RESYNC-BOW/steps", "data/cad_sync/records/2026-12-29_resyncbow.json"
# right part -> (left part, [hole centre in the right part's own frame, clearance r, counterbore r, |y| in frame B where the counterbore ends, |y| of the outer face])
RIGHT = {"PlateArm_ M": ("PlateArm", [((103.438, 13.545), 1.55, 3.0, 11.0, 14.5), ((109.588, 14.345), 1.55, 3.0, 11.0, 14.5)]),
         "PlateMidarmV2_M": ("PlateMidarmV2", [((8.0864, -40.3176), 1.55, 3.1, 3.45, 6.45)])}


def frame(part):
    t = json.loads((ROOT / READ).read_text(encoding="utf-8"))["parts"][part]["instances"][0]["transform"]
    return np.reshape(t[:9], (3, 3)).T, np.array(t[9:12])


def solid(gmsh, part):
    occ = gmsh.model.occ
    left, holes = RIGHT.get(part, (part, []))
    R, o = frame(left)
    v = [d for d in occ.importShapes(str(ROOT / STEPS / f"{left}.step")) if d[0] == 3]
    occ.affineTransform(v, [float(q) for r in range(3) for q in (*R[r], o[r])])
    if holes:
        occ.mirror(v, 0, 1, 0, 0)
        R, o = frame(part)
        for c, r, rc, y0, y1 in holes:
            x, _, z = R @ [*c, 0.0] + o
            v, _ = occ.cut(v, [(3, occ.addCylinder(x, 0.5, z, 0, -20, 0, r)), (3, occ.addCylinder(x, -y0, z, 0, -(y1 - y0 + 3), 0, rc))])
    occ.synchronize()


def check():
    import gmsh

    from tools.fe import twin
    from tools.fe.case import REPO  # noqa: F401
    ref, out = json.loads((ROOT / READ).read_text(encoding="utf-8"))["parts"], {}
    for part in ("PlateArm", "PlateArm_ M", "PlateMidarmV2", "PlateMidarmV2_M"):
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        solid(gmsh, part)
        assert len(gmsh.model.getEntities(3)) == 1, part
        vol = sum(gmsh.model.occ.getMass(3, t) for _, t in gmsh.model.getEntities(3))
        P = np.asarray(twin.part_mesh(part + "#1").vertices)
        faces, d = gmsh.model.getEntities(2), np.full(len(P), 9.0)
        for _, t in faces:
            b = np.array(gmsh.model.getBoundingBox(2, t))
            k = np.flatnonzero(((P > b[:3] - 0.3) & (P < b[3:] + 0.3)).all(1))
            if len(k):
                q, _ = gmsh.model.getClosestPoint(2, t, P[k].ravel())
                q = np.reshape(q, (-1, 3))
                # getClosestPoint works on the untrimmed surface: enough here, a wrong hole or depth leaves its own vertices off every surface
                d[k] = np.minimum(d[k], np.linalg.norm(q - P[k], axis=1))
        gmsh.finalize()
        out[part] = {"volume_mm3": round(vol, 2), "cad_mm3": ref[part]["volume_mm3"], "off_pct": round(100 * (vol / ref[part]["volume_mm3"] - 1), 3),
                     "twin_vertex_to_solid_max_mm": round(float(d.max()), 4), "vertices": len(P)}
        print(part, out[part], flush=True)
    (HERE / "geom.json").write_text(json.dumps({"label": "geometry from the CAD, read 12-29", **out}, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    check()
