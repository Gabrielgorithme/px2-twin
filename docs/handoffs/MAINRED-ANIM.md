# MAINRED-ANIM: main red on px2_twin/web/3d/test_animate.py

**Cause:** CAD-TOUCH session 2 (65cadf27, Gabriel 12-13 "limb should be clipping the TPU instead of the limb retainer, same in
the twin") draws each limb's free length up to 0.96 mm off the sim centreline on purpose (`LIMB_CROWN_OFFSET` /
`limbCrownOffset` in `animate.js`, drawing only). The page's limb self-test (`viewer.js` `selftestAnim`, section 3) still
measured the mid-surface against the bare sim centreline, so `test_limbs_bend_on_the_sim_centreline` read
`full_draw_midsurface_max_mm` = 0.908 mm > 0.5 mm on limb_left_lower (simulated, headless page, 12-14). FE-MOVE3 is not involved.

## Decisions
1. **The page check measures against the line the rig is meant to draw, not the bare sim line.** In `viewer.js` each sim
   point at full draw is shifted by `crownSign * limbCrownOffset(s)` along the same left normal the rig uses (s = arc length
   from the contract root, the rig's own `sd`), and the mesh mid-surface is checked against that within the same 0.5 mm.
   The test file, its 0.5 mm limit and the thickness / root checks are unchanged; no skip, no timeout changed.
   Alternatives: (a) remove the crown offset: undoes a Gabriel-requested drawing fix and puts the limb back 0.43-0.93 mm
   into the retainer crown; (b) raise the 0.5 mm limit to ~1 mm: loosening, not allowed, and it would hide a real
   misplaced limb. The chosen form keeps the check's purpose (the mesh is bent where the rig puts it, within 0.5 mm) and
   still catches a wrong offset (a wrong sign would read ~1.9 mm).
2. **The departure from the sim stays visible.** The page now also reports `full_draw_midsurface_vs_sim_max_mm` (the raw
   distance the old check read) and `full_draw_crown_offset_max_mm` (the offset applied, at most 0.96 mm) per limb, so
   the drawing-only shift is disclosed beside the pass number.
3. `test_viewer_wires_the_animator` pins the exact text `import { Animator } from "./animate.js"`, so the new helper comes in
   on its own import line instead of widening that one.

No reference file regenerated (none involved).

## Tests (12-14, on this branch = main 36da32ff + the fix)
- `tests/test_line_endings.py px2_twin/web/3d/test_animate.py`: 13 passed (before the fix: test_limbs_bend_on_the_sim_centreline failed, 0.908 > 0.5 mm).
- One file at a time: `px2_twin/web/3d/test_fe_tex.py` 17 passed, `tests/test_fe_move.py` 9 passed, `px2_twin/web/3d/test_perf.py` 5 passed.
