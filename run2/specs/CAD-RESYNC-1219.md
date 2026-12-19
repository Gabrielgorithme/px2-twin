# CAD-RESYNC-1219: clear CAD-STALE's pending refusal and refresh the stale derived files after SEAR-CAD

Added 2026-12-19 by the coordinator. Coordinator decision 12-19 21:50 on CAD-STALE's card, option (a): CAD-STALE
hands in as it is (manifest, stale command, `data/cad_sync/pending/`, the sources it re-read) and this task does the
rest. Start from CAD-STALE's handoff (`docs/handoffs/CAD-STALE.md`, sections "Today's stale list", "Open pending
refusal" and "Follow-up"): it has the 19 refused parts, the 15 stale rows and the accept commands.

Tier 2, `needs_sw`, size M. Runs after SEAR-CAD and CAD-STALE have merged, so it sees SEAR-CAD's new sear and spring:
flat stop lug, pin D moved 2.5 mm, stock 1.4 mm spring, Flexfill 98A block on a 7075 bar.

**This task only reads Gabriel's CAD and exports from it. It never saves his CAD.** Inventory of his CAD folder
(size, mtime, SHA-256) before and after, identical, in the handoff.

## 1. Clear the pending refusal (`data/cad_sync/pending/2026-12-19_cadstale.pending.json`, 19 parts)
- SEAR-CAD's parts (Sear, SearSpring, SearSpringSpacerA/B, StopDowel3x24, SearNeedle, the slider plates): re-run the
  re-validations the registry (`data/cad_sim_deps.json`) names for them, on the merged geometry read back from the CAD:
  - TRIG-CHK1's latch checks at 517 / 600 N (`px2_twin/sims/latch_contact/`, the `test_chk1.py` path);
  - TRIG-HW's latch twin (`docs/trigger_hw/hw_twin.py`, `hw_twin.json`) with the new stop positions and spring.
  Table old -> new per row, each number labelled simulated / hand / estimate. If SEAR-CAD's handoff already holds
  these re-runs on the same CAD read-back (same SHA-256), cite them instead of re-running, and say so.
- The 12-17 23:02 saves (ArmSpacer, PlateArm, PlateArm_ M, PlateMidarmV2(_M), PlateSliderV3(_M), M4x14; placements
  moved 0.0001-0.0003 mm, M4x14 rotation 3.2e-4): check from the read-back that nothing a simulation reads moved
  beyond read noise, and write why in the handoff.
- Then the accepts (`python -m tools.cad_sync accept ... --by CAD-RESYNC-1219 --record ...`), only for parts whose
  re-validation passed, and `pending --close`. A failed re-validation is not accepted: stop with `needs_human`, the
  numbers and one cheap picture.

## 2. `cad_sync` to a PASS
- `python -m tools.cad_sync cosmetic` (or `sim` where the registry asks) until the guard passes, so it builds the new
  mesh sets for both p2_sized (the 12-17 set, front page) and p2_pick (the 12-14 set). Viewer check as `CAD_SYNC.md`
  section 1 step 3 says.

## 3. Re-export the `docs/fe/inputs` STEP copies
- The card says four; the stale list names five files, re-export all that the stale command lists:
  `SliderBody_MidPlate2_frameB.step`, `SliderBody_OutPlateV2_frameB.step`, `Tensioner.step`, `TriggerLeft.step`,
  `TriggerRight.step`. Same frame and units as the old files.
- Clear the selection before each STEP export (a live selection exports only the selected body). Check each export's
  volume against the part's mass properties in SolidWorks (within 0.1 %), old -> new in the handoff.
- Never export into Gabriel's CAD folder.

## 4. Refresh the other derived files
- `docs/sear_bush/searbush_asbuilt_spec.json` (springs, plunger, stop bolt), `data/string_spec.json`,
  `docs/cad/CAD-STR/string_geometry.json`, `docs/sear_chk/cad_profiles.json`, and the centre plate that
  `sear_vs_nut_B()` reads (CAD-STALE decision 6: it refuses until re-read).
- One hash read of LeftCam and NutV2 for the two rows that are `unknown` only for lack of a recorded hash
  (`data/cad_exports/2026-12-14_TWIN-MESH_cam`, `data/cad_snapshots/2026-12-01_cam_grooves_hooks.json`,
  `data/cad_snapshots/2026-12-03_CAD-D1_nut.json`): re-extract only if the geometry differs.
- Each refresh updates its row in `data/cad_sync/derived.json` with the hash of its own read. Where a refresh moves a
  number another study uses, give old -> new; a design number that moves goes to `needs_human`.

## Done means
- `python -m px2_twin.cad_stale` lists only pinned or superseded rows, each with its reason (output in the handoff),
  and no open pending refusal.
- Never change a guard, a threshold or a test to get a pass. `tests/test_cad_sync.py`, `tests/test_cad_stale.py` and
  `px2_twin/sims/latch_contact/test_chk1.py` pass unchanged. Run only the listed test files, never whole folders.
- `docs/handoffs/CAD-RESYNC-1219.md` with a plain summary first and `## Decisions`.

## Coordinator note (12-19, after SEAR-CAD session 21 and Gabriel's ~23:00 answers)
- **StopDowel3x24 and SearStopSleeve are gone from the design** (superseded 12-19 ~20:55, `run2/lock/7_order_and_later.md`):
  SEAR-ASM suppresses them in A. Slider. Do not re-validate or accept them as live sear-stop parts; list them as
  superseded in the stale list with that reason. The new parts are **StopBlock98A** (printed Flexfill 98A),
  **BackerBar7075** (2.5 mm 7075-T6) and the new **SearSpring** (stock 1.4 mm wire / OD 7 / 3 turns, B0CZYLVJ4M); they
  enter the mesh sets and the derived-file manifest.
- Runs after SEAR-ASM (A. Slider re-mated: spring on pin D, block and bar inserted), so the mesh sets carry the right
  pose.
- It resyncs the approved 12-19 ~20:55 geometry. SEAR-MARGIN (a study ending on a card) runs after it; if SEAR-MARGIN's
  edits later change his CAD after his approval, the resync after that merge (CAD-RESYNC-AUTO or a new CAD-RESYNC task)
  covers it.
- This task covers SEAR-CAD's and SEAR-ASM's CAD merges: CAD-RESYNC-AUTO must not queue another resync for them.
