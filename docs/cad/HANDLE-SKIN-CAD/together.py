"""The parts that share the skin, as SolidWorks exported them, placed as on the bow (frame B) in one plain STEP, so that SolidWorks' zebra stripes (parts only, refused in an assembly) run over all of them: together.py -> C:/PX2work/sw_jobs/HANDLE-SKIN-CAD/stripes/{old,new}.step
old: scratch/cad/old (exports of the backup's files); new: scratch/cad/*_a.step (exports of the saved files)."""
import sys
from pathlib import Path
import build123d as b
from nanocct.STEPControl import STEPControl_AsIs, STEPControl_Writer
sys.path.insert(0, "docs/handles/rear")
sys.argv = ["x"]
import shapes as S
O = Path("C:/PX2work/sw_jobs/HANDLE-SKIN-CAD/stripes"); O.mkdir(exist_ok=True)
for t, f in (("old", "scratch/cad/old/{}.step"), ("new", "scratch/cad/{}_a.step")):
    w = STEPControl_Writer()
    s = [b.import_step(f.format(n)).solids()[0].moved(S.loc(n + "-1")) for n in ("HandleCheekLeft", "HandleLeft", "HandleBowPiece")]
    for k in s:
        w.Transfer(k.wrapped, STEPControl_AsIs)
    w.Write(str(O / f"skin_{t}.step"))
    print(t, [round(k.volume, 1) for k in s])
