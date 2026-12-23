# DRYFIRE-GAINS: established (audit round 1 passed, 2026-12-23)

- Cam axle to limb centre plane is 7.85 mm in the CAD (was 7.75); brace and draw move 0.006 mm, peak pull +1.1 N, simulated at limb E 35; docs/dryfire/gains/clamp_shift_bow.json
- LimbClamp has two configurations, Default (upper clamps) and Lower (lower clamps, also used through SDSliderTest/MirrorLimbClamp1); a dimension edit must set both, read from CAD; docs/cad/DRYFIRE-GAINS/CHANGE_LOG.md

## Superseded: do not use any more

- Limb clamp slot face over the axle bore 468 MPa, u 1.02 (DRYFIRE-GAINS-DRAFT) -> 449 MPa, u 0.98
- Cam axle to limb centre plane 7.75 mm -> 7.85 mm in the CAD
- Limb clamp slot face over the axle bore 449 MPa, u 0.98 (this task, axle's inner end held to ground; its wall by the slot, 433-437 MPa, has the same fault) -> 484-504 MPa at 460 yield, up to 0.20 % permanent strain at a node, about 0.3 mm deep (CLAMP-BORE, axle's end free)
