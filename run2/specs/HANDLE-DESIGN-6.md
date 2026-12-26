# HANDLE-DESIGN-6: smaller linkage, a harmonious upper part, and the real worries fixed

## Why
Gabriel, 12-26, on the 3D view of HANDLE-DESIGN-5: "Before we put the handle into the cad : The linkage at the back looks kind of monstrous in the normal position, it's alright but if we can make it smaller I'd like to. The old upper part of the handle is just cut abruptly, we'd need to make it more harmonious and maybe incorporate wood there as well. Also they should try to think of everything that's going to go wrong with this mechanism, keep the worries that aren't paranoid, and fix them". The rest of the design stands: his wood on two bones, Swing links, ball-mill finish.

## Inputs to use, not re-derive
- `docs/handles/fold/option5/` (scripts, solids, solves), `docs/handoffs/HANDLE-DESIGN-5.md`; `C:/PX2work/scratch/handle_3d/` (the 3D view and its `build/bake.py`)
- `C:/PX2work/run2_state/HANDLE_WORRIES.md` from HANDLE-WORRIES, running beside this: read it before fixing the final shape
- Today's CAD export for the part above the grip; `run2/lock/2_build.md` handle lines

## Lock lines
DESIGN_LOCK rule 2; "Added metal follows the part"; no sharp vertical inside corner; internal corners R1.1 or more; no custom steel parts; u 0.85 or less; his knurl or better.

## Files
- New: `docs/handles/fold/option6/`, `docs/handoffs/HANDLE-DESIGN-6.md`, `docs/cards/HANDLE-DESIGN-6_*.png`
- Must not change: his CAD, the twin, option5

## Steps
1. **Linkage smaller in the normal (down) position.** Measure what he sees: outline area and how far it stands out behind the grip, today against each try. Search the pin places, link lengths, cam and horn size, link width and thickness (the horn and cam behind the grip above all); hide what can be hidden between the bones or behind the wood. Hold: u 0.85 in both locks, the folded place, 2 mm to the arm's sweep, short-of-home band no wider than now. If size and strength pull apart, show the curve in one line and take the best middle. If the links can't get clearly smaller, say so and show how much smaller the Thumb ledge (his backup) would look.
2. **Upper part.** The metal left from today's handle between its three black screws, the bow and the grip looks cut off. Say first what that part is in his CAD and what is really left of it. Redraw it as one flowing shape from the bow into the bones, in his style; try it with wood on it (cheeks that continue the grip's line, same maple) and without. No change to the riser or the trigger parts. Machinable in his set-ups.
3. **Worries.** Fix every "fix" of the list in the shape, parts or assembly; one line each on how. What stays open goes on the mock-up list.
   **For the CAD later (Gabriel 12-26, `run2/lock/6_solidworks.md`, "Old shapes are removed, never erased with a cut"):** read today's part's feature list from the existing exports or inventories (no SolidWorks needed) and write in the handoff which of its features would be deleted, edited or kept, what hangs on them, and whether a clean rebuild of the part is simpler. The shape must not depend on cutting away old material.
4. Motion, clearances, strength again on the final shape, two meshes where u is 0.6 or more. New load, missed in option 5: a sideways push on the grip, 150 N at mid-grip (CONCEPT.md, assumed), both ways, down and folded, through the links and pins. Folded and pushed back (240 degrees): solve on a clean solid; option 5 read 328 MPa at the foot of the ear by a 0.01 mm seam. Pins that only glue holds in, all four (A0, A, B, B0): one choice of where each is glued (HANDLE-WORRIES 1 and 2 against option 5's), not glue alone on B (hand calc. u 0.82 greased, 1.37 dry in the 400 N knock): a positive stop, or a push test and look that cover all four.
5. For him: the same 3D page with the new shape and a switch "before / new", both down and folded, wood on the upper part as a switch if both are good. No picture series. Files in `C:/PX2work/scratch/handle_3d/page_v2/`; the coordinator puts it online. Park with the question.

## Done when
One recommended design with solids, numbers old against new (size behind the grip, width, mass, parts, set-ups, u), the page, and the sorted worries answered; parked for his go. No CAD task before it.

## Size and budget
- Size: 5 agent-hours. Test budget: 5 min. Memory class: medium. needs_sw: none. Audit tier hint: full. Up to 3 subagents.

## Out of scope; stop and park if
His CAD, buying, the riser.
