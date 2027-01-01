"""CAD-RESYNC-REAR: the rear limb holder as saved on 1 January (SCREW-HEADS-CAD) in the dry fire its Effort row is judged at: 2190 N along each limb's root (nine dry fires in ten, POST-SWING), rear lift 156.7 N as in
HOLDER-PINHOLE's dry fire. SCREW-HEADS' own model (docs/screws/rear_flush.py, shape low2: low heads, face 1.0 out, 12.5 pin); it had solved the ringing dry fire (2689 N) and the shot only.

    python docs/cad/CAD-RESYNC-REAR/holder_solve.py 60LR20B20      -> holder_solve.json     (Winder, about 8 GB, 15 min)"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from docs.screws import rear_flush as F  # noqa: E402

PUSH = json.loads((REPO / "docs/dryfire/swing/posts/load.json").read_text(encoding="utf-8"))["pull_nine_in_ten"]["along"]
OUT = HERE / "holder_solve.json"

if __name__ == "__main__":
    F.TODAY["ring"] = (PUSH, F.NOW["dry_ring"][1])          # rear_flush gives "ring" one loading step; only the push differs here
    F.ROWS = REPO / "scratch/rear_rows"
    for m in sys.argv[1:]:
        a = f"ring:2800:{m}:low2"
        F.solve(a)
        row = json.loads((F.ROWS / (a.replace(":", "_") + ".json")).read_text(encoding="utf-8"))[a]
        d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"label": "simulated (contact; friction and screw pull assumed)", "cases": {}}
        d["cases"][f"nine:2800:{m}:low2"] = {"axial_N": PUSH, "rear_N": F.NOW["dry_ring"][1], **row}
        OUT.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
