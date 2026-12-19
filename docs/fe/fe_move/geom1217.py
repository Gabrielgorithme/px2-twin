"""LIMB-TWIN (12-18, coordinator: re-solve FE-MOVE3 on the 12-17 parts): SliderBody_OutPlateV2's 12-17 shape, cut out of
Gabriel's 12-17 assembly STEP (read-only), frame B, exactly as geom1212.py cut the 12-12 shape. The 12-17 plate differs
from 12-12 at the rear bush hole (TRIG-STOCK, x -226 .. -220) and the stop boss (STOPS-CAD, x -195 .. -189, z 22 .. 25.4).

FE-MOVE3's 12-12 note follows.

Why: docs/fe/inputs/SliderBody_OutPlateV2_frameB.step comes from the part STEP of 12-04 17:48; the SLDPRT was saved again
at 12-04 20:25 and every assembly STEP since (PX2_2026-12-12_b included, the source of mesh set px2_2026-12-12) carries
an R1.5 radius at the outline's inner corner by the front screws (frame B x -3.4, z 0) that the old STEP has sharp
(decision 14). Same method as docs/fe/fe1212/geom.py: match the volume to the twin node by volume (1 %) and box, write a
one-solid STEP, re-import and check, and check every surface node of a coarse mesh against the twin surface (0.1 mm).
Never rewrites a written STEP (its bytes are in the FE keys).

    python docs/fe/fe_move/geom1217.py   -> docs/fe/inputs/fe_move3/geometry_check_1217.json
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

SRC = Path("C:/Users/gabri/OneDrive/PX2/STEP/PX2_2026-12-17.STEP")
MESH_SET = "px2_2026-12-17"
PART = "SliderBody_OutPlateV2#1"
OUT = REPO / "docs" / "fe" / "inputs" / "fe_move3" / "SliderBody_OutPlateV2_1217.step"
CHECK = OUT.parent / "geometry_check_1217.json"


def main() -> dict:
    import gmsh
    from tools.fe.twin import _point_to_mesh_distance, part_mesh
    m = part_mesh(PART, MESH_SET, merged=True)
    lo, hi = m.bounds
    vt = float(abs(m.volume))
    res = dict(source=str(SRC), mesh_set=MESH_SET, part=PART, file=str(OUT.relative_to(REPO)).replace("\\", "/"))
    if not OUT.is_file():
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        try:
            gmsh.model.occ.importShapes(str(SRC))
            gmsh.model.occ.synchronize()
            best = None
            for _, t in gmsh.model.getEntities(3):
                vol = gmsh.model.occ.getMass(3, t)
                if abs(vol - vt) > 0.01 * vt:
                    continue
                bb = gmsh.model.getBoundingBox(3, t)
                err = max(abs(bb[i] - [*lo, *hi][i]) for i in range(6))
                if best is None or err < best[1]:
                    best = (t, err, vol)
            if best is None or best[1] > 0.3:
                raise SystemExit(f"no STEP volume matches {PART}: {best}")
            t, err, vol = best
            res.update(step_volume_tag=int(t), extract_box_err_mm=round(err, 4))
            gmsh.option.setNumber("Geometry.OCCExportOnlyVisible", 1)
            gmsh.model.setVisibility(gmsh.model.getEntities(), 0, recursive=True)
            gmsh.model.setVisibility([(3, t)], 1, recursive=True)
            OUT.parent.mkdir(parents=True, exist_ok=True)
            gmsh.write(str(OUT))
        finally:
            gmsh.finalize()
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        gmsh.model.occ.importShapes(str(OUT))
        gmsh.model.occ.synchronize()
        v3 = [t for _, t in gmsh.model.getEntities(3)]
        vol = sum(gmsh.model.occ.getMass(3, t) for t in v3)
        gmsh.option.setNumber("Mesh.MeshSizeMax", 1.0)
        gmsh.model.mesh.generate(2)
        _, xyz, _ = gmsh.model.mesh.getNodes()
        xyz = xyz.reshape(-1, 3)
    finally:
        gmsh.finalize()
    d = _point_to_mesh_distance(m, xyz)
    i = int(np.argmax(d))
    res.update(n_volumes=len(v3), volume_step_mm3=round(vol, 2), volume_twin_mm3=round(vt, 2),
               volume_diff_pct=round((vol - vt) / vt * 100.0, 3),
               box_err_mm=round(float(max(np.abs(xyz.min(0) - lo).max(), np.abs(xyz.max(0) - hi).max())), 4),
               surface_nodes=int(len(xyz)), max_node_to_twin_mm=round(float(d[i]), 4),
               at_B=[round(float(v), 3) for v in xyz[i]], sha256=hashlib.sha256(OUT.read_bytes()).hexdigest())
    CHECK.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    main()
