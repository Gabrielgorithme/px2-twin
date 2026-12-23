# SKETCH-INTENT: agents correct the original sketch and draw sketches a person can edit

## Result (session 1, 2026-12-23)
Status: ready, with two hand actions for the coordinator (below).
- **patch_audit** on a copy of LeftCam: 34 of its 57 features, among those made since 11-29, only correct an earlier one (21 "yes", 13 "look").
- **Fold recipe** on a copy: `Boss_ArmWide` into `Sketch2` and `Boss_HubShelf_z06` into `Sketch_FloorCorner`, 57 to 55 features, largest gap 0.00004 mm,
  0 errors, all 229 faces that did not belong to a patch are still the same faces for SolidWorks. A mate on a patch's own face must be re-pointed.
  A third fold (`Boss_HubNotch_z42` into `Sketch_NeckWall`) changed the shape by 2.73 mm, was refused by the compare and not saved; cause not determined.
- **sketch_quality**: LeftCam is fully defined yet "editable NO" (22 of 39 sketches); his own `Sketch1` is editable; the demo cam is editable, 0 odd unnamed values.
- **Demo cam** (9 sketches, 8 features, from an empty part): `edit_test` passes on five changes. It is the cam's base only, not a part to machine.
- **Second agent**, given the skill, the guide and one paragraph: bracket "editable yes, agent standard yes", 4 script runs, both sketches solved first time.
  It found that `edit_test` missed a hole that only moves (fixed, re-run on its bracket: passes) and gaps in the guide (filled after its run, not re-tested by a new agent).
- **Not met on time**: "about a minute" holds on Winder (63 s); the one run on this PC took 150 s, 92 s of it in one small sketch, cause not looked into.
- None of his CAD files was opened for writing.

**Coordinator, to finish "prompts and audit require it":** (1) `run2/` is closed to builders: `git apply docs/cad/SKETCH-INTENT/prompts.patch`
(builder, auditor, spec template; applies clean on main 3dfecb99). (2) The helpers are on the local branch `sketch-intent` of GG-SolidWorks-MCP, checked out
here, not pushed. Merge it, update Winder's copy, and copy the new lines of both `SKILL.md` to the synced plugin skills, which I did not touch.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Features on LeftCam that only correct an earlier one | 34 of 57 | none | - | measured (CAD copy) | docs/cad/SKETCH-INTENT/tables.md |
| Fold, largest gap to the old solid | 0.00004 mm | 0.001 mm | 25x | measured (CAD copy) | docs/cad/SKETCH-INTENT/fold_leftcam.py |
| Fold, volume change | +0.0012 mm3 of 6957 | - | - | measured (CAD copy) | same |
| LeftCam sketches not editable | 22 of 39 | - | - | measured (CAD copy) | tables.md |
| Demo cam, odd values without a reason | 0 of 54 | 0 | met | measured (CAD) | tables.md |
| Demo cam build time, Winder / this PC | 63 s / 150 s | about 60 s | missed here | measured, one run each | demo_cam.py |
| round_outline on the 6 CAM-DRYPROOF-CAD loops | 0.045 to 0.050 mm; -1.32 to +1.16 mm3 | 0.05 mm | met | computed | tools/sw/round_outline.py |

## Decisions
- 2026-12-23 Decided: spec version f93a9569 (main), fold first; the branch copy is older.
- 2026-12-23 Decided: the helpers live in a new `sw2025/sketch_intent.py`, loaded by `sw_helpers.py`; alternative: grow `cad_tools.py`; why: one subject, testable alone.
- 2026-12-23 Decided: two verdicts, "editable" (a person can change it) and "agent standard" (also named, few excuses), so his own D1-style sketches are not called bad.
- 2026-12-23 Decided: points of a layout sketch are not "bare outline points"; why: post centres are where coordinates belong.
- 2026-12-23 Decided: `patch_audit` does not flag a boss of 10 % of the part or more for sharing two segments with another layer; why: it flagged the demo's second layer.
- 2026-12-23 Decided: `edit_test` also compares the solid's second moments, so a moved hole counts as a change.
- 2026-12-23 Decided: the demo's `Spoke_W` is tested at 3 and 4.5 mm; at 5 mm the fourth window closes on itself and SolidWorks reports it, a real limit of that shape.
- 2026-12-23 Decided: one subagent did a SolidWorks drawing (new bracket on Winder), against the general rule, because the frozen acceptance asks for a second agent.
- 2026-12-23 Decided: the picture compares two different sketches of the cam and says so; the neck pad itself was not redrawn.

## Next steps
None for this task. For CAD-SKETCH-SWEEP: start from the "yes" rows of tables.md, in tree order, one at a time with `shape_compare`; expect some to change the
shape because a later cut now acts on the added metal.

Picture for Gabriel: `docs/cards/SKETCH-INTENT_before-after.png`. No question for him.
