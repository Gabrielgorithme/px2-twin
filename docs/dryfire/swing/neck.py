"""STRING-SWING step 4: the cam's string post neck at the string's new peak, on Winder. DRYFIRE-SETTLE's own model (parts_fe.py `cam`, mesh
"ep", its elastic-plastic 7075-T6), only the loads move: string 3100 N with 1700 N in the cable and 3100 N on the axle, about what the runs
with the guide show at that instant (runs.json at_string_peak). Simulated, one density.
    python -m docs.dryfire.swing.neck        -> neck.json"""
from __future__ import annotations

from pathlib import Path

from docs.dryfire.settle import parts_fe as S

if __name__ == "__main__":
    S.LOADS["second"] = (3100.0, 1700.0, 3100.0)
    S.OUT = Path(__file__).resolve().parent / "neck.json"
    S.cam("ep", "second")
    print(S.OUT.read_text(encoding="utf-8")[:1500])
