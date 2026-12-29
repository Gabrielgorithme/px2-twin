"""CARRIAGE-TOOTH-CAD step 3: the two solves of CARRIAGE-TAPE-CAD (docs/cad/CARRIAGE-TAPE-CAD/fe_final.py: same load, supports, mesh, limit) on the relieved plates.
    python docs/cad/CARRIAGE-TOOTH-CAD/solve.py R L     -> fe_final.json (simulated)"""
import importlib.util, json, sys
from pathlib import Path
H = Path(__file__).resolve().parent
s = importlib.util.spec_from_file_location("fe_final", H.parent / "CARRIAGE-TAPE-CAD/fe_final.py")
FF = importlib.util.module_from_spec(s); s.loader.exec_module(FF)
FF.H = H
FF.STEP = {"R": H / "PlateSliderV3_M_drawn.step", "L": H / "PlateSliderV3_drawn_cut0p75.step"}
for a in sys.argv[1:]:
    FF.solve(a)
    f = H / "fe_final.json"; r = json.loads(f.read_text()); r["task"] = "CARRIAGE-TOOTH-CAD"
    f.write_text(json.dumps(r, indent=1) + "\n", encoding="utf-8", newline="\n")
