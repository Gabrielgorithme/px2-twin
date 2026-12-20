# CAD-RESYNC-1220: one resync for SEAR-BACKER's saves and Gabriel's cam edit (coordinator 12-20, queue audit option B)

Added 2026-12-20 by the coordinator. Tier 2, `needs_sw`, size M. Procedure: `docs/cad/CAD-RESYNC.md` (read it first;
its rules hold here in full: Gabriel's CAD read-only, `reference.json` a reviewer's file, accept commands written for
the coordinator and never run, no guard, threshold or test weakened).

## Status: HELD until Gabriel's cam edit after CAM-FLOOR
- **Held until Gabriel's cam edit after CAM-FLOOR; one resync covers SEAR-BACKER + his cam edit.** Resyncing twice
  (once now for SEAR-BACKER, once after the cam) would bake every field twice on a mesh set that is stale an hour later.
- How it is held: `QUEUE.json` has no held flag (holds live in `state.json` through `run2.py hold`), so the task depends
  on **GAB-CAM-EDIT** (after CAM-FLOOR). Until 12-20 ~13:40 it was a manual placeholder for Gabriel's own edit; Gabriel
  then handed the edit to a worker ("If there's no reason have a worker do it", `run2/lock/2_build.md`), so it is now a
  `needs_sw` worker task (`run2/specs/GAB-CAM-EDIT.md`) that saves LeftCam and MirrorLeftCam from CAM-FLOOR's steps and
  writes their cad_sync commands. This task starts when it has merged; read its handoff and snapshot for "the cam save"
  below. If it parks and the cam ends up unchanged, the coordinator marks it done and the resync covers SEAR-BACKER
  alone (say so in the handoff).
- It also waits for SEAR-BACKER, FE-PLATES-1219 and HSS-FATIGUE to merge: it removes the TEMPORARY flags they leave,
  and if HSS-FATIGUE ends with a slot geometry fix Gabriel approves and a CAD task applies, that save is covered here too.
- **Also depends on SLOT-TBONE (coordinator 12-20 ~17:55).** Gabriel took HSS-FATIGUE's slot fix ("T-bone slot, judge on
  average (Recommended)", 12-20 ~17:50): SLOT-TBONE (`run2/specs/SLOT-TBONE.md`) saves the T-bone reliefs in
  SliderBody_MidPlateV2 Sketch19 (mirror following) and writes their cad_sync commands. This resync covers that save:
  read its handoff and snapshot with the cam save, and re-solve both MidPlateV2 on the T-bone slot. The slot edge is
  judged on average bearing (DESIGN_LOCK, 12-20 ~17:50); the peak is reported, not rated.
- It belongs to the next phase, not to tonight's cut list.

## Why (evidence, 12-20 ~11:00)
- `python -m px2_twin.cad_stale --json` (main, 12-20 10:53): `data/meshes/px2_2026-12-20`, `data/cad_sync/reference.json`
  and `docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-19.json` are stale against SliderBody_MidPlateV2,
  MirrorSliderBody_MidPlateV2, StopBlock98A, SearSpringSpacerA and SearSpringSpacerB, all saved by SEAR-BACKER
  (12-20 10:15-10:46).
- SEAR-BACKER's `cad_sync` was refused: `data/cad_sync/pending/2026-12-20_searbacker.pending.json` (on its branch
  `run2/SEAR-BACKER` until it merges): BackerBar7075 gone, BackerFlatHSS2x4 new (not yet in `data/cad_sim_deps.json`),
  M4x14 rotation 2.86e-02, SearNeedle placements moved 2.93 mm (the same move the closed `2026-12-20_resync1219` refusal
  showed: check whether the reference simply was not updated for them, and say), StopBlock98A.
- CAM-FLOOR ends with edit steps for Gabriel's LeftCam / MirrorLeftCam: his edit will make the cam rows stale again.

## Job
1. **Stale list first**: `python -m px2_twin.cad_stale --json` and `python -m tools.cad_sync pending` (save both).
   CAD read-back of every part in scope (SHA-256, mtime) against SEAR-BACKER's record
   (`data/cad_snapshots/2026-12-20_SEAR-BACKER.json`) and Gabriel's cam save; a difference no task explains is a
   `needs_human` card with one picture.
