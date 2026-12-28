# BOW-EDITS-CAD: limb clamps, limb posts, body pins and fewer screws go into the CAD in one session

## Why
Four studies on the bow's front and body end about together. Gabriel 12-27: "Don't wait for me for CAD". One SolidWorks session instead of four; he is shown old against new after.

## Inputs to use, not re-derive
- Handoffs and edit scripts of LIMBCLAMP-ONE, RETAINER-FLAT, BODY-PINS and FEWER-SCREWS; `run2/specs/RISER-FRONT-HOLE.md` and `docs/handoffs/RISER-FLAT.md` (the riser's front-most screw hole; this task replaces RISER-FRONT-HOLE). Only what its study and its audit passed goes in. A "no" or an open solve stays out.

## Lock lines
`run2/lock/6_solidworks.md`: "Don't wait for me for CAD", backup, copies first, correct the original sketch or feature, named dimensions, saves, crash list.

## Files
- Change in his CAD: only the parts those studies name and the assemblies that hold them; `docs/cad/BOW-EDITS-CAD/`, change records with their lines in `classification.json`, the shopping list and hardware lines
- Must not change: every other file (hashes before and after), `NutV2`, cam tracks

## Steps
1. Before SolidWorks: read all inputs, find where they touch the same part (riser: post flat, front hole, one or two holder screws), settle the order, write what a study left out as a script. Prices of new stock parts go to the coordinator: nothing is bought.
2. In SolidWorks: each change back-read, tried on a copy, then the real file, rebuild, read back, saved, noted, next. A change that fails stays out and doesn't hold up the others.
3. Front holder: either one screw in the middle (FEWER-SCREWS' yes) or both holes deep enough, never both.
4. One check of the whole bow at the end: 0 errors, clashes at rest, full draw and folded, every screw reachable, limbs and cams free.
5. After the last save and check tell COORDINATOR "SolidWorks free", then pictures, records and handoff.

## Done when
Every change that passed is in the CAD, saved one by one, 0 rebuild errors, one picture old against new per change, no codes.

## Size and budget
- Size: 5 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
Two changes can't both go in, or one makes a part clearly harder to machine.

## From RISER-FLAT's audit (12-27, passed)
Before the front limb holder's two M4 holes get their depth: the load per screw must be known for the shot and for a dry fire. RISER-FLAT's 203/399/777 N per screw, the 3.5 margin and the thread's u 0.43 come from full-draw cushion loads only. FEWER-SCREWS works it out; read its numbers first.

## From BODY-PINS' audit (12-28)
`pivot_arms_edit.py` grows the lever hub to R5.7 but neither adds nor checks the R2 rounds where the bigger hub meets the arm's straight edges. After the edit look whether those two inside corners stayed sharp; if so, add the R2 rounds before the arm is saved (no sharp inside corner on his mill, and the arm carries the cocking load there). No solve includes the R5.7 hub: one cocking solve of the arm as drawn.

## Axle cap screws (FRONT-SAFE, waits for Gabriel's answer CAP-SCREWS)
On his yes: `cap_edit.py` and `cap_clamp_edit.py` of FRONT-SAFE (M4x10 socket head 12.9, plain cap 6.5) go in here together with LIMBCLAMP-ONE's clamp, which needs the same two holes; check the cam's 0.4 mm and the string's 1.3 mm clearance in the CAD. On a no: nothing, and the bench sheet says to replace the M3 after a shot without a bolt. No answer yet when this task starts: ask COORDINATOR.
CAP-SCREWS is a question to Gabriel (`C:/PX2work/run2_state/questions/`, answered ones in `archive/`), not a task: this task carries the whole change. Two things first (FRONT-SAFE's audit): read the finer solve `CS_477ef26671a3ae3d` (m4:0.10:5295:4750:h1.7; the auditor expects u about 0.83, over 0.85 means torque or shape again), and write the M3x8 to M4x10 swap in `A. Cam` and `MirrorA. Cam`, which has no script yet.

The clamp's pocket is drawn from LIMB-PRESS (final shape and any liner), not from LIMBCLAMP-ONE alone.
More from BODY-PINS' second audit (12-28):
- The stop bolt is held by shape only once the hub is R5.7. `pivot_arms_edit.py` has never run and finds the hub dimension by trial. After the edit run `stop_cover.py` and a full lever swing on the edited arms: the 0.85 mm cover is a sum, not a read-back.
- Round the middle plate's pivot hole edge as the arm's (0.3, same tool, same set-up) if BODY-PINS' record allows it: that edge is over yield too when the lever snaps back (u 2.13 at 2708 N, elastic).
