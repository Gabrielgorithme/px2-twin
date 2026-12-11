# Spec for CAD-SYNC2: bring the CAD into the twin again (catch up the cad_sync backlog)

Added 2026-12-11 by the coordinator. CAD-GAB3's export ran twice: `STEP\PX2_2026-12-11.STEP` and `_b.STEP`. Both times
the `cad_sync` guard refused, so **the twin's meshes still show the 12-07 CAD**. Gabriel's fixes (the left cam tilt,
the strings at the knobs, the reliefs, the 7075 block) are not visible in the twin.

About 20 refusals come from earlier tasks that changed the CAD and never synced. The list is in
`docs/handoffs/CAD-GAB3.md`, section "Export":
- CAD-E's bolt-hold parts: new parts, no registry entries;
- BoltGuide (CAD-E);
- FrontSpacer and MidPlateV2 (CAD-STOW);
- LimbClampSpacer (CAD-GAB2);
- the Tensioner touch-up;
- TopCylLimbRetainer;
- LoadPrimaryString_ext (STR-MODEL-CAD);
- sub-µm placement moves;
- the SearNeedle rollers;
- plus CAD-GAB3's own lines:
  - the cables;
  - TriggerReleaseBlock;
  - `3x27 Dowel`;
  - PlateMidarmV2 / `_M`.

This task runs after BOLT-VANES, so one export also carries the bolt parts.

## Phase 1: re-validate and list (no reference write)
- Re-export (`python -m tools.cad_sync cosmetic`, how-to `docs/cad/CAD_SYNC.md`) and take the full refusal list.
- For every refused part, do one of these:
  - **cosmetic**: no sim reads it (registry `no_sim_use`), or the change does not touch what the sim reads (show the
    read values before and after);
  - **re-validated**: run its registry recipe (`python -m tools.cad_sync sim <part>`, or the check it names). Examples:
    - TWIN-12's midarm row for the PlateMidarmV2 reliefs;
    - the crank-pin row for the plain 3x27 dowel;
    - the Tensioner verdict;
    - the BoltGuide and MidPlateV2 recipes.
    Give the verdict with numbers. A failing re-validation stops the task with `needs_human` and the numbers.
  - **registry gap**: add the missing `data/cad_sim_deps.json` entries (CAD-E's bolt-hold parts, the bolt parts from
    BOLT-VANES) with their recipe or `no_sim_use`, and say why.
- **The guard's reference (`data/cad_sync/reference.json`) is a reviewer's file: do not write it.** End phase 1 with
  `needs_human`. List one `python -m tools.cad_sync accept <parts> --by <task>` command per group, each with its
  one-line reason. The coordinator checks the list and runs the commands.

## Phase 2 (after the coordinator's unblock note)
- Re-run the export with `--record` on the phase-1 record, or a fresh one if the CAD moved.
- The guard passes. The mesh set and part map are updated, the twin shows the new CAD, and the viewer checks pass.
- Commit the sync record under `data/cad_sync/records/` (the `test_cad_sync` coverage tests pass now that the
  registry is complete).
- Check with numbers in the twin:
  - left cam not tilted;
  - cables in their knob grooves;
  - midarm and handle reliefs present;
  - the release block in 7075 in `parts.json`.
- Say what changed in the default view: a correction, allowed by DESIGN_LOCK section 1.

## Rules
- CAD read-only: the 166 files are identical before and after.
- No threshold or guard tolerance changes.
- Frozen files stay frozen.

## Acceptance
- Every refusal classified with its evidence.
- Registry complete.
- The coordinator's accepts applied.
- Mesh set updated, with the twin checks by numbers.
- `docs/handoffs/CAD-SYNC2.md` with `## Decisions`.
