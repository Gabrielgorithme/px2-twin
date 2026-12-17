# LIMB-TWIN: the twin's limbs follow the new limb shape; remove the temporary limb exemption (coordinator 12-17, LIMB-PATH card)

## Why
LIMB-PATH (12-17) drew the limbs from STR-REPOSE's crown + TPU-pad simulation. The twin's limb stress colours and its
limb position check still use FE-LIMB's `twin_pose_centreline` (rigid clamp, p2_pick), which sits up to 1.08 mm off the
new line (s 104). Two simulations disagree, so the check would read 3.58 mm against its 3.5 mm bound. The bound is not
to be loosened (Gabriel's rule: scientifically honest).

Coordinator decision on LIMB-PATH's card, under Gabriel's 12-16 standing OK on temporary test measures:
- **(b) now:** TWIN-MESH's re-centred limb check stays, labelled TEMPORARY, bound unchanged at 3.5 mm.
- **(a) this task:** re-solve the twin's limb fields on the crown + TPU root, then remove the temporary check. This task
  owns removing it (it took the job over from LIMB-PATH; TWIN-REVIEW-FIX's cam exemptions are not this task's).

## Steps
1. **Register the other tasks' CAD changes in `data/cad_sync/reference.json`.** About 30 parts that the CAD read
   refuses (docs/handoffs/LIMB-PATH.md decision 11): TriggerLeft/Right, TriggerPlunger/Spring, SafetyStopBolt,
   DetentWire gone, EccentricBush, Sear/SearNeedle/SearRoller, slider plates and PlateArm (6061 → 7075),
   LimbClampSpacer (PLA → POM), NutV2 rotation, M2 Washer.
   - Accept each one only against the handoff of the task that changed it (TRIG-STOCK, SEAR-BUSH, PINS-SIMPLE,
     PLATES-7075 or whichever it was), citing it.
   - **NutV2:** the D2 nut is frozen. Check that its change is only a placement or mate value and not geometry. If its
     geometry changed, stop and park with the numbers.
   - A part no handoff explains is not accepted: list it and park.
2. **Refresh the twin limb mesh:** `python -m tools.cad_sync cosmetic --record
   docs/limb_path/cad_sync_2026-12-17_limbpath.json --date 2026-12-17` (no SolidWorks), or a fresh read if that record
   is out of date.
3. **Re-solve FE-LIMB on the crown + TPU-pad root**, at STR-REPOSE's poses (`data/limb_path/str_repose_poses.json`),
   E37, today's Tensioner setting (0.71 mm take-up). Mesh-converged as FE-LIMB was. New `twin_pose_centreline` and
   fields on all four limbs. The twin shows the new strain (LIMB-PATH expects about 0.73 % at full draw instead of
   0.749 %, simulated: report the value you get, whatever it is).
   - The 0.77 % limb strain limit is unchanged. Any row it changes (bench sheet, margins, CUT-READY) is updated and
     listed old → new.
4. **Remove the temporary check:** `tests/test_fe_limb.py::test_fields_on_all_four_limbs` back to
   `place_on_centreline` on `twin_pose_centreline` (the pre-TWIN-MESH form, blob 93c35d9c), bound 3.5 mm, passing on
   the new fields. Remove every TEMPORARY label this exemption carried, and re-word FE-LIMB's caveat (LIMB-PATH
   decision 10).

## Done when
- The limb position check passes in its original form at 3.5 mm. `grep -i temporary` finds no limb exemption left.
- The twin's limb stress colours come from the crown + TPU simulation, labelled simulated, with the strain at full draw.
- The cad_sync reference holds every part of the newest read, each accepted one citing its task.
- Handoff with old → new numbers and ## Decisions. No CAD edit, no limit or bound changed.
