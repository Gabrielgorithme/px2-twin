# TWIN-SNAP: established (audit round 1 passed, 2026-12-08)

- Twin hand-over (p2_pick 250 gr, smooth answer, mesh px2_2026-12-07_final): the nut takes the string at sample 132, where the carriage's string seat passes the nut seat at x -183.12 mm; drawn string within 0.183 mm of the CAD rest point and at most 0.040 mm into a seat mesh (simulated; tools/twin_motion_check.py --handover, docs/handoffs/TWIN-SNAP.md)
- latch_contact's string point while the carriage holds the string is +0.88 mm in x and -0.69 mm in z from the carriage seat (1.83 mm into the CAR-W notch); its latched x -182.863 is 0.225 mm into the NutV2 groove, whereas the build's latched x -183.135 is 0.047 mm from it (simulated vs CAD mesh; docs/handoffs/TWIN-SNAP.md section 3)
- On the CAR-W carriage (px2_2026-12-07_final), at string height the cord bears on a tooth at |y| 3.9-5.9 (outer corner about R1.5), not at the |y| 10 outer face of STR-SEAT's sliders seat, whose face there is 14 mm further forward (from CAD mesh; docs/handoffs/TWIN-SNAP.md Decision 5)

## Superseded: do not use any more

- TWIN-SMOOTH: the latch.pull_away string jump of 6.99 mm left to TWIN-SNAP -> 0 (hand-over drawn continuously)
- TWIN-SMOOTH release -> launch string x mismatch of -0.268 mm -> 0 (release now held at the shot's latched point)
