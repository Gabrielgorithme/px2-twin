"""SCREW-HEADS: today's rear holder at the ringing dry fire on the finer mesh SHOT-RING dropped, to compare with rear_flush.py's ring rows.

    python -m docs.screws.rear_today [HS_<key>]   -> rear_today.json        with a key: reads that finished solve instead of solving again
SHOT-RING's own model and load (docs/ballistics/shot_ring/hole.py), nothing changed but the mesh and the file it writes."""
import sys
from pathlib import Path

from docs.ballistics.shot_ring import hole

CASE = "dry_ring:60LR20B20"

if __name__ == "__main__":
    hole.P.OUT = Path(__file__).with_name("rear_today.json")
    if sys.argv[1:]:
        key = sys.argv[1]
        hole.P.M.solve = lambda c, *a, **k: hole.P.M.saved(key, c["name"])
    sys.argv[1:] = [CASE]
    hole.main()
