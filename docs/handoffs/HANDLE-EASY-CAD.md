# HANDLE-EASY-CAD: the handle's parts are redrawn for easy milling, on his files

## Result (rework of session 2, 2026-12-29)
Status: ready. 17 handle parts, 4 screw files, `A. Handles` and `PX2` saved with 0 rebuild errors (session 1). Hashes read again after the merge with main, 12-29: all the same except `PX2`, saved since by BOW-EDITS-CAD, which started from this task's file. All FE below is simulated.
- **No part has to change, if the folded key seats.** With the key where the CAD draws it, the folded lock reads u 0.76, 0.89 with the plan's x 1.17: over the 0.85 target. Slid in 0.67 mm until it touches both sides, as its springs should do: u 0.32, 0.37 with x 1.17. Not proven on metal: bench check in `CHANGE_LOG.md`.
- **Editability, on copies:** `edit_test` passes on three dimensions each for the body's halves, cheeks, side woods and lever; `patch_audit` and `flat_mill_check` rows are in `CHANGE_LOG.md`.
- **Fold, 47 positions, halves in the plan's places, lever and outer walnut as planned:** overlap 0.07 mm3 at most. In the saved assembly, handle down, each half overlaps `HandleMiddle` by 1.16 mm3, 0.019 to 0.025 mm deep: the handle stands 0.05 deg farther out, the key goes 0.08 mm deeper.
- **Stop edge, 120 N, 25 000 cycles:** 146 / 177 / 195 MPa on three meshes, still climbing; u 0.58 read, about 0.65 extrapolated by hand.
- **Knock, handle down:** halves / key / hook u 0.67 / 0.70 / 0.64 of yield. **Folded arm:** u 0.42.
- Auditor first: `saved_fe.json` (`lock_folded*`, `edge_*`), then `CHANGE_LOG.md`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Stop edge R0.5, right half, 120 N, elements 0.20 / 0.10 / 0.05 mm | 146 / 177 / 195 MPa peak; 133 / 134 / 140 beyond 0.3 mm | 338 fatigue | 0.43 / 0.52 / 0.58; 0.41 | simulated, peak not converged: last step 10 % | `saved_fe.json` |
| Same, left half, elements 0.18 mm | 144 MPa peak; 115 beyond 0.3 mm | 338 | 0.43; 0.34 | simulated, one density | same |
| Same, right half, 200 N once, elements 0.10 mm | 293 MPa peak; 214 beyond 0.3 mm; contact pressure 512 at one spot | 460 yield | 0.64; 0.46 | simulated, one density, not converged | same |
| Knock 400 N at the toe (assumed), down: halves / key / hook | 310 / 324 / 295 MPa | 460 yield | 0.67 / 0.70 / 0.64 | simulated, one density here; the plan's two meshes of the same case agree within 3 % | same, `tongue_down` |
| Sideways 150 N (assumed), down: left / right half | 199 / 197 MPa | 460 yield | 0.43 / 0.43 | simulated, one density | same |
| Sideways 150 N, folded: left half | 201 MPa | 460 | 0.44 | simulated, one density | same |
| Folded lock (562 N), key where drawn, elements 0.25 / 0.16 / 0.10 mm: half | 258 / 314 / 351 MPa peak; 199 / 227 / 240 at 0.3 mm beside it, 187 / 203 / 210 at 0.5 | 460 yield | 0.56 / 0.68 / 0.76; x 1.17: 0.89 | simulated, not converged | same, `lock_folded`, `_at0.12`, `_at0.08` |
| Same three meshes: key | 256 / 335 / 316 MPa peak; 178 / 229 / 240 at 0.3, 164 / 211 / 217 at 0.5 | 460 | 0.56 / 0.73 / 0.69; x 1.17: 0.80 | simulated, not converged | same |
| Folded lock, key slid in 0.67 mm: half / key / long link | 130 / 141 / 145 MPa | 460 | 0.28 / 0.31 / 0.32; x 1.17: 0.33 / 0.36 / 0.37 | simulated, one density | same, `lock_folded_seated` |
| Folded arm: half / long link / key | 194 / 101 / 49 MPa | 460 | 0.42 / 0.22 / 0.11 | simulated, one density | same, `arm_folded` |
| Fold, halves in the plan's places, lever and outer walnut as planned: largest overlap; least gaps: key to halves / to body | 0.07 mm3; 0.031 / 0.04 mm | none wanted | - | simulated, geometry | `fold_cad.json` |
| Stop, handle down, saved assembly: each half in the bow body's middle | 1.16 mm3, 0.019 to 0.025 mm deep | - | turns out 0.049 deg | simulated, geometry | `overlap.json`, `stops.json` |
| Key's extra travel from it | 0.08 mm | 1.0 reserve | - | hand calc. | below |
| Short link to bow piece, folded | 0.003 to 0.008 mm | contact | the fold's stop | simulated, geometry | `stops.json` |
| Pin holes, slot end walls, slot flanks against the plan | 0.015, 0.004, 0.057 mm | 0.05 | flanks over at the rounded rims; the first slot's flat low flank is about 0.045 off | simulated, geometry | `compare.json` |
| Stop faces against the plan, both halves, 2 011 / 1 401 spots | under 0.01 mm | 0.05 | - ; the 0.082 of session 1 was one stray spot of the test | simulated, geometry | read here with `compare_bone.py`'s test |
| Pin 8 x 30 with M5: one / ten | 0.48 each "from", stock not shown; or 5.10 / 10.14 EUR, 462 in stock | - | - | read on the shops' pages 12-28 | shopping list P49 |
| Nine set screws | 1.89 EUR, stock not shown | - | - | same | F08 |

