# FEWER-SCREWS: the screws that aren't needed go, and today's front limb holder gets a real check

## Why
Gabriel 12-27: "Good about the steel pins I'm open to it too, this crossbow has so many screws". A count (`C:/PX2work/scratch/ahead/FEWER-SCREWS/AHEAD.md`, `work/calc.py`, `today_proposed.png`) finds 78 screws and four joints, beside the limb clamps and limb posts, that can do with fewer. All of it is hand calculation.

## Inputs to use, not re-derive
- That page; `docs/handoffs/FE-RISER.md`; the results of RETAINER-FLAT, RISER-FLAT, SMALL-PARTS, LEVER-RING, BODY-PINS (their shapes win where they touch the same part)

## Files
- Change: `tools/fe/`, `docs/fe/fewer_screws/`, edit scripts, handoff
- Must not change: any CAD file, NutV2

## Steps
1. **First, today's front limb holder:** FE-RISER glued its seat and got u 0.56; by hand it is u 1.14 (6061) if its edges lift off the riser. Solve it in contact, screws tightened, both cushions and one alone, medium and hardest cushion (26 to 100 MPa, assumed), shot, dry fire, 25 000 cycles. Two densities.
2. Front holder with one M4 12.9 on the cushions' centre line, 2 mm thicker in the middle, 7075: same cases. One screw has no backup: say what happens to limbs, string and cables if it comes loose at full draw. If that can throw a part or hurt him, keep two. Room for the thicker part in motion.
3. Bolt hold bracket: two M3 in line instead of three (fits SMALL-PARTS' new tongue).
4. Front of the body: one M3 and its nut become a 3x24 dowel, reamed with the others (fits BODY-PINS' keeper; it must come out again).
5. Lever's middle arm: the front tie screw goes, only with LEVER-RING's shape; solve the side push on the grip. Its screw is drawn 2.1 mm beside its hole in the 25 December export: read it back.
6. One picture per joint, today against proposed, no codes. BOW-EDITS-CAD draws the yeses, he sees them after ("Don't wait for me for CAD", 12-27).

## Done when
Today's front holder has a trusted margin, each of the four joints has a yes or no with numbers, and the edit scripts of the yeses are ready.

## Size and budget
- Size: 5 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: none. Audit tier hint: full

## Swarm
Yes, until 1 January (`run2/lock/2_build.md`). One heavy calculation on this PC at a time, the rest on Winder (long queue: batch).

## Out of scope; stop and park if
Riser clamp, cable mount, knobs, carriage, trigger halves, axle caps: they stay. Stop if today's front holder is over yield: that is told first.

## From RISER-FLAT's audit (12-27)
Work out the front limb holder's two M4 in the shot and in a dry fire: load per screw from the cushion's force there, clamping, thread engagement and the hole depth they need. Only full-draw loads exist so far (FE-RISER; RISER-FLAT's 203/399/777 N per screw). BOW-EDITS-CAD drills by your numbers.

## RETAINER-FLAT: its shape is final, not merged yet (coordinator, 12-28 16:50)
It waits only for Gabriel's answer on a small mark at the pin's end (6061 or 7075 posts); the shape is the same either way. Read it from its branch: `git show run2/RETAINER-FLAT:docs/handoffs/RETAINER-FLAT.md`, "What to draw". For your front holder: post flange flat at n +9.50 with R3 corners, riser pocket flat at n +9.65. It has not been audited yet: if its audit changes a size, the coordinator tells you.
The loose-hole solve this spec used to ask for first is done there (loose hole refused on the limb-tip side, snug 5.02 to 5.03 instead): nothing left for you.
