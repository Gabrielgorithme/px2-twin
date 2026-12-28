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
2. Front holder: FEWER-SCREWS keeps both screws, so both holes deep enough (6.0).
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

Shopping list: BODY-PINS dropped the pack of 5 mm dowels, RETAINER-FLAT needs it (5 m6, pins cut to 13.5): it stays on the list.

## From RETAINER-FLAT's audit (passed, 12-28 17:29), and Gabriel's answer
- He said yes at 17:24: posts in 6061, the hidden mark at the pin's end is fine, that spot only (`run2/lock/2_build.md`).
- **Pins, holes, drawing and shop list: only the table in `docs/handoffs/POST-ONE-KIND.md`** (12-28 21:52). Left and right posts are the same part: both pin holes at s +-7.50, drawn 5.03, 5.02 to 5.035; `LOOSE_S = 7.5`, `SNUG = LOOSE = 5.03`, the `Right` configuration goes. It replaces POST-WAY-ROUND's -7.0 hole and every older size. Pin 13.5, straight side 12.6 to 12.9, pushed in so that 4.2 to 4.3 stands out on each side: the centring keeps the mark at the size Gabriel accepted. It goes on the drawing and the bench sheet, with the check that a pin can't slide in the riser by hand.

## Prepared, never run in SolidWorks (12-28)
`C:/PX2work/scratch/ahead/POSTS-SCREWS-CAD/AHEAD.md`: order in nine steps, draft scripts, solids of posts and riser that agree with RETAINER-FLAT's solved shape, values to read first. Check them, don't trust them. Final hole places, depth and pin length come from `docs/handoffs/POST-ONE-KIND.md`. FEWER-SCREWS' 0.6 edge breaks on the riser, if it keeps them, are not in those scripts. Bench sheet: each post must lie flat by hand, without a gap, before its M5 goes in; ream each pair of pin holes in one set-up. Not checked yet: room at rest and folded.

## From FEWER-SCREWS (12-28)
Its section "For BOW-EDITS-CAD (POSTS-SCREWS-CAD)" lists scripts and order; the bracket's ear and the middle arm's neck come from `docs/handoffs/EAR-AND-NECK.md`. Drawing note on the front holder: don't cut before one printed cushion has been pressed (its push at a known squeeze); the holder's 0.82 to 0.84 holds up to about 765 N per cushion.

## From the audits of POST-ONE-KIND and EAR-AND-NECK (passed, 12-28 21:52)
- **Bench sheet, post holes:** nothing catches a hole that is too big, and one of 5.05 or more makes the mark larger than the one he accepted. Mill a trial hole in 6061 scrap first; a post is good if its holes are 5.02 to 5.035: the dowel goes in by hand and a 5.04 gauge doesn't (rule in `READY_TEXT.md`, below). Name a stock gauge or a home way to do it.
- **Lever's middle arm:** measure the gap to the outer arm plate, lever folded, on the copy before the real files change (0.70 mm computed, 1.20 today, pin play and flex left out). Under 0.4 read: stop and tell the coordinator. Put a 0.2 to 0.3 edge break at (-38.8, 7.9, 0) on the drawing of both halves; as a modelled round if SolidWorks takes it.
- That neck's fact reads right only with this beside it: local corner, still rising with the mesh (u 0.75, 0.79, 0.83, 0.91), u 0.64 to 0.67 more than 0.5 mm away.
- **Bolt hold arm's hinge** (`docs/handoffs/BOLT-HINGE.md`, audit passed 12-28 22:28): M3 x 10 socket screw instead of the M2 x 10, bracket ear tapped M3, arm's hole reamed 3.0. Its scripts have never run in SolidWorks: copy first. Bench sheet and buy list: **threadlocker in the ear's M3 thread is a required step, not a tip**: the ear reads u 0.54 with the thread held on both sides, 0.99 with play in it.
- **Bench sheet, told to Gabriel 12-28:** never cock the bow while it is clamped in a vise or to a bench: if the lever slips then, the middle arm's neck goes over yield (560 to 590 MPa at 2708 N, simulated). In the hand it doesn't (u 0.75 to 0.79 at 1670 N). Check that no existing bench step asks for it.

## Start here: scripts at the final sizes (12-28 22:57, never run in SolidWorks)
`C:/PX2work/scratch/ahead/POSTS-SCREWS-CAD/v2/`: `RUN_ORDER.md` (17 steps with expected values and what only SolidWorks can tell), `scripts/`, `check/`, `READY_TEXT.md` (buy list, tools, bench, drawings). It replaces the older drafts in the folder above it and the scripts in `docs/cad/FEWER-SCREWS/` and `docs/cad/BOLT-HINGE/`: three of those used whole-bow positions inside sub-assemblies and the bracket kept the wrong front hole. Check, don't trust.
- **More files change than listed under "Files"**, all follow-ons of passed changes: LimbCushion, Tensioner (one spare countersunk hole closed; his chamfers stay as they are), BoltHoldArm, BoltHoldSpring, SliderBody_SlotMaster and its six body parts, PlateMidarmV2_M, the post stock, new pin and screw files.
- **Decided (coordinator, 12-28): the riser's flat goes in as one added feature with its own named, fully defined sketch,** not by redrawing Sketch2: that outline has 30 segments, the web hangs on it and A. Riser crashed six times on 12-27. Say so in the change log so that patch_audit's line is explained.
- **Decided: the bracket's countersunk screw is drawn as it is bought, M3x6:** copy `M3x8 Countersunk.SLDPRT` to `M3x6 Countersunk.SLDPRT` with length 6 (SMALL-PARTS, point 6).
- Not checked anywhere yet: the thicker front holder and cushion against their neighbours, limb at rest and at full draw. Do it on the copy, before his files.
- A. Riser: run `look` first, save after every step, and stop after two crashes on the same step; hand over with what is saved.
