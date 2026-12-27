# HANDLE-CAD-ASM: the folding handle in his assembly, down and folded

## Why
Gabriel chose grip A with the wood on top (12-26), decided the handle and not the trigger adapts to his hand, and on 12-27 morning, after the 3D page of the raised handle: "My one last request before putting the handle in cad is the thumb button, have it easy to grip with the thumb, right now it's all smooth". The button is done (`scratch/hinge_up/1/result_thumb/`), so this is the CAD work. Also his (12-26): "make sure cad changes happen cleanly when it does", not "15 operations in the cad tree just erasing them with a cut extrude".

## Inputs to use, not re-derive
- `docs/handoffs/HANDLE-GRIP.md`, `docs/handles/fold/grip_a/DESIGN.md` (part 5 making, part 6 CAD list), `docs/established/HANDLE-GRIP.md`
- Shapes: `C:/PX2work/scratch/grip/mockup/final/` (handle.json, motion.json: the solids of the strength check) and `C:/PX2work/scratch/handle_grip/solids/` (clean solids); lever: `C:/PX2work/scratch/hinge_up/1/result_thumb/` (NOTES.md: break outside edges 0.45, 20 % stiffer springs: together about 20 N with the key home, 30 N pulled); body corner: `C:/PX2work/scratch/hinge_up/1/result_clean/`. Placement in frame B.

## Lock lines
`run2/lock/6_solidworks.md`, all of it: named round editable dimensions from real datums; the feature that makes a wall is the one edited; old shapes removed, never erased with a cut; nothing suppressed or dead left; no sharp vertical inside corner; machined shapes as his mills leave them. Rehearse on copies, then replay. "no custom steel parts" (12-23). No STEP export for machining.

## Files
- Change: A. Handles, PX2.SLDASM only as far as it must (backup first); BOM and order list source (`docs/procurement/shopping_list.csv`): new plate, wood, pins, springs, screws (M4x30 from 6 to 3) with offers from a French or European shop where missing
- New: `docs/cad/HANDLE-CAD-ASM/`, a change record in `data/cad_snapshots/` WITH its line in `classification.json`, the `cad_sync` accept commands for the coordinator
- Out of the assembly: HandleSwivel, TopHandle, their M6x16, the three M4 with nuts. Their files stay on disk, never deleted
- Must not change: the position of any other component (0.001 mm), the carriage and trigger, the configurations Load and Preload

## Steps
1. Mates to pivots and real faces, few and named; the handle moves with one named angle, limits at down and folded; lock, lever and key follow it.
2. Two named handle positions, Down (default) and Folded, that work in Load and Preload.
3. Take the old handle out: components, their mates, patterns and references; no dangling mate, nothing suppressed.
4. Clearances down, folded and at 12 places between, against everything, limbs and strings latched and at rest and the cocking arm's sweep included: against DESIGN.md part 3 within 0.1 mm. Each whole-assembly check in its own call (SolidWorks crashed on one on 12-26).
5. Mass and centre of gravity old against new.
6. One picture: down and folded, no codes, for Gabriel.
7. **From HANDLE-CAD-BODY's audit (12-27), both allowed as edits beside the files above (backup first):**
   - Before mating the cheeks: the body pocket's step has the cutter's R1.5 corner, the cheeks (`HandleCheekRight`, `HandleCheekLeft`) are still sharp there and would bear on it and stand proud. Round the cheek at that step in the sketch that makes it, then check cheek against pocket: no overlap, seated on its floor.
   - Once HandleSwivel is out of A. Handles: delete Sketch16 from HandleStock, the old grip's last sketch, kept only for the swivel. Check the three derived parts (0 errors, same volumes).
8. **Assemble the parts as they are drawn now** (Gabriel 12-27: "Assembling the handle will maybe help reveal some issues too so it shouldn't be pushed off until we check everything"). Some will be redrawn for easier milling later (HANDLE-EASY-CAD): mate to pins, bores and seats that will stay, not to outlines or rounds. Write down everything the assembly shows that is awkward, tight, impossible to put together in order, or out of a tool's or a hand's reach: a short list in the handoff under "What the assembly showed", for HANDLE-MILL-PLAN.

## Done when
0 rebuild errors, 0 dangling mates, the handle folds in the CAD by one angle, clearances as solved, old handle out, order list source updated.

## Second pair of eyes
Gabriel, 12-27: "For every agent on the handle mechanism, have a Fable 5.2 agent check their work and suggest improvements if possible". Before you finish, start one subagent on model `fable` (Fable 5.2) with this spec, your result and your files, read only. It checks the work and suggests improvements. Take what is right, answer the rest in one line each under "## Fable review" in your handoff. You still check every number yourself. The coordinator also has one looking at the work in progress: answer its points there too.

## Size and budget
- Size: 3 agent-hours. Test budget: 15 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
SolidWorks crashes twice on the same step, or an overlap needs a changed part.
