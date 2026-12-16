# TOY-LEVER-REF: established (audit round 1 passed, 2026-12-15)

- Lever released from full draw (134 deg), p2_sized: catch in 29.2 ms (25.7-33.6), grip speed 24.0 m/s (21.1-27.2), lever-chain energy 12.2 J (10.3-14.0) over mu 0.1-0.3 and inertia x0.9-1.1; simulated (reduced model, CAD inertias assumed); docs/handoffs/TOY-LEVER-REF.md, toy pack part=lever release_band
- The rigid-string lever reduction is within 0.14 % (arrival time) and 0.42 % (energy) of shot_dynamics' elastic-string equations with the lever's referred mass on the nock, so no string elasticity is needed in Play's lever; simulated; toy pack part=lever elastic_check
- The lever returns by itself from every angle for mu 0.1/0.2/0.3: smallest net return torque 0.0034/0.0028/0.0023 N m at 32.1 deg (just above the catch); simulated; toy pack part=lever no_self_lock

## Superseded: do not use any more

- Planner's lever estimate from full draw (24.7-31.2 ms, 20.2-25.5 m/s, 8.5-13.6 J, hand-lumped inertias) -> 29.2 ms, 24.0 m/s, 12.2 J nominal with CAD inertias and returning-sense friction (docs/handoffs/TOY-LEVER-REF.md)
- TOY_PLAN prototype's smallest net return torque 0.05 N m at 32.6 deg (mu 0.2, return friction = pull friction) -> 0.0028 N m at 32.1 deg on the returning-sense tables
