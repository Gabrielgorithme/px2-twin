"""CAD-RESYNC-BOW: the inner plates' moving-load picture solved again on his plates of 12-29 (the lever magnet's slot, the pocket's rim 0.22 further out; outer plate with the
hinge hole's edge round). docs/cad/CAD-RESYNC-MOUNT/plate_solve.py as it is: same loads, holds, mesh rule, one density; only the two STEP files are today's.

    python docs/cad/CAD-RESYNC-BOW/plate_solve.py [local]            -> plate_solve.json     (Winder)
"""
import hashlib
import importlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
STEPS = [HERE / "steps/SliderBody_MidPlateV2.step", HERE / "steps/SliderBody_OutPlateV2.step"]
REC = REPO / "data/cad_sync/records/2026-12-29_resyncbow.json"


def plates(gmsh, sha=""):
    """Body 0 the inner plate, body 1 the outer plate, both placed as in his assembly."""
    parts, occ = json.loads(REC.read_text(encoding="utf-8"))["parts"], gmsh.model.occ
    for f in STEPS:
        t = next(i for i in parts[f.stem]["instances"] if "Mirror" not in i["name"])["transform"]
        r, p = np.array(t[:9]).reshape(3, 3).T, t[9:12]
        occ.affineTransform(occ.importShapes(str(f)), [v for i in range(3) for v in (*r[i], p[i])])
    occ.synchronize()


def point():
    """points resync1220's solve module at the 12-29 plates, and returns it"""
    M = importlib.import_module("docs.cad.CAD-RESYNC-MOUNT.plate_solve")
    was = M.cases

    def cases():
        s = was()["midplateV2_station"]
        s["name"] = s["name"].replace("_1227_", "_1229_")
        s["geometry"] = {"py": "docs.cad.CAD-RESYNC-BOW.plate_solve:plates", "cache_tag": "b1", "args": {"sha": hashlib.sha256(b"".join(f.read_bytes() for f in [*STEPS, REC])).hexdigest()[:16]}}
        return {"midplateV2_station": s}
    M.R.cases, M.R.MESH_SET, M.R.CKPT, M.R.OUT = cases, "px2_2026-12-29", HERE / "plate_solve_ckpt.json", HERE / "plate_solve.json"
    return M.R


def main():
    point().main(["midplateV2_station"])


if __name__ == "__main__":
    main()
