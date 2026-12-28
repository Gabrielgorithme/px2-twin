# AXLE-PRESS-CHECK: CalculiX's answer on the clamp's pocket

Split from AXLE-PLAY (its handoff, "Next steps"; spec step 4). The pocket stresses that decided the 0.10 mm opening (63.9 MPa shot, 96.8 MPa dry fire, `docs/axle_play/press.json`) come from one solver.
Run `python -m docs.axle_play.crosscheck_one shot` and `... dry` on Winder. **Run them on the clamp Gabriel picked on 12-28: `docs/axle_cap_flush/closed_clamp.step` (one solid piece, no cap), with the 0.10 mm opening cut into its pocket**; the old capped shape only if you need it to explain a difference. Tell the coordinator the two client process IDs as soon as they are queued: they go first in line; do other checks meanwhile, and don't end the session just to wait less than 3 hours.
Within about 10 % (forces scaled as `mean_1mm_MPa` does): write both numbers in `docs/handoffs/AXLE-PRESS-CHECK.md`. Else find out why, and say whether the opening or the length changes.
Budget 1 agent-hour besides solving; needs_sw none; audit light.
