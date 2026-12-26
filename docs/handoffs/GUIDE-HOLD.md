# GUIDE-HOLD: four small set screws and a guide 1 to 1.5 mm thicker underneath keep it in the bow

## Result (session 2, rework, 2026-12-26)
Status: needs_human (a new CAD change). `simulated` on `assumed` inputs, 60 dry fires (30 sets of inputs, run twice), none measured. No CAD or twin touched.

- **Recommended:** two pairs of M2 x 6 set screws (plain steel 45H) through the MidPlateV2s into the guide's sides, at x -150 and -27.5; the guide's underside level at z 19.4 (1.0 mm deeper at the rear, 1.45 at the front); a 0.2 mm radius in MidPlateV2's lug pockets. It still comes off with a 0.9 mm key.
- **The guide stays in: 0 of 60 leave (today 30 of 30).** At the 9-in-10 load: guide at a screw hole u 0.74 (0.85 if the screws have no play), screw 0.77, MidPlateV2 strip 0.71 at most, OutPlateV2 0.70.
- **At the worst load** the guide yields locally at a front hole (u 1.15) and OutPlateV2 at its slot's end (1.06). The guide still stays: the pull is 0.72 of what the metal under the hole carries once yielded through (hand).
- The auditor was right on both points: session 1's hole factor held the hole in space, and the strip's lug pockets were left out. Both now have their own FE (README 3).
- One set of 30 is a thin sample: OutPlateV2 reads 0.95 in one set and 0.65 in the other.
- **Notch web, not good:** MidPlateV2's 1.3 mm web passes yield on a sharp edge in 2 runs of 30 today and 20 of 60 held (u about 1.29 at 9 in 10, not converged; 0.78 at 0.8 mm from it). Rule 28, a real limit, is not met there. Own task proposed.
- Auditor first: README 3 and 4; `fit.py`; `hold.py` `Held.replay`.

## Numbers
Typical / 9 in 10 / worst of 60, screws with play. All cases: `docs/dryfire/guide_hold/README.md` 4.

| Quantity | Value | Limit | u | Label | Source |
|---|---|---|---|---|---|
| Guide at the front screw holes | 142 / 204 / 318 MPa | 276 | 0.51 / 0.74 / 1.15 | simulated, beam + FE | guide_hold/verdict.json |
| Same, no play | 141 / 234 / 305 MPa | 276 | 0.51 / 0.85 / 1.11 | simulated, beam + FE | same |
| Guide at the rear screw holes | 104 / 187 / 234 MPa | 276 | 0.38 / 0.68 / 0.85 | simulated, beam + FE | same |
| Guide, bending | 83 / 126 / 143 MPa | 276 | 0.30 / 0.46 / 0.52 | simulated, beam | same |
| One screw | 144 / 249 / 316 N | 1100 MPa (assumed) | 0.44 / 0.77 / 0.98 | hand | same |
| Upward pull on one hole, rear | 144 / 236 / 294 N | 426 N to tear through | 0.34 / 0.55 / 0.69 | hand, plastic | same |
| MidPlateV2, front lug pocket | 162 / 249 / 355 MPa | 460 | 0.35 / 0.54 / 0.77 | simulated, beam x FE | same |
| MidPlateV2, rear lug pocket | 185 / 300 / 459 MPa | 460 | 0.40 / 0.65 / 1.00 | simulated, beam x FE | same |
| MidPlateV2, slot's end | 172 / 306 / 376 MPa | 460 | 0.37 / 0.67 / 0.82 | simulated, beam x FE | same |
| MidPlateV2, its screw holes | 176 / 280 / 461 MPa | 460 | 0.38 / 0.61 / 1.00 | simulated, beam x FE | same |
| OutPlateV2, slot's end | 169 / 324 / 489 MPa | 460 | 0.37 / 0.70 / 1.06 | simulated, beam x FE | same |
| MidPlateV2 web, sharp edge | 400 / 595 / 845 MPa | 460 | 0.87 / 1.29 / 1.84 | simulated, not converged | same |
| Guide today, loose | 255 / 505 / 572 MPa | 276 | 0.92 / 1.83 / 2.07 | simulated, beam | same |
| Mass of the guide | 8.5 -> 11.9 g | - | - | CAD, hand | README 3 |
| Carriage pin under the guide | 1.90 -> 0.91 mm | 0.2 guideline | - | simulated on CAD | room.json |
| Slot's top edge to the underside | 1.29 -> 0.30 mm (rear) | 0.2 guideline | - | simulated on CAD | room.json |

## Decisions
- 2026-12-26 Decided: set screws from the sides; alternatives cross pin, hooked lugs, screws from above, a post to the plates' middle (README 2); why: least metal out of the strips, and the guide still comes off.
- 2026-12-26 Decided: guide deeper, not 7075; why: geometry first, and today's bar has no room for an M2 hole at the height of the strips.
- 2026-12-26 Decided: screws at x -150 and -27.5, not at the lugs; why: a key hole at x -166 raised OutPlateV2's slot-end stress by about 7 % and an M2 hole there cuts the lug's seat.
- 2026-12-26 Decided: the strips bend with the guide in the string model (option `strips`, off by default); why: they give 1 mm per 100 N, and on solid ground the web's load cannot be read.
- 2026-12-26 Decided: `today` run to 60 ms instead of 120 for time; why: the guide has left by 36 ms in every draw.
- 2026-12-26 Decided (rework): underside level at z 19.4 instead of 1 mm all along, rear holes 0.15 mm higher; why: twice the metal under the front holes, same room for the carriage, and a level cut is easier.
- 2026-12-26 Decided (rework): 0.2 mm radius in the lug pockets; why: geometry first, 18 % less stress, only another cutter corner.
- 2026-12-26 Decided (rework): every draw run twice; why: the later hits are chaotic, and one set of 30 swings by half on OutPlateV2.

## Next steps
On a yes: a CAD task on BoltGuide, both MidPlateV2, both OutPlateV2 and the liner, with README 3's dimensions. The web gets its own task either way.

## Open for Gabriel
"Are you okay for changing the bolt guide (1 to 1.5 mm thicker underneath, held by four small screws from the sides), for keeping it in the bow if it is ever fired with no bolt?" Picture: `docs/cards/GUIDE-HOLD_screws.png`.
