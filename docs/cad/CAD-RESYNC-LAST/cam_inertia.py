"""CAD-RESYNC-LAST: LeftCam's inertia about the axle (part z axis through the origin) from the STEP of the saved part
(CAM-FLOW-CAD's export of the file this read hashes), by OpenCASCADE through gmsh, uniform density 2.81 g/cm3 (SolidWorks'
7075-T6). Method check: the same on trial 13's STEP against FE-1212's SolidWorks reading (6568.546 g mm2).

    python docs/cad/CAD-RESYNC-LAST/cam_inertia.py   -> cam_inertia.json
"""
import json
from pathlib import Path

import gmsh
import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
RHO = 2.81e-3  # g/mm3


def read(step: str) -> dict:
    gmsh.clear()
    gmsh.model.occ.importShapes(str(REPO / step))
    vols = [t for d, t in gmsh.model.occ.getEntities(3)]
    assert len(vols) == 1, vols
    v = gmsh.model.occ.getMass(3, vols[0])
    c = np.array(gmsh.model.occ.getCenterOfMass(3, vols[0]))
    I = np.array(gmsh.model.occ.getMatrixOfInertia(3, vols[0])).reshape(3, 3)  # about the centre of mass, unit density
    return dict(step=step, volume_mm3=round(v, 4), com_mm=[round(float(x), 5) for x in c],
                Izz_com_gmm2=round(float(I[2, 2]) * RHO, 3), I_axle_gmm2=round(float(I[2, 2] + v * (c[0] ** 2 + c[1] ** 2)) * RHO, 3))


gmsh.initialize()
gmsh.option.setNumber("General.Terminal", 0)
out = {"label": "CAD volume x database density (assumed); nothing weighed",
       "method_check_trial13": read("docs/fe/inputs/LeftCam_2026-12-12_trial13.step"), "solidworks_trial13_I_axle_gmm2": 6568.546,
       "now": read("docs/cad/CAM-FLOW-CAD/LeftCam_saved.step")}
gmsh.finalize()
(HERE / "cam_inertia.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(out, indent=1))
