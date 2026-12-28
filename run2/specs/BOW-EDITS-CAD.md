# BOW-EDITS-CAD: limb tips, lever magnet, lever and body pins, and the trigger fix go into the CAD in one session

## Split (coordinator, 12-28 17:20)
Limb posts, riser holes, front limb holder and dropped screws moved to `run2/specs/POSTS-SCREWS-CAD.md`; they wait for Gabriel's answer and for FEWER-SCREWS. This task draws blocks A to D of the prepared session, nothing else. Where a line below still names those, it is not yours.

## Prepared, never run in SolidWorks
Start from `C:/PX2work/scratch/ahead/BOW-EDITS-CAD/AHEAD.md`: change table, order, read-backs, one merged clamp solid (`clamp/merged_clamp.step`, 5641.02 mm3, computed), ten draft scripts, drafts for the documents. Check them, don't trust them: `FN="look"` first, then a copy of the folder, then his files. Settled on its open points:
- **The 0.3 round goes on the OUTER plate's outer face, at the pivot hole** (`SliderBody_OutPlateV2` and its mirror; `outplate_edge_edit`): BODY-PINS' peak (933 to 981 MPa, elastic, 2708 N) is on the plate face right beside the arm (checked in `pivot_fine.json`). The middle plate gets no round there.
- **His R0.5 at the clamp's axle-hole floor stays.** The solved solid was sharp there, so solve the drawn clamp once (shot and dry fire, `docs/axle_play/` tools) before the bow is called done.
- **TriggerLeft D31 = 16.928** must be read and held: without it the front edge drops 1.45 mm. The front round is deleted and made again.
- Section 8 of BUILD_STRINGS: use the draft with the second safety loop, because with cables and tips off only the strap holds the limbs. It stays marked "checked on the CAD, not tried", with nobody's hands or face in the limbs' way.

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
3. (Moved to POSTS-SCREWS-CAD.)
4. One check of the whole bow at the end: 0 errors, clashes at rest, full draw and folded, every screw reachable, limbs and cams free.
5. After the last save and check tell COORDINATOR "SolidWorks free", then pictures, records and handoff.

## Done when
Every change that passed is in the CAD, saved one by one, 0 rebuild errors, one picture old against new per change, no codes.

## Size and budget
- Size: 5 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
Two changes can't both go in, or one makes a part clearly harder to machine.

## From BODY-PINS' audit (12-28)
`pivot_arms_edit.py` grows the lever hub to R5.7 but neither adds nor checks the R2 rounds where the bigger hub meets the arm's straight edges. After the edit look whether those two inside corners stayed sharp; if so, add the R2 rounds before the arm is saved (no sharp inside corner on his mill, and the arm carries the cocking load there). No solve includes the R5.7 hub: one cocking solve of the arm as drawn.

