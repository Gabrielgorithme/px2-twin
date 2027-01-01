"""CAD-RESYNC-REAR: docs/cad/CAD-STALE/trigger_zone_envelope_2027-01-01_rear.json from mesh set px2_2027-01-01_rear, with docs/cad/CAD-RESYNC-KNOB/derived_files.py's recipe -> derived_files.json.
    python docs/cad/CAD-RESYNC-REAR/derived_files.py"""
import importlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
K = importlib.import_module("docs.cad.CAD-RESYNC-KNOB.derived_files")
src = Path(K.__file__).read_text(encoding="utf-8")
for a, b in (('"px2_2026-12-30", part + "#1"', '"px2_2027-01-01_trim", part + "#1"'), ('CC._scene("px2_2027-01-01")', 'CC._scene("px2_2027-01-01_rear")'), ("the 12-30 file with", "the file before with")):
    assert src.count(a) == 1, a
    src = src.replace(a, b)
exec(compile(src.split('if __name__ == "__main__"')[0], K.__file__, "exec"), K.__dict__)     # noqa: S102  the same functions, on the two sets of this task
K.TASK, K.OLD, K.DAY = "CAD-RESYNC-REAR", "2027-01-01_trim", "2027-01-01_rear"


def step():
    """docs/fe/inputs/SliderBody_OutPlateV2_frameB_2027-01-01.step: the saved plate's export, placed in frame B as outplate_solve.py places it"""
    import gmsh
    O = importlib.import_module("docs.cad.CAD-RESYNC-REAR.outplate_solve")
    new, old = (ROOT / f"docs/fe/inputs/SliderBody_OutPlateV2_frameB_{x}.step" for x in ("2027-01-01", "2026-12-29"))
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        O.plate(gmsh)
        gmsh.write(str(new))
        v, b = [], []
        for p in (old, new):
            gmsh.clear()
            gmsh.model.occ.importShapes(str(p))
            gmsh.model.occ.synchronize()
            v.append(round(sum(gmsh.model.occ.getMass(3, t) for _, t in gmsh.model.getEntities(3)), 3))
            b.append([round(x, 3) for x in gmsh.model.getBoundingBox(-1, -1)])
    finally:
        gmsh.finalize()
    new.write_bytes(new.read_bytes().replace(b"\r\n", b"\n"))
    return {"volume_mm3_old_new": v, "box_B_old_new": b}


r = {"envelope": K.envelope(), "step": step()}
(HERE / "derived_files.json").write_text(json.dumps(r, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(r, indent=1))
