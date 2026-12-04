# Spec for STR-MODEL: put the sized strings into the twin and the CAD

Added 2026-12-04 19:15 by the coordinator. Gabriel: "then model the string in the twin and the CAD".

Input: `data/string_spec.json` and `docs/handoffs/STR-SIZE.md`.

## Keep every function
List first what the strings feed: the draw-force curve, the cam lever arms, the shot energy and bolt speed, the dry-fire loads, the latch and nut seat, the drift checks and the viewer. Show each one with numbers before and after.

## Twin (sims)
1. **Centreline, not contact line.** Check how the sims place the string: on the groove/post contact surface or at its centreline. Gabriel sees the strings drawn halfway into the sliders, which suggests a 1-D line on the contact surface. If the physics uses the contact line, the lever arms are off by half a string diameter: fix it with the `centreline_offset_mm` from string_spec.json, everywhere it applies (cam grooves, posts, nut seat, slider/carriage contact), and report how much the draw-force curve, the stored energy and the bolt speed change.
2. Set the strings' mass per length and EA from string_spec.json in the presets (replacing the assumed ones). EA keeps its range for the sensitivity runs.
3. Re-run the validation and the checks the change touches; list every number that moved more than 1 %, and say plainly if a margin drops (stop with needs_human if one fails).

## CAD
4. Rebuild the string and cable parts with CAD-STR's builder (`string_paths.py`, as `docs/handoffs/CAD-STR.md` describes) at the sized diameters (served where served), centred on the corrected centreline. DESIGN_LOCK §6 applies: backup zip first, save after each part, zero rebuild errors, no live references.
5. Interference check of each string against the cam grooves, posts, nut seat, sliders and the BoltGuide, at brace and full draw; list any contact that isn't a designed seat.

## Output
`docs/handoffs/STR-MODEL.md` (functions table before/after, centreline finding, numbers that moved, interference table, `## Decisions`), `docs/cad/STR-MODEL.md` (per part).

## Frame fix first (coordinator, 12-04 19:50)
PX2 was re-grounded tonight (`docs/cad/CAD-GND/CAD-GND.md`): mate `FrameB_X` fixes the frame, and **Preload now sits at frame B like Load** (the old −231.72 mm Preload shift is gone). When you rebuild the string parts: set `PRELOAD_DX = 0` in `docs/cad/CAD-STR/string_geometry.py` (line 28) and HOWTO.md line 15, and place the Preload string parts at the origin (today they are fixed at x +231.724 to cancel the old shift). Mate the string parts to the frame if you can rather than fixing them in space. New mates arrive suppressed in Preload: unsuppress them. Add a note in `px2_twin/core/frames.py` that `P_TO_B_X_OFFSET = 5.24` applies only to old Run 1 reads (keep the value).
