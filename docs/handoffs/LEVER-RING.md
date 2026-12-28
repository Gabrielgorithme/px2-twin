# LEVER-RING: screw off the trigger pocket, crank pin held in a ringed, closed hole; five edit scripts ready for SMALL-EDITS-CAD

## Result (session 1, 2026-12-27)
Status: ready. SolidWorks was not opened: the scripts in `docs/cad/LEVER-RING/` have never run (lint only).
- **Screw:** its head recess was cut 0.54 mm into the trigger pocket; moved 5.7 mm, it has 2.06 mm of metal all round (asked 1.5).
- **Crank pin at the rear stop (644 N):** arm's hole edge 234 to 197 MPa (u 0.43), mid arm's 283 to 205 (u 0.45), pin 166 to 160. All pass.
- **Lever snapping back (2708 N, upper bound): one failure stays, smaller than today.** The hole edges are over yield (elastic): arm 952 to 782 MPa (u 1.70), mid arm 1149 to 877 (u 1.91). The mid arm's was missed until now. The ring, its closed hole and edge rounds do not cure it; a longer ring would rub. It is a local dent: plastic strain 2.5 to 1.6 % at the worst edge, while 1 mm away the metal is at 331 MPa (u 0.72) and the average bearing at 83 (u 0.18). It is not signed off here: Gabriel accepted judging a 7075 slot edge on average bearing on 12-20, for another part. The rule to lower the lever by hand stands.
- **Don't sell it as a stronger pin:** 730 to 686 MPa in the snap back; the gain is the holes, and that the pin can no longer walk out.
- **Side push:** even 120 N sideways on the grip puts 35.1 N on the carriage, under GUIDE-PAD's assumed 50. No extra metal on the rear eye.
- Nothing touches through the swing; closest 1.05 mm (ring to inner plates, folded), on the 25 December shapes.
- Auditor, first: the snap-back row, and `arms_edit.py` step 2.

## Numbers
Stresses: simulated, one density except the new shape's snap back (two); 7075-T6 yield 460 MPa and pin 1300 MPa (assumed). Loads: 644 N at the rear stop, 2708 N when the lever snaps back (upper bound, friction 0.1).

| Quantity | Today | New | Limit / target | u new | Source file |
|---|---|---|---|---|---|
| Metal round the moved screw: head recess / clear hole / thread, mm | -0.54 / 1.01 / 1.31 | **2.06 / 3.61 / 3.91** | 1.5 at the recess | - | work ahead's outline of the 25 Dec export, distances re-measured |
| Recess edge, 644 N, MPa | 41.1 | 32.9 | 460 | 0.07 | work ahead's solves, read back |
| Rear stop: arm hole edge, MPa | 234 | **197** | 460 | 0.43 | `pin_results.json` old:stop:0:0:0.3, new:stop:0:0.5:0.3 |
| Rear stop: mid arm hole edge, MPa | 283 | **205** | 460 | 0.45 | same |
| Rear stop: pin bending, MPa | 166 | 160 | 1300 | 0.12 | same |
| Snap back: arm hole edge, elastic, MPa | 952 | **782** (761 coarser) | 460 | **1.70, fails** | same file, old:kick:0:0:0.3; new:kick:0:0.5:0.2 and :0.3 |
| Snap back: mid arm hole edge, elastic, MPa | 1149 | **877** (791 coarser) | 460 | **1.91, fails** | same; 11 % between meshes, not converged |
| Snap back: arm 1 mm off the hole, MPa | 344 | 331 (303 coarser) | 460 | 0.72 | same; 9 % between meshes |
| Snap back: pin bending, MPa | 730 | 686 (754 coarser, spoiled) | 1300 | 0.53 | same |
| Snap back: plastic strain arm / mid arm, % | 1.72 / 2.54 | 0.84 / 1.64 | - | - | `:plastic` rows; from two solves (arm sharp; mid arm round), hardening curve assumed |
| Snap back: average bearing, arm hole, MPa | 75 | 83 | 460 | 0.18 | 1354 N / (3 x 6.0) and (3 x 5.45), hand |
| Ring to mid arm, each side, mm | 1.05 gap | 0.10 | no rub | - | `lever_geo.py` |
| Folded lever, ring to inner plates, mm | - | 1.05 | > 0.5 | - | work ahead's `sweep.py`, re-run |
| Next nearest fixed part through the swing, mm | - | 8.3 | > 0.5 | - | same |
| Side force on the carriage, 50 / 80 / 120 N on the grip, N | 16.4 / 19.0 / 22.5 | 21.0 / 23.6 / 35.1 | 50 (GUIDE-PAD, assumed) | 0.70 | `side_push.json` + hand calculation |
| Rear eye bending at 120 N sideways, MPa | - | 32-42 | 460 | 0.09 | `side_push.json` |
| Volume, mm³: PlateArm | 15420.03 | 15459.07 | - | - | `lever_geo.py` |
| PlateArm_ M | 15199.73 | 15264.88 | - | - | same |
| PlateMidarmV2 / _M | 7775.00 / 7575.71 | 7774.44 / 7572.29 | - | - | export's solid |
| 3x27 Dowel | 190.85 | 169.65 | - | - | arithmetic |

