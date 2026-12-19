# TWIN-FE-PICK: FE fields show on the p2_pick build again (coordinator 12-19)

## Why
LIMB-TWIN (merge 50652c0a), decision 15, moved only the p2_sized build to mesh set px2_2026-12-17 and remapped all 91
FE fields onto it (`tools/fe/twin.mesh_set_info`, `cad_sync.TWIN_BUILD`). p2_pick and p2_pick_strbal stay on
px2_2026-12-14. Result on main:
- `discover_fe_fields` (`px2_twin/twin/fe_fields.py`) marks all 91 fields `stale: True` on p2_pick, and the viewer
  skips them: no FE colours on p2_pick.
- `px2_twin/web/3d/test_perf.py:257` (`res["pass"]`) fails: its feActive / synActive part fails for
  SliderBody_MidPlateV2#1.
- `px2_twin/web/3d/test_fe_tex.py` fails (`fdMid` undefined, an `attrU` error).
- `px2_twin/web/3d/ws_v/a/test_va_black.py::test_accuracy_tag` fails (added 12-19): acc_check.js's active FE entry on
  p2_pick is `stale` (MirrorLeftCam#1), so no FE colours are drawn and the tagged field gets no tree / panel / legend
  title mark (`tree_name_mark`, `panel_name_mark`, `legend_title_mark` all false).
All three tests run on build=p2_pick. The coordinator's decision: do **not** move the tests to p2_sized, which would hide a
real viewer bug. Fix the twin. Scratch worktree with the reproduction: `C:\PX2work\wt_coord\red-perf`.

## Job
1. **Reproduce** the three failures on main and list which of the 91 fields are stale on p2_pick and fresh on p2_sized.
2. **Make the fields show on p2_pick, honestly.** Never show a field on a mesh it was not solved for or mapped onto.
   In order of preference:
   - (a) Bring p2_pick onto px2_2026-12-17 if p2_pick's parts match it. Read LIMB-TWIN decisions 10 and 15 first:
     decision 15 rejected this because the 12-17 part map has one limb-tip frame (TipGrip's, axle 10 mm from s 212),
     while rigid p2_pick's tip frame is axle 40 mm from s 182 (`tests/test_cycle_contract.py`'s rule). Do it only if
     that is solved without breaking the contract rule or p2_pick's physics (decision 10: p2_pick's statics stay pinned
     to strbal, `test_pick_differs_from_strbal_only_in_the_shot`, `test_reproduces_str03`).
   - (b) Otherwise give each mesh set its own field mapping: map the fields onto px2_2026-12-14 for p2_pick too, using
     the rigid 12-14 to 12-17 per-part fits LIMB-TWIN already measured (its placement table), for parts that are the
     same on both sets. Fields on parts that really differ between the sets (limb, sear, trigger, the six moved
     studies of decision 17, ...) stay stale on p2_pick, listed with the reason.
3. **No test edits, no threshold changes.** `test_perf.py`, `test_fe_tex.py` and `ws_v/a/test_va_black.py` must pass on
   p2_pick unchanged. If the tests cannot pass honestly (for example MidPlateV2's field cannot be
   placed on the 12-14 mesh within its fit residual), stop with `needs_human`, the numbers and one cheap picture.
4. p2_sized's view, fields and checks unchanged; twin look unchanged (locked since 12-09).

## Handoff
`docs/handoffs/TWIN-FE-PICK.md`: one plain line first (what was wrong, what now shows on p2_pick), which option and
why, the stale-field list before / after for p2_pick vs p2_sized, and ## Decisions.
