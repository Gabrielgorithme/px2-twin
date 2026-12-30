"""SHOT-RING step 4: the rear holder's joint solved with contact at the load it gets when the riser rings in a dry fire (100LR30B30 run; the finer mesh and the shot case were dropped unfinished, 12-30).

    python -m docs.ballistics.shot_ring.hole <case>:<mesh> ...      -> hole.json      case: LOADS below; mesh as docs/dryfire/holder_pinhole/run.py, e.g. 100LR30B30, 60LR20B30

HOLDER-PINHOLE's own model (his 7075 holder, the pin he makes, screws at 2.69 kN, friction 0.05 under the heads, elastic-plastic, on Winder); only the push along the limbs differs. Every case is let off
again to 2 % of its load, so what stays in the metal shows. Load per limb, N; the holder carries two. Loads simulated; friction, preload and yield curves assumed."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from docs.dryfire.holder_pinhole import run as P

HERE = Path(__file__).resolve().parent
P.OUT = HERE / "hole.json"
# along each limb, the rear lift with it. dry_ring: nine dry fires in ten on the riser's spring at the likely 2 % damping (docs/dryfire/swing/posts/gives.json `free`); lift as in HOLDER-PINHOLE's dry fire
LOADS = {"dry_ring": (2689.0, 156.7)}
if (HERE / "loads.json").is_file():
    LOADS |= {k: tuple(v) for k, v in json.loads((HERE / "loads.json").read_text(encoding="utf-8")).get("hole_cases", {}).items()}
TAIL = ":mu50:snug:7075"


def main() -> None:
    real = P.M.FT.holder_load
    P.M.FT.holder_load = lambda s: dict(axial_N=LOADS[s][0], rear_N=LOADS[s][1]) if s in LOADS else real(s)
    P.R.LOADS |= {k: k for k in LOADS}
    sys.argv[1:] = [f"{a.split(':')[0]}:2600:p10fin:{a.split(':')[1]}{TAIL}" for a in sys.argv[1:]]
    P.main()


if __name__ == "__main__":
    main()
