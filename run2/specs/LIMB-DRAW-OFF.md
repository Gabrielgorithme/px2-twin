# LIMB-DRAW-OFF: the limbs' FE root and tip patches are drawn off the limb again (0.14 mm typical, 17.5 mm worst)

## Why
`test_limb_root_twin_browser` failed on 2026-12-22 14:38 in STRING-PATH-REAL's merge, which only changes documents, so the fault is on main. All four limbs, all three samples: dist_p50 0.131-0.141 mm (limit 0.05), dist_max 16.9-17.5 mm (limit 1.0); the far points are tip-patch points 27 mm and more from the tip origin. The numbers repeat from limb to limb and sample to sample: not a loaded PC. The test is slow, so it was not in the affected set of the merges before it.

## Inputs to use, not re-derive
- Failure text: `C:\PX2work\run2_state\logs\tests_failed_20261222_143851.txt`.
- The coordinator saw this file pass on main in the morning of 12-22. Merged since then with viewer code: DMESH-LITE-PEAK (d5a5f1f1), PLAY-FIRST-PULL-SMOOTH (20398f6c). First suspect, not a finding: 1cec5d7b "limb basis texture packed and sent in steps"; then e2eb6e3f and `tri_order.js` / `slices.js`.
- 12-21's failure of the same test had other numbers (two limbs, p50 0.28): another cause, already fixed.

## Lock lines
DESIGN_LOCK "Gabriel's two rules": honest; the look is locked at `twin-look-2026-12-09`.

## Files
- Read: above; `fe_limb_root.js`, `fe_stress.js`, `px2_twin/web/3d/test_limb_root_twin.py`
- Change: the viewer file at fault, a fast test, `docs/handoffs/LIMB-DRAW-OFF.md`
- Must not change: the test's limits (0.05 / 0.25 / 1.0 mm), any FE value, PLAY-FIRST-PULL-SMOOTH's 50 ms result

## Numeric rules
- Patch to limb: p50 ≤ 0.05, p95 ≤ 0.25, max ≤ 1.0 mm (the test's own limits)

## Steps
1. Run the test on main and on the parents of the two merges. Output: the merge that brought it, then the commit.
2. Say which is wrong: the limb as Gabriel sees it, the patch, or only what the test reads from the page (limb geometry and patch positions at different steps). Output: positions read from the scene, timeline and Play, before and after.
3. Fix the cause. If only the test's reading is behind, make the page finish its steps before it is read; never widen a limit.
4. A test of under 20 s in the quick set that fails on today's code: the patch and the limb agree once a field has landed.

## Done when
The slow test passes on its own limits, the quick test guards it, and the first pull's longest frame is still 50 ms or less.

## Size and budget
- Size: 1 agent-hours.
- Test budget: 30 min.
- Memory class: browser
- needs_sw: none
- Audit tier hint: full

## Depends on
- none

## Out of scope; stop and park if
Other viewer speed work.
