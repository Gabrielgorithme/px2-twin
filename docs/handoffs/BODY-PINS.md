# BODY-PINS: every body pin has a keeper, the stop block can be changed, the bench sheet has the whole order

## Result (session 2, 2026-12-28)
Status: ready. No CAD file opened. Five edit scripts in `docs/cad/BODY-PINS/` for BOW-EDITS-CAD, **never run** (syntax only).
- **One row over yield, today and after:** if the lever snaps back (2708 N, upper bound), the pivot leans on the inner edge of the arm's hole: 1055 MPa today, 934 with the hole closed and its mouth rounded 0.3 (7075 yields at 460: **u 2.29 / 2.03**, a local dent; elastic, one density). 1 mm off the edge u 0.95 today, 0.76 after; pin 0.48. At the lever's rear stop: 0.63 today, 0.56 after. Closing the hole costs nothing. The rule to lower the lever by hand stays.
- **Carriage pins:** stock ejector pin (DIN 1530 A) cut to length, head on the left, one ground groove and an E-clip on the right; the two loose 4 mm spacers go. Rear pin u 0.36 at 600 N, 0.55 at worst.
- **Lever pivot:** plain 3 x 31.4 pin, shut in by the two arms' holes (1.0 floor). Crank pin: LEVER-RING's closed holes.
- **Trigger's stop bolt:** the lever's hub reached only 0.15 mm over it. Hub R5.0 to R5.7 gives 0.85. Price: the bushes turn only with the lever off (SMALL-PARTS had kept room for a blade).
- **Nut, sear, trigger pin, nut stop:** nothing but glue holds them; three punch dents close the hole's edge over each end. Strength is a rough guess (96 N): the sheet asks for a 5 kg test on scrap first.
- **Pins C and D:** the new Tensioner's wings stop them after 1.5 and 2.0 mm; no glue any more.
- **Stop block:** comes out without a slot in the plates and without breaking a glued pin.
- **Safety bolt:** 0.8 x 0.8 screwdriver slot in each end.
- A Fable 5.2 agent reviewed it; its findings are fixed (`_log/BODY-PINS.md`).
Auditor first: `pivot_results.json`, `pivot_arms_edit.py`, bench sheet §8 steps 8 and 12.

## Numbers
All in `docs/cad/BODY-PINS/`; geometry: CAD of 27 December (`px2_2026-12-27`, branch CAD-RESYNC-MOUNT) with the new handle's solids.

| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Rear carriage pin, 600 N string | 397 MPa | 1105 (0.85 x core strength 1300) | 0.36 | stress simulated (TRIG-22), yield assumed | `hand.json` |
| Same, rear stop and 120 N at the grip, drawn / frozen lever | 428 / 603 MPa | 1105 | 0.39 / 0.55 | same | same |
| E-clip, all 193 N of eye friction sideways, front / rear | 645 / 370 MPa | 1100 | 0.59 / 0.34 | hand, assumed; no maker's rating found | same |
| Room round the new heads and clips, whole travel | 1.4 (front), 2.0 (rear) mm | > 0.5 | - | simulated | `cover.json` |
| Travel for which something covers the plain carriage pins' or the pivot's ends today | 0 % | 100 % | - | simulated | same |
| Tensioner wing to pin C / D / sear pin | 1.5 / 2.0 / 5.5 mm | - | - | simulated | same |
| Hub over the stop bolt's end, least over the travel, R5.0 / R5.7 | 0.15 / 0.85 mm | > the 0.3 broken edge | - | simulated / + 0.7 | `stop_cover.json` |
| Hub R5.7 to the folded handle | 1.04 mm (was 1.74) | > 0.5 | - | simulated | session log |
| Arm sliding off, lever 20 to 45 deg open | touches nothing in 19 mm | > 0 | - | simulated, rigid | `arm_off.json` |
| Stop block's way out | 7.3 back, then up and back | comes out | - | simulated, rigid | `block_out_sear_in.json` |
| Lever snaps back, 1354 N per arm: arm at the hole's edge, today / closed / closed with 0.3 round | 1055 / 1046 / 934 MPa | 460 (yield 7075) | **2.29 / 2.27 / 2.03** | simulated, elastic, one density (0.3) | `pivot_results.json` |
| Same, 1 mm off the edge | 436 / 435 / 349 MPa | 460 | 0.95 / 0.95 / 0.76 | same | same |
| Same, pivot pin bending | 590 / 598 / 619 MPa | 1300 | 0.45 / 0.46 / 0.48 | same | same |
| Same, middle plate's hole edge (this task changes nothing there) | 943 / 938 / 933 MPa | 460 | 2.05 / 2.04 / 2.03 | same | same |
| Rear stop, 644 N per lever: arm at the edge, today / closed with round | 290 / 258 MPa | 460 | 0.63 / 0.56 | same | same |
| Rear carriage pin 5 mm longer with a 10 mm brake spring under the clip, to right outer plate / arm / Tensioner | 2.0 / 3.15 / 3.67 mm | > 0.5 | - | simulated | session log |

