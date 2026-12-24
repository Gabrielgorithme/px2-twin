"""CAM-FLOW-CAD step 3: the SolidWorks export of the cam solved as CAM-FEET solved t5 (same model, loads, mesh settings; the balls of the first mesh sit on t5's peaks).
  python docs/cad/CAM-FLOW-CAD/run_fe.py mid|fine cable|neck|shot      -> fe.json, on Winder
One load per process: CAM-FEET's "neck" leaves its loads set, and a shot solved after it in the same process got the dry-fire loads (caught on 12-24, solved again)."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from docs.cam_feet import run as F  # noqa: E402

TAG = "cf1"
F.step_of = lambda t: f"docs/cad/CAM-FLOW-CAD/LeftCam_{t}.step"
F.HERE = HERE
OUT = HERE / "fe.json"

if __name__ == "__main__":
    level = sys.argv[1]
    assert len(sys.argv) == 3, "one load per process"
    if level == "mid":                                                  # t5's own peaks place the refinement
        d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
        s = json.loads((REPO / "docs/dryfire/settle/parts_fe.json").read_text(encoding="utf-8"))
        t = json.loads((REPO / "docs/cam_tracks/fe.json").read_text(encoding="utf-8"))
        d[f"{TAG}_cable_scr"] = dict(s["cam_t5_cable_mid"], label="t5's peaks: only place the balls")
        d[f"{TAG}_neck_scr"] = dict(s["cam_t5_string_mid"], label="t5's peaks: only place the balls")
        OUT.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
    for load in sys.argv[2:]:
        F.fe(level, load, [TAG])
