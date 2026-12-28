# BODY-PINS: every cross pin of the body stays in, and wear parts can be changed

## Why
A bench walk through building the body (`C:/PX2work/scratch/ahead/BENCH-BODY/AHEAD.md`, `BUILD_ORDER.md`, `bench_body.png`) found pins with nothing to keep them in. The rear carriage pin carries the string while cocking: if it walks out, the string lets go. Nothing is machined yet, so it can still be solved in the shapes.
Gabriel's goal: very clever parts that do their jobs excellently and are as easy to machine as they can be. No custom steel parts; bought parts are stock.

## Inputs to use, not re-derive
- That folder; `docs/procurement` rows P14, P15, P16, S4; `docs/handoffs/HW-BUY.md`, `TRIG-22.md` (headed 5 mm pin with a clip), `CAD-GAB3.md`, `PINS-SIMPLE.md`; `docs/trigger_hw/bench_sheet.md`
- The specs of LEVER-RING and SMALL-PARTS: the crank pin and the bushes are theirs

## Lock lines
`run2/lock/2_build.md`, `3_*`, `4_*` (trigger: function validated, `NutV2` frozen); bought parts rule and "no custom steel parts" in `run2/DESIGN_LOCK.md` and the log

## Files
- Change: `docs/cad/BODY-PINS/` (designs, pictures, scripts), `docs/trigger_hw/bench_sheet.md` (build order), handoff
- Must not change: any CAD file, `NutV2`, the shopping list (propose the lines)

## Steps
1. On the newest shapes (plates, guide and Tensioner changed 26-27 December): is each finding true? Look first for a decision or a part that already answers it.
2. **Four pins** (lever pivot 3 x 33, front carriage pin 3 x 33, rear carriage pin 5 x 33, crank pin 3 x 27): sideways forces, what covers each end through the whole motion, and the simplest keeper for each. Compare closed holes in the neighbour part, a pad or plate that covers the end, a stock headed pin or shoulder screw with a clip, push-on rings on longer dowels. Strength of the rear pin at the string's load (600 N case) for anything softer than today's dowel.
3. **Sear stop block (printed, a wear and safety part) can't be changed without breaking bonded pins:** a slot through the right middle and outer plate as proposed, or something cleverer. Plate strength at the slot (dry fire governs, u already 0.84 to 0.85).
4. **Safety bolt has nothing to turn it by:** the slots proposed, or simpler.
5. `BUILD_ORDER.md` checked and merged into the bench sheet, with the mistakes that show late and their guards (uncocked push-back of the trigger spring, latch test upside down).
6. One picture old against new per change, no codes, and an edit script for each: BOW-EDITS-CAD draws what passes, he sees it after ("Don't wait for me for CAD", 12-27).

## Done when
Every cross pin has a keeper that is shape or a stock part, the block can be changed, the bench sheet has the full order, and each change comes with its picture, strength and what it costs.

## Size and budget
- Size: 4 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: none. Audit tier hint: full

## Swarm
Yes, until 1 January (`run2/lock/2_build.md`). One heavy calculation on this PC at a time, the rest on Winder. A Fable 5.2 agent reads the result before you finish.

## Out of scope; stop and park if
The rear carriage pin can't be kept without a custom steel part.
