"""CAD-RESYNC-MOUNT: the rear limb holder's joint with the bow latched, HOLDER-PINHOLE's slipping-joint model as it is (saved holder, 7075-T6, 10 x 12 pin as he
makes it, low end of the tightening); only the load is FIELDS-TODAY's latched_E40. Its dry fire and shot are already in docs/dryfire/holder_pinhole/results.json.

    python docs/cad/CAD-RESYNC-MOUNT/holder_latched.py      -> holder_latched.json     (Winder; cached)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from docs.dryfire.holder import run as R  # noqa: E402
from docs.dryfire.holder_pinhole import run as H  # noqa: E402

R.LOADS["latched"] = "latched_E40"
H.OUT = HERE / "holder_latched.json"
sys.argv = [sys.argv[0], "latched:2600:p10fin:100LR30:mu50:snug:7075"]
if __name__ == "__main__":
    H.main()
