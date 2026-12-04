# TWIN-1: established (audit round 1 passed, 2026-12-04)

- run_build('p2_pick') is the one-call twin of the Prototype 2 pick (cam D, 30x5 limbs, final trigger), reproducing STR-03 within 5.2e-7 rel and BAL-04 exactly (E_shot 15.0677 J nut-held); simulated; px2_twin/twin/build.py, data/twin/builds/p2_pick.json
- Twin seams on the pick: latch sim latched x -182.863 vs shot start -183.135 mm (E_shot -0.60 %), final nut kink 3.42-3.45 vs 3.5236 (-0.15 %), both 14.956 J (-0.74 %); simulated; docs/handoffs/TWIN-1.md
- Pick twin run time: 72.1 s cold, 1.3 s from scratch/twin_cache; measured on the MSI; docs/handoffs/TWIN-1.md
