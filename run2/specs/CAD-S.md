# Spec for CAD-S: fully define the agent-made sketches, with design-intent dimensions

Added 2026-12-03. Gabriel found that Run 1's CAD agents left many sketches under-defined (geometry drawn by coordinates) and stacked patch features. A method-finding agent built and proved the tool. This task applies it to what the CAD agents touched, **before** CAD-A..D edit those parts, so that their edits become dimension changes.

## Tool and method
- Tool: the `sketch_*` functions are preloaded in `sw_run_script` (merged into the MCP's `sw_helpers.py`). If `sketch_define` is not defined in your session, load the project copy with `exec(open(r"<your worktree>\tools\sw\define_sketch.py", encoding="utf-8").read())`. Functions: `sketch_audit`, `sketch_define`, `sketch_spline_redraw`, `sketch_describe`, `sketch_snapshot` / `sketch_compare`, `sketch_children*`, `sketch_usage`, `sketch_delete_unused`.
- How-to: `docs/cad/sketch_method/METHOD.md` (follow it). Scope list: `docs/cad/sketch_method/SCOPE.md`, sections A–C. Measurements: `NOTES.md`.
- Load the `solidworks-2025-mcp` skill first. DESIGN_LOCK section 6 applies in full (backup zip first, save after each part, zero rebuild errors, restore and stop if you can't).

## Decisions already made (coordinator, 12-03, under DESIGN_LOCK section 0). Don't ask about these.
1. **Scope:** SCOPE.md section A, plus these items from section C: PlateArm_ M Sketch1, PlateMidarmV2 Sketch15 / Cut-Extrude8, PlateArm Sketch_StowClearance, IgliCoating Sketch1 / LinerRear. Defining a sketch moves no geometry, so a borderline case costs nothing.
   **Excluded:** NutV2 (CAD-D rebuilds the nut from TRIG-FIX, with this tool), BoltGuide (CAD-E edits it, with this tool), and everything in section D (Gabriel's own work).
2. **Noisy values:** a value within 0.001 mm of a multiple of 0.01 mm (angles: within 0.001° of 0.01°) is snapped to it (e.g. R11.250004 → R11.25). Any other value is kept as it is. Report the largest point move caused by snapping, which must stay ≤ 0.001 mm.
3. **Unused sketches (Gabriel, 12-03): delete nothing.** An unused sketch in scope gets defined like any other. That is cheaper than proving it unused, and Gabriel cleans up himself. Ignore the "delete" lines in SCOPE.md and METHOD.md; don't call `sketch_delete_unused`.
3b. **TriggerSpringSupport** was never scanned for rebuild errors: run `sketch_audit` and `whats_wrong` on it and report. Don't edit it unless it is in scope.
4. **SlotMaster slots (design intent first):**
   - Before fitting arcs, check whether each slot contour (Slots, SlotsMidOnly) is the pin path (PinPaths) offset by ± half the slot width. If the deviation is ≤ 0.02 mm, rebuild the contour as an offset of the pin path, driven by **one slot-width dimension**. CAD-C will then widen the slots for the bigger pin with a single dimension change.
   - Only if a contour is not an offset, redraw its splines with `sketch_spline_redraw` at 0.01 mm.
5. **MidPocket** (a relief, one 55-point spline): replace it with the simplest lines-and-arcs shape that contains today's pocket. It may grow by ≤ 0.2 mm, never shrink; aim for about 6 segments. No wall may drop under 2.0 mm. Report the volume change.
6. **Patch features:** fold the two judged safe, Cut-StowClearance (PlateArm) and Boss-FrontPinArm (PlateSliderV3), into their original profile sketches. Then delete the emptied patch features and their sketches, and confirm the bodies are identical by volume and bounding box. Leave the risky ones (MidRearRelief, PinPathsLocal), since mates sit on them.

## Order and checks
Masters first; save a master only after its children pass. The order and the derived-child recheck are in `docs/cad/sketch_method/METHOD.md`:
1. SliderBody_SlotMaster;
2. MidPlateV2, OutPlateV2, IgliCoating;
3. PlateSliderV3;
4. PlateArm;
5. PlateMidarmV2.

Use `EditRebuild3`, never `ForceRebuild3` (it moves the slider carriage).

Known traps:
- A plain rebuild already changes PlateArm (−1.163 mm³) and PlateArm_ M (+0.459 mm³), because their saved bodies are stale: report it, it is not your change.
- The handle parts only rebuild with the assembly open.

## Output
- `docs/cad/CAD-S.md`: the change log. Per part: the backup zip path, each sketch's before/after dimensions and relations (`sketch_describe`), snaps, deletions, folds, volume changes.
- A new snapshot under `data/cad_snapshots/`.
- Every `refuse` / `presque` line from the tool's report, each with what you did about it.
