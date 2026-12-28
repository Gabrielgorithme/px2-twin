# POSTS-SCREWS-CAD: limb posts on two pins, the riser's holes and the dropped screws go into the CAD

## Why
Second half of BOW-EDITS-CAD, split off on 12-28 so that the limb tips, magnet, pins and trigger fix don't wait for these. Gabriel 12-27: "Don't wait for me for CAD"; he is shown old against new after.

## Inputs to use, not re-derive
- `docs/handoffs/RETAINER-FLAT.md`, "What to draw", and **Gabriel's answer** to its question (hidden mark at the pin's end: posts in 6061, or the same shape in 7075), in `run2/lock/`. No answer, no pin holes: park.
- `docs/handoffs/FEWER-SCREWS.md` and its edit scripts; `docs/handoffs/RISER-FLAT.md`; `run2/specs/RISER-FRONT-HOLE.md` (this task replaces it)
- `C:/PX2work/scratch/ahead/BOW-EDITS-CAD/AHEAD.md` rows E and F, and `docs/handoffs/BOW-EDITS-CAD.md` for what changed just before

## Lock lines
`run2/lock/6_solidworks.md`: "Don't wait for me for CAD", backup, copies first, correct the original sketch or feature, named dimensions, saves, crash list.

## Files
- Change in his CAD: riser, limb posts, front limb holder, bolt hold bracket, body front, lever's middle arm (only what FEWER-SCREWS passed) and the assemblies that hold them; `docs/cad/POSTS-SCREWS-CAD/`, change records with their lines in `classification.json`, shopping list and hardware lines
- Must not change: every other file (hashes before and after), `NutV2`, cam tracks

## Steps
1. Posts and riser pocket edge first, mates moved from the M3 holes to the pin holes before the M3 holes go, then the riser's front M4 holes: depth from RISER-FLAT with the flat edge (6.0), load per screw from FEWER-SCREWS.
2. Front holder: either one screw in the middle (FEWER-SCREWS' yes) or both holes deep enough, never both.
3. The other passed screw changes. A change that fails stays out and doesn't hold up the others.
4. Whole bow: 0 errors, clashes at rest, full draw and folded, every screw reachable, limbs and cams free. Then tell COORDINATOR "SolidWorks free", then pictures, records, handoff.

## Done when
Every change that passed is in the CAD, saved one by one, 0 rebuild errors, one picture old against new per change, no codes.

## Size and budget
- Size: 3 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
Two changes can't both go in, or one makes a part clearly harder to machine.

## From RISER-FLAT's audit (12-27, passed)
Before the front limb holder's two M4 holes get their depth: the load per screw must be known for the shot and for a dry fire. RISER-FLAT's 203/399/777 N per screw, the 3.5 margin and the thread's u 0.43 come from full-draw cushion loads only. FEWER-SCREWS works it out; read its numbers first.

Shopping list: BODY-PINS dropped the pack of 5 mm dowels, RETAINER-FLAT needs it (5 m6, pins cut to 13.6): it stays on the list.

## From RETAINER-FLAT's audit (passed, 12-28 17:29), and Gabriel's answer
- He said yes at 17:24: posts in 6061, the hidden mark at the pin's end is fine, that spot only (`run2/lock/2_build.md`).
- **Pins, holes, drawing and shop list: only the table in `docs/handoffs/POST-WAY-ROUND.md`** (merged 12-28 18:54). It replaces RETAINER-FLAT's 13.6 and its audit's 12.9 to 13.1: pin 13.5, straight side 12.6 to 12.9, pushed into the riser so that 4.2 to 4.3 stands out on each side. The centring is what keeps the mark at the size Gabriel accepted (the straight side then ends where it was solved): it goes on the drawing and the bench sheet, with the check that a pin can't slide in the riser by hand.

## Prepared, never run in SolidWorks (12-28)
`C:/PX2work/scratch/ahead/POSTS-SCREWS-CAD/AHEAD.md`: order in nine steps, draft scripts, solids of posts and riser that agree with RETAINER-FLAT's solved shape, values to read first. Check them, don't trust them. Final hole places, depth and pin length come from `docs/handoffs/POST-WAY-ROUND.md` (looser hole at s -7.0: a wrong post stays about 4 mm up). FEWER-SCREWS' 0.6 edge breaks on the riser, if it keeps them, are not in those scripts. Bench sheet: each post must lie flat by hand, without a gap, before its M5 goes in; ream each pair of pin holes in one set-up. Not checked yet: room at rest and folded.

**If `docs/handoffs/POST-ONE-KIND.md` says yes, its table replaces POST-WAY-ROUND's:** both holes equal, one kind of upper and one of lower post (Gabriel 12-28: "Does it have to not be interchangeable?").

## From FEWER-SCREWS (12-28)
Its section "For BOW-EDITS-CAD (POSTS-SCREWS-CAD)" lists scripts and order; the bracket's ear and the middle arm's neck come from `docs/handoffs/EAR-AND-NECK.md`. Drawing note on the front holder: don't cut before one printed cushion has been pressed (its push at a known squeeze); the holder's 0.82 to 0.84 holds up to about 765 N per cushion.
