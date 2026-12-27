"""CAD-RESYNC-MOUNT: the inner plates' moving-load picture solved again on his plate of 12-26 (PLATE-CAD). CAD-RESYNC-1220's case as it is (docs/fe/resync1220/solve.py
midplateV2_station: MidPlateV2 tied to OutPlateV2, same loads, supports, mesh rule and two-density check); only the mesh set moves, px2_2026-12-21 -> px2_2026-12-27.

    python docs/cad/CAD-RESYNC-MOUNT/plate_solve.py            -> plate_solve.json     (Winder)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "docs/fe/resync1220"))
import solve as R  # noqa: E402

R.MESH_SET, R.CKPT, R.OUT = "px2_2026-12-27", HERE / "plate_solve_ckpt.json", HERE / "plate_solve.json"
_cases = R.cases


def cases():
    s = _cases()["midplateV2_station"]
    s["name"] = s["name"].replace("_1221_", "_1227_")
    return {"midplateV2_station": s}


R.cases = cases
if __name__ == "__main__":
    R.main(["midplateV2_station"])
