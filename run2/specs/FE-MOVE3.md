# Spec for FE-MOVE3: moving loads on the outer plates, as on the mid plates

Added 2026-12-12 17:05 by the coordinator. Gabriel 12-12: "Outplates should have the moving loads same as midplates."

## Today
`SliderBody_OutPlateV2#1` and `MirrorSliderBody_OutPlateV2#1` carry one baked field (FE-COCK,
`latched_rear_stop_E40_cock`, 137.9 MPa at the rear slot flank, margin 2.00 on 276 MPa, one fixed pin position). The mid
plates carry moving influence lines: the pins' positions and loads come from the server for each sample
(`docs/handoffs/FE-MOVE.md`, `FE-MOVE2.md`, `px2_twin/web/3d/fe_moving.js`, `tools/fe/twin.py`).

## Do
1. Solve the unit-load stations along the outer plates' slots with FE-MOVE2's method (one factorisation, batched
   right-hand sides, its station spacing and refined mesh at the slot ends), on the 12-12 CAD shape. The mirror plate
   shares the files if the shapes are still exact mirrors.
2. Also carry the loads that do not move along a slot: the lever pivot (half of the pivot reaction per side, the plate's
   largest load), the trigger, sear and nut pins. Each scales with its own solved load per sample. If the format cannot
   combine fixed and moving loads, extend it.
3. Load share between mid and outer plates: the mid plates use 1.0 of their side's pin load and the outer plates 0.5, both
   bounds. Derive a share from the solved stiffnesses of the two plates if the solves make it cheap, report it, and keep
   the bounds for the margins. Never present the share as measured.
4. Checks: FE-MOVE2's slow-slide check at its unchanged limits (far field 0.03, peak 5 %); two densities at the peak; at
   the rear stop the moving field against FE-COCK's baked field.
5. Report the plate's highest stress over the whole cycle, where and when, with its margin. Report only, no resize.

## Rules
- **No test, budget, threshold or gate changed** (not authorised). A miss stops with `needs_human` and the table.
- Solves one at a time on this PC unless Gabriel has freed Winder (`fe_cache/_winder_queue/winder_away.json`). Never
  relaunch a cached solve. No SolidWorks.
- `test_perf.py` stays green: two more moving parts must fit the existing budgets.

## Acceptance
- The outer plates' colours follow the cocking like the mid plates'; the checks of item 4 as a table.
- `docs/handoffs/FE-MOVE3.md` with `## Decisions`.

## Start now, export after FE-1212 (coordinator 12-13 17:55)
Gabriel freed Winder until 12-15 17:00 and reminded us of this task ("There's also FE-MOVE 3"). The plates don't depend on
the cam, so start now and do the solves on Winder (the long part). FE-1212 is still rebuilding the twin mesh set
`px2_2026-12-12` in place for the new cam, which changes the GLB hashes the fields record. So: solve and check now. Merge
main and export or register the twin fields only after FE-1212 has merged (`git log main --oneline | grep "FE-1212"`). If
your solves are done before that, hand in with "continue" and a note saying so; don't export against the old GLB.
Touch no FE-1212 file.
