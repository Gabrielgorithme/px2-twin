# ROLLER-TILT: today's R4 block stands a tilted roller by the run-in rule (u 0.84 at 600 N after bedding in); no shape change

## Result (session 1, 2026-12-23)
Status: ready.
- **Verdict by TRIG-NOBLOCK's Decision D4: it stands it at all four tilts.** Once the high end has bedded in and the line bears evenly, 600 N gives
  890 MPa on the 1063 MPa limit: u 0.838, target 0.85, whatever the tilt. No change to the block is proposed.
- **Before run-in it is over the limit at 600 N from 0.58 mrad on:** 1094 / 1246 / 1388 MPa at 0.69 / 1.3 / 2.0 mrad (u 1.03 / 1.17 / 1.31).
  So the verdict rests on the run-in, more than it did on the old block (1184 MPa on 1162 at 1.3 mrad).
- **What D4 assumes and nothing here proves:** that the line ends up even. The metal must only flow until the end is down to 1063 MPa, so the
  real end pressure after run-in lies between 890 and 1063 MPa (u 0.84 to 1.00). Under the limit, but the 0.85 target is only sure if it evens out.
- **Tilt today's sear can have:** typical 1.0, worst 1.9 mrad (assumed), so 2.0 covers it. The known 0.66-0.69 counts only the
  pivot pins; the roller's own axle holes add 0.57 and a taper on the milled block 0.71.
- **Latch with the face sunk 0.010 mm** (the bound is 0.008): pull up by at most 0.12 N, self-hold and break angle by at most 0.05 deg. All 24 runs latch and release.
- D4's dent figure (tilt x L / 2) is the middle of the line. The high end must sink twice that to bear evenly: 7.0 um at 1.3 mrad, not 3.5.
- Auditor first: `tilt()` (which terms are counted) and `capped()` in `docs/trigger_noblock/tilt_r4.py`.

## Numbers
All in `docs/trigger_noblock/tilt_r4.json`. Contact: hand line model (TRIG-NOBLOCK's, imported unchanged), assumed; roller force and latch: simulated (2D twin).
Ø7 roller, 5.4 mm line, R4 face, 7075 at 460 MPa. Limit 2.31 x 460 = 1063 MPa (ledger #38, real limit).

| String force (roller force) | Tilt (mrad) | Before run-in | After, line even (D4) | After, if flow stops at the limit | Dent, middle / high end when even |
|---|---|---|---|---|---|
| **600 N** (420 N) | 0 | 890 MPa, u 0.84 | 890, u 0.84 | 890 | 0 |
| | 0.69 | 1094, u 1.03 | **890, u 0.84** | 1063 | 1.9 / 3.7 um |
| | 1.3 | 1246, u 1.17 | **890, u 0.84** | 1063 | 3.5 / 7.0 um |
| | 2.0 | 1388, u 1.31 | **890, u 0.84** | 1063 | 5.4 / 10.8 um |
| 408 N (286 N), no verdict | 0 / 0.69 / 1.3 / 2.0 | 734 / 962 / 1119 / 1246 | 734, u 0.69 | 734 / 962 / 1063 / 1063 | as above |
| 331 N (236 N), no verdict | 0 / 0.69 / 1.3 / 2.0 | 666 / 907 / 1061 / 1182 | 666, u 0.63 | 666 / 907 / 1061 / 1063 | as above |

- **Old case first:** TRIG-NOBLOCK's nine values (906 / 1184 / 1309 MPa at 600 N, and 517, 375 N) come out equal to the MPa.
- The aligned 890 MPa agrees with TRIGGER-FIELD's contact solve, 888 MPa (simulated).
- **Inputs varied, 600 N, after run-in:** bush cut to 5.9: 898 MPa, u 0.845. With its edges broken 0.4 as well: 916, u 0.86. Roller force +5 %: 912, u 0.86.
- **Axle bending** would leave about 75 % of the tilt at the contact (hand): 1045 / 1166 / 1289 MPa before run-in. Not used for the verdict.

| Where the tilt comes from (all assumed) | mrad |
|---|---|
| Sear and trigger pivot pins, reaming wander 0.005 over 18 mm, each | 0.28 |
| Left over from bonding under load (TRIG-HW 5.1) | 0.10 |
| Roller axle: 0.005 over 8.75 mm between the cheeks' middles (span read from his saved Sear) | 0.57 |
| Block face not parallel to its back: 0.005 over 7 mm (no earlier task counted it; my estimate) | 0.71 |
| **Sum, worst / root sum of squares** | **1.94 / 1.0** |

Not in the sum: axle holes not reamed together (0.02 mm off gives 2.3 mrad; the bench sheet reams them together), and a step between the two
halves' pocket floors (it lets the block rock with the roller, so it adds no forced tilt; hand reasoning).

| Latch, nominal -> face sunk 0.010 mm (simulated) | 331 N | 408 N | 600 N | Limit |
|---|---|---|---|---|
| Pull at r 38, rest -1.00, mu 0.05 | 14.47 -> 14.52 | 17.05 -> 17.12 | 23.47 -> 23.57 N | >= 10 real |
| same, mu 0.30 | 16.64 -> 16.71 | 19.70 -> 19.79 | 27.34 -> 27.46 N | <= 45 guideline |
| Hold at half travel, mu 0.30 | -1.45 -> -1.47 | -1.78 -> -1.80 | -2.24 -> -2.25 deg | <= 0 real |
| Hold at the latch | -6.64 -> -6.68 | -6.66 -> -6.71 | -6.72 -> -6.76 deg | <= -2 real |
| Break angle, mu 0.30 | 4.25 -> 4.26 | 3.99 -> 4.01 | 3.66 -> 3.67 deg | >= 1.5 real, <= 4 guideline (4.25 is TRIG-TOL-REAL's known miss) |

- Old R6 block, same 0.010 mm: pull 27.66 -> 27.77 N, hold -4.50 -> -4.53 deg, break 3.135 -> 3.149 deg (TRIG-NOBLOCK). The R4 block is as insensitive.
- Rest -0.80 moves the same way (json). The nominal rows give TRIG-TOL-REAL's numbers (-1.21, -1.45 deg; 13.6, 14.5 N).
- **CAD check:** the saved block (267a52c5) and Sear (9fd1d52d) in his folder have the hashes of the geometry used.

## Decisions
- 2026-12-23 Decided: pass by D4, with the 890-1063 MPa range stated; alternative: fail it on the peak before run-in; why: the spec sets D4 as the method, and the end cannot stay above the limit.
- 2026-12-23 Decided: no crown or larger radius; why: it passes, and a larger radius gives back self-hold (R6 had -0.49 deg at half travel, R4 has -1.21).
- 2026-12-23 Decided: count the axle holes and a block taper in the tilt; alternative: TRIG-HW's 0.69 alone; why: both turn the contact line and neither was counted.
- 2026-12-23 Decided: sink the face 0.010 mm, as TRIG-NOBLOCK did; why: the bound for this block is 0.008 (5.4 tilt, 0.7 aligned dent, 1.9 elastic).

## Next steps
None. On the bench, test 3's marker line on the block shows the real tilt. Rerun: `python docs/trigger_noblock/tilt_r4.py contact`, `latch`, `table`.
