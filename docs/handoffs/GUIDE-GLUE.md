# GUIDE-GLUE: glue does not hold the bolt guide in a dry fire; its own lugs do, in pockets closed on top

## Result (session 1, 2026-12-26)
Status: needs_human (a new CAD change). `simulated` on `assumed` inputs, 30 sets of inputs, no dry fire or glue joint measured. No CAD or twin touched.

- **Recommended instead of the four screws: close his pockets on top**, 0.95 mm of plate left over the lugs, lugs longer (8 mm) and wider (0.9 mm over the plate), guide 0.5 mm thicker underneath. No screws, no glue, no holes in the outer plates or liner.
- **The guide cannot leave.** At the 9-in-10 load, 0.05 mm play: guide u 0.80 at both lugs, 0.64 in bending; plate round the pockets 0.58. Worst of 30: 0.95, 0.92, 0.88; OutPlateV2 0.99. With 0.15 mm of play a lug reaches 0.88 and 1.27, so the fit matters.
- **What he has, glued: no.** Glue all along both sides (679 mm2) must stand 67 MPa at 9 in 10, 82 at worst; a fresh epoxy gives 24, and about 6.5 can be counted on. It tears off in 30 of 30 (15 of 30 at full fresh strength).
- **The price:** the guide only comes out with one inner plate off. Screws would let it lift out.
- **Not good, with either way:** MidPlateV2's thin web still needs MID-WEB's round (u 1.37 today's shape, 0.80 rounded).
- Auditor first: README 2 and 4; `bond.py` `march`; `loads.py` `fields` and `spot`.

## Numbers
Typical / 9 in 10 / worst of 30. All cases: `docs/dryfire/guide_glue/README.md`.

| Quantity | Value | Limit | u | Label | Source |
|---|---|---|---|---|---|
| Glue all along, stiff epoxy | 34 / 67 / 82 MPa | 6.5 (24 fresh) | 5 / 10 / 13 | simulated, beam; limit assumed | guide_glue/glue.json |
| Guide round the front lug | 120 / 221 / 263 MPa | 276 | 0.43 / 0.80 / 0.95 | simulated, beam x FE | guide_glue/loads.json |
| Guide at the rear lug's relief | 138 / 221 / 257 MPa | 276 | 0.50 / 0.80 / 0.93 | simulated, beam x FE | same |
| Guide, bending | 120 / 176 / 255 MPa | 276 | 0.43 / 0.64 / 0.92 | simulated, beam | same |
| MidPlateV2 round the rear pocket | 210 / 265 / 403 MPa | 460 | 0.46 / 0.58 / 0.88 | simulated, two densities | same; fe.json |
| MidPlateV2 strip, slot's end | 189 / 294 / 364 MPa | 460 | 0.41 / 0.64 / 0.79 | simulated, beam x FE | same |
| OutPlateV2 strip, slot's end | 172 / 309 / 453 MPa | 460 | 0.37 / 0.67 / 0.99 | simulated, beam x FE | same |
| Most a pair of lugs holds down | 250 / 455 / 628 N | - | - | simulated | same |
| Seat of one lug, today -> new | 0.24 -> 5.8 mm2 | - | - | CAD | shapes.json |
| Carriage pin under the guide | 1.90 -> 1.40 mm | 0.2 guideline | - | simulated on CAD | room.json |
| Mass of the guide | 8.5 -> 10.1 g | - | - | CAD | shapes.json |

Geometry: export 2026-12-25; SHA-256 of BoltGuide and both MidPlateV2 still match its record on 12-26.

## Decisions
- 2026-12-26 Decided: closed pockets; alternatives glue, four screws; why: uses his own lugs, adds no part and no hole, and takes away the open pocket's sharp top corner (1.8 times the slot end's stress today).
- 2026-12-26 Decided: glue judged by letting it tear piece by piece, with the strain it would need beside it; why: no data sheet gives a stock epoxy's strain in shear, and both readings say no.
- 2026-12-26 Decided: lugs 8 mm long and 0.9 mm over the plate, guide 0.5 mm deeper; alternative a roof only; why: with a roof only the guide yields at worst (282 MPa).
- 2026-12-26 Decided: front lug ends rounded R2.0, relief kept at the rear lug, which places the guide; why: the relief makes 2.4 times the bending stress.
- 2026-12-26 Decided: stresses read 0.2 mm from the model's sharp inside edges; why: his cutter's corner radius is there.

## Next steps
On a yes: PLATE-CAD takes README 3's table into BoltGuide and both MidPlateV2, in one save with MID-WEB's round, instead of GUIDE-HOLD's screws, key holes and liner holes. On "screws": GUIDE-HOLD README 3; its rear pocket stays open and needs its own check (about u 0.8 to 1.0 there at 9 in 10, scaled by hand).

## Open for Gabriel
"Are you okay for changing the bolt guide's pockets (closed on top, with longer lugs), for keeping it in the bow if it is ever fired with no bolt?" Picture: `docs/cards/GUIDE-GLUE_pockets.png`.
