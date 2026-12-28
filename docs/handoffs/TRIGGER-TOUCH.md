# TRIGGER-TOUCH: today's lever arms press the trigger at the rear stop; new arm pocket and trigger tip leave 0.54 mm in the worst case

## Result (session 1, 2026-12-28)
Status: continue: only the finer stress solve is open.
- **Today's CAD: could it fire while cocking? Yes, in the worst build pulled hard; no in a nominal or usual build.** As drawn, the arms touch the trigger's lower tip at the stop (gap 0.00 mm). A usual build pulled at 120 N turns the trigger to +0.53 deg, short of the 2.62 deg release (1.60 of its 3.69 deg travel). The worst build turns it to 1.75 deg at 120 N and **3.35 deg at 150 N, past the release**. Simulated on CAD shapes; tolerance bands assumed.
- **Cause:** SEAR-BUSH (12-16) turned the trigger's rest 0.80 deg forward. Gap 0.538 mm on the mesh sets of 12-07 to 12-14, 0.00 from 12-17 on. The arm did not change.
- **Worst overtravel:** 0.25 mm past the stop, plus 0.10 mm of length play, plus the arm's bend (0.30 mm per kN; 0.19 mm at 120 N of hand force).
- **New shapes** (arm pocket, trigger tip): 2.51 / 1.96 / 1.29 mm at the three close places as drawn, and **0.54 mm or more in the worst case at 150 N** (0.63 at the 120 N limit).
- **Arm stress is about today's** (512 against 501 MPa per kN; one density; the finer solve was still running at hand-over). At the 120 N hand limit: static u 0.69. Fatigue, if all 25 000 cycles are pulled at 120 N: **u 0.94, over the 0.85 target but under 1; today's arm has 0.92**. At the real latch force (62 N at the hand): fatigue u 0.49. The 1.0 round could not bring the first one to 0.85: the peak sits where the outer web's edge meets the scallop, and today's arm has it too.
- **Guard:** `tests/test_trigger_touch.py`. The next mesh set must have the new gaps; only the two sets already drawn may fall short.
- **What stops it today:** only the trigger's free travel in a normal build. Safe blocks it, but only if it was set before the last pull.
- **No SolidWorks here:** BOW-EDITS-CAD draws it from the sizes below. Auditor: check first `touch.py` (bands `EX`, `DL`, `OUT`) and the caveat on the STEPs.

Picture, old against new: `docs/cad/TRIGGER-TOUCH/old_new.png`.

