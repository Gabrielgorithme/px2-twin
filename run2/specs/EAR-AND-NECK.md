# EAR-AND-NECK: two small weak spots get more metal before they are drawn again

## Why
FEWER-SCREWS (12-28) found two spots over yield that have nothing to do with the screws, and both parts are about to be redrawn anyway (POSTS-SCREWS-CAD). A short margin is fixed with geometry first (`run2/DESIGN_LOCK.md`).
1. **Bolt hold bracket (small plate on the body that holds the bolt's spring arm), corner of its ear:** 224 MPa off the corner (u 1.16 of 193, 5052), 563 in the corner drawn sharp, worst dry fire 280 N.
2. **Lever's middle arm, neck beside the rear pin at (-38.8, 8.0):** 592 MPa (u 1.29 of 460, 7075) when the lever snaps back with 2708 N, an upper bound; about 1670 N with the body free (LEVER-LAND).

## Inputs to use, not re-derive
- `docs/handoffs/FEWER-SCREWS.md`, `docs/fe/fewer_screws/bracket.py`, `midarm.py` and results; `docs/cad/FEWER-SCREWS/bracket_edit.py`, `midarm_edit.py`; SMALL-PARTS, LEVER-RING, TRIGGER-TOUCH (the arm's pocket and trigger room), LEVER-LAND

## Files
- Change: `docs/fe/fewer_screws/`, `docs/cad/EAR-AND-NECK/`, `docs/handoffs/`
- Must not change: any CAD file, NutV2

## Steps
1. Bracket: the ear with a real inside radius (his 4 or 3 mm cutter, or the true bend radius if it is bent: say which it is), wider or thicker where there is room, or 6061/7075 off stock already on the list. u 0.85 or less in the worst dry fire, no yield. The bolt arm's free movement and SMALL-PARTS' stop screw stay.
2. Middle arm: widen the neck by the least that brings the snap-back at 1670 N to 0.85 and at 2708 N under yield, if the room allows; if not, say what is left. Both halves, no added set-up, his outline's flow kept, clearances of the whole swing and the trigger's room (`tools.trigger_room`) read again.
3. Two densities at both spots. The edits go into the two existing scripts as named dimensions, marked never run.

## Done when
Both spots have a shape under 0.85 or a clear "not possible, because", with one picture old against new each, parts named in plain words.

## Size and budget
- Size: 2 agent-hours. Test budget: 5 min. Memory class: medium. needs_sw: none. Audit tier hint: light

## Out of scope; stop and park if
A new purchase, an extra set-up, or a change of the look that he would notice at arm's length.
