# GUIDE-HOLD: four small set screws and a guide 1 mm thicker underneath keep it in the bow

## Result (session 1, 2026-12-26)
Status: needs_human (a new CAD change). `simulated` on `assumed` inputs, 30 sets of inputs, no dry fire measured. No CAD or twin touched.

- **Recommended:** two pairs of M2 x 6 set screws (plain steel 45H) through the MidPlateV2s into the guide's sides, at x -150 and -27.5, and the bar 1.0 mm deeper underneath. It still comes off with a 0.9 mm key through small holes in the OutPlateV2s.
- **The guide stays in: 0 of 30 leave (today 30 of 30).** At the 9-in-10 load, with 0.05 mm of play: guide u 0.69 at a screw hole and 0.45 in bending, screw u 0.66 (214 N each). At the worst load 0.94, 0.53 and 0.98: nothing yields in the guide or the screws, but the screw is close.
- Bolt, vanes, string and carriage swing keep today's gaps. Under the guide: 0.90 mm to the carriage's pin (was 1.90), 0.29 mm to the slot's edge.
- **Notch web settled, not good:** the 1.3 mm web of MidPlateV2 yields on a sharp edge in 2 runs of 30 today and in 5 to 7 with the guide held (u about 1.24 to 1.37 at 9 in 10, not converged; 0.82 at 0.8 mm from the edge). A small local set is likely then, not a break. Rule 28, a real limit, is not met there. Own task proposed.
- Auditor first: README 1 and 5; `hold.py` `Held.replay`; `python -m docs.dryfire.hits.study same` (0.0 N).

## Numbers
Typical / 9 in 10 / worst of 30, screws with play. All cases: `docs/dryfire/guide_hold/README.md` 4.

| Quantity | Value | Limit | u | Label | Source |
|---|---|---|---|---|---|
| Guide, bending | 82 / 125 / 147 MPa | 276 | 0.30 / 0.45 / 0.53 | simulated, beam | guide_hold/verdict.json |
| Guide at a screw hole | 116 / 191 / 259 MPa | 276 | 0.42 / 0.69 / 0.94 | simulated, beam + FE | same |
| One screw | 123 / 214 / 319 N | 1100 MPa (assumed) | 0.38 / 0.66 / 0.98 | hand | same |
| MidPlateV2 strip, slot's end | 152 / 270 / 397 MPa | 460 | 0.33 / 0.59 / 0.86 | simulated, beam x FE | same |
| OutPlateV2 strip, slot's end | 169 / 288 / 421 MPa | 460 | 0.37 / 0.63 / 0.92 | simulated, beam x FE | same |
| MidPlateV2 web, sharp edge | 356 / 628 / 862 MPa | 460 | 0.77 / 1.37 / 1.87 | simulated, not converged | same; loads.json |
| Guide today, loose | 255 / 505 / 572 MPa | 276 | 0.92 / 1.83 / 2.07 | simulated, beam | same |
| Mass of the guide | 8.5 -> 11.3 g | - | - | CAD, hand | README 3 |
| Carriage pin under the guide | 1.90 -> 0.90 mm | 0.2 guideline | - | simulated on CAD | room.json |

## Decisions
- 2026-12-26 Decided: set screws from the sides; alternatives cross pin, hooked lugs, screws from above, a post to the plates' middle (README 2); why: least metal out of the strips, and the guide still comes off.
- 2026-12-26 Decided: guide 1 mm deeper, not 7075; why: geometry first, and today's bar has no room for an M2 hole at the height of the strips.
- 2026-12-26 Decided: screws at x -150 and -27.5, not at the lugs; why: a key hole at x -166 raised OutPlateV2's slot-end stress by about 7 % and an M2 hole there cuts the lug's seat.
- 2026-12-26 Decided: the strips bend with the guide in the string model (option `strips`, off by default); why: they give 1 mm per 100 N, and on solid ground the web's load cannot be read.
- 2026-12-26 Decided: `today` run to 60 ms instead of 120 for time; why: the guide has left by 36 ms in every draw.

## Next steps
On a yes: a CAD task on BoltGuide, both MidPlateV2, both OutPlateV2 and the liner, with README 3's dimensions. The web gets its own task either way.

## Open for Gabriel
"Are you okay for changing the bolt guide (1 mm thicker underneath, held by four small screws from the sides), for keeping it in the bow if it is ever fired with no bolt?" Picture: `docs/cards/GUIDE-HOLD_screws.png`.
