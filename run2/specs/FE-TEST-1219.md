# FE-TEST-1219: tools/fe/test_fe.py red since LIMB-TWIN, mid-plate masking test and TriggerReleaseBlock (coordinator 12-19)

## Why
`tools/fe/test_fe.py` has been red on main since LIMB-TWIN's 12-17 fields. Nobody saw it: the background full suite
collects only pyproject's `testpaths` (`px2_twin`, `tests`), so a test under `tools/` runs only as a task's targeted
test. MAINRED-1219 found it (its handoff, section "tools/fe/test_fe.py: red on main, not from this task", and
`docs/cards/MAINRED-1219_fetest.png`) and fixed one of the causes there (the cam dry-fire interpolation). The
coordinator merged MAINRED-1219 without the rest (option (a) of its card, 12-19 18:35). Three causes are left:

1. `test_twin_not_converged_masking_and_manifest_staleness` maps the 12-07 MidPlateV2 study `0be9d9e03202f3f8`
   (its log says `mesh_set: px2_2026-12-07_final`) onto the default mesh set, which LIMB-TWIN moved to the 12-17
   plate. The display-mesh self-check stops it, rightly (FE corner 1.11 mm off the twin surface, limit 0.1 mm).
2. `test_fe_field_demo_export`, TriggerReleaseBlock `L2_latched_600N_mu030_O1_D2`: 6 matching points, needs 20.
   The part was re-placed by `rotate_B` (b5ae3fe4), so few twin vertices still sit within 1 um of an FE node.
   The 6 that do agree within 0.01 %, median vertex-to-FE 0.000 mm, peak check true.
3. `test_fe_field_demo_export`, Sear `L2_latched_600N_mu030_4140`: 0 matching points. The field is FE-TRIG's solve
   of the old CAD-D2 sear on SEAR-BUSH's reshaped sear. It needs a re-solve on SEAR-CAD's sear: that is
   **FE-SEAR-1219** (deps SEAR-CAD), **not this task**.

## Job
### 1. Mid-plate masking test: point it at its solve's mesh set (housekeeping test edit)
In `tools/fe/test_fe.py::test_twin_not_converged_masking_and_manifest_staleness` only, add
`mesh_set="px2_2026-12-07_final"` to its `twin.part_mesh(...)` call, its two `map_to_twin(...)` calls and its four
`export_all(...)` calls. Change nothing else: no assertion, tolerance, distance rule or other test. MAINRED-1219's builder
ran a scratch copy with exactly this change, and it passed with no check changed.

This is a housekeeping test edit, like "a renamed data set": the study was solved on that mesh set, and the test
checks masking and staleness, not which plate is current. Gabriel 12-12: "You can change stuff like that if it
doesn't change the safety/intent of the project". Put that quote in a comment next to the edit and in the handoff.
If the edit needs anything beyond the mesh-set argument to pass, stop and park needs_human with the numbers.

### 2. TriggerReleaseBlock field: make it pass on the current mesh, never loosen the check
The test's own rule (DESIGN_LOCK 3, `run2/lock/2_build.md`, Gabriel 12-08) accepts an `"approximate"` tag only "by
Gabriel's decision for that field". No such decision exists for TriggerReleaseBlock, so **do not tag it**. Instead:
- Re-export the field on the current mesh (`px2_2026-12-17`) if a solve at the current placement is in `fe_cache`, or
- re-solve FE-1212's block sub-model (`docs/fe/fe1212/trig_block_ball.py`, study
  `fe1212_trig_600_service_b14_block_hole`) on the current CAD placement through `tools/fe` (Winder, one solve,
  cached solves never relaunched, two-density convergence kept), then re-export it.
The field must then pass every assertion of `test_fe_field_demo_export` unchanged (>= 20 matching points, max
difference <= 5 %, peak checks), and `tests/test_fe_trig.py` must stay green. Report old -> new peak (simulated, MPa),
u against its allowable and the matching-point count. If the peak or u moves by more than 5 %, say so plainly first.
If no honest re-solve can give 20 matching points, park needs_human with the numbers and one cheap picture, asking in
Gabriel's template: "Are you okay for tagging the TriggerReleaseBlock stress map 'approximate' (6 matching points, all
within 0.01 %, after the part was turned slightly), for keeping it in the twin until <what>?"

### 3. Sear: not here
Leave the Sear field and its TEMPORARY flags alone (FE-SEAR-1219). Because the Sear field still fails
`test_fe_field_demo_export`, this task's targeted run leaves that one test out (`--deselect` in `tests`). This is
TEMPORARY, coordinator 12-19, under Gabriel's 12-16 temporary-measures rule. It is scoped to this task and ends with it.
FE-SEAR-1219 runs the whole file. To show that the field test fails **only** on the Sear field, run it once with a
scratch copy that skips only `data/fe_fields/Sear/` (never committed) and put the result in the handoff.

## Never
- Never change a tolerance, limit, distance rule, matching-point count or any test other than the one mesh-set edit
  in part 1.
- Never re-export or touch the other fields: list in the handoff any field file the change rewrote.

## Acceptance (also in QUEUE.json)
See the task's acceptance lines. Handoff: `docs/handoffs/FE-TEST-1219.md`, with one plain line per cause first and
`## Decisions`.
