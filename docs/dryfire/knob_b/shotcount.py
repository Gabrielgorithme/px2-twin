"""KNOB-B-CHECK: fatigue at the low rear edge in ordinary shots (30 shots, 190 gr), KNOB-LOOK's count (docs/dryfire/knob_look/shotcount.py) on ring.py's solves here, also with all frequencies 3 % lower and higher.

    python -m docs.dryfire.knob_b.shotcount <name> [factor]     -> shot.json   (one name and factor per process; two may run side by side)"""
import json
import sys

from docs.dryfire.knob_b import model as B
from docs.dryfire.knob_look import shotcount as SC

if __name__ == "__main__":
    name, s = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
    key = name if s == 1 else f"{name} x{s:g}"

    class Case(SC.R.Case):
        def __init__(self, _, hold):
            super().__init__(name, hold)
            self.fr, self.w, self.G = self.fr * s, self.w * s, self.G * s * s
    SC.R.Case = Case
    part = SC.K.M.G.REPO / f"scratch/knob_look/shot_{key.replace(' ', '_')}.json"
    part.unlink(missing_ok=True)
    SC.OUT = part
    SC.main([key])
    row = json.loads(part.read_text(encoding="utf-8"))
    f = B.HERE / "shot.json"
    d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    f.write_text(json.dumps(d | row, indent=1) + "\n", encoding="utf-8", newline="\n")
