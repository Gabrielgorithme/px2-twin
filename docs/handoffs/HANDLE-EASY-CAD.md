# HANDLE-EASY-CAD: the handle's parts are redrawn for easy milling, on his files

## Result (session 2, 2026-12-28)
Status: ready. Session 1 drew and saved everything; session 2 checked the saved parts from their STEP exports, the rework on copies in SolidWorks. No part has to change.
- **Saved, 0 rebuild errors (session 1):** 17 handle parts, 4 new screw files, `A. Handles`, `PX2`. The files on disk still have the change log's hashes.
- **Fold, 47 positions, halves in the plan's places, lever and outer walnut as planned:** no overlap over 0.07 mm3. In the saved assembly, handle down at the stop, each half overlaps the bow body's middle by 1.16 mm3, see "Handle down".
- **Stop edge, 120 N across the grip at the toe, one half taking all of it, 25 000 cycles:** peak 146, 177, 195 MPa with elements of 0.20, 0.10, 0.05 mm. It still climbs, by less each time; carried on at that pace it ends near 220 MPa, u 0.65 of fatigue 338 (extrapolated by hand). Read at the finest mesh: u 0.58. Under 0.85, so no shape change. Left half on the first mesh: 144. 200 N once (misuse): 293 MPa, u 0.64 of yield 460; with the same climb about 364, u 0.79 (hand).
- **Knock, handle down, saved halves:** halves 310, key 324, hook 295 MPa, u 0.67 / 0.70 / 0.64 of yield, within 4 % of the plan's.
- **Handle down, saved assembly:** each half stands 0.019 to 0.025 mm inside the bow body at the stop. In metal that is the handle standing 0.05 deg farther out, 0.12 mm at the toe; the key goes about 0.08 mm deeper, out of its 1 mm of reserve.
- **Folded:** the bow piece and the short link are meant to touch, that is the fold's stop. The CAD shows the short link's flat to size; a note in the part says to leave 0.2 on it, and it is filed at assembly.
- **Editability, on copies (rework, 22:28):** `edit_test` passes on three dimensions each for the body's halves, cheeks, side woods and lever; `patch_audit` on the side woods and `flat_mill_check` on the body's halves and cheeks are run. Rows and notes: `CHANGE_LOG.md`.
- Auditor first: `saved_fe.json` (`edge_*`), then `stops.json`, then `CHANGE_LOG.md`, "line by line".

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Stop edge R0.5, right half, 120 N, elements 0.20 / 0.10 / 0.05 mm | 146 / 177 / 195 MPa peak; 133 / 134 / 140 beyond 0.3 mm | 338 fatigue | 0.43 / 0.52 / 0.58; 0.41 | simulated, peak not converged: last step 10 % | `saved_fe.json` |
| Same, left half, elements 0.18 mm | 144 MPa peak; 115 beyond 0.3 mm | 338 | 0.43; 0.34 | simulated, one density | same |
| Same, right half, 200 N once, elements 0.10 mm | 293 MPa peak; 214 beyond 0.3 mm; contact pressure 512 at one spot | 460 yield | 0.64; 0.46 | simulated, one density, not converged | same |
| Knock 400 N at the toe (assumed), down: halves / key / hook | 310 / 324 / 295 MPa | 460 yield | 0.67 / 0.70 / 0.64 | simulated, one density here; the plan's two meshes of the same case agree within 3 % | same, `tongue_down` |
| Sideways 150 N (assumed), down: left / right half | 199 / 197 MPa | 460 yield | 0.43 / 0.43 | simulated, one density | same |
| Sideways 150 N, folded: left half | 201 MPa | 460 | 0.44 | simulated, one density | same |
| Fold, halves in the plan's places, lever and outer walnut as planned: largest overlap; least gaps: key to halves / to body | 0.07 mm3; 0.031 / 0.04 mm | none wanted | - | simulated, geometry | `fold_cad.json` |
| Stop, handle down, saved assembly: each half in the bow body's middle | 1.16 mm3, 0.019 to 0.025 mm deep | - | turns out 0.049 deg | simulated, geometry | `overlap.json`, `stops.json` |
| Key's extra travel from it | 0.08 mm | 1.0 reserve | - | hand calc. | below |
| Short link to bow piece, folded | 0.003 to 0.008 mm | contact | the fold's stop | simulated, geometry | `stops.json` |
| Pin holes, slot end walls, slot flanks against the plan | 0.015, 0.004, 0.057 mm | 0.05 | flanks over at the rounded rims | simulated, geometry | `compare.json` |
| Stop faces against the plan, both halves, 2 011 / 1 401 spots | under 0.01 mm | 0.05 | - ; the 0.082 of session 1 was one stray spot of the test | simulated, geometry | read here with `compare_bone.py`'s test |
| Pin 8 x 30 with M5: one / ten | 0.48 each "from", stock not shown; or 5.10 / 10.14 EUR, 462 in stock | - | - | read on the shops' pages 12-28 | shopping list P49 |
| Nine set screws | 1.89 EUR, stock not shown | - | - | same | F08 |

