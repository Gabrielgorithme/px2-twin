"""CAD-RESYNC-BOW: the outer plates' moving-load picture on his plate of 12-29 (hinge hole's edge round, lower front pin's hole, no leftover circle): docs/fe/plates1219's station case as it is but for its holes,
on this task's STEP placed in frame B.

    python docs/cad/CAD-RESYNC-BOW/outplate_solve.py                 -> outplate_solve.json                       (Winder)
    python docs/cad/CAD-RESYNC-BOW/outplate_solve.py stations        -> station cache moving_outplate_v5          (about 2.2 GB, after the solve; v4 = the 12-20 plate, kept)
"""
import hashlib
import importlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(REPO), str(REPO / "docs/fe/plates1219"), str(REPO / "docs/fe/fe_move")]
import numpy as np  # noqa: E402

STEP, REC = HERE / "steps/SliderBody_OutPlateV2.step", REPO / "data/cad_sync/records/2026-12-29_resyncbow.json"


# the holes that hold the plate on the body, read from the STEP: the M3 at (-202.5, 14.18) is gone, the lower front screw is a 3 mm pin at (9.5, 1.0)
HOLES = [((-216.0, 13.2), 1.0, 0.06), ((-210.5, 12.25), 1.5, 0.06), ((-192.0, 22.4), 1.5, 0.06), ((10.3, 18.0), 1.6, 0.08), ((9.5, 1.0), 1.5, 0.06)]


def plate(gmsh, sha=""):
    t = next(i for i in json.loads(REC.read_text(encoding="utf-8"))["parts"][STEP.stem]["instances"] if "Mirror" not in i["name"])["transform"]
    r, p, occ = np.array(t[:9]).reshape(3, 3).T, t[9:12], gmsh.model.occ
    occ.affineTransform(occ.importShapes(str(STEP)), [v for i in range(3) for v in (*r[i], p[i])])
    occ.synchronize()


def point():
    """points plates1219's module at the 12-29 plate, and returns it"""
    P = importlib.import_module("plates1219")
    P.BODY_HOLES_1220 = HOLES
    was = P.cases

    def cases():
        o = was()["outplate_station"]
        o["name"] = o["name"].replace("_1220", "_1229")
        o["geometry"] = {"py": "docs.cad.CAD-RESYNC-BOW.outplate_solve:plate", "cache_tag": "b1", "args": {"sha": hashlib.sha256(STEP.read_bytes() + REC.read_bytes()).hexdigest()[:16]}}
        return {"outplate_station": o}
    P.cases, P.MESH_SET, P.CKPT, P.OUT = cases, "px2_2026-12-29", HERE / "outplate_solve_ckpt.json", HERE / "outplate_solve.json"
    return P


if __name__ == "__main__":
    P = point()
    if "stations" in sys.argv:
        S = importlib.import_module("stations_outplate1220")
        P._patch()
        S.SO.load_mesh, S.SO.CACHE_NAME, S.SO.HERE = S.load_mesh, "moving_outplate_v5", HERE
        S.SO.run(force=False)
    else:
        P.main(["outplate_station"])
