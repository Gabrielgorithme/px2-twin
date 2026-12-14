# SEAR-BUSH: the sear roller becomes a stock DIN 179 drill bush, with nothing hardened for Gabriel to modify (12-14)

His words, 12-14: "Yes, queue the 7mm bushing. It has to be studied carefully to preserve all the progress we made on
the trigger mechanism, but trying to avoid buying expensive parts and especially me having to make or modify precision
hardened stuff: that's not really in my abilities".

Start from SEAR-BEARING (main: docs/handoffs/SEAR-BEARING.md, docs/sear_bearing/). Its variant B2 is a DIN 179 A
4 x 7 x 8 bush as a Ø7 roller with the axle moved 0.5 mm. The latch rows match to 0.01 N, block pressure 906 → 862 MPa,
and the creep margin is thin: worst build 3.98° against the 4° limit. **But B2 still has him cut the hardened bush from
8 to 5 mm and lap it, and the needles are still stock 1 x 5.8 ground to 4.8 (S9). Both are exactly the precision work on
hardened parts he can't do. This task removes both.**

## 1. Every hardened part as bought, or garage work at most
Refined by Gabriel 12-14: "I can do some cutting and sanding on hardened steel but it's only stuff anyone can do in their garage with modest tools and aptience" (DESIGN_LOCK, hobby hardware).
Prefer as bought. A garage cut and sand of the bush's width (about ±0.1 mm, its end faces aren't rolling surfaces) is
acceptable if it clearly beats the other options. Then say whether the 5.2 slot works with a ±0.1 width, and adjust
the slot if not. Bringing nine Ø1 needles to 4.80 each is still out (a batch of tiny parts to size): use a stock needle
length. Compare the as-bought layout and the one-cut layout in a short table (parts, his steps, cost, gate margins), and
pick the easier one that passes.
- Roller: a DIN 179 bush (or an equivalent stock hardened ground bush) at a stock length, uncut. Look up the real stock
  lengths for bore 4 / OD 7 (and nearby sizes, such as bore 3 / OD 6, if a length fits), from his sources.
- Needles: a stock needle-roller length that fits inside the chosen bush, unground. For example NRA 1 x 5.8 in a 6 mm
  long bush, or another stock Ø1 or Ø1.5 length. Check the needle count, the end clearance and C0.
- Axle: a stock hardened dowel, at most cut roughly to length where its length is not critical.
- If no stock width fits the current 5.2 fork slot, change the geometry instead of the part: widen the fork slot (and
  whatever stacks with it: sear plates, cheeks, spacers) to the bush's stock width plus clearance. Say every dimension
  that changes and why.

## 2. Preserve the trigger work: the gates (all must pass, labelled simulated, hand calculation or assumed)
- Every latch rule from TRIG-CHK1 / TRIG-CHK2 / TRIG-FIX / TRIG-NOBLOCK, re-run on the final geometry with the latch
  twin: engagement, hold, release, trigger pull in its window, creep in 2-4°, no-block. Compare row by row with today's
  values, in a table.
