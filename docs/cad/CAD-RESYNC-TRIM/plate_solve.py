"""CAD-RESYNC-TRIM: the trimmed middle plate latched at 517 N, for its stress picture -> plate_solve.json.

FE-HANDLE's latched case (pin forces, share 0.5 per plate, an upper bound) on the STEP of the saved plate, round bores, held at the two M4
bolts that are really there (PLATE-TRIM-CAD). Two densities. `step` first puts that STEP in frame B, docs/fe/inputs, old against new.
    python docs/cad/CAD-RESYNC-TRIM/plate_solve.py step | solve"""
import hashlib
import importlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
import numpy as np  # noqa: E402

from docs.fe.handle import fe_handle as H  # noqa: E402
from tools import fe  # noqa: E402

P = importlib.import_module("docs.cad.PLATE-TRIM-CAD.strength")
SRC = REPO / "docs/cad/PLATE-TRIM-CAD/SliderBody_MidPlate2.step"
OLD, NEW = (f"docs/fe/inputs/SliderBody_MidPlate2_frameB_{d}.step" for d in ("2026-12-25", "2027-01-01"))
OUT = HERE / "plate_solve.json"


def step():
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        occ = gmsh.model.occ
        occ.affineTransform(occ.importShapes(str(SRC)), P.M)
        occ.synchronize()
        gmsh.write(str(REPO / NEW))
        occ.remove(occ.getEntities(3), recursive=True)
        a, b = occ.importShapes(str(REPO / OLD)), occ.importShapes(str(REPO / NEW))
        vol = lambda q: sum(occ.getMass(3, t) for d, t in q if d == 3)  # noqa: E731
        r = {"old": OLD, "new": NEW, "volume_mm3_old_new": [round(vol(a), 2), round(vol(b), 2)]}
        for k, (x, y) in {"removed": (a, b), "added": (b, a)}.items():
            c, _ = occ.cut(x, y, removeObject=False, removeTool=False)
            r[k] = [[round(occ.getMass(3, t), 3), [round(v, 2) for v in occ.getBoundingBox(3, t)]] for d, t in c if d == 3 and occ.getMass(3, t) > 0.005]
    finally:
        gmsh.finalize()
    return r


def case():
    H.BOLTS = P.BOLTS
    c = H.midplate2_case("latched", H.latch_pin_forces("517_mu030"), H.hand_force(), step=True)
    c["refine"] = [*c["refine"], dict(at=[-225.6, 9.0, 13.4], r=3.0, h=0.4)]         # the window's R3.5 corner, as FE-TEST-1219
    c.update(name="midplate2_latched_517_mu030_trim", geometry={"step": NEW}, material="7075-T6", allowable=460.0)
    return c


def solve():
    c = case()
    r = fe.solve(c, where="winder", quiet=True, timeout_s=3000)
    f = r.fields()
    X, vm = f["nodes"], f["vm"]
    near = lambda p, d: np.hypot(X[:, 0] - p[0], X[:, 2] - p[1]) < d  # noqa: E731
    return {**H._summary(r, {k: H._spot(X, vm, m) for k, m in {"nut pin hole": near(H.NUT_C, 2.5), "window corner R3.5": near((-225.6, 13.4), 2.3), "M4 holes (held)": near(P.BOLTS[0], 2.8) | near(P.BOLTS[1], 2.8),
            "new lower edge": (X[:, 0] < -264) & (X[:, 2] < -1.5)}.items()}), "step_sha256": hashlib.sha256((REPO / NEW).read_bytes()).hexdigest(), "label": "simulated"}


if __name__ == "__main__":
    for a in sys.argv[1:]:
        d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
        d[a] = {"step": step, "solve": solve}[a]()
        OUT.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(a, json.dumps(d[a], indent=0)[:2500], flush=True)
