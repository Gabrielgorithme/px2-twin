"""RISER-FLAT: hand sums for the front limb holder's two M4 (python -m docs.riser_flat.front). Hand calculation on simulated cushion loads; preload, thread share assumed."""
import json
import math
from pathlib import Path

CUSHION = {"soft rubber (25 MPa)": 203.0, "middle (50 MPa)": 399.0, "hardest (100 MPa)": 777.0}     # N per limb at full draw, docs/handoffs/FE-RISER.md sections 2 and 5; the rubber is not measured
AHEAD, REAR = 4.0, 4.49        # mm from the cushions' middle to each screw, and from the rear screw to the holder's rear end (25 December export)
PRE = (2690.0, 4100.0)         # N, one M4 at 2.4 N.m, both ends of the friction range (HOLDER-THREAD)
ENG = 4.0                      # mm of thread in the riser: M4x8 through 4 mm of holder
rows = {}
for name, p in CUSHION.items():
    one = 2 * p * (AHEAD + REAR) / REAR
    rows[name] = dict(both_clamp_N=p, rear_one_alone_N=round(one), margin_both=round(PRE[0] / p, 1), margin_alone=round(PRE[0] / one, 2))
area = math.pi * 4.0 * ENG * 0.75
out = dict(per_screw=rows, thread_shear_MPa=round((PRE[1] + 0.2 * 777) / area), thread_u=round((PRE[1] + 0.2 * 777) / area / (460 / 3**0.5), 2), label="hand calculation")
Path(__file__).with_name("front.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(out, indent=1))
