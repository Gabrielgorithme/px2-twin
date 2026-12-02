"""BAL-08 rework (audit BAL-08.2 F5): dump where the string bears on the nock in z, latch to brace, as computed by the
bolt plugin (StringAtNock, guide as drawn and walls cut), for bolt_bal03_moment.py.

    python docs/ballistics/bolt_string_offset_dump.py [preset] [out.csv]

Columns: travel of the nock from the latch (mm), string x, Ø5 axis z, string z band (lo, hi) with the guide as drawn
and with the walls cut. Offset = string z - axis z: positive above the axis (nose-down moment on the bolt).
Geometry: CAD reads and assumed nock dimensions (as the plugin). About 1 min on Winder.
"""
import sys

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import TwinEngine, load_preset
from px2_twin.sims.bolt.sim import SIM
from px2_twin.sims.draw_force.sim import SIM as DRAW
from px2_twin.sims.shot_energy.sim import SIM as SHOT

preset = sys.argv[1] if len(sys.argv) > 1 else "frozen_2026_11_29"
out = sys.argv[2] if len(sys.argv) > 2 else f"docs/ballistics/bolt_string_offset_{preset}.csv"
design, cad = load_preset(preset), load_snapshot()
df, _ = DRAW.run(design, cad, {})
lc = TwinEngine().run(design, cad, targets=["latch_contact"], preset_name=preset).sims["latch_contact"]
se, _ = SHOT.run(design, cad, {"draw_force": df, "latch_contact": lc})
res, _ = SIM.run(design, cad, {"draw_force": df, "latch_contact": lc, "shot_energy": se})
with open(out, "w", newline="\n") as f:
    f.write(f"# BAL-08 string at the nock, preset {preset}, Ø5 shaft (bolts_v1.json); "
            "offset = string z - axis z (+ above the axis); for another OD subtract (OD - 5)/2\n")
    f.write("travel_mm,string_x_B,axis_z_B,z_lo_drawn,z_hi_drawn,z_lo_cut,z_hi_cut\n")
    for q in res.string_at_nock:
        f.write(f"{q.stroke_mm:.4f},{q.string_x_B:.4f},{q.axis_z_B:.4f},{q.z_band_B[0]:.4f},{q.z_band_B[1]:.4f},"
                f"{q.z_band_walls_cut_B[0]:.4f},{q.z_band_walls_cut_B[1]:.4f}\n")
print(out, len(res.string_at_nock), "stations")