**The key's 0.08 mm:** the half turns 0.024 deg against the long link, 0.006 mm at the key's 14 mm arm, over the wedge's slope of 0.07.

**Load:** the 200 N had no source. His hand limit is 120 N at the grip and `grip_a/sums.py` gives each half 60, so 120 on one half is twice that (coordinator, 12-28). 200 N stays as a misuse, once, against yield.

**Solved bodies:** the halves are the saved STEPs; key, bow piece, links and the body's middle are the plan's solids, whose carrying faces are within 0.09 mm of the saved ones.

**Every place where the drawn part leaves the plan by more than 0.2 mm now has its cause** (`CHANGE_LOG.md`): the 0.92 mm is a shallow dip in the planned solid that the drawn top edge spans; the key's 0.58 is a round that ends differently, under 1 mm wide, never near a slot's end; the bow body's middle has 588 mm3 more than the planned solid (376 riser holes blind instead of through, 136 the shorter M6, about 76 a 0.05 sideways offset between the two frames); the slots' R1 rounds and the room's floor round are drawn on purpose. Links 0.24 and 0.27 sit at the set-screw holes: drawn at tap-drill size, solved with the thread's notch.

**The stop does not seat flat:** turned out by 0.049 deg, the half first touches at the end of the bow body's underside (x 65.1) and stands 0.013 mm off at x 42.4; the solves press on a flush block. That is within milling tolerance; the bench check looks for the mark.

**Sharp corners `flat_mill_check` flags** (`sharp.json`, 13 parts, not the side woods): none asks for a new cutter. One needs a chisel: the upright corner of the front spring's room in the middle wood.

## Decisions
- 12-28 Decided: stop edge stays R0.5; alternatives R1.0, the pad set back 1 mm; why: 120 N gives u 0.58 at the finest mesh and about 0.65 carried on, and R1.0 did not settle either.
- 12-28 Decided: the folded lock and the folded arm are not solved again on the saved halves; why: the plan has them at u 0.45 and 0.39, the slots and pin holes are drawn within 0.06 mm of it, and HANDLE-MILL-PLAN asked for them only if the lock area came out different.
- 12-28 Decided: M2.5x4 with M2.5x3 on top in the long links, not x5; holes opened to 3.0 and 3.6 beyond 10.5.
- 12-28 Decided: M6x20 for the bow piece (M6x16 before); from his kits, no exact 12.9 offer found.
- 12-28 Decided: `Conc_MidPlateLeft_Low` on in Load; without it the bow turned 0.22 deg.
- 12-28 Decided: first slot's outer round on the low flank and two corners only; SolidWorks refuses the rear wall with it.
- 12-28 Decided: pull thread in the long pins drilled 4.2 x 12 deep, assumed; read it on the bought pin.
- 12-28 Decided: middle wood's square corner by chisel, no CAD change; a cutter's R1 would overlap the front spring's end by 0.1 mm2.

## Fable review
Fable 5.2, read only, 3 min, before the last solves were in.
1. Left half not solved at 120 N: since solved, in the table.
2. The peak does not converge, so u 0.52 is a floor: right. A third mesh gives 0.58, the climb slows from 31 to 18 MPa, and it heads for about 0.65.
3. Body's middle not covered: its 588 mm3 are explained above.
4. The short link's 0.2 is a note, not metal in the CAD: right, wording corrected; no CAD change, the flat is fitted by hand either way.
5. The stop seats on a line, not flat: added above.
6. Pictures: remaining outside parts named, the one outside change said, "no hollow here any more".
7. 0.082 mm on the right stop face: one stray spot of the test; 2 011 spots on the flat read under 0.01.
8. Shopping row F08: 13 screws, hole depth corrected; the second pin shop named as the surer one. M2.5x4 not x5, why: the thread ends 6.5 from the bore, an x5 leaves the upper screw about 2 of it.
9. Fold run's frame and the parts in `sharp.json`: said above. Sideways 150 N is a knock, once, so against yield.
10. Improvements: left half, third size and pictures done.

## Pictures for Gabriel
Old against new, every part named: `docs/cards/HANDLE-EASY-CAD_handle.png` (handle down and folded), `docs/cards/HANDLE-EASY-CAD_halves.png`.

Session 1's handoff, with its review: `docs/handoffs/_log/HANDLE-EASY-CAD.md`.
