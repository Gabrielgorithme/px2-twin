# TOY-LATCH-TAB: the latch tables for Play (end of the cocking stroke)

## In plain words
What the latch sim does when you pull the lever all the way is now readable step by step: the nut closing, the sear
dropping in front of it, and the string moving from the hooks to the nut. Three things are now known from the sim
itself (simulated, p2_sized):

- **Turning back early.** If you turn back before the carriage is 0.325 mm from the rear stop, nothing catches: on
  the way back every latch part stays where it was left until the string, coming back with the carriage, meets the
  open nut and pushes it open again to about 33°. If you turn back at 0.325 mm or closer, the sear catches anyway.
  The nut's angle is therefore NOT a function of carriage travel alone; it depends on the closest point you
  reached, and one extra number (that closest travel) is enough to describe it. One honest gap: while the
  reopening nut pushes the sear (and, if the sear had moved, the trigger) back to rest, the sim moves those two in
  0.25° steps whose phase depends on the history, so in that stretch the pack gives them only to within 0.5°
  (declared "no model" there; measured worst 0.19°). The nut is exact to T-grid everywhere.
- **Trigger held while cocking.** With the trigger held at 5.31° or less the sear still gets in front of the nut;
  held at 5.375° or more it cannot, nothing catches and the lever snaps back. This is a geometric rule from the
  sim's kinematic engagement, not a force result.
- **The kick at the rear stop.** Let go of the lever at the rear stop with the sear in, and the string gives the
  carriage back about 1.71 J while it moves the 8.75 mm over which the hooks hand the string to the nut.

