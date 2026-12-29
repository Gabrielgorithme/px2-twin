# CHECK: second look at the thicker carriage plates (29 December)

**Short:** thicken on the inner side only, 2.25. It gives the same strength as 2.40 (0.78 against 0.77), keeps the cord's gap and his 6.10 plate. The spacer screw needs no change. Never move the string window.

**Corrected 12-29 (CARRIAGE-TAPE-CAD):** the folding pocket in `MidPlateV2` is 2.65 deep today (floor at 6.15 from the middle, PLATE-CAD 12-26), not 2.70 (6.20) as taken here. So the tooth has 0.15 to that floor instead of 0.20 (0.12 at its foot round), and 0.03 instead of 0.10 with the carriage hard over. Measured gaps: `docs/handoffs/CARRIAGE-TAPE-CAD.md`.

## Draw this
| Part | Dimension | Old | New | If he wants only the 0.12 tape |
|---|---|---|---|---|
| `PlateSliderV3`, `_M` | lane thickness | 1.90 | **2.25**, +0.35 on the inner face only | 2.40: +0.35 inside, +0.15 outside |
| same | full width (his plate) | 6.10 | **6.10** | 6.25: needs thicker stock |
| `PlateSliderV3_M` | round, lane to head wall | 1.2 | **1.0** | 1.0 |
| `PlateSliderV3` | same round | sharp, cut 0.75 | same | same |
| both plates | string window, hook seat, tooth | as is | **as is** | as is; file the post's outer rear edge 0.25 deep x 0.7 long |
| `PlateSliderV3_M` | screw recess depth | 2.6 | 2.6 | 2.75 (floor stays 3.50 from the inner face) |
| `SliderSpacer` | width | 7.80 | **8.00, cut last** for 0.20 total play over the tapes | same |
| `SliderSpacer`, screw | outline, M2.5x16 12.9, 0.57 N·m oiled | as is | **as is** | as is |
| `IgliCoating` outer two | thickness | 0.50 W300 | **0.30 PTFE glass-cloth tape** (the 12-29 choice) | 0.15 (the 0.12 tape) |
| `IgliCoating` inner two | thickness | 0.50 W300 | **removed, bare** (the 0.12 tape may go there as a guard) | 0.15 |
| closer bushing | place | on its dowel | **flange on MidPlateV2's inner face**; part and dowel unchanged | same |

## Reasons
1. **Cord to the post.** The cord is the main string's served leg (2.67, at most 2.85; 223 N at the stop). It leaves the tooth's R1.5 round and passes outside the post, the bar that closes the string window at the front. The gap is where the cord leaves the round (5.81) plus 12.08 x its slope, minus the plate's outer face (10.00). No sliding: the leg swings in as the carriage goes back and is nearest at the stop; a touch would chafe the serving on an edge.
   - The 0.22 is from the 12-05 bow. With today's string direction the gap is **0.39 today and 0.24 with +0.15 outside** (hand, same formula). It moves 0.24 per degree of string angle.
   - **Moving the window's front 0.45 forward gets the gap back but takes the governing corner from 0.77 to 0.91** (simulated, one mesh): that corner sits at the window's top. Rejected.
   - The +0.15 outside adds almost no strength: corner **0.779 inside only, 0.768 with it** (simulated, same mesh; today 0.857). It only fills the room a thin tape leaves. A 0.30 outer tape fills it too.
2. **Spacer screw: no change needed.** I get CAR-W's 1111 N and 1.01 with its formula. That formula is too kind twice: the cord's force goes through the round's centre (lever 4.65, not 3.90), and it pushes 4.8 below the face's middle, which lifts the top. With both, first lift needs 1685 N: **0.67**, and 1.3 would need 2190 N, more than an M2.5 seat takes (1545 N).
   - The study's own model agrees and shows the lift is harmless (re-run here, 2.40 case): at the design load and 1123 N, 12 to 22 % of the face lifts 1.7 µm and the screw gains 2 N. **At 1.3 times the load: 5 µm, screw +34 N (3 %), room inside unchanged at 0.11.** Dry (1000 N): +9 N. The screw gains 5 % only below about 800 N.
   - So the reserve he asked for exists on what matters (screw load, plates rubbing). Rear edge 0.5 back gains 6 % on first lift; M3's head does not fit the 5.69 band, which a thicker plate does not change; two screws do not fit a 7.1 long face; a dowel or step carries shear, and there is under 2 N of it.
3. **Closer bushing: closes as surely as today.** Its flange (2.5 to 3.5 from the middle) sits against MidPlateV2's inner face, so the wider spacer cannot move it: overlap stays **0.81**, 0.69 with every 0.05 against it. The 0.71 appears only if the CAD carries the bushing with the plate, and then the flange cuts 0.10 into MidPlateV2. The dowel ends 0.10 inside the bushing (hand, from the 12-27 mesh).
4. **Worth it?** Modest: 9 % on a corner that already meets its target. Inside only costs one cutter depth and nothing else. Bare inner faces keep 0.35 of room (0.11 if every error and the drift add); 2.40 with four tapes keeps 0.11 (0.04 with one error).
5. **Spot checks.** Play stack by worst cases instead of random builds: inner room left 0.21 / 0.09 / 0.01 for tape 0.12 / 0.15 / 0.17 at 2.40, negative at 2.45: agrees. Side gaps by hand: outer 0.10, inner 0.20, tooth to nut 0.675, bolt guide 0.60, groove side 0.20: agree. With the carriage hard over, the groove side is 0.10.

## Measure on the copy
- Cord to the post's outer rear edge at the rear stop, string direction 0.935 / 0.355: expect 0.37 to 0.39.
- Folding, 30 poses: round to MidPlateV2 (expect 0.24), tooth to groove side at 0.20 and with the carriage pushed 0.10 sideways, FrontSpacer 0.51.
- Cocking, 10 poses, lever swung: play 0.10 per side on the outer tape, 0.35 inside, tooth to nut, bolt guide, MidPlate2 0.55, lever arm.
- Bushing flange to MidPlateV2: 0, not -0.10; overlap on the nut 0.81; pinch 0, latch catch 0.45.
- Screw: thread in the left plate 4.5 at spacer 8.00 (4.1 at 8.39), head 0.10 under the face, walls 0.40 and 0.49.
- Where the 1.0 round folds over the inner plate: no tape there. Pin to slot wall, so a tape cut flush with the wall is clear.

## Not settled
- Is his plate 6.10 as bought? Then 6.25 needs new stock.
- The 0.30 tape is a second purchase; its exact thickness with glue is to be measured.
- Left plate inside only: not solved (0.60 at 2.40).
- Tape: stick on the degreased, warmed plate before assembly, cut the slots with a blade along the slot wall, stop 0.5 short of the top and front edges (my advice, not tested).

Files: `check/` (`joint2.py`, `model/sweep.json`, `stress2.json`, `win.py`). Nothing measured on parts; no CAD or repo file changed.
