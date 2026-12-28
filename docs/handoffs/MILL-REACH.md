# MILL-REACH: his own 4 mm cutters are fine to 31 mm out of the collet with light side cuts, and nearly useless beyond

## Result (session 3, 2026-12-27, every depth over its whole row)
Status: ready.
- **`docs/handles/fold/mill/reach/REACH.md` (data `range.json`): each depth now holds over the whole range of stick-outs in its row**, under 800 MPa, 0.5 mm apart, with the cutter's frequency 10 % lower to 10 % higher. All `simulated`, normal inputs.
- **His 4 mm (12 mm flutes, plain shank), 7075, 0.2 wide, 2000 mm/min:** 6 deep from 15 to 25 out, 4 deep to 31, 0.3 to 36, then don't use. The short-flute depths to 31 were right; 35, 40 and full width at 25 were not.
- **Long flutes:** 17 to 20 mm: 4 deep to 20 out, 1 to 25, then don't use. 21 to 26 mm: 4 deep to 20 out, then don't use. The auditor's peak is confirmed (1598 MPa at 28.5 out in his run).
- **Test cut:** no 30 out test for flutes over 16. For his cutters at most 11 deep at 20 out and 8 at 30.
- **Bow piece's slot, from the rear (30.2 deep):** still yes in about 5 min, but set to 31 out (30.7 to 31.5), flutes 8 to 12. Unlucky: hours. From below (13.9 deep): 3 min, 18 if unlucky.
- **Not measured: his mill's stiffness (1500 N/mm, 600 to 4000 `assumed`).** With every unknown bad at once, 0.1 to 0.5 deep holds beyond 15 out, and a howling planned cut can reach the breaking stress (2560 MPa). So the test cut decides.
- **Auditor, look first at:** `range_table.py` (`worst`, `PLAN`) and the two depth tables in `REACH.md`.

## Numbers
Limit 800 MPa (`assumed` working stress; breaks at about 2500). All 7075 unless said, highest over the row.
| Quantity | Value | Highest stress, u | Label | Source file |
|---|---|---|---|---|
| Flutes 8 to 12, side 0.2 wide, out 10-15 / 15-20 / 20-25 / 25-31 / 31-36 | 11 / 6 / 6 / 4 / 0.3 deep | 662 / 649 / 659 / 557 / 499; u 0.83 at most | simulated | range.json |
| Slim neck, same rows | 11 / 6 / 6 / 4 / 0.5 | 566 / 595 / 603 / 754 / 679; u 0.94 | simulated | range.json |
| Flutes 13 to 16, to 31 out | 4 deep from 15 out | 732; u 0.92 | simulated | range.json |
| Flutes 17 to 20, 15-20 / 20-25 out | 4 / 1 | 706 / 748; u 0.94 | simulated | range.json |
| Flutes 21 to 26, 15-20 out | 4 | 706; u 0.88 | simulated | range.json |
| Finishing 0.1 wide, flutes 8 to 12, to 31 out | flute length | 661; u 0.83 | simulated | range.json |
| Finishing 0.1, 11 high, first pass leaves, 15-20 / 25-31 out | 0.031 / 0.052 mm (goal 0.05) | - | simulated | range.json |
| Full width, 10-15 / 15-20 / beyond 20 out | 0.7 / 0.1 / no | 398 / 75 | simulated | range.json |
| Test cut 6061, flutes 12, 20 / 30 out within 1 mm | 11 / 8 deep | 536 / 562 | simulated | slot.json |
| Test cut 6061, flutes 17 to 26, 20 out within 1 mm | 8 deep | 776; u 0.97 | simulated | slot.json |
| Slot from the rear, slim neck, 30.7 to 31.5 out | 4.0 + 0.6 min; unlucky 302 | 705; u 0.88 | simulated; 60 % of the feed assumed | slot.json |
| Same, plain shank, flutes 12 | 4.0 + 0.5 min; unlucky 151 | 744; u 0.93 | same | slot.json |
| Slot from below, 15 to 17 out | 2.6 + 0.5 min; unlucky 18 | 742; u 0.93 | same | slot.json |
| Slot's 5 mm arms bend, rear / below | under 0.03 / 0.002 mm (0.2 free) | - | simulated, cantilever, too soft on purpose | slot.json |
| 10 N at the tip moves it, flutes 12, 20 / 30 out | 0.013 / 0.023 mm | - | simulated | slot.json |

What the frequency check cannot show: the stiffness and damping themselves being off; that is the "unlucky" column.

## Decisions
- 12-27 Decided: three input sets (normal, kind, unlucky) instead of one number; alternative one set with a margin; the machine's stiffness is unknown by a factor of 6, so one number would be false precision.
- 12-27 Decided: chatter from a simulation in time, with the classic formula only as a check; the formula gave too little for tall side cuts and too much for slots.
- 12-27 Decided: fine steps (0.1 mm slices, 2880 per turn); a first coarse version showed chatter that wasn't there (found by an independent check, fixed, all rows recomputed).
- 12-27 Decided: only 24 000 rpm, his spindle speed; other speeds not studied.
- 12-27 Decided: 800 MPa as the working stress for cheap carbide, a third of the lowest breaking value found.
- 12-27 Decided: the core of small cutters (0.55 D) and the collet's tilt stay `assumed`; no source found.
- 12-27 Decided: finishing feed 2000 mm/min instead of 1000; at 1000 a long cutter sings.
- 12-27 Decided: two helpers more than the rule's one, because the coordinator allowed it: one web search, one independent check of the sums, one shop search. Every force and stiffness input was checked again here; what wasn't is marked (s) or (h) in `REACH.md`.
- 12-27 (round 3, coordinator 20:30) Decided: every depth holds over its row: stick-outs 0.5 mm apart, frequency 0.90 to 1.10 in five steps, all smaller depths too. The two trial depths that failed this (804 and 856 MPa) were lowered, not excused.
- 12-27 (round 3) Decided: rows end at 31, not 30 or 35; why: the cliff is between 31 and 33 mm out, and the bow piece's slot needs 31.
- 12-27 (round 3) Decided: "don't use" where less than 1 mm holds with long flutes, and beyond 36 out for all; why: useless depths invite going deeper.
- 12-27 (round 3) Decided: his own cutters (12 mm flutes, plain shank, coordinator's message) are the main table; the others are "only if he buys". His row holds for 8 to 12 mm flutes.
- 12-27 (round 3) Decided: the slot is recomputed the same way, though only the tables were named; its time and set-out are fact 3.

## Next steps
None for this task. The test cut is Gabriel's. The coordinator's card for his cutters (`scratch/ahead/MY-CUTTERS`, 0.5 deep at 35 out) should follow the new row: 0.3.

## Open for Gabriel
Not blocking. One number sharpens the whole table: **when the 4 mm cutter went well at 0.7 deep, full width, how far did it stick out of the collet?** If it was over 20 mm, his mill is better than the normal case. Picture: `docs/cards/MILL-REACH_stickout.png`.
