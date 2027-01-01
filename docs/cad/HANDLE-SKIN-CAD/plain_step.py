"""docs/handles/skin/cad/Tool_<part>.step once more as one bare solid (SolidWorks read the first files as an assembly and would not import them into a part) -> scratch/cad/tool/<part>.step. Needs build123d."""
from pathlib import Path
import build123d as b
from nanocct.STEPControl import STEPControl_Writer, STEPControl_AsIs
o = Path("scratch/cad/tool"); o.mkdir(parents=True, exist_ok=True)
for n in ("HandleStock", "HandleCheekLeft", "HandleCheekRight", "HandleBowPiece"):
    s = b.import_step(f"docs/handles/skin/cad/Tool_{n}.step").solids()[0]
    w = STEPControl_Writer(); w.Transfer(s.wrapped, STEPControl_AsIs); w.Write(str(o / f"{n}.step"))
    t = b.import_step(str(o / f"{n}.step")); print(n, s.volume, t.volume, (o / f"{n}.step").read_text().count("NEXT_ASSEMBLY"), [round(f.area,1) for f in t.faces()])