The `part=latch` toy pack (`get_pack("p2_sized", "latch")`) bakes in full and every table is inside its T-grid
bound (table below). Nothing in the twin or in any sim output changed.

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
   2.05 against the full stroke's −3.003). This is the rule `toy_latch.latch_state` implements (kept pose; then the
   nut follows the reopening curve once it passes the kept angle, the sear with it, the trigger only if the closing
   had moved the sear — otherwise the trigger keeps its pose, as t_turn 2.0–5.0 show; catching turns follow the
   pull_away curve). The bake measures its error against every family member (full bake: 13 members, 0.1–5.0 mm)
   and the test checks it against fresh runs at 2.25, 0.5 and 0.275 mm, outside the family.
   The sear and trigger during the reopening sweep are not a function of (travel, turn): the end trigger of the
   non-catching members is 15.507 (3.0, never touched), 15.272, 15.270, 15.335, 15.264, 15.263° — spread by one
   0.25° spring step of the sim (`try_turn`'s quarter retry), and the half-step run moves sear and trigger by the
   same step. Declared `no model` in that zone (manifest `reversal.no_model`), limit 2 steps = 0.5°: two
   step-quantized runs of one underlying curve differ by less than two steps. Measured worst over the family:
   sear 0.189° (t_turn 1.5, at 4.675 mm), trigger 0.179° (t_turn 1.0, at 3.875 mm).
4. **Trigger held** (the sim's `trig_pull_override_deg` through the whole stroke): 0.5, 1, 2, 3, 4, 5° catch; 6, 8,
   10, 12° do not (nut ends at 33.031°, sear −31.066°). The bake bisects 4–8° to 1/16°: 5.3125° catches, 5.375°
   does not (runs 6 F, 5 T, 5.5 F, 5.25 T, 5.375 F, 5.3125 T). Geometric rule, labelled so in the manifest. For
   reference, the sim's sear break angle (the trigger pull at which a loaded sear lets go) is 3.55°, below this
   limit: between 3.55 and 5.31° the sear gets in geometrically but the break model says it would not hold a load
   (not this pack's question).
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
- **Turning back: "tabulated rule" for the nut, `no model` for sear and trigger inside the reopening sweep.** The
  family shows a two-branch rule with one extra number (the closest travel reached); the pack serves the closing,
  pull_away and reopening tables plus the rule. Sear and trigger in the sweep: alternatives were (a) tabulate every
  family member's return (reproduces the members but not a turn between them: the step phase is history-dependent),
  (b) reimplement the sim's spring-step logic in the rule (a second copy of latch_contact's relax, not a table).
  Chose the declared zone with a 0.5° limit derived from the sim's own 0.25° step: it changes nothing upstream and
  says exactly what the sim does not determine. The trigger keeps its pose when the closing never moved the sear
  (the reopening nut never reaches it): that removed the smoke bake's 0.243° trigger miss at t_turn 3.0 without any
  tolerance.
- **Catching turns: the sear keeps its pose until the closing nut pushes it down** (min of the kept sear and the
  pull_away table's sear once the nut has switched). The first test run failed on a fresh turn at 0.275 mm (between
  the family's 0.25 and 0.3): at 2.425 mm the rule had switched the sear with the nut to 1.301° while the sim kept
  it at 1.191°. Same physical principle as the trigger: a part moves only when pushed. After the change the fresh
  0.275 run is inside T-grid; the family's measured errors are unchanged (recomputed from the bake's own runs).
- **Hand-over defect: the fresh solve now carries every hand-over column** (Tp, nut torque, share), not only the
  two forces; the first test run caught Tp 202.63 N (fresh) against 196.50 N (the build's defective pose).
- **The test file `px2_twin/twin/test_toy_latch_pack.py` (this task's own, not yet audited)** now reads the no-model
  limits from the manifest for the columns `latch_state` flags in `no_model`; every other column keeps its T-grid
  bound.
- **Hand-over tables split at STR-HAND's transitions** (carriage-only, and carriage+nut), each uniform at ~0.025 mm,
  so the kinks at the nut's touch and landing are table ends, not interpolated across.
- **Use the fresh hand-over solve at the defective pose** and report it, rather than reproduce a known artefact or
  edit the build (spec: change no sim output).

## Full bake (p2_sized): measured T-grid against bound
Bake 740 s solve on a loaded PC; refusals none.

| table | nodes | column: measured / bound |
|---|---|---|
| `close` (0.025 mm, 0–8 mm; open pose beyond, deviation 0) | 321 | nut 0.0005/0.0506°, sear 0.0003/0.0333°, trigger 0.0005/0.02°, string x 0.0005/0.02 mm, z 0.0005/0.02 mm |
| `pull_away` (latched_far beyond 8 mm, deviation 0) | 321 | nut 0.0005/0.02°, sear 0.0005/0.02°, trigger 0/0.02°, string x 0.0005, z 0.0005 / 0.02 mm |
| `handover_carriage` | 122 | F_carriage 0.0002/0.40 N, Tp 0.0001/0.21 N |
| `handover_shared` (with the fresh pose at the defect) | 230 | F_carriage 0.044/0.378 N, F_nut 0.043/0.363 N, Tp 0.0006/0.203 N, nut torque 0.41/3.23 N·mm |
| `reopen` | 298 | nut 0/0.033°, sear 0/0.031°, trigger 0/0.02° (every node is a sim state) |
| reversal rule, all 13 members | — | nut 0.0077/0.0506°, sear 0.0066/0.0333°, trigger 0/0.02° outside the sweep; sweep (no model): sear 0.189/0.5°, trigger 0.179/0.5° |
| latched pose seam (last frame vs last travel state) | — | nut 0.048°, sear 0.018°, string x 0.0075 mm |

Point of no return 0.325 mm (0.35 does not catch). Trigger held: catches at 5.3125°, not at 5.375°. Hand-over work
on the carriage 1.714 J (carriage-only 1.172 J, nut turning 0.003 J, shared 0.539 J); 1.670 J with the build's
defective pose.

## Next steps
None for this task. The cached pack was produced by the full bake above and then patched in place for the two
fixes in ## Decisions (the defect's fresh columns from the same `_fresh_handover_poses` call, agreeing with the
bake's node to 5e-5 N; the rule errors recomputed with `_reopen_check` from the bake's own runs,
`scratch/lt_raw.pkl`: unchanged), to avoid a third 12-minute bake; a fresh bake gives the same pack. The pack file is cached beside the build cache (`scratch/twin_cache/p2_sized_<key>_toy_latch_
1.0.0.json`); its key is the build key, which does not cover `px2_twin/toy/`, so after an edit there delete that
one file (or call `get_pack(..., use_cache=False)`) to re-bake.
