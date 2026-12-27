# MILL-REACH: a 4 mm cutter with short flutes is fine to 30 mm out of the collet with light side cuts, slow at 35, and can make the bow piece's slot

## Result (session 2, 2026-12-27, rework of long flutes)
Status: ready.
- **Depth table** in `docs/handles/fold/mill/reach/REACH.md` (data `reach.json`, `guide.json`). 4 mm with **short flutes (about 11 mm)**, 7075, 0.2 wide, 2000 mm/min: plan 6 deep at 20 to 25 mm out, 4 deep at 30, 0.7 at 35, finishing only from 40. Full width only to 15 mm out (0.7), 0.1 at 20 to 25. All `simulated`.
- **Long flutes (over 12) have their own table now**, each depth under 800 MPa. With 26 mm flutes: 4 deep at 20 out, 1 at 25, 0.5 at 30. The old rule "5 mm less reach" gave up to 964 MPa and is gone. Finishing height is limited too (1.5 high at 30 out).
- **Not measured: his mill's stiffness (1500 N/mm, 600 to 4000 `assumed`).** With every unknown bad at once the depths fall to 0.1 to 1 mm from 20 mm out on. So the table is a plan, and the test cut decides.
- **Bow piece's slot (as drawn 12-27 17:54: from the rear, 8.4 wide, 30.2 deep): yes with a 4 mm**, 32 out, about 5 min of cutting (80 if unlucky), walls within about 0.05; the link has 0.2 free each side. Needs flutes of 8 to 12, 31 mm of slim neck or a plain 4 mm shank, and an R1 corner. From below (13.9 deep) is calmer: 3 min, 8 if unlucky, 0.02 to 0.03, one more set-up. Keep the drawing; from below is the way back if the test cut sings.
- **Test cut:** push test with 10 N, side steps 0.5 to 11 deep, full width, one finishing pass, at 20 and 30 out. Predictions are for short flutes; a table gives the greatest depth for longer ones.
- `TOOLS.md` (asked by the coordinator during the task): what to buy, what not. Nothing ordered.
- Nothing in the CAD, limits or checks was touched. **Auditor, look first at:** "Long flutes" and the test cut in `REACH.md`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Side cut 0.2 wide, 20 out, 7075, short flutes | plan 6 deep, limit 11; unlucky 0.3 quiet, 1 noisy | wall 0.15, 800 MPa | 561 MPa at 6, u 0.70 | simulated | guide.json |
| Same, 30 out | plan 4, limit 8 quiet, 11 noisy; unlucky 0.1 to 0.3 | same | 415 MPa at 4, u 0.52 | simulated | guide.json |
| Same, 35 / 40 out | 0.7 / 0.5 | same | 249 / 642 MPa, u 0.31 / 0.80 | simulated | guide.json |
| Flutes 26, side 0.2 wide, 20 / 25 / 30 out, 7075 | plan 4 / 1 / 0.5 | 800 MPa | 651 / 738 / 660 MPa, u 0.81 / 0.92 / 0.83 | simulated | guide.json |
| Flutes 16 and 20, same, 20 to 30 out | plan 4 | 800 MPa | at most 594 and 742 MPa, u 0.74 and 0.93 | simulated | guide.json |
| Flutes 26, 0.1 wide, 20 / 25 / 30 out, 7075 | 8 / 4 / 1.5 high | 800 MPa | 684 / 706 / 602 MPa, u 0.86 / 0.88 / 0.75 | simulated | guide.json |
| Test cut, flutes 26, 6061, 20 / 30 out | at most 8 / 1 deep | 800 MPa | 728 / 655 MPa, u 0.91 / 0.82 | simulated | slot.json |
| Full width, 15 / 20 / 30 out | 1.5 / 0.1 / none quiet | same | - | simulated | guide.json |
| Finishing 0.1, 11 high, first pass leaves | 0.032 at 20 out, 0.052 at 30 | 0.05 | - | simulated | reach.json |
| 4 mm ball, last pass on a slope, 20 / 30 out | 0.010 / 0.018; unlucky 0.034 / 0.052 | 0.05 | - | simulated, hand sum, no chatter | reach.json |
| 10 N at the tip moves it, 20 / 30 out | 0.013 / 0.025 mm | - | - | simulated | slot.json |
| Slot from the rear, 30.2 deep | 4.0 + 0.8 min; unlucky 75 + 6 | - | 634 MPa, u 0.79 | simulated; 60 % of the feed assumed | slot.json |
| Slot from below, 13.9 deep | 2.6 + 0.6 min; unlucky 7.1 + 0.6 | - | 741 MPa, u 0.93 of 800 at 0.4 wide | simulated; same | slot.json |
| Slot's 5 mm arms bend, rear / below | under 0.03 / 0.002 mm | 0.2 free per side | - | simulated, cantilever, too soft on purpose | slot.json |
| Carbide working stress | 800 MPa | breaks at about 2500 | 3 | assumed | reach.py |

## Decisions
- 12-27 Decided: three input sets (normal, kind, unlucky) instead of one number; alternative one set with a margin; the machine's stiffness is unknown by a factor of 6, so one number would be false precision.
- 12-27 Decided: chatter from a simulation in time, with the classic formula only as a check; the formula gave too little for tall side cuts and too much for slots.
- 12-27 Decided: fine steps (0.1 mm slices, 2880 per turn); a first coarse version showed chatter that wasn't there (found by an independent check, fixed, all rows recomputed).
- 12-27 Decided: only 24 000 rpm, his spindle speed; other speeds not studied.
- 12-27 Decided: 800 MPa as the working stress for cheap carbide, a third of the lowest breaking value found.
- 12-27 Decided: the core of small cutters (0.55 D) and the collet's tilt stay `assumed`; no source found.
- 12-27 Decided: finishing feed 2000 mm/min instead of 1000; at 1000 a long cutter sings.
- 12-27 Decided: two helpers more than the rule's one, because the coordinator allowed it: one web search, one independent check of the sums, one shop search. Every force and stiffness input was checked again here; what wasn't is marked (s) or (h) in `REACH.md`.

- 12-27 (rework) Decided: long flutes get a table by flute length (16, 20, 26 calculated), read from the model, instead of a rule of thumb. The earlier short-flute rows came out identical (0 of 240 changed in `guide.json`).
- 12-27 (rework) Decided: 0.5 deep at 35 out with 26 mm flutes although the model allows 0.7; it allows only 0.5 at 30, and a longer cutter shouldn't be planned deeper.

## Next steps
None for this task. The test cut is Gabriel's.

## Open for Gabriel
Not blocking. One number sharpens the whole table: **when the 4 mm cutter went well at 0.7 deep, full width, how far did it stick out of the collet?** And how long are its flutes and the whole cutter?
If it was 20 mm or more, the depths in the table can go up. Picture: `docs/cards/MILL-REACH_stickout.png`.