## Numbers
Gaps in mm at toe (trigger's lower tip) / front (its front edge) / nose (its front end under the sear). Simulated on CAD shapes; bands assumed. Source `docs/cad/TRIGGER-TOUCH/touch.json`.

| Case | Today | New | Needed |
|---|---|---|---|
| As drawn, at the stop | 0.00 / 0.37 / 0.55 | 2.51 / 1.96 / 1.29 | 2.47 / 1.86 / 1.21 (test: 2.50 / 1.90 / 1.25) |
| As drawn, 0.45 mm before (latch click) | 1.01 / 1.14 / 1.10 | 3.36 / 2.16 / 1.82 | |
| As drawn, 5 mm before | 4.21 / 5.55 / 5.68 | 5.30 / 5.55 / 6.11 | |
| Trigger where Safe stops it (0.49 deg), at the stop | 0.87 / 0.82 / 0.62 | 3.37 / 1.77 / 1.20 | |
| Trigger at release (2.62 deg), at the stop | 1.85 / 1.46 / 0.73 | 3.02 / 1.59 / 1.08 | |
| Usual build, 120 N | touches | 1.46 / 1.24 / 0.97 | |
| Worst case, 120 N (lock's hand limit) | presses | 0.69 / 0.70 / 0.63 | 0.5 |
| Worst case, 150 N | presses | 0.54 / 0.60 / 0.58 | 0.5 |
| Worst case, 200 N | presses | 0.31 / 0.43 / 0.49 | none: over the hand limit, still no touch |
| Rear pads lost, 120 N | presses | 0.36 / 0.41 / 0.42 | none: still no touch |

| Today: the arms push the trigger to | Angle | First touch, before the stop |
|---|---|---|
| Nominal, no hand force | -0.77 deg | 0.08 mm |
| Usual, 62 N (string only) / 120 N | 0.13 / 0.53 deg | 0.34 / 0.46 mm |
| Worst, 120 N / 150 N | 1.75 / 3.35 deg | 0.78 / 0.84 mm |

Release: 2.62 deg nominal, 2.09 worst of 28 latch draws, 1.57 latch all worst. So 1.75 deg fires only a latch with every tolerance against it.
**Order and Safe.** The latch clicks 0.45 mm before the stop. The touch comes after the click in a nominal or usual light pull, about with it at 120 N, and before it in the worst build. Safe stops the trigger at 0.49 deg, but can only be set with the trigger short of about 0.5: Safe set before the last pull holds the trigger against the arms; after a hard pull it may refuse to go in.

Overtravel past the stop, worst (assumed): slot end 0.05, pad length 0.05, pad squeeze 0.02, pad wear 0.03, pin in pad 0.02, 5.1 hole on the 5.0 pin 0.05, hole place 0.03 = **0.25 mm**. Length play 0.10. Outlines and trigger pivot 0.09 (mean square). Trigger rest -1.10 deg. Usual: 0.10 and 0.05.

| Arm stress, per kN of pull in one arm (CalculiX, linear, simulated; `arm_fe.json`) | Peak MPa | Cache key |
|---|---|---|
| Today, h 0.8 | 501 | ab4c0e8fd445f4de |
| New outline, sharp foot, h 0.8 / 0.55 | 683 / 643 (sharp corner, does not converge) | 540f2aef4f89c9f5 / 68c47ee45b8f1359 |
| New, R0.5 round, h 0.8 | 545 | f23072b69ad1593e |
| **New, R1.0 round**, h 0.8 / 0.55 | **512 / running** | be4ac182ad4b85a2 / 05aae2e75987a0de |

One arm carries hand force x 214.2 / 20.66 / 2: 120 N gives 0.622 kN, 62 N gives 0.32 kN. Allowables 460 MPa (yield) and 338 MPa (0 to max, 25 000 cycles), lock row 24. The solves carry the round along the whole scallop; the part's round stops 9 mm from the peak (one mesh was not repeated for that). They leave out LEVER-RING's crank-hole round, 110 mm away.

## Sizes for BOW-EDITS-CAD (part mm, his own features)
| Part, sketch | Size | Old | New |
|---|---|---|---|
| PlateMidarmV2, `TriggerPocketSketch` (the _M half follows) | D1, bulge radius | R21.5 | **R19.9**, same centre |
| same | bulge to the R5.5 arc (D2 stays) | arcs meet | new line, tangent to both |
| same | scallop D3 R14.1 (stays), centre (-31.556, -2.944) | arc to the R1.5 corner | from 121 deg round its centre, new line tangent to the arc and to the R1.5 corner (D10 stays) |
| same | D9 | 12.1 | **11.1** |
| same, new fillet after the pocket | scallop wall to the outer web's inner face, from the new tangent line round the arc | sharp in the CAD | **R1.0**, ending above part x -30.7 (24 mm from the eye), so that it stays clear of the trigger's front edge (ball or R1 corner mill along that wall) |
| PlateMidarmV2, Sketch10 | `RearScrew_X` / `RearScrew_Y` | -16.5 / 17.5 | **-17.5 / 17.85** (head recess keeps 1.52 mm of wall) |
| TriggerLeft, `Sketch1` (TriggerRight follows) | centre of the R2 tip, still tangent to the R46 back arc | (1.8, 47.0) | **(-0.35, 45.547)** |
| same | front edge near the tip | R26 arc | new line, tangent, from the R26 arc at (-0.667, 37.976) to the tip at (1.555, 44.939) |

Same mill, same set-up, no added operation. The tip is about 2 mm shorter; the curve above it, the sear and the safety are not touched. The wall between the front edge and TriggerRight's M3 head recess goes from 0.94 to **0.62 mm** (simulated; strength not solved).
STEPs: `docs/cad/TRIGGER-TOUCH/new_{PlateMidarmV2,PlateMidarmV2_M,TriggerLeft,TriggerRight}.step`. **They are for the changed outline only.** They start from older exports and lack LEVER-RING's 0.5 round at the crank hole, the 12-23 safety pocket and the 1.1 pin hole. Draw the sizes into today's CAD; never import the STEP over it. Near the trigger, the outlines match today's CAD within 0.03 mm (limit 0.05).
After the CAD edit, `python -m tools.trigger_room --npz <tess.npz>` must print `ok` (the file needs both arms and all three trigger parts).

## Decisions
- 2026-12-28 Decided: change arm and trigger tip together; alternative arm alone; why: the elbow would need about 2.5 mm out of the arm's most bent place.
- 2026-12-28 Decided: scallop opened with a tangent line, not a larger radius; why: R14.9 thinned the neck and raised its stress (616 to 746 MPa per kN, not converged).
- 2026-12-28 Decided: R1.0 round at the foot of the scallop wall; alternatives none (sharp, does not converge) and R0.5 (545 against 512 MPa per kN). It costs the trigger no needed room: with 0.2 mm of side play the front keeps 1.95 mm and the nose 1.86 at that height.
- 2026-12-28 Decided: worst case taken at 150 N, 25 % over the lock's 120 N hand limit; why: he pulls hard at the stop.
- 2026-12-28 Decided: the guard lets the two mesh sets drawn before the change fall short and checks that they do; why: the CAD edit is another task. Any new set must pass.
- 2026-12-28 Decided: supersedes CAD-GAB2C's "clears the trigger group by >= 0.525 mm" (true on 12-05, false since 12-16).

## Next steps
1. Read `scratch/tt/w0.55.log`, or run `arm_fe.py new 0.55` (cache 05aae2e75987a0de, never relaunch by hand), add its row to `arm_fe.json` as `new:0.55`, and put the peak in the Result block and the table. Within 5 % of 512 MPa per kN: status ready.
2. Nothing else is open.
