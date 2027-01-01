# CAD-RESYNC-KNOB: established (audit round 1 passed, 2027-01-01)

- Mass of the bow 2036.25 g (from CAD, not weighed), was 2094.78 g; docs/handoffs/CAD-RESYNC-KNOB.md
- Cable as drawn in the twin is at most 0.001 mm inside the knob through the whole cycle, both sides (simulated, read from the scene); px2_twin/web/3d/test_knob_cable.py holds the 0.1 mm limit in the timeline
- Worst u in a dry fire without arm ringing: knob 0.80, bar 0.78, knob screw 0.57 (simulated); docs/cad/CAD-RESYNC-KNOB/effort_src.json

## Superseded: do not use any more

- Bow mass 2094.78 g
- Knob u 0.56 shot / 0.63 dry fire (M8 shoulder-screw mount)
- Drawn cable 2.36 mm inside the knob (checks/string_clearance.py, 12-26)
