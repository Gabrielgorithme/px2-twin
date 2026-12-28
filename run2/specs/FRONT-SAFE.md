# FRONT-SAFE: nothing can press on a limb, no cam goes on the wrong side, no cap screw comes loose

## Why
A bench walk through building the bow half (`C:/PX2work/scratch/ahead/BENCH-FRONT/AHEAD.md`, `BUILD.md`, `old_new.png`) found things that look right when built wrong, two of them a safety matter. Nothing is machined yet.

## Inputs to use, not re-derive
- That folder; the clamp's solved model (`docs/handoffs/FE-BOW.md`), `docs/handoffs/KNOB-EDGE.md`, `DRYFIRE-HITS.md`, `BUILD_STRINGS.md`; LIMBCLAMP-ONE's new shape and loads

## Files
- Change: `docs/cad/FRONT-SAFE/` (edit scripts, pictures), the bench and string sheets, handoff
- Must not change: any CAD file (SMALL-EDITS-CAD applies the scripts), cam tracks and outline

## Steps
1. **Cushion screw:** on the newest shapes, is the hole through and how far is the screw's tip from the bent limb, at rest, full draw and dry fire? Close the printed cushion's hole, 2 mm or more of rubber left: does the cushion's stiffness (the limb's root loads use it) stay the same? A longer screw from the kit must not reach the limb either. Edit script. Better if it holds: no screw at all, a button printed on the closed cushion that snaps through the holder (hole 3.1 to 5.0; `C:/PX2work/scratch/ahead/FEWER-SCREWS/AHEAD.md`, best five no. 1): four screws fewer, nothing hard near the limb.
2. **Cams swapped:** confirm with solids that each cam turned over fits the other side, and where the string then runs. Best guard: a shape that can't be put on wrong for free, else a mark on the string side. Gabriel said yes on 12-27 ("Sure") to a small milled dot on the string side of each cam if no shape makes the swap impossible: shallow, cut in the set-up that already mills that face, in a low-stress spot (margin 1.3 kept, shot and dry fire), visible with the string on.
3. **Axle cap screws** (8 countersunk M3x8, 2.9 mm of thread): their load from the existing clamp model, shot and dry fire, today's clamp and the one-piece one; torque, threadlocker, check interval. Too much: geometry first.
4. **Limb post nuts** that no ordinary tool holds: hand over to RETAINER-FLAT's result (one pin, or a shape he can mill), whichever it says. Gabriel 12-27: "I can't machine square holes there so careful". This holds for every pocket you propose.
5. **Relaxing the bow and changing string and cables without a press** (`BUILD.md` section 2): check the method as someone who could be hurt by it: strap force, what happens if it slips, eyes and hands out of the line, never cocked. It goes into his string sheet only if it is safe with what he owns.
6. Sheets: M3x8 only at the caps, M4x12 bottoms in the rear holder, knob right way up and its size, no grease and 10 N m at the knob screw, and the safety sentence on a broken string (DRYFIRE-HITS).
7. One picture old against new per change, no codes.

## Done when
No screw can reach a limb, a swapped cam is impossible or obvious, the cap screws have a load and a margin, the sheets are written, scripts ready for SMALL-EDITS-CAD.

## Size and budget
- Size: 3 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: none. Audit tier hint: full

## Swarm
Yes, until 1 January (`run2/lock/2_build.md`). One heavy calculation on this PC at a time, the rest on Winder.

## Out of scope; stop and park if
A cap screw is over its limit and no simple shape solves it.

## From HANDLE-CAD-ASM's audit (12-27)
With step 6's sentence for his sheets, add one more: "Fold the handle before cocking": handle down, the arm hits the grip about 96 degrees into its 132.7.