120 N is his hand limit along the pull, so 120 N fully sideways is already an extreme; 50 N sideways is a 120 N pull 25° off line. This replaces the work ahead's 60 N at 100 N (it left out the hand bar that ties the two arms). If the bar's joints were loose the bound is about 56 N at a 50 N push.

## Shapes
- **Mid arms:** rear M3 from part (-12.95, 22.0) to (-16.5, 17.5), same holes and recess. New: 0.5 round on the outer mouth of the crank hole (corner-rounding cutter, or a countersink and a stone).
- **Arms, both:** ring R3.5 round the crank hole, 0.95 high (top at 6.55 from the middle), R0.5 at its foot, one flat in line with the stow step's wall, 2.84 from the hole. Hole Ø3 H7 blind to 12.4 from the middle, 118° drill tip, Ø1.5 punch hole through. The old Ø6.5 x 1 head recess of the right arm goes.
- **Pin:** 3 x 24, from the same 3 x 40 stock; stands 12 to 12.
- **Outer body plates:** the old 3 mm sear stop hole goes; nothing passes through it.
- **Assembly:** punch the pin into one arm first, lay the clamped mid arm on it, press the other arm on, then the hand bar and its screws; the lever pivot last. To take apart: bar's screws out, then a 1.4 punch through either small hole. The pin cannot leave with the arms on.
- **Machining:** same inner-face set-up as today. Clamp and measure the real mid arm first; cut the ring's top last, to 0.1 clearance per side.

## Decisions
- 2026-12-27 Decided: the work ahead's shape is kept; alternatives a longer ring (would rub) or a 4 mm pin (new bores in five parts); why it raises the hole's margin without touching the outline.
- 2026-12-27 Decided: 0.5 round on the mid arm's hole, none on the arms'; why on the same mesh it takes the mid arm from 1027 to 771 MPa but the arm only from 731 to 690, and it would shorten the arm's grip.
- 2026-12-27 Decided: two solved values are set aside as single-node contact spikes on the unloaded side of a bore: `new:stop:0.5:0.5` arm 823 and `new:kick:0:0.5:0.3` mid arm 995 (791 at the loaded mouth) with its pin 754; why neighbours read 580 and less, and the finer mesh has no such spike.
- 2026-12-27 Decided: no extra metal on the mid arm's rear eye; why the side push gives 42 MPa there, not the 540 the work ahead estimated.
- 2026-12-27 Decided: the ring's flat is drawn in the ring's own sketch, collinear with the step's wall; the work ahead expected `Cut-StowClearance` to cut it, but that cut's sketch sits elsewhere (read from the scan, not in SolidWorks).
- 2026-12-27 Decided: the pin keeps its file name `3x27 Dowel` though it is 24 long; why the twin, the drift check and the lists find it by name.

## For SMALL-EDITS-CAD
Copies first (`tools/cad_rehearse.py`), then the real files, before LEVER-MAGNET. Order: `midarm_edit.py`, `arms_edit.py`, `pin_edit.py`, `asm_edit.py`, `outplate_edit.py`. Each reads the live geometry first and stops if it isn't what was assumed, then checks volumes, bores, errors and movement.
- Corrected after the audit (2026-12-27): `arms_edit.py` expected 5.42 mm² for the punch hole's wall, the shape has 7.77; `asm_edit.py` now accepts the rear M3x8 (`M3x8-1`) moving on opening or on a rebuild and checks its final place against the new hole's axis. Bore areas checked on the `lever_geo.py` solid, the screw logic on the recorded transforms (reference.json) for both opening states.
- Riskiest: which later bosses of PlateArm repeat the crank circle (`arms_edit.py` finds them by place and prints them), and the three concentric mates that lose their face (`asm_edit.py`).
- Read back that the inner plates' underside is still at z 0 (they changed on 26 December; the 1.05 folded clearance rests on it), and run one swing check after LEVER-MAGNET.
- The `sketch_quality`, `edit_test` and `patch_audit` tables need SolidWorks: produce them on the copy.
- With the CAD: `docs/procurement/SHOPPING_LIST.md` P13 "Dowel 3 x 27" to "3 x 24", P14's "crank pin (P13, 1 x 27)" to "1 x 24", `shopping_list.csv` line P13 the same. No screw length changes.
- If the envelope snapshot is ever regenerated: `drift.py`'s crank bore reader takes the nearest hole, and the Ø1.5 punch hole now shares the Ø3's centre.

Picture: `docs/cad/LEVER-RING/old_new.png`.