**Folded lock, why it reads higher than the plan (149 / 175 MPa):** the peak sits where the slot's flat low flank ends in its R1 round (-316.4, 8.2, -40.0), and on the key just across from it. In the plan's solve the key starts 0.011 mm from that flank; on the saved half, 0.058. The model holds the key at one node against sliding, so it tilts 0.6 deg instead of 0.3 and presses on a strip about 1.5 mm wide instead of 3. Not the mesh alone (same mesh rule: 258 against 149) and not the set-screw holes (in neither model). `--seated` slides the key along its wedge's face, 4.0 deg to the bar, which closes the gap with both faces flat. A gap of 0.05 is ordinary milling, so a new round would not cure it; a seated key does. The 1.17 is `grip_a`'s, not read again. One hold at the butt that should carry nothing takes 54 N (32 seated).

**The key's 0.08 mm:** the half turns 0.024 deg against the long link, 0.006 mm at the key's 14 mm arm, over the wedge's slope of 0.07.

**Load:** the 200 N had no source. His hand limit is 120 N at the grip and `grip_a/sums.py` gives each half 60, so 120 on one half is twice that (coordinator, 12-28). 200 N stays as a misuse, once, against yield.

**Solved bodies:** the halves are the saved STEPs; key, bow piece, links and the body's middle are the plan's solids, whose carrying faces are within 0.09 mm of the saved ones.

**Every place where the drawn part leaves the plan by more than 0.2 mm now has its cause** (`CHANGE_LOG.md`): the 0.92 mm is a shallow dip in the planned solid that the drawn top edge spans; the key's 0.58 is a round that ends differently, under 1 mm wide, never near a slot's end; the bow body's middle has 588 mm3 more than the planned solid (376 riser holes blind instead of through, 136 the shorter M6, about 76 a 0.05 sideways offset between the two frames); the slots' R1 rounds and the room's floor round are drawn on purpose. Links 0.24 and 0.27 sit at the set-screw holes: drawn at tap-drill size, solved with the thread's notch.

**The stop does not seat flat:** turned out by 0.049 deg, the half first touches at the end of the bow body's underside (x 65.1) and stands 0.013 mm off at x 42.4; the solves press on a flush block. That is within milling tolerance; the bench check looks for the mark.

**Sharp corners `flat_mill_check` flags** (`sharp.json`, 13 parts, not the side woods): none asks for a new cutter. One needs a chisel: the upright corner of the front spring's room in the middle wood.

## Decisions
- 12-28 Decided: stop edge stays R0.5; alternatives R1.0, the pad set back 1 mm; why: 120 N gives u 0.58 at the finest mesh and about 0.65 carried on, and R1.0 did not settle either.
- 12-28 Decided: folded lock and folded arm solved again on the saved halves (coordinator).
- 12-29 Decided: no shape change for the folded lock's u 0.89; alternatives a larger slot round, more flank; why: the key seated reads 0.37, so the play makes the peak, and the bench check covers it.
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

## Next steps
1. Bench, on the metal: the folded key slides in until it touches both sides (steps in `CHANGE_LOG.md`), and the mark at the front of the stop face.
2. The twin's handle meshes follow at the next CAD resync.

## Pictures for Gabriel
Old against new, every part named: `docs/cards/HANDLE-EASY-CAD_handle.png` (handle down and folded), `docs/cards/HANDLE-EASY-CAD_halves.png`.

Session 1's handoff, with its review: `docs/handoffs/_log/HANDLE-EASY-CAD.md`.
