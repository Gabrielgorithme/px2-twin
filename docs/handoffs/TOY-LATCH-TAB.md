# TOY-LATCH-TAB: the latch tables for Play (end of the cocking stroke) — first session, to be continued

## In plain words
What the latch sim does when you pull the lever all the way is now readable step by step: the nut closing, the sear
dropping in front of it, and the string moving from the hooks to the nut. Three things are now known from the sim
itself (simulated, p2_sized):

- **Turning back early.** If you turn back before the carriage is 0.325 mm from the rear stop, nothing catches: on
  the way back every latch part stays where it was left until the string, coming back with the carriage, meets the
  open nut and pushes it open again to about 33°. If you turn back at 0.325 mm or closer, the sear catches anyway.
  The nut's angle is therefore NOT a function of carriage travel alone; it depends on the closest point you
  reached, and one extra number (that closest travel) is enough to describe it.
- **Trigger held while cocking.** With the trigger held at 5° or less the sear still gets in front of the nut; held
  at 6° or more it cannot, nothing catches and the lever snaps back. This is a geometric rule from the sim's
  kinematic engagement, not a force result.
- **The kick at the rear stop.** Let go of the lever at the rear stop with the sear in, and the string gives the
  carriage back about 1.71 J while it moves the 8.75 mm over which the hooks hand the string to the nut.

The code that turns all of this into the `part=latch` toy pack runs end to end (a reduced smoke bake: 3 reversal
runs instead of 11, held-trigger bisection to 0.5°). The full bake and the test run are left for the next session
(commands below): the PC was heavily loaded and the first full bake was stopped at the 10-minute background limit. Nothing in the twin or in any sim output changed.

## Event table (p2_sized, simulated; travel = rear-pin x − rear stop −183.52, lever angle by TOY-TAB's closure)

