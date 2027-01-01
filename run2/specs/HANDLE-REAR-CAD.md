# HANDLE-REAR-CAD: the new rear of the handle in his SolidWorks

## Why
Gabriel, 1 January 2027, 13:21, to the picture with the whole change (today against new, strip from the front, upper wood smoothed) and the question "Put it in your CAD?": **"Yes, all"**. That is the yes to both items of `docs/handles/rear/CAD.md`: the new rear with the strip, and the upper wood's face redrawn smooth.

## Inputs to use, not re-derive
- `docs/handles/rear/CAD.md` (every size, per part and feature), target solids in `docs/handles/rear/step/`, the strip's free shape as its table there. Handoff and audit of HANDLE-REAR-LOOK. How the last handle edit went: `docs/handoffs/HANDLE-LOOK-CAD.md`.
- Woods' targets lie in `C:/PX2work/scratch/handle_rear/shapes/final/` and `step/proposal/`.

## Steps
1. Backup by hash. Read the parts again: if one differs from what the sizes were made on, say what before you edit.
2. Rehearse on copies. `HandleBowPiece`, `HandleBoneLeft`, `HandleBoneRight`, `HandleWoodLeft`, `HandleWoodRight`, `HandleCheekLeft`, `HandleCheekRight`: **correct his existing sketches and surfaces, few named round dimensions; no cuts or lumps stacked on top.** Every curved face is one smooth surface, never a copy of a mesh or a chain of small faces; check with zebra stripes, look at it. Gabriel on the preview: "The curved surface look bumpy".
   The key's slot: flanks run on in the same plane from the lip through the new metal (a 0.03 step there gave 2970 MPa).
3. New part `HandleSeal`: TPU 98A, one piece, drawn in its closed shape in the bow, with the free shape for the print (squeeze 0.1) as a second configuration; mated to the left grip half. Print file (STL, free shape) beside the other print files. Named and coloured like his other printed parts.
4. Compare each saved part with its target solid: 0.05 mm on machined metal, 0.1 on wood and print. On the bow: 0 errors, 0 new warnings, handle down, half way and folded, key and lever in both positions; no clash new against today, except the strip's squeeze, listed.
5. Save in one go, read back, nothing else changed. `HandleLeft`, `HandleRight`, `HandleMiddle`, the middle plates and the tensioner's configurations untouched; `NutV2` is not opened for saving.
6. Lists: the strip in the print list, the two hand-drilled 2 mm holes and the glue in the assembly steps, the 2 mm flat cutter's pockets in the milling notes of the grip halves.
7. One picture from SolidWorks: before / after from the views he approved (`docs/cards/HANDLE-REAR-LOOK_final.png`), plus the front.

## From HANDLE-REAR-LOOK's audit (1 January)
- The side woods' target solids exist only in scratch: first copy `HandleWoodLeft.step` and `HandleWoodRight.step` into `docs/handles/rear/step/` and commit them.
- Key's slot: a 0.03 mm step is inside what his mill does. Measure the saved flanks (one plane, no step above the lip), and write in the milling notes of both grip halves: each flank in one pass, same set-up, no proud step above the lip. If a small relief above the lip (metal set back 0.1 to 0.2, never proud) makes the slot safe against such a step, draw it and say so.
- The strip is unproven (9 N is a hand estimate, walls 0.33 to 0.5): in the assembly steps, print and try one strip before the two 2 mm holes are drilled, and before the halves are cut if possible.

- **Tensioner first:** Gabriel compared trial tips in PX2 on 1 January and may have left or saved one active. Read the bar's referenced configuration in `PX2` and `A. Handles` before the backup's reading and before you save: it must be `Default` (today's bar). His open PX2 follows the lock's rule: closed without saving only if nothing but assemblies is unsaved and he is not working in it.

## Done when
The acceptance lines hold.

## Size and budget
- Size: 4 agent-hours. Test budget: 10 min. Memory class: light. needs_sw: edit. Audit tier hint: full.

## Depends on
- HANDLE-REAR-LOOK (sizes, target solids)
- TENS-TIP-CONFIG (it has the bow open and saves it)

## Out of scope; stop and park if
A shape SolidWorks refuses and that would need another look than the one he approved; any row that would pass 0.85; new studies. He uses this PC: if he is working in SolidWorks, wait.

## Changed on 1 January, about 15:10
Gabriel rejected the redrawn upper wood at its zebra stripes. `HandleCheekLeft` and `HandleCheekRight` stay as they are in his files; HANDLE-SKIN redraws them. The acceptance line on curved faces then counts for the other parts only, and the strip must fit today's upper woods.

## Added on 1 January, about 15:30: one limb clamp looks different (at the very end, after your own parts are saved)
Gabriel: "Minor fix, one of the limb clamps is a different material than the 3 others in the cad". That is the yes for this fix.
The four on the bow: `LimbClamp` (Default and Lower), `MirrorLimbClamp`, `SDSliderTest/MirrorLimbClamp1` (Lower). The last read says 7075-T6 (SN) and the same mass for all four, so look at what he sees: appearance and colour on part, configuration, body, feature and face, and overrides in the assemblies and their display states. Name the odd one and its difference, give it what the other three have, at the lowest level that holds it. Shape, material name, mass and mates stay. Backup first; if a file besides the clamp itself has to be saved, say which and why.
Done when all four read the same in material and appearance, shown in the handoff as a small table old against new.
