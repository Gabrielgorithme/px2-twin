# CAD a person can edit: the only road for agent CAD work (Gabriel 12-23)

Full method with examples: `sw2025/docs/SKETCH_INTENT.md` in the GG-SolidWorks-MCP repository (helpers preloaded in `sw_run_script`).
Worked examples here: `docs/cad/SKETCH-INTENT/fold_leftcam.py` (patches folded into their originals) and `demo_cam.py` (a part from nothing).

1. **Correct the original, don't stack.** Which existing sketch makes the wall? Change that one: `set_dim`, or `sketch_edit` for its lines.
   A new feature only for a real separate operation. Find old patches with `patch_audit(d)`; fold them on a copy: `shape_snapshot`, `sketch_edit`,
   rebuild, `fold_delete`, `shape_compare` within 0.001 mm.
2. **Draw from intent** with `sketch_from_intent`: relations first, then few named, round dimensions from a real datum; shared values with `globals_set`.
3. **Round before the solve**: `python -m tools.sw.round_outline FILE KEY INDEX --thickness 4.2` moves a computed outline at most 0.05 mm onto round values
   and prints the largest distance and the volume change. Never tracks, bores, fits or frozen parts (`--keep`). Simulate the rounded outline.
4. **Show it in the handoff**: the `sketch_quality` table ("editable yes, agent standard yes" for each sketch you made or edited), `edit_test` on three named
   dimensions, and `patch_audit` with no "yes" row of yours. A value that must stay odd has a true reason (`why=`).

`tools/sw/define_sketch.py` (METHOD.md) stays the tool for finishing an existing under-defined sketch without moving it.
