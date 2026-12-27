# HANDLE-CAD-PARTS: the folding handle's new parts as clean, editable CAD

## Why
Gabriel chose grip A with the wood on top (12-26), decided the handle and not the trigger adapts to his hand, and on 12-27 morning, after the 3D page of the raised handle: "My one last request before putting the handle in cad is the thumb button, have it easy to grip with the thumb, right now it's all smooth". The button is done (`scratch/hinge_up/1/result_thumb/`), so this is the CAD work. Also his (12-26): "make sure cad changes happen cleanly when it does", not "15 operations in the cad tree just erasing them with a cut extrude".

## Inputs to use, not re-derive
- `docs/handoffs/HANDLE-GRIP.md`, `docs/handles/fold/grip_a/DESIGN.md` (part 5 making, part 6 CAD list), `docs/established/HANDLE-GRIP.md`
- Shapes: `C:/PX2work/scratch/grip/mockup/final/` (handle.json, motion.json: the solids of the strength check) and `C:/PX2work/scratch/handle_grip/solids/` (clean solids); lever: `C:/PX2work/scratch/hinge_up/1/result_thumb/` (NOTES.md: break outside edges 0.45, 20 % stiffer springs: together about 20 N with the key home, 30 N pulled); body corner: `C:/PX2work/scratch/hinge_up/1/result_clean/`. Placement in frame B.

## Lock lines
`run2/lock/6_solidworks.md`, all of it: named round editable dimensions from real datums; the feature that makes a wall is the one edited; old shapes removed, never erased with a cut; nothing suppressed or dead left; no sharp vertical inside corner; machined shapes as his mills leave them. Rehearse on copies, then replay. "no custom steel parts" (12-23). No STEP export for machining.

## Files
- New part files beside today's handle parts, plain names in his style (read his naming first): bow piece, bone left, bone right, short link, long link (one file, used twice), key, lever, three woods (left, right, middle), two cheeks, spacers; bought pins, screws and springs from the toolbox or as simple stock parts
- New: `docs/cad/HANDLE-CAD-PARTS/`, a change record in `data/cad_snapshots/` WITH its line in `classification.json`
- Must not change: any existing CAD file

## Steps
1. One layout sketch or part that holds the four pivots, the grip's lean and the hand height as named dimensions; the parts refer to it or carry the same named values. Say which and why; no fragile chain of in-context references.
2. Each part as a short tree: stock outline, pockets, holes, then rounds. Grip's swept outline as real curves with few points; mirrored parts by mirror where they are the same.
3. Knurl: its own named feature group at the end of each wood's tree, off in a "Light" configuration if it makes the rebuild slow (over about 10 s). The lever's four grooves are real cuts.
   The key's second bar has a crowned top (R120 along, R30 sideways, highest at |y| 5.9, about 0.05 mm lower beside the bones' inner face): its own named feature with those dimensions and a note "check with marking blue in the slot before first use; a flat top still doesn't yield (u 0.95) but bears on its edge". 0.05 mm is his mill's own error, so also say how he gets it for sure (a few strokes of fine paper on the two edges, for example).
4. Compare each part with its solved solid: 0.05 mm on faces that touch or carry (pins, tongue, seats, wedge, key, link), 0.2 mm on free grip surfaces. A difference is fixed in the CAD, not in the solid.
5. Materials: bones, bow piece, links, key, lever 7075-T6 as DESIGN.md says; woods walnut. Assembly notes: lock faces dry, no grease; edges broken 0.45 on the lever.
6. flat_mill_check on every metal part; one picture of all parts laid out.

## Done when
Every new part saved with 0 errors, sketches fully defined, within the tolerance of step 4, and nothing existing touched.

## Size and budget
- Size: 4 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
A solved shape cannot be made on his machine as drawn: park with the one part and a proposal.
