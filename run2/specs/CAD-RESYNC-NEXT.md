# CAD-RESYNC-NEXT: the twin, its meshes and the CAD reference match his CAD after this round of saves

## Why
His Tensioner fillet (saved 12-21 19:49), KNOB-M6X20-CAD and possibly TRIG-SELFHOLD (trigger shape) change the CAD; stale geometry fed a day of reviews on 12-18. TRIG-STOP-TRIM (approved 12-21) trims both trigger halves too.

## Inputs to use, not re-derive
- Method and files: `docs/handoffs/CAD-RESYNC-1220.md` (mesh id, trigger packs, `cad_sim_deps`), `docs/cad/CAD_SYNC.md`.
- `data/cad_sync/reference.json` and the six open refusals: the coordinator runs the accept list of that handoff before this task.

## Lock lines
`run2/lock/6_solidworks.md` ("Sim outlines from the CAD"); DESIGN_LOCK "CAD read-back first".

## Files
- Read: his CAD, read-only
- Change: `OneDrive\PX2\STEP\` (step 2b only), `data/meshes/px2_<read date>/` (new id), `data/cad_sync/`, `data/twin/builds/p2_sized.json` (mesh id), `p2_pick_latch_spec.json` and the sear row of the part map (step 3 only), re-baked packs, `docs/cad/CAD-RESYNC-NEXT/`, `docs/handoffs/CAD-RESYNC-NEXT.md`
- Must not change: any CAD file; older mesh sets; `reference.json` accepts (write the commands, don't run them)

## Numeric rules
- Ledger #13
- Ledger #19, guideline

## Steps
1. Read his CAD: changed files against the 12-21 read, with what changed. A change nobody listed is named first. Output: table.
2. Export STEP and meshes under a new id; volumes within 0.01 % of SolidWorks. Point p2_sized at it.
2b. Machining STEPs: for every part whose CAD is newer than its file in `OneDrive\PX2\STEP`, move the old file to `STEP\_archive\<date>\` and export the new one (known stale: Tensioner 12-04, HandleLeft and HandleRight 12-11; also check the trigger release block, trigger halves, right carriage plate, liner, knob screws). An old handle and the new Tensioner overlap by 0.08 mm, so a stale file is a wrong part. Output: part, old date, new date, volume against SolidWorks.
3. Apply the whole build-spec table of `docs/handoffs/TRIG-SELFHOLD.md` in one step (block face R4.0 and its centre, `FACE_R_MM`, the `cheek_strip()` step in `cad_contact.py`, the sear turned 3.08 deg, sear and nut stops; without `cheek_strip()` the exact roller contact drops out unseen and the pull reads 1.3 N too high) after checking them on the new meshes, shown old -> new. Re-derive what `px2_twin.cad_stale` lists as behind; re-bake the trigger packs if a trigger file changed. Output: cad_stale before and after.
4. Measure the trigger over-travel margin on the new meshes (was 0.74 deg). Output: deg and mm.

- Also: `data/cad_exports/tools/build_cad11.py:432` has `fc[0] == "cone" or True`: make that PlateSliderV3_M countersink check real, break it once to show it fails, and confirm the extra faces on the _M plate are the countersink and PLATE-ROUNDS-CAD's two rounds.

## Done when
`cad_stale` shows no live row behind the CAD except the reference row waiting on accepts; the twin shows the new parts; accept commands written and checked on a copy.

## Size and budget
- Size: 2 agent-hours.
- Test budget: 30 min.
- Memory class: heavy
- needs_sw: read (measure and export; saves nothing)
- Audit tier hint: full

## Depends on
- BOLTGUIDE-WALLS: the new `BoltGuide` shape is taken in here too. It never blocks this task (lock 6): if the link is dropped, note the guide as still to sync.
- KNOB-M6X20-CAD, TRIG-SELFHOLD, TRIG-STOP-TRIM: reads the CAD those tasks save. `M6x16 Countersunk` left his CAD and `M6x20 Countersunk` is new: accept both with the command in `docs/handoffs/KNOB-M6X20-CAD.md`.

## Out of scope; stop and park if
His CAD changes during the read, or an unlisted change touches a stressed part: finish the read, then park with the list.