## Axle caps: gone, one solid clamp (Gabriel's pick, 12-28 14:32)
He picked "A, one solid piece, and the small dent is fine" (the coordinator's recommendation; picture `docs/cards/AXLE-CAP-FLUSH_options.png`), after refusing the M4 with raised heads the same morning ("It really looks back with the screws sticking out").
- Draw `docs/axle_cap_flush/closed_clamp.step` in his `LimbClamp`, together with LIMBCLAMP-ONE's shape and the pocket opening of AXLE-PLAY / AXLE-PRESS-CHECK: nose as wide as the clamp, corners R7, R5 into the wall, blind bore for the axle. Correct the original features; the cap's seat, its screw holes and threads leave the tree.
- `ExtLimbClamp` and its M3x8 screws leave the assembly (files to `_archive/`), the hardware list and the strength rows; the axle can no longer be lifted out sideways, so check that cam, washers and axle go together in the assembly order.
- Rewrite section 8 of `docs/strings/BUILD_STRINGS.md` (steps 3 and 5): cables off first, bow strapped to 247 mm or less axle to axle (at 250 the string goes tight before the tips are off), the two cross pins out, both tips slid off with the string still on its posts. The removable-cap way out no longer exists. Mark it "checked on the CAD, not tried"; he tries it once on the real bow.
- `cap_edit.py` of FRONT-SAFE is not used.

The clamp's pocket is drawn from LIMB-PRESS (final shape and any liner), not from LIMBCLAMP-ONE alone.

## More from BODY-PINS' second audit (12-28)
- The stop bolt is held by shape only once the hub is R5.7. `pivot_arms_edit.py` has never run and finds the hub dimension by trial. After the edit run `stop_cover.py` and a full lever swing on the edited arms: the 0.85 mm cover is a sum, not a read-back.
- (Corrected above: outer plate, not middle.) Round the middle plate's pivot hole edge as the arm's (0.3, same tool, same set-up) if BODY-PINS' record allows it: that edge is over yield too when the lever snaps back (u 2.13 at 2708 N, elastic).

## From TRIGGER-TOUCH (12-28, safety) and its independent audit (passed, 12-28 15:05; scripts `C:/PX2work/scratch/trig_audit/`)
Draw the sizes of its handoff's table in the arms and both trigger halves; then `python -m tools.trigger_room --npz <tess.npz>` prints `ok`, and read the gap back at the stop and over the last 5 mm. The audit adds:
- Arc centres, part mm: R19.9 at (-31.864, 23.061), R5.5 at (-5.419, 28.503). Their tangency, which may place the R5.5 today, goes.
- TriggerLeft D14 goes from 1.8 to -0.35, through zero: move the point across first, then set it. D13 45.547, or driven if over-defined.
- The R1.0 front edge round and the 0.5 back chamfer follow the new line and tip on both halves (the STEPs are sharp there).
- Move the lower M3x4 from part x -3.767 to -4.017 in both halves: no added machining, the wall to the front edge goes from 0.67 to 0.91 (1.00 at the back). The handoff's 0.62 was measured the wrong way.
- R1.0 round in the arms: 2 mm ball, or a cutter of 3 mm or less with R1 corner; it runs out with the cutter.
- `new_PlateMidarmV2_M.step` lacks the rear screw hole and recess: read both back in the CAD on both arms, recess wall 1.5.
- **Bench sheet, before the first cocking with a string:** rear pads in place; pull the lever hard to the stop; the trigger is still loose, with room to see. With the auditor's harder tolerances 0.16 mm is left at 120 N and 0.02 at 150 N (simulated, bands assumed), and with the rear pads missing too the lever could still fire it. Never cock parts cut to the old shapes.

## From MAGNET-DISC (Gabriel 12-28: no machined steel at the lever magnet)
Draw its magnet and pockets in the middle plates, delete `MagnetStrip` from A. Slider and move its file to `_archive`, correct `Sketch_LugPockets` itself.
Sizes, places and read-back: the table in `docs/handoffs/MAGNET-DISC.md` (block magnet 10 x 3 x 2 across the gap, a slot in each middle plate). Its audit adds a line for `docs/mfg/MACHINING_NOTES.md`: try the bought block in both slots before the plate leaves the set-up (it has only about 0.04 mm of play in a nominal 2.2 slot) and open the slot about 0.05 mm if it is tight; never press it, it chips.

## From AXLE-PLAY's audit (passed, 12-28)
- **Axle and its bore:** aim for a radial clearance of 0.025 mm (never 0.04), axle cut towards 26.3 to 26.4, not 26.2. With 0.04 loose and a bed half as stiff the clamp just touches in a dry fire (0.41 of 0.40 mm, 1631 MPa); a shot keeps a wide margin. Say it in the bench sheet and the dimension's note.
- **Strength row** "Axle pin / bending between the limbs" in `px2_twin/effort/rows.json`: 1696.2 MPa was with the limb held without play. When the new clamp and axle are drawn, set it from `docs/axle_play/results.json` (today's bow 1902 MPa, u 0.60; opened pocket with the 26.3 axle 1652, u 0.52).