2. **Re-validate** what the open refusal(s) name (`2026-12-20_searbacker` and the one your own read writes), per
   `data/cad_sim_deps.json`: latch checks (TRIG-CHK1 at 517 / 600 N, the `test_chk1.py` path) with the new spacers and
   block, the M4x14 rotation, the SearNeedle placements, the cam rows the registry names for LeftCam. Cite SEAR-BACKER's
   or CAM-FLOOR's results where they were made on the same read-back (same SHA-256) instead of re-running. Add
   BackerFlatHSS2x4 to `data/cad_sim_deps.json` (the sims it feeds: backer FE, TWIN-SEAR's stop rows). Then the accept
   and `pending --close` commands for the coordinator, `--by CAD-RESYNC-1220`, never run.
3. **New mesh set with an explicit id.** `tools/cad_sync.py` defaults to `mesh_id = px2_<date>` (line 743): run on
   12-20 it would overwrite `data/meshes/px2_2026-12-20`, which 91 baked fields are mapped on. Always pass
   `--mesh-id`, a name that does not exist yet under `data/meshes/` (for example `px2_<date>_r2`; check first).
   Viewer check as `docs/cad/CAD_SYNC.md` says.
4. **Re-point p2_sized** to the new set (the way TWIN-MESH-1220 moved it to `px2_2026-12-20`: build config, part map,
   `px2_twin/web/3d/meshes/index.json`). p2_pick stays on `px2_2026-12-14` unless its parts changed; say which.
5. **Every FE field re-mapped**: `python -m tools.fe export-all --mesh-set <new id>` (one export at a time), the
   display-mesh self-check on each; a field that fails it is reported, never masked.
6. **SliderBody_MidPlateV2 and MirrorSliderBody_MidPlateV2 re-solved on the new slot** (4.05 x 2.05 mm, four
   r 0.75 reliefs, as saved by SEAR-BACKER and read back), through `tools/fe` on Winder, same load cases as
   FE-PLATES-1219's fields plus the HSS-flat-in-slot stop cases; the slot-edge numbers taken from HSS-FATIGUE's
   converged solve (cite it; do not re-derive a different edge model). Two-density check on the governing spot. Register
   in `data/fe_fields/manifest.d/CAD-RESYNC-1220.json` (never `manifest.json`). Old -> new peak and u per field; a rise
   in u said first; a part above u 0.85 reported plainly, nothing lowered.
7. **Remove every TEMPORARY flag this task owns**: those FE-PLATES-1219 leaves on the two MidPlateV2 fields
   ("owner CAD-RESYNC-1220") and any other flag, note, tag or flag-asserting test form whose handoff names
   CAD-RESYNC-1220 as owner (grep the handoffs and code for `CAD-RESYNC-1220`). The tests then assert again what they
   asserted before; no new exemption added. List each removal (file, line, what it asserts again).
8. **Derived files**: re-extract every row step 1 listed (the trigger-zone envelope, the cam rows), each row in
   `data/cad_sync/derived.json` updated with its own read's hash.

## Done means
- `python -m px2_twin.cad_stale --json` lists only pinned or superseded rows, each with its reason; every open refusal
  carries its accept commands in the handoff.
- p2_sized on the new mesh set, every field exported and self-checked, both MidPlateV2 fields solved on the new slot,
  no TEMPORARY flag owned by CAD-RESYNC-1220 left anywhere.
- Gabriel's CAD inventory identical before and after (only the `cad_sync` STEP export under `STEP/` may be added).
- Listed tests pass unchanged (never whole folders); pinned values only under `run2/lock/5_test_edits.md`, otherwise
  `needs_human` with old -> new and one cheap picture.
- `docs/handoffs/CAD-RESYNC-1220.md`: plain summary first, stale list before/after, accept commands, field table old ->
  new, the flag removals, `## Decisions`.

## Note
If the live run has CAD-RESYNC-AUTO's hook by the time SEAR-BACKER merges (it had none on 12-20: the patch waits for a
restart) and it queues its own `CAD-RESYNC-SEAR-BACKER`, the coordinator removes that one: this task covers SEAR-BACKER.

## Coordinator note (12-20 ~11:45, second audit)
- **The twin's 98A block inputs** (TWIN-SEAR-1219, `docs/twin/TWIN-SEAR-1219/sear_inputs.py` ->
  `data/twin/builds/p2_sized_sear_stop.json`): Play's stop law uses W 8.1 mm (the drawn block length) and I2 58.009 mm²
  (the drawn stepped block profile). As assembled the block covers the lug over 7.85 mm (`docs/handoffs/SEAR-ASM.md`,
  block against the -y MidPlateV2 face), and SEAR-BACKER flattened the block's back. Re-derive W (loaded overlap) and I2
  from the saved StopBlock98A and A. Slider on your read, regenerate the inputs file with its script, let the packs
  re-bake through their own builders, and give the release-replay rows old -> new (display rows; the judged stop rows
  stay SEAR-CAD's / SEAR-MARGIN's).
- **Re-measure coil to trigger sweep** on your read (SEAR-MARGIN: 0.172 mm on today's environment files, rule 0.2; SEAR-CAD
  read 0.235 on 12-19), with the coil where SEAR-BACKER put it (0.3 mm along pin D) and the trigger's real y extent. Still
  under 0.2: say so first in the handoff; the coordinator decides or asks Gabriel.
- **cad_stale at the end:** TWIN-MESH-1220 leaves `data/meshes/px2_2026-12-20` stale on purpose (not pinned), owner this
  task: your new set supersedes it (`superseded_by` on its row, as TWIN-MESH-1220 did for 12-17).
