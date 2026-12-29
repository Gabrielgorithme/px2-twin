# HANDLE-EASY-CAD: the handle's parts redrawn for easy milling, in his CAD

## Why
HANDLE-MILL-PLAN's list of shape changes. Gabriel, 12-27: "Making those parts in a clever way that requires less setups will save me hours and hours in front of the machine later, so give it all the effort needed".

## Inputs to use, not re-derive
- `docs/handoffs/HANDLE-MILL-PLAN.md`, `docs/handles/fold/mill/PLAN.md`; `docs/handles/fold/easy_mill/` (key, bow piece); `docs/cad/HANDLE-CAD-PARTS/`, `HANDLE-CAD-BODY/`, `HANDLE-CAD-ASM/` (scripts, `compare.py`, `fit.py`, mates)

## Lock lines
`run2/lock/6_solidworks.md`, all of it: named round editable dimensions, the original corrected and nothing stacked, copies first, backup.

## Files
- Change: only the handle's parts named in the list, in his `Components` (backup first); A. Handles for a mate that lost its face; `docs/procurement/shopping_list.csv` if stock or screws change
- New: `docs/cad/HANDLE-EASY-CAD/`, a change record in `data/cad_snapshots/` with its line in `classification.json`
- Must not change: every other file of his (hashes before and after); the place of every component that isn't on the list (0.001 mm)

## Steps
1. Draw the changes in the features that make those shapes. If a part changes a lot, a fresh tree in the same file after a backup, not cuts over the old one.
2. Compare with the planned solids: 0.05 mm at pins, joints, seats and lock faces, 0.2 elsewhere. Mates, fit and gaps in the assembly, down, folded and between.
3. `sketch_quality`, `edit_test`, `patch_audit`, `flat_mill_check` old against new in the change log.
4. One picture for Gabriel if anything looks different from outside.

## Done when
All listed parts saved with 0 errors, compared and fitted in the assembly, no dangling mate.

## Second pair of eyes
Gabriel, 12-27: "For every agent on the handle mechanism, have a Fable 5.2 agent check their work and suggest improvements if possible". Before you finish, start one subagent on model `fable` (Fable 5.2) with this spec, your result and your files, read only. It checks the work and suggests improvements. Take what is right, answer the rest in one line each under "## Fable review" in your handoff. You still check every number yourself. The coordinator also has one looking at the work in progress: answer its points there too.

## Size and budget
- Size: 4 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
A change on the list doesn't fit in the assembly: say which and what is in the way.

## From the audit of the grip halves (12-27)
On the saved parts, solve again the 150 N sideways cases and the left half alone: on the final shape only the knock and the right half alone were solved, the sideways u 0.51 is scaled by hand, and the opened room raised the same round from 245 to 262 MPa.
- If the second plan's shapes are used: also solve side_down and side_down_right again on the final shape (bone u 0.470 and 0.473 as drawn; low risk), beside the arm_folded and folded-lock cases its handoff lists.

## From HANDLE-CAD-ASM's audit (12-27, passed)
- **HandleBowPiece:** its bow face and M6 seats sit on the bow body's rear face at 23.224 degrees, the hinge was solved on 23.0. Turn the bow face and seats by that 0.22 against the pin bores, then `Key_Gap` back from 1.25 to 0.5 and the key against HandleMiddle's tongue again: 0 overlap. The key's strength and the lock's feel were never solved at the 0.75 mm shorter engagement.
- **Folded end:** the hard stop and the key's notch fall at the same angle (118.75; the short link is 0.097 mm3 into the bow piece). Give the stop or the notch 0.2 to 0.3 mm so the key drops in with milling tolerance.

## From HANDLE-MILL-REST's audit (12-27, passed)
Long link, set-screw hole at the handle end: the peak (359 MPa, u 0.78; 387, u 0.84 at the allowed set-up error) sits where the screw hole opens into the pin bore, and no solve has the M3 thread's notch. Break that edge with a small chamfer, or keep the thread short of the bore if the screw still reaches the pin's notch, and solve the link again as drawn.