- A full tolerance Monte Carlo at his machining tolerances (SEAR-BEARING section 4.3's gate). The creep must stay inside
  2-4° with a real margin. B2's 0.02° isn't enough: aim for at least 0.15° worst case, and use the geometry freedom (the
  axle position along the force line, the slot floor) to get it back. If no stock-only design reaches a margin you'd
  defend, stop and card it with the numbers. Don't loosen the 2-4° rule.
- Contact on the 7075 release block (Hertz, shakedown basis as TRIG-NOBLOCK), the needle set's static safety at
  600 N (at least today's 3.19, or say why less is still enough), and the sear sections around the moved holes
  (FE or a hand check, under the existing margins).
- The frozen D2 nut and its contact with the sear: unchanged. The release block's working faces: unchanged.
- Fit: the cocking lever sweep, the safety (SAFE-SOURCE's new design), and no interference in the trigger area.

## 3. Apply it (he said yes)
When every gate passes, apply it to his CAD:
- before the first edit, zip every file you'll save to C:/PX2work/_archive/cad_backup_2026-12-14_searbush.zip and check
  the zip;
- edit, run interference detection on the trigger area, and save;
- run the twin's CAD re-read for the changed parts;
- update the trigger sims' inputs if they read the geometry (so the twin's trigger rows reflect the new roller).
If a gate fails, apply nothing and card it with the numbers and the closest stock-only alternative.

## 4. The shopping list
Replace P22 / P23 / S9 and the old roller lines with the new stock parts (bush, needles, axle), priced from his sources
(Amazon.fr → AliExpress → French → EU, no Amazon.de). Regenerate the Excel file. Remove every hand step on hardened parts
from the list's instructions for this assembly.

SolidWorks: check memory with mem_guard before saves (at least 1.5 GB of free commit). Don't kill anything you didn't
start. Hand in docs/handoffs/SEAR-BUSH.md: a plain summary first (the gate table with old vs new), then ## Decisions.

## Added 12-14 11:00 from the trigger hardware review (Gabriel: "Feel free to queue anything else from the fable review")
The review (docs/reviews/TRIGGER_HW_REVIEW_2026-12-14.md) is model output: check each point before using it, and say what you found.
- **Cheeks as the fork (review §5):** the centre plate's fork has 0.9 mm walls and a 5.2 slot no stock needle length
  suits. Consider letting the two 1.75 cheeks be the fork (7.0 between them): a bush cut roughly to about 6 mm (garage
  work), 1 x 5.8 needles as bought, M2 washers on the axle as side keepers; contact on the block gets longer (about
  780 MPa at 600 N, hand estimate). The cost is axle bending: about 695 MPa at 600 N on a Ø2 axle across the cheeks,
  against 435 today (hand, simply supported). Check it properly and compare it with your other layouts.
- **Pin C moved (idea 7):** move pin C about 1.9 mm on its arc round pin D, so the stock 180° sear spring goes in with
  its legs only cut, not re-bent (a ±3° bend error is ±24 N·mm on 34.6). Check it with the latch rows.
- **Spring pins C and D (review §4):** they carry about 5-15 N. Check whether a drilled Ø2.0 hole and Ø2 stock at its
  bought length do instead of hardened m6 dowels in reamed H7 holes.
- **Plain roller (idea 8):** keep it as the documented fallback only; the review agrees it fails creep above a journal
  friction of about 0.07.

## Added 12-14 11:25 from SEAR-7075 (sear compliance)
SEAR-BEARING's creep gate counted the sear as rigid. With the steel sear's own FE deflection (48 µm at the nose dowel,
docs/handoffs/SEAR-7075.md "Note for SEAR-BUSH", offsets in sear7075_fe.json), B2's stack goes 3.984 → 4.053°, over the
4.0 limit; today's Ø6 roller goes 3.648 → 3.711°. Include the sear compliance offsets in every creep run and in the
Monte Carlo. The 0.15° worst-case margin is measured with them in.

## Added 12-14 17:30 from the queue review (docs/reviews/QUEUE_REVIEW_2026-12-14.md, model output, checked by the coordinator)
- **Build on the stops.** TRIG-STOPS (docs/handoffs/TRIG-STOPS.md) and STOPS-CAD change the sear before you: design S
  steps the sear's lobe with a 2.0 mm rib, adds a Ø3 dowel + TPU sleeve sear stop, grows pin D from Ø2 to Ø3, and fits
  the stock sear spring with leg S1 cut to 7.0 and S2 bent to 194.6°. Start from that CAD. Where this spec says "move pin
  C so the spring is not re-bent" or "pins C/D as Ø2 stock", treat it as an option to check against design S, not a
  given: say which wins and why, with the latch rows.
- **Hold rule R6 is one-sided now (DESIGN_LOCK, 12-14):** ≤ −2°, more hold preferred within pull 15-45 N and creep 2-4°.
  Compare against TRIG-HOLD's rest setting (docs/handoffs/TRIG-HOLD.md), and re-run that rest setting if your bush
  changes the geometry.
- **Do the study first and stop before the CAD if a gate fails** (B2 creep with sear flex is 4.053° against 4.0;
  the gate wants 0.15° margin): report and keep today's roller, rather than force a CAD change.
- Add the latch tests the twin has for the trigger to your test run, one file at a time.