| event | travel (mm) | lever angle (deg) |
|---|---|---|
| closing: the closer bushing meets the nut, the nut starts to close (46°) | 5.600 | 128.247 |
| closing: nut passes 0° (between the 0.350 and 0.325 steps) | 0.332 | 138.876 |
| closing: point of no return (a turn-back from here still catches; 0.350 does not; sim's 0.025 mm lattice) | 0.325 | 138.893 |
| closing: sear at its +2° stop in front of the nut | 0.225 | 139.135 |
| rear stop | 0.000 | 139.689 |
| pull-away: string held by the nut (latch_contact's own 2D flag) | 1.725 | 135.691 |
| pull-away: sear holds the nut, the catch (latch_contact `latch_t_mm`) | 2.575 | 133.900 |
| pull-away: hand-over starts, nut meets the cord (STR-HAND) | 3.016 | 133.010 |
| pull-away: nut lands on the sear (STR-HAND) | 3.024 | 132.995 |
| pull-away: hand-over ends, teeth leave the cord (STR-HAND) | 8.746 | 123.253 |
| end of latch_contact's pull-away (latched) | 40.000 | 93.074 |

The two models disagree on when the string reaches the nut (1.725 mm in latch_contact's 2D string point, 3.016 mm
in STR-HAND's string statics); the pack keeps both, each labelled with its model.

## What was established (evidence)

1. **The recorder reproduces the build's frames.** `px2_twin/toy/latch_trace.py` runs the sim object latch_contact
   builds (`_build_latch_cfg`, `_LatchSim`) with its own `move_to` / `relax` and records the state after every
   travel step (0.025 mm near the stop). Against every approach, rear_stop and pull_away travel frame of the build:
   nut 0, sear 0, trigger 0.0005°, string x/z 0, rear pin 1e-13 mm (frame rounding only). The one exception is the
   last pull_away frame, auto_test's contact-constrained latched pose (not a travel step): nut 0.048° and sear
   0.018° from the last travel state (nut bound 0.051°, sear 0.033°: inside T-grid; served as `latched_pose` with
   that seam).
2. **The closer bushing is the contact that closes the nut** (sim's own `_bush_gap`/`_deepest`): gap 0.32 mm at
   6.0 mm travel, 0.0005 at 5.5, then within ±0.005 mm (the relax tolerance) all the way to the stop; the closer rod
   inside it stays 1.18–1.30 mm away.
3. **Reversal family** (approach to t_turn, then back to 40 mm; same sim): t_turn 5.0, 4.0, 3.0, 2.0, 1.5, 1.0, 0.6,
   0.4 do not catch; 0.3, 0.25, 0.2, 0.1 catch. In every run all three parts keep their turn pose on the way back
   (exactly, to the printed 0.001°) until the string meets the nut (at 2.65 mm for t_turn 0.4 up to 7.1 mm for 3.0);
   from there the nut is pushed open along one curve and ends at 33.031–33.035° (t_turn ≤ 3.0; 4.0 and 5.0 stay at
   36.069 and 42.411°, above that curve). At 9.25 mm every run reads 32.785–32.786°. Catching runs follow the
   pull_away curve once it passes their kept nut angle (t_turn 0.1: kept −3.122° until 1.975 mm, then −3.005 at
   2.05 against the full stroke's −3.003). This is the rule `toy_latch.latch_state` implements (kept pose, then the
   reopening curve or the pull_away curve, whichever has the larger nut angle); the bake measures its error against
   every family member and the test checks it against fresh runs at turn travels outside the family.
4. **Trigger held** (the sim's `trig_pull_override_deg` through the whole stroke): 0.5, 1, 2, 3, 4, 5° catch; 6, 8,
   10, 12° do not (nut ends at 33.031°, sear −31.066°). The bake bisects 4–8° to 1/16°.
5. **Hand-over work on the carriage**: ∫ F_carriage d(xR) from the rear stop to the teeth release = 1.714 J
   (simulated, STR-HAND statics; slot friction not deducted). With the build table as stored: 1.670 J (see 6).
6. **A defect in the build's hand-over table.** The pose exactly at the nut landing (rear pin −180.4964) is stored as
   phase `nut` with F_carriage 0 and F_nut 363.38 N between carriage-held poses (377.73 N at −180.504, 326.0 N at
   −180.27). A fresh `HandoverModel.pose` there gives carriage+nut, 378.007 / 0.004 N, and −180.49 gives
   376.47 / 1.50 N: a sweep artefact, not physics. The timeline plays this as a one-pose dip of the carriage force
   to 0. The pack uses the fresh solve and lists the defect in `manifest.handover.build_pose_defects`; it does not
   change the build.
7. **Seam with TOY-TAB**: string force at the rear stop 399.17 N in the cocking pack (hooks curve) against 399.89 N
   in the hand-over table (0.72 N, above the 0.40 N T-grid bound): reported as a seam, two models.
8. **The sim's own resolution** (sensitivity, not T-grid): the same stroke at half the travel step (0.0125 mm)
   moves the nut by up to 0.045°, the sear by 0.22° and the trigger by 0.25° — the sear and trigger move in 0.25°
   nudges while the nut pushes them. The pack reproduces the build's run; this spread is the sim's, stated here.

## Decisions
- **Record the sim's states rather than interpolate its frames.** The recorder wraps the instance's `relax` and calls
  the original (test: same end state with and without it), so every table node is a state of latch_contact itself,
  including between the build's 0.05/0.15 mm frames. Alternative (resample the 255 frames) rejected: it would hide
  what the sim does between frames and could not support the reversal runs.
- **Bake code in a new package `px2_twin/toy/`, not `px2_twin/twin/`.** `build._code_fingerprint` hashes every .py
  under core/twin/sims/effort, so each edit there re-keys every build cache (a 10-minute rebuild of p2_sized on this
  PC; it cost this session two rebuilds). Registration: `toy_latch` puts `latch` into `toy_pack.BAKERS` on import;
  the server endpoint imports it. `toy_pack.py` is unchanged.
- **Turning back: "tabulated rule", not `no model`.** The family shows a two-branch rule with one extra number (the
  closest travel reached); the pack serves the closing, pull_away and reopening tables plus the rule.
- **Hand-over tables split at STR-HAND's transitions** (carriage-only, and carriage+nut), each uniform at ~0.025 mm,
  so the kinks at the nut's touch and landing are table ends, not interpolated across.
- **Use the fresh hand-over solve at the defective pose** and report it, rather than reproduce a known artefact or
  edit the build (spec: change no sim output).

## Smoke bake (reduced family, p2_sized): measured T-grid against bound
- `close` 321 nodes (0.025 mm, 0–8 mm): nut 0.0005/0.0506°, sear 0.0003/0.0333°, trigger 0.0005/0.02°, string x/z
  0.0005/0.02 mm against every build frame; far poses (t > 8 mm) constant, deviation 0.
- `pull_away` 321 nodes: nut 0.0005/0.02°, sear 0.0005/0.02°, trigger 0/0.02°, string 0.0005/0.02 mm.
- `handover_carriage` 122 nodes: F_carriage 0.0002/0.40 N, Tp 0.0001/0.21 N.
- `handover_shared` 230 nodes: REFUSED in the smoke bake (2.35 N at −180.27) because the defect fix evaluated the
  fresh pose exactly at the landing x, where the model itself returns the nut-only branch; fixed after the smoke bake
  (`FRESH_DX_MM`, re-solve 1e-4 mm inside the phase, as the probe that gave 378.007 N), not yet re-baked.
- Reversal rule against every family member: nut 0.008/0.051°, sear 0.016/0.033° (within T-grid); **trigger
  0.243/0.02° (over T-grid)** at t_turn 3.0, travel 7.2 mm: in the reopening run the trigger was nudged to 15.264°,
  in the t_turn 3.0 run it stayed at 15.507°. This is the sim's own 0.25° nudge resolution (the half-step run moves
  the trigger by 0.25° too). Open: either a rule that keeps the sear and trigger until the reopening nut actually
  sweeps them, or declare the trigger `no model` in the reversal zone with that 0.25° limit.
- Point of no return 0.325 mm (0.35 does not catch). Trigger held: catches at 5.0°, not at 5.5° (reduced
  bisection; earlier runs: 5 catches, 6 does not).
- Hand-over work with the build's defective pose: 1.670 J; with the corrected pose (hand computation): 1.714 J.

## Next steps
Done and committed: `px2_twin/toy/latch_trace.py`, `px2_twin/toy/toy_latch.py` (bake, `latch_state`),
`px2_twin/twin/test_toy_latch_pack.py`, server registration. Not done: one complete bake, the test run, the
pack's measured T-grid table in this handoff, the 0.325/0.35/0.375 point-of-no-return runs (the bake does them).

1. Build cache: the new test file changed the code fingerprint, so p2_sized rebuilds once (~600 s CPU). Run it in
   the background with a long timeout and a log:
   `PYTHONPATH=. python -u -c "from px2_twin.twin.build import run_build; run_build('p2_sized'); from px2_twin.twin.toy_pack import get_pack; get_pack('p2_sized','cocking')"`
2. Debug bake (about 25 sim runs of ~7 s CPU each, plus 1–2 hand-over solves of ~30 s): `scratch/lt_bake.py`
   (prints events, manifest, every table's measured/bound, refusals) — run with `run_in_background` and a timeout
   above 600 s. Fix what it shows (the code has not run end to end yet), then write the T-grid table here.
3. `python -m pytest tests/test_line_endings.py px2_twin/twin/test_toy_latch_pack.py px2_twin/twin/test_toy_pack.py`.
4. Evidence files of this session (scratch, not committed): `scratch/lt_exp_p2_sized.json` (base, half-step,
   reversal family, held-trigger runs), `scratch/lt_full_p2_sized.json`.