## From HANDLE-EASY-MILL's audit (12-27, passed)
Once the key, the bow piece and HANDLE-MILL-REST's new links are saved in the CAD, run the fold (all 47 positions) and the folded-lock solve again on the CAD exports. The branch's numbers (long link u 0.48) used grip_a's links, without the 30 degree set-screw holes and the R2 hand edge, and the fold ran on the key before its groove end moved 1.2 mm.

## Condition before the two grip halves are drawn (HANDLE-MILL-PLAN, 12-28)
Every other part can go ahead. Before drawing the halves, read the two solves still owed of the stop face's outer edge with its R0.5 (Winder clients 11348 right, 11724 left; keys and command in HANDLE-MILL-PLAN's handoff, Next steps, and at the top of `docs/handles/fold/mill/plan/CHANGES.md`). Pass: all at 391 MPa or less (u 0.85) and each half's two meshes within 5 % (finest: right 317, left 352). If not: R1.0 on that edge or a longer, flatter front round, solved again on two meshes, then draw. If a request never came back, send it again as the handoff says.

## From HANDLE-MILL-PLAN's second audit (passed, 12-28 16:14)
- **Long links, handle-end M2.5 hole (9.1 to 10.9 mm deep, CHANGES.md 6):** a common M2.5 hand tap has about 9 mm of thread and a 2.8 mm shank, wider than the 2.5 hole: it would stop before full thread reaches the bore and the M2.5x5 would miss the notch. The coordinator's choice: open the outer part of the hole to 3.0 (a stock drill, same hole, same set-up) down to just above the lock screw, so an ordinary tap gets there; solve that spot before drawing (two meshes at u 0.6 or more). Only if that fails, name a long-neck tap he can buy, with its price. Check the screw can be driven down the 3.0 hole with a stock key.
- **Stop edge:** both second meshes of the plan (Winder 11348 right, 11724 left) are read first, then the stop edge is solved again on the saved halves (two meshes each) and the knock with the handle down (one mesh), before the halves are accepted.
- Compare the drawn halves with `C:/PX2work/scratch/handle_final/final_bone_left.ply` and `final_bone_right.ply`, not with any solver solid.
- SolidWorks: `IBody2.GetTessellation`, and face triangles read after a rebuild in memory, crashed or hung it on 12-28 (the skill's `crashes.md`): read shapes from the saved files, freshly opened, or from a STEP.

## Second session: no SolidWorks (coordinator, 12-28 19:20)
Everything is drawn and saved. What is left (the handoff's Next steps) runs from the exported STEPs, while BOW-EDITS-CAD has SolidWorks. **Don't open it.** If a check shows a part must change, write the correction as a ready script with its read-back in the handoff's Next steps, end "ready" with it named, and tell COORDINATOR: it goes in as its own small CAD task.
- **The load at the stop edge.** The 200 N across the grip has no source. His hand limit is 120 N at the grip (real limit, `run2/DESIGN_LOCK.md`); `grip_a/sums.py` gives each half 60. Judge like this: 120 N with one half taking all of it, 25 000 cycles, against fatigue 338; 200 N once, as a misuse case, against yield 460. Solve 120 N, don't scale: the contact isn't linear. Two meshes with really different element sizes AT the peak (the last two were 0.153 and 0.156 mm).
- If the 120 N peak still doesn't settle and reads over 0.85 of 338, the cause is the contact ending at the flat's front corner: propose the smallest shape change that ends it elsewhere (the pad of the piece behind the bow set back about 1 mm from that corner, or the corner itself rounded in plan by the outline cutter), solve it, no extra pass.
- **0.008 mm between the bow piece and the short link when folded** is no clearance: his parts come out within a few hundredths. Say whether they are meant to touch there (the fold's stop) or need 0.2 mm, and which part gives it.
- 1.16 mm3 overlap at the stop, handle down: say what it does to the locked angle and the key's gap.
- The two pictures for Gabriel are drawn from the STEPs, old against new, whole handle down and folded, and the halves: every part named with what it is in brackets.
