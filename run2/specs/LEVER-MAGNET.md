# LEVER-MAGNET: two small magnets keep the cocking lever folded

## Why
Gabriel, 12-27: the hand bar's round pocket is for a "Magnet so it locks". In the CAD it faces an empty 7 mm gap between the two middle body plates, so it grabs nothing. Shown the picture and asked about a second magnet and its steel strip in the CAD and the bar's pocket at 3.1 mm, "if the body plates pass their strength check": "Nope that's great" (nothing else in mind, go ahead). Source: `C:/PX2work/scratch/mill_all/magnet/DESIGN.md`, `magnet.png` (read only).

## Inputs to use, not re-derive
- That folder; the middle plates' studies (`git grep -n "MidPlateV2" -- docs/established`), their models and cache; TOY-STOP (the lever's real stop and landing energy); `docs/mfg/MACHINING_NOTES.md`

## Lock lines
`run2/lock/6_solidworks.md`: the feature that makes the shape is corrected, named round dimensions, copies first, backup, inside corners R1.1 where stressed. u 0.85.

## Files
- Change in his CAD: `ArmSpacer` (pocket 2.8 to 3.1 deep), `SliderBody_MidPlateV2` and its mirror (the strip's two shallow pockets in the inner face); new parts: steel strip 9 x 5 x 2, magnets 6 x 3 and 6 x 2, placed in the assembly; shopping list (both magnets, epoxy, strip from scrap); change record with its line in `classification.json`
- Must not change: every other file (hashes); the plates' outside; anything in the carriage's or the lever's way

## Steps
1. CAD read-back of the place, the gap, the plates' slot beside it (1.05 mm stays) and what moves there, with today's plates (their pockets changed on 26-27 December).
2. Strength of the plates with the two pockets: cocking, shot, the lever landing on the body (12 J case and the 1.0 to 1.5 J hand-over), two densities from u 0.6. If it fails: smaller or moved pockets, else no pockets and a 7 mm strip glued between the plates.
3. Metal over the bar's front screw hole with 3.1 mm (0.36 said): enough, or screw or pocket moved a little.
4. Magnets never touch when the lever hits its real stop; clear through the whole swing.
5. Apply, fits, 0 errors, one picture. In the notes for assembly: which way round the magnets go, glue, fit them after all filing.

## Done when
Magnets, strip and pockets are in the CAD, the plates pass, the magnets keep their gap at the lever's hard stop, both magnets are on the list, 0 rebuild errors.

## Size and budget
- Size: 3 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Swarm
Yes, until 1 January (`run2/lock/2_build.md`). One heavy calculation on this PC at a time, the rest on Winder.

## Out of scope; stop and park if
Neither the pockets nor a glued strip works.

## Work done ahead
A subagent works ahead on this task since 12-27 18:45: `C:/PX2work/scratch/ahead/LEVER-MAGNET/` (`AHEAD.md`, read only for you). If the page is there, start from it: check its shape against the live CAD and its loads and solves against their sources, then apply; don't solve again what holds. If it isn't there yet, begin with the CAD read-back and look again. Its numbers count only once you have checked them.

## Split, 12-27 19:00 (wins over the lines above)
SolidWorks was reserved 70 % of its time by tasks that were calculating. So this task doesn't open SolidWorks: it ends with the exact shape, margins old against new, clearances, and one edit script per change in `docs/cad/LEVER-MAGNET/` (reads the live geometry back first and stops if it isn't what the design assumed; corrects the feature that makes the shape, named round dimensions; reads the result back). `SMALL-EDITS-CAD` runs the scripts. The CAD read-back steps above become checks inside the script; geometry here comes from the newest export and records.

## With the other changes (12-27, `C:/PX2work/scratch/ahead/TOGETHER/AHEAD.md`)
- **The dry fire governs the middle plates** (u 0.84 to 0.85, worst of 30 over yield): it is a load case of step 2, first in line.
- PlateArm is also LEVER-RING's: agree on one shape if the hand bar's screw moves.

## Bench walk of the body (12-27, `C:/PX2work/scratch/ahead/BENCH-BODY/AHEAD.md`; check it)
- The strip goes in before the inner plates close, never after: say so in the assembly notes.
- The hand bar's hole stays blind with about 0.8 mm: an uncut screw would push through 0.36 mm and pop the magnet out.

## The work ahead is complete (12-27, `C:/PX2work/scratch/ahead/LEVER-MAGNET/AHEAD.md`; check it, newer than the lines above)
- Its picks: strip's pockets 1.1 deep in `Sketch_LugPockets` / `Cut-LugPockets` (one sketch, one cut); two equal 6 x 2 N52 magnets and a 2.2 deep bar pocket, so 1.26 mm stays over the screw hole instead of 0.36. This replaces the 6 x 3 magnet and the 3.1 pocket Gabriel said go to: same thing for him, stronger bar, slightly less pull (about 2.3 to 2.85 N, hand calculation).
- The bar's screw hole runs straight through: it can't be made blind.
- Not checked there: the strip against the carriage's bush and GUIDE-PAD's new pad.
- The lever's landing on the plates is LEVER-LAND's: if it moves the touch or adds a pad, the magnets' 0.5 mm gap at the stop changes.
