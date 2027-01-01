"""CAD-RESYNC-REAR: the outer plates' moving-load picture on his left plate of 2027-01-01 (front screw countersunk; the right one has a 2.5 thread hole there instead): docs/fe/plates1219's station case as it is but for its holes,
on this task's STEP placed in frame B.

    python docs/cad/CAD-RESYNC-REAR/outplate_solve.py                 -> outplate_solve.json                       (Winder)
    python docs/cad/CAD-RESYNC-REAR/outplate_solve.py stations        -> station cache moving_outplate_v6          (about 2.2 GB, after the solve; v5 = the 12-29 plate, kept)
    python docs/cad/CAD-RESYNC-REAR/outplate_solve.py rearstop        -> outplate_rearstop.json  docs/fe/bow_fields/solve.py's latched case (loads, holds, mesh unchanged) on the same plate
    ... right | right stations   the same two for the right plate's own shape, mirrored to the left so that loads and holds stay as they are -> outplate_solve_right.json, cache moving_outplate_v6r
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

STEP, REC = HERE / f"steps/{'Mirror' * ('right' in sys.argv)}SliderBody_OutPlateV2.step", REPO / "data/cad_sync/pending/2027-01-01_resyncrear.json"


# the holes that hold the plate on the body, read from the STEP: the M3 at (-202.5, 14.18) is gone, the lower front screw is a 3 mm pin at (9.5, 1.0)
RIGHT = "right" in sys.argv
HOLES = [((-216.0, 13.2), 1.0, 0.06), ((-210.5, 12.25), 1.5, 0.06), ((-192.0, 22.4), 1.5, 0.06), ((10.3, 18.0), 1.25 if RIGHT else 1.6, 0.08), ((9.5, 1.0), 1.5, 0.06)]


def plate(gmsh, sha=""):
    t = next(i for i in json.loads(REC.read_text(encoding="utf-8"))["parts"][STEP.stem]["instances"] if RIGHT or "Mirror" not in i["name"])["transform"]
    r, p, occ = np.array(t[:9]).reshape(3, 3).T, t[9:12], gmsh.model.occ
    b = occ.importShapes(str(STEP))
    occ.affineTransform(b, [v for i in range(3) for v in (*r[i], p[i])])
    if RIGHT:
        occ.mirror(b, 0, 1, 0, 0)
    occ.synchronize()


def point():
    """points plates1219's module at this plate, and returns it"""
    P = importlib.import_module("plates1219")
    P.BODY_HOLES_1220 = HOLES
    was = P.cases

    def cases():
        o = was()["outplate_station"]
        o["name"] = o["name"].replace("_1220", "_0101" + "r" * RIGHT)
        o["geometry"] = {"py": "docs.cad.CAD-RESYNC-REAR.outplate_solve:plate", "cache_tag": "b2r" if RIGHT else "b2", "args": {"sha": hashlib.sha256(STEP.read_bytes() + REC.read_bytes()).hexdigest()[:16]}}
        return {"outplate_station": o}
    P.cases, P.MESH_SET, P.CKPT, P.OUT = cases, "px2_2026-12-29", *(HERE / f"outplate_solve{'_right' * RIGHT}{q}.json" for q in ("_ckpt", ""))
    return P


if __name__ == "__main__":
    P = point()
    if "rearstop" in sys.argv:
        from docs.fe.bow_fields import solve as B
        P._patch()
        P.plates1217.MESH_SET = "px2_2026-12-29"
        c = P.plates1217.outplate_case_1217()
        c.update(name="resync_rear_outplate" + "_right" * RIGHT, material="7075-T6", allowable=B.SY, geometry=P.cases()["outplate_station"]["geometry"])
        row = B.one("outplate", c)[1]
        (HERE / f"outplate_rearstop{'_right' * RIGHT}.json").write_text(json.dumps({"label": "simulated", "outplate": row}, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(json.dumps(row))
    elif "stations" in sys.argv:
        S = importlib.import_module("stations_outplate1220")
        P._patch()
        S.SO.load_mesh, S.SO.CACHE_NAME, S.SO.HERE = S.load_mesh, "moving_outplate_v6" + "r" * RIGHT, HERE / "right" if RIGHT else HERE
        S.SO.run(force=False)
    else:
        P.main(["outplate_station"])
