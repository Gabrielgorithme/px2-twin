# HANDLE-SKIN-CAD: the handle's clean skin in his SolidWorks

## Why
Gabriel, 1 January 2027, 16:32, after turning the new skin in 3D beside today's, to "Okay to put it in your CAD? Changes upper woods, metal strip, bow piece": **"Yes, put it in"**. He left no comment on a spot.

## Inputs to use, not re-derive
- `docs/handles/skin/CAD.md` (lines, sections, named sizes, order of cuts), target solids in `docs/handles/skin/step/` (frame B), `docs/handles/skin/master.json` (the one patch). Handoff of HANDLE-SKIN.
- What is in his files now, and the traps met: `docs/handoffs/HANDLE-REAR-CAD.md` and `docs/handoffs/_log/HANDLE-REAR-CAD.md`. The bow piece opens with `OpenDoc6`; `ActivateDoc3` on it hung once.

## Steps
1. Backup by hash. Read the parts again; the tensioner's configuration in `PX2` and `A. Handles` must be `Default`.
2. On copies, the one thing nobody has tried: can SolidWorks hold the patch? First the patch itself (imported surface, or a spline surface made from `master.json`), then a boundary surface from its sections. Keep the one within 0.05 mm of the target whose stripes are clean. Say which it is, and what stays editable: an imported surface is fixed, so the edges, flat sides, holes and rounds round it keep named dimensions, and the way to replace the surface is written down.
3. `HandleCheekLeft`, `HandleCheekRight`, the strip on `HandleLeft` and `HandleRight`, the two lower ends of `HandleBowPiece`: cut from that surface. Today's faulty faces go out of the tree, no second skin stacked on them. Every other face stays.
4. The bow piece's nine equations still follow `Plate_T`, `PlateTop_Z` and `Half_W` by +/-0.1 with 0 errors, or the line that no longer can is named.
5. Look at it on the bow with stripes, from his views and up close at the worst spot, as a person who has to sign it. He is not the one who finds the ripple.
6. Against the targets: 0.05 mm on metal, 0.1 on wood. Fold in 47 positions, strip, screws and lever free. 0 errors, 0 new warnings. Saved in one go, read back, nothing else changed; `NutV2` untouched.
7. One picture from SolidWorks, before and after, the views of `docs/cards/HANDLE-SKIN_clean.png`, stripes below. Milling notes: cutters and set-ups of the changed faces.

## Lock lines
`run2/lock/` for 2027-01-01 (visible shapes are designed, rounds cut with a smaller cutter), `6_solidworks.md`.

## Files
- Change: the five CAD parts named above, `docs/cad/HANDLE-SKIN-CAD/`, `docs/cards/`, milling notes, handoff
- Must not change: any other CAD part, the twin

## Numeric rules
Design target 0.85 on loaded sections (guideline; the handle's sections stay as thick as in `docs/fe/handle_rear/`, or say so).

## Done when
The acceptance lines hold.

## Size and budget
- Size: 3 agent-hours. Test budget: 10 min. Memory class: light. needs_sw: edit. Audit tier hint: full.

## Depends on
- HANDLE-SKIN: sizes and target solids

## Out of scope; stop and park if
SolidWorks holds neither surface cleanly; a look other than the one he turned in 3D; new studies. He uses this PC: if he is working in SolidWorks, wait.