## Decisions
- 2026-12-27 Decided: no slot for the stop block; alternative 4.05 x 2.05 through two plates; why: it comes out without, and the plates are at u 0.84 to 0.85.
- 2026-12-28 Decided: headed ejector pins with one clip; alternatives push-on rings (need a soft shaft), two ground grooves, collars; why: one groove, stock parts, his drawn pins already look like this. The surface is hard (950 HV) but only 0.1 deep: a cut-off wheel goes through. Not tried.
- 2026-12-28 Decided: head on the left, as his CAD mates it; the other way round has the same room.
- 2026-12-28 Decided: hub R5.7 for the stop bolt; alternatives: dents in the bushes (0.8 wall, a blow turns them), closed bushes (rest lost at every cleaning).
- 2026-12-28 Decided: dents for the four glued pins; alternative closed plate holes (the six plates are reamed together, and the pins must come out).
- 2026-12-28 Decided: the pivot gets its own file; the front pin's file is shared with it today. The carriage pins keep their file names, the twin finds them by those.

- 2026-12-28 Decided: the hinge hole's inner edge gets a 0.3 round, the cheap part of the cure for the snap-back dent.

## Next steps
- **Not run: the second mesh density.** The runner set the finer snap-back solve aside (`aside_req_1798414833367_16520`, key 299384e5889eb6ff, 26 500 nodes) and the session ended first. Run `pivot_cases.py closed:kick:0.3:0.2` once Winder's queue is short. Until then every u of 0.6 and more in the pivot rows rests on one density.
- The solver's highest values for the rounded hole (1038 snap-back, 432 MPa rear stop) are single nodes off the loaded side with neighbours far lower (`pivot_read.py`); the table gives the loaded side, 934 and 258.
- Brake spring on the rear carriage pin (coordinator's question): yes, a pin 34 instead of 29.2 head to clip fits, the clip is on the right, nothing of the new folding handle is within 12 mm.

## For BOW-EDITS-CAD
After SMALL-EDITS-CAD (LEVER-RING's scripts). Order: `pivot_pin_edit.py`, `pivot_arms_edit.py`, `pivot_asm_edit.py`, `carriage_pins_edit.py`, `safety_edit.py`. Copies first; the assembly ones with `sw_run_script`.
- Riskiest: `pivot_arms_edit.py`. The hinge hole is a hole feature (Sketch6), and which number of Sketch1 is the hub is tried, not known. Then one swing check of the lever with the bigger hub.
- `sketch_quality`, `edit_test`, `patch_audit` need SolidWorks: make them on the copy. The twin's "3x33 Dowel" lever row (`px2_twin/effort/rows_hand.json`) then needs the new pin's name.
- Shopping lines to propose: **+** ejector pin DIN 1530 A 3.0 x 100 and 5.0 x 100, [Scholz SM 1010](https://shop.scholz-mechanik.de/en/Ejector-pin-DIN-1530-A-SM-1010/104643M), same shop as P17, from 8.12 EUR each (these two sizes' prices not read), one spare each advised; **+** E-clips DIN 6799 2.3 and 4 (price not read); **-** P16 (10.94 EUR); P14 cut plan: pivot 31.4 instead of two 33; the two POM spacers go. Nothing ordered.

Pictures, old against new: `carriage_pins.png`, `lever_pivot.png`, `hub_cover.png`, `staked_pins.png`, `safety_slot.png`, `stop_block_out.png`.
