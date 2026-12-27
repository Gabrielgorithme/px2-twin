"""CAD-RESYNC-MOUNT: the inner plates' moving-load picture solved again on his plate of 12-26 (PLATE-CAD). CAD-RESYNC-1220's case as it is (docs/fe/resync1220/solve.py
midplateV2_station: MidPlateV2 tied to OutPlateV2, same loads, supports, mesh rule), one density (u 0.3); only the mesh set moves, px2_2026-12-21 -> px2_2026-12-27.
Meshed from the CAD's STEP files, not the twin's facets: his saved plate has a 0.002 mm sliver where the pocket's round meets its wall, (-38.34, 3.5 to 4.6, 20.30) in frame B,
nothing to a cutter, but gmsh hangs on its facets.

    python docs/cad/CAD-RESYNC-MOUNT/plate_solve.py            -> plate_solve.json     (Winder)
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "docs/fe/resync1220"))
import solve as R  # noqa: E402

R.MESH_SET, R.CKPT, R.OUT = "px2_2026-12-27", HERE / "plate_solve_ckpt.json", HERE / "plate_solve.json"
_cases = R.cases
STEPS = [HERE / "steps/SliderBody_MidPlateV2.step", HERE.parents[2] / "docs/fe/inputs/SliderBody_OutPlateV2_frameB_2026-12-25.step"]
REC = HERE.parents[2] / "data/cad_sync/pending/2026-12-27_resyncmount.json"


def plates(gmsh, sha=""):
    """Body 0 the inner plate, placed as in his assembly; body 1 the outer plate, already in frame B."""
    t = json.loads(REC.read_text(encoding="utf-8"))["parts"]["SliderBody_MidPlateV2"]["instances"][0]["transform"]
    r, p = np.array(t[:9]).reshape(3, 3).T, t[9:12]
    occ = gmsh.model.occ
    occ.affineTransform(occ.importShapes(str(STEPS[0])), [v for i in range(3) for v in (*r[i], p[i])])
    occ.importShapes(str(STEPS[1]))
    occ.synchronize()


def cases():
    s = _cases()["midplateV2_station"]
    s["name"] = s["name"].replace("_1221_", "_1227_")
    s["geometry"] = {"py": "docs.cad.CAD-RESYNC-MOUNT.plate_solve:plates", "cache_tag": "s1", "args": {"sha": hashlib.sha256(b"".join(f.read_bytes() for f in STEPS)).hexdigest()[:16]}}
    s.update(curvature=0, second_order_linear=1, high_order_optimize=0, converge=False)      # as for a twin part; one density: u 0.3 (lock, "Precision")
    holes = [q["cyl"][0] for f in s["fix"] for q in (f["on"] if isinstance(f["on"], list) else [f["on"]]) if q.get("tol") == 0.03]
    s["refine"] = [*s["refine"], *(dict(at=[a[0], 8.0, a[2]], r=4.0, h=0.7) for a in holes)]      # the held holes: on a true cylinder a 2.5 mm mesh cuts too deep to be found
    for f in s["fix"]:
        for q in f["on"] if isinstance(f["on"], list) else [f["on"]]:
            if q.get("tol") == 0.03:
                q.update(tol=0.08, centroid=True)
    return {"midplateV2_station": s}


R.cases = cases
if __name__ == "__main__":
    R.main(["midplateV2_station"])
