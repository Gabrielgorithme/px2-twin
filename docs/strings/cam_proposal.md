# Cam redesign proposal: geometry in the twin (STR-14, rework 1)

2026-12-01, WINDER. **This is a proposal.** The frozen cam stays the baseline until Gabriel accepts it (North Star §3). No preset, snapshot or baseline is edited. Step 2, the CAD attempt, belongs to a later CAD task. The first submission is archived in `_archive/cam_proposal_submission1_0523798.md`; audit STR-14.1 answered in `ops/reports/STR-14.md`.

Provenance:
- Every force, energy, strain and hand force is `simulated`: draw_force 1.3.0 solves the whole limb–cam–string system at every hook position, with the cam tracks swapped through `cam_polylines`. Hand force is carriage_statics.
- `assumed`: E 35 GPa (30–40; forces, energies and hand force scale exactly with E·I), the grip at R 216.77 on the ArmSpacer, μ 0.2, the 120° rotation limit, the 65 % bolt efficiency, the 10 N brace margin, the 1.0 mm catch margin, the 2.0 mm wall and the R8 anchor hub size.
- Primary track: CAD-11's read (branch, unaudited, in rework). Its R6 end and straight agree with the STR-02.2 mesh read; its R8 hub is confirmed here on the export mesh (groove bottom 6.517 about (−8.1149, 21.3320) from −20° to 130°, flange 8.000).
- Nothing is measured.

Data: `cam_proposal_metrics.json` (every row, the widened rows, the geometry, the catch sweep). Generator, about 4 min on 4 processes:
```
python -m px2_twin.sims.string_opt.cam_variants report
```

**Conventions of every table.**
- Strings sized so the **full-draw** strain (CAD Load kink y 3.5236, the build string of STR-11), bending plus membrane, is 0.770 %. Gabriel's 0.77 % is judged there, as he wrote it. The **rear-stop** strain (string on the hooks, 1.8 mm further) is given beside it. No row is re-sized to the rear stop (SUP 14:55 (a)).
- **Hand force** is the cocking value: string on the hook plates, outer face y 10.0 (the worse), over the whole travel to the rear stop, at the ArmSpacer grip. Inner face y 8.1 in brackets. STR-12, which does this in the engine, is not merged. This task computes the same thing with main's carriage_statics, on `solve_at_string_x(kink_y=10.0 / 8.1)` plus the point solver over the over-travel. On STR-12's case it gives 127.075 / 121.455 N, against STR-12's 127.07 / 121.5 (test `test_hand_on_hooks_reproduces_str12`). The old `points` value (y 3.5236) is in the JSON as `hand_points_N` and is 7–13 % lower.
- **Brace behind the catch**: −38.01 − brace x. The frozen carriage seats the string at x −38.01 (HANDOFF §3.3).
- **Rear-stop force**: string on the hooks (outer face), at the rear stop.

## 1. Answer

**Inside Gabriel's stack allowance, the cam does not change the stored energy.** At 0.77 % at full draw and E 35:
- four 30 × 5 limbs store **14.9–16.0 J** with every valid cam (15.2–16.0 J for A, C and D);
- four 25 × 5 limbs store **12.5–12.8 J** on the valid rows (C, D). A and today's cam give 13.1 J at 25 mm, but A is under its brace margin there and today's cam is slack.

The limbs set the energy, at 0.43–0.46 of their uniform-bending capacity. The cam only changes the shape of the curve.

**What a cam change buys:**
1. **A build that exists at all at 0.77 %.** With today's cam both strings are slack at brace (Tp −8 to −10 N at E 35). Every proposed cam is taut and braces behind the catch.
2. **A fatter curve: a lower peak and less hand force for the same energy.** At 30 mm:
   - Today's cam, if it were taut: 507 N, 122.9 N of hand.
   - **D**: **334 N** at the nut-side peak (331 N latched on the nut), **92.4 N** of hand.
   - That is 34 % off the nut, sear and latch load, and 30 N off the hand. It costs 0.70 J against today's cam (or 0.73 J against A).
3. **Energy only with more limb.** Widened until the first cap binds, **the hand force binds first for every cam, at every E**: hand and peak both scale with E·I, so their ratio does not depend on E.
   - **D at 38.35 mm stores 19.80 J at 120 N.** That is today's build energy (19.83 J at 1.0 %) at 0.77 %, with less hand force (131.6 N today on the hooks) and a lower peak (434 against 512 N).
   - D at 38.35 mm needs +13.4 mm of stack per limb, **outside Gabriel's ~4.5 mm**.

**Proposal: D, a one-track cam.** Today's primary track and its dead end stay as they are. The cable track becomes an R11 circle on the axle, with a new anchor hub.
- A (R17) and C (R13) are the same cam with a larger cable circle. They are listed as alternatives.
- A stores the most at 30 mm (15.97 J). But it is at its own brace margin: Tp 10.1 N at E 30 against 10 N, and slack after 7.6 mm of primary creep. It is not valid at 25 mm, and its hand force is 126.1 N at E 40.

**Floors and aims** (bolt energy at the assumed 65 %):
- **11 J at the bolt needs 16.9 J stored.** No row inside the allowance reaches it: the best is A at 30 mm, 15.97 J, which is 10.4 J at the bolt.
- Widened to the hand cap, three rows reach it:
  - D: 19.80 J, 12.9 J at the bolt;
  - C: 19.27 J, 12.5 J;
  - A: 17.37 J, 11.3 J.
  
  All three are outside the stack allowance.
- **The 41 J aim (or 37 J on BAL-06's maker figures) is out of reach at 0.77 %.**
  - Under the hand cap the energy per newton of hand saturates at 0.166 J/N. 41 J would need 247 N of hand.
  - At a fixed hand force, energy needs more limb volume, not a different cam.

![Hook force over the draw for D, A, today's cam at 0.77 % and today's build, and the same curves normalised](cam_proposal_curves.png)

`cam_proposal_curves.png` (written by the generator from the rows below, E 35, simulated). Left: hook force over the draw. Right: the same curves divided by their peak and stroke. D carries more force early for the same strain and stores its energy under a 334 N peak. Colours: reference palette slots 1–4 in their documented order; the palette validator could not be run (no Node.js on WINDER).

### Results at 25 and 30 mm (stock, unwidened)

Figures are E 30 / **35** / 40.

| Cam | Limbs | Peak at full draw N | ΔU J | Fill | Strain full / rear stop % | Hand on the hooks N [inner, E 35] | Brace Tp / Ts N, E 35 (Tp E 30) | Brace behind catch mm | Rotation | Rear-stop force N | Valid |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Today's build (reference, 1.0 %) | 20 ripped | 439 / **512** / 585 | 16.99 / **19.83** / 22.66 | 0.266 | 1.014 / 1.087 | 112.8 / **131.6** / 150.4 [125.7] | 20.7 / 27.7 (17.8) | −0.15 | 84.5° | 540 / **630** / 720 | at 1.0 %, not 0.77 %; braces 0.15 mm forward of the seat (the auditor: plate clears by 3.57 mm) |
| Today's cam, 0.77 % | 25 | 357 / **417** / 476 | 11.22 / **13.09** / 14.96 | 0.222 | 0.770 / 0.848 | 86.5 / **100.9** / 115.4 [96.5] | **−8.1 / −11.1** | 3.84 | 74.7° | 438 / 511 / 584 | **no: slack** |
| Today's cam, 0.77 % | 30 | 435 / **507** / 580 | 13.66 / **15.94** / 18.22 | 0.222 | 0.770 / 0.848 | 105.4 / **122.9** / 140.5 [117.6] | **−9.8 / −13.5** | 3.84 | 74.7° | 534 / 623 / 712 | **no: slack** |
| A (cable R17) | 25 | 301 / **352** / 402 | 11.24 / **13.11** / 14.99 | 0.265 | 0.770 / 0.834 | 77.6 / **90.6** / 103.5 [87.2] | 9.6 / 17.1 (8.3) | 4.73 | 87.8° | 356 / 416 / 475 | **no: Tp 8.3 N at E 30** |
| A (cable R17) | 30 | 367 / **428** / 489 | 13.69 / **15.97** / 18.25 | 0.265 | 0.770 / 0.834 | 94.6 / **110.3** / 126.1 [106.2] | 11.7 / 20.8 (10.1) | 4.73 | 87.8° | 434 / 506 / 579 | yes (Tp 0.1 N over its margin) |
| C (cable R13) | 25 | 267 / **311** / 356 | 10.98 / **12.81** / 14.65 | 0.288 | 0.770 / 0.826 | 68.4 / **79.8** / 91.2 [77.1] | 20.1 / 47.1 (17.3) | 2.90 | 97.6° | 311 / 362 / 414 | yes |
| C (cable R13) | 30 | 325 / **379** / 433 | 13.38 / **15.61** / 17.83 | 0.288 | 0.770 / 0.826 | 83.3 / **97.2** / 111.1 [93.9] | 24.5 / 57.4 (21.0) | 2.90 | 97.6° | 378 / 441 / 504 | yes |
| **D (cable R11)** | 25 | 235 / **274** / 313 | 10.73 / **12.52** / 14.30 | **0.324** | 0.770 / 0.820 | 65.0 / **75.9** / 86.7 [73.6] | 26.3 / 66.6 (22.6) | 4.63 | 104.1° | 273 / 319 / 364 | yes |
| **D (cable R11)** | 30 | 286 / **334** / 382 | 13.06 / **15.24** / 17.42 | **0.324** | 0.770 / 0.820 | 79.2 / **92.4** / 105.6 [89.6] | 32.0 / 81.1 (27.5) | 4.63 | 104.1° | 333 / 388 / 444 | yes |
| B of submission 1 (primary ×1.3, cable R13) | 30 | 279 / 325 / 372 | 13.24 / 15.45 / 17.65 | 0.311 | 0.770 / 0.820 | 78.1 / 91.1 / 104.1 | 25.0 / 76.6 | **−7.01** | 93.6° | 324 / 378 / 432 | **no: braces 7.0 mm forward of the catch** |

Stack widening: none at 25 mm. At 30 mm, **+5.0 mm per limb**, 0.5 mm over the ~4.5 mm Gabriel quoted. He asked for 30 mm builds by name. CAD-10 §4: the strip grows outward only; LimbClamp ×4, LimbClampSpacer ×4 and M4×12 ×8 change.

Latched on the nut (x −183.135), E 35, 30 mm:

| Row | Force on the nut |
|---|---|
| Today's cam | 501.6 N |
| A | 424.3 N |
| C | 375.3 N |
| D | 331.2 N |
| Today's build | 506.6 N |

### Widened to the first cap (517 N or 120 N hand at E 35; 0.77 % holds by construction)

Stadium section, exact E·I scaling from the 30 mm row. Positions and strains do not depend on E·I. Each cell gives peak at full draw N / ΔU J / hand on the hooks N [inner face, E 35 only] / rear-stop force N.

| Cam | Width (stack per limb) | Binds | E 30 | E 35 | E 40 | Cable tension at full draw, E 35 / 40 |
|---|---|---|---|---|---|---|
| Today's cam | 29.34 (+4.3, within) | hand | 425 / 13.34 / 102.9 / 521 | 495 / 15.56 / 120.0 [114.8] / 608 | 566 / 17.79 / 137.1 / 695 | 366 / 419 N. **Slack: not buildable** |
| A | 32.45 (**+7.5, outside by 3.0**) | hand | 399 / 14.89 / 102.9 / 472 | 466 / **17.37** / 120.0 [115.5] / 551 | 532 / 19.85 / 137.1 / **630** | 469 / 537 N |
| C | 36.56 (**+11.6, outside by 7.1**) | hand | 401 / 16.51 / 102.9 / 467 | 468 / **19.27** / 120.0 [116.0] / 545 | 535 / 22.02 / 137.1 / **623** | 576 / 658 N |
| **D** | **38.35 (+13.4, outside by 8.9)** | hand | 372 / 16.97 / 102.9 / 432 | 434 / **19.80** / 120.0 [116.3] / 504 | 496 / 22.63 / 137.1 / 576 | 651 / 745 N |

- Rear-stop strain of every widened row: A 0.834 %, C 0.826 %, D 0.820 % (same as at 30 mm).
- At E 40 the hand force of every widened row is 137.1 N: over Gabriel's 120 N and under the 150 N fail limit.
- A and C pass 600 N at the rear stop at E 40 (630 and 623 N); D stays at 576 N. The hooks, pins and sliders are resized above 600 N if needed. The nut sees the latched force: D 430 N at E 35, 492 N at E 40.
- Sizing at E 40 instead of E 35 scales every width's E·I by 35/40.

### The one-track family at 30 mm (where the trend ends)

| Cable circle R | 17 (A) | 15 | 13 (C) | 12 | **11 (D)** | 10.5 | 9.5 |
|---|---|---|---|---|---|---|---|
| Fill | 0.265 | 0.275 | 0.288 | 0.305 | **0.324** | 0.335 | 0.361 |
| Peak at full draw N, E 35 | 428.1 | 405.5 | 379.1 | 356.5 | **334.0** | 323.0 | 302.2 |
| ΔU J, E 35 | 15.97 | 15.85 | 15.61 | 15.44 | **15.24** | 15.13 | 14.91 |
| Hand on the hooks N, E 35 | 110.3 | 103.4 | 97.2 | 94.7 | **92.4** | 91.4 | 90.0 |
| ΔU per N of hand, J/N | 0.145 | 0.153 | 0.161 | 0.163 | **0.165** | 0.166 | 0.166 |
| ΔU when widened to 120 N, J | 17.37 | 18.39 | 19.27 | 19.56 | **19.80** | 19.86 | 19.88 |
| Brace behind the catch mm | 4.73 | 3.33 | 2.90 | 3.37 | **4.63** | 5.69 | 9.15 |
| Brace Tp at E 30, N | 10.1 | 15.3 | 21.0 | 24.1 | **27.5** | 29.3 | 33.7 |
| Rotation (120° assumed) | 87.8° | 92.5° | 97.6° | 100.6° | **104.1°** | 106.3° | 111.7° |
| Groove-bottom wall to the bore R 5.983, mm | 9.5 | 7.5 | 5.5 | 4.5 | **3.5** | 3.0 | **2.0** |
| Cable tension at full draw N, E 35 | 432 | 447 | 466 | 484 | **502** | 510 | 526 |

**Why D.**
- What decides once the stack grows is the energy per newton of hand. It saturates: R11 is within 0.4 % of R9.5.
- Against R9.5, R11 keeps:
  - 3.5 mm of wall under the groove, against 2.0 mm, which is on the investigate line of AUDIT_STANDARD E;
  - 104° of rotation, against 112° (120° limit, assumed).
- It has the most brace tension of the proposed three: 27.5 N at E 30, and **32 mm of primary creep before slack**, against 7.6 mm for A and about 17 mm for today's build (audit O2). Creep moves the brace rearward: D −0.35 mm per mm of primary, so the catch margin grows.
- The searched range runs past it to R9.5, so D is not on the edge of the search.

## 2. Why the curve stacks, and what limits a fatter one

| Track | Behaviour over the draw (today's build) | What a profile can do |
|---|---|---|
| Primary | Leaves the R6 corner between 152.8° and 178.4° about its centre. The direction is non-monotonic: 171° → 153° → 178°. dp stays 32.8–33.6. | It can change only the mean primary lever, not early against late. |
| Cable | The normal at the leaving point sweeps monotonically, −48.8° → +20.6°. ds runs 25.2 → 24.1. | The only track whose lever can be shaped along the draw. |

Searches (`cam_proposal_search{,2,3}.json`, submission 1; their `valid` flags predate the catch rule):
- Falling cable levers (let-off laws, h 25–37 → 9–21) are slack at 0.77 %. They take up too much cable, and the brace state must then hold negative deflection.
- Constant low levers are taut. Fill rises as the ratio of cable lever to primary lever falls.

**Limits, hardest first:**
1. **Limb capacity at 0.77 %.** ΔU = η × uniform-bending capacity. η is 0.43–0.46 for every taut cam. The cam does not make the limbs bend more evenly.
2. **Hand force at the grip, once the stack is widened.** A fatter curve puts force mid-stroke, where the crank's leverage is poorest:
   - the hook-held hand peak sits at 105–122 mm of draw (127 mm today);
   - the ratio of hand to peak rises from 0.258 (A) to 0.277 (D) and 0.298 (R9.5);
   - so the hand cap binds before 517 N on every cam.
3. **The catch** rules out a larger primary. The brace string runs along y at x = axle x + primary lever at brace. The axle sits at x −70.5 to −72.8 at brace, so the lever at brace must stay at about 33 mm or less. B (×1.3, lever about 40) braces 7.0 mm forward. s_p 1.1 with R13 braces 0.44 mm forward. s_p 1.1 with R11 is 1.23 mm behind, with fill 0.332 against D's 0.324, but it needs a second track redrawn. Not proposed.
4. **The bore wall and the rotation** end the cable circle at about R9.5.
5. **Brace tension** limits the large circles. A is at its 10 N margin, and fails it at 25 mm.

## 3. Machinable geometry (variants A, C, D)

All dimensions are in the **cam frame**: the LeftCam part x-y, origin on the axle. The export mesh `data/cad_exports/2026-11-30_v1/meshes/LeftCam__Default.stl` is in this frame (its x min −32.5606 is the primary flat). Every track is a **pitch curve**: CAD-11's groove is 3.0 × 1.5 with Fillet R1.49, so a Ø3 cord sits with its centre on the outline.

- **Layers unchanged**: primary groove z_B 25.51, cable groove z_B 21.29. The part spans z_B 19.079–27.479 (z_B = z_part + 23.279).
- **To frame B**: B = axle_B + Rot(φ)·p_cam.
- The **axle bore is unchanged.** Its radius at the cable groove's z is 4.967 on the mesh. The auditor read 5.983 in the 20.5–23.0 band. Every wall below uses the larger figure, 5.983. The mesh value adds about 1.0 mm.
- **Primary: today's track and its dead end, unchanged** (CAD-11): R33 about (0.4394, 0.4932) 270° → 180°, flat to (−32.5606, 7.3720), R6 about (−26.5606, 7.3720) to 132.079°, tangent straight 23.046, R8 hub about (−8.1149, 21.3320) to −21.794°. Groove to 108.264 mm, then R10, line 9.386, R4, R7.5 axle hub, open end (0.5638, 7.4788).
- **The cable layer is re-cut.** Today's part carries cable-layer material only on the cable side (−60° to +80°, out to R 22–25) and is cut back to about R 6–7 elsewhere; the primary layer is the opposite lobe. The new cable layer is:
  - the disc of the circle, rim = pitch, grooved 3.0 × 1.5 from the fixed point to the groove end;
  - a lobe round the anchor hub. Its outline is the hull of the disc and a circle of R 11.5 about the hub centre (8 + 1.5 cord + 2.0 wall). It holds the hub's full-circle groove, which is today's anchor feature (Cut-Revolve2) moved, with the lead groove on its edge.
  
  Everything else on the cable layer goes: the R28 track, the R5 corner, today's R8 anchor hub at (12.835, −11.415) and its groove. The cable's free span passes there.
- **Anchor:** the cord's end eye goes round the R8 hub. The lead is a straight line tangent to the circle at the fixed point and to the hub. The cord turns the same way all along, so there is no reverse bend. The eye's throat sits on the lead (≥ 10 mm).

| | A (R17) | C (R13) | **D (R11)** |
|---|---|---|---|
| Cable arc | R17 about (0, 0), −129.353° → 3.019°, CCW | R13 about (0, 0), −168.528° → −7.222°, CCW | **R11 about (0, 0), −197.041° → −15.136°, CCW** |
| Fixed point → groove end | (−10.7796, −13.1454) → (16.9764, 0.8952), 39.275 mm | (−12.7403, −2.5856) → (12.8969, −1.6344), 36.599 mm | **(−10.5170, 3.2237) → (10.6184, −2.8723), 34.923 mm** |
| Cable leaves (mm from fixed point), brace → rear stop | 10.0 → 33.28; groove 6.0 past | 10.0 → 30.60; 6.0 past | **10.0 → 28.92; 6.0 past** |
| Lead line | (−10.7796, −13.1454) → (−23.1517, −2.9999), 16.0 | (−12.7403, −2.5856) → (−16.2209, 14.5648), 17.5 | **(−10.5170, 3.2237) → (−5.2419, 20.4334), 18.0** |
| Anchor hub R8, full-circle groove | centre (−18.0790, 3.1861), 18.358 from the axle | (−8.3807, 16.1559), 18.200 | **(2.4069, 18.0889), 18.248** |
| Wall, bore R 5.983 → track groove / hub eye | 9.52 / 2.88 | 5.52 / 2.72 | **3.52 / 2.77** |
| Hub eye → cord on the grooved arc | 6.89 | 8.24 | **8.70** |
| Free cable (whole draw and over-travel) → hub eye / lobe outline | 14.94 / 12.94 | 15.90 / 13.90 | **11.41 / 9.41** |
| Lobe outer radius from the axle (today's cam: 33.56) | 29.86 | 29.70 | **29.75** |
| Primary leaves (mm from fixed point), margin to the groove end 108.264 | 62.0–89.7, 18.6 | 63.4–93.0, 15.3 | **88.0–95.4, 12.9 (on the R8 hub)** |
| Strings, pitch per half | primary 215.81 (164.81 + 51.00); cable, post centre → fixed point 165.89, → hub 181.89 | 224.20 (+59.39); 163.89, 181.39 | **230.55 (+65.74); 162.61, 180.61** |
| Full draw: axle B, φ | (−65.083, 85.111), 146.678° | (−65.082, 85.034), 162.489° | **(−65.081, 84.955), 174.581°** |
| Brace: axle B, φ | (−72.819, 133.891), 234.504° | (−71.328, 128.632), 260.050° | **(−70.500, 125.427), 278.720°** |

The cable post stays at the CAD knob B(−188.187, 27.677). The cable lengths are measured the twin's way, to the post centre.

**What CAD-11's groove read constrains** (branch `task/CAD-11`, `docs/cad/cam_grooves_hooks.md`, unaudited):
- **Section** 3.0 × 1.5 with Fillet R1.49, so the pitch curve is the outline. Kept for the new tracks and the hub.
- **The primary groove ends at 108.264 mm.** D's string leaves on the R8 hub between 88.0 and 95.4 mm, 12.9 mm inside that end. A and C start on the straight. The twin's old R6 continuation to 61.9° does not exist in the part and is not used.
- **Cable:** today's R28 ends at 56.528°, then a grooved R5 corner. All three variants replace that track and the anchor hub, so neither constrains them.

**For the CAD attempt:**
1. Re-cut the cable layer. The new outline is the R_c disc plus the lobe.
2. Groove the arc and the lead.
3. Move the anchor hub and its revolve groove.

The primary layer is not touched.

## 4. Rules used

**Valid** means all of these hold:
- brace Tp and Ts ≥ 10 N at E 30 (`assumed`, this task; the twin's check is > 0);
- rotation ≤ 120° (`assumed`);
- |W − ΔU| ≤ 0.01 J + 0.1 % (the variants close to 0.3–2.0 mJ);
- each string leaves ≥ 3 mm inside each end of its track over brace, the draw and the over-travel;
- **new in rework 1: the brace is at least 1.0 mm behind the catch seat x −38.01** (`assumed` margin).

The catch is also swept with the frozen stow plate (`plate_outer_C` on the handoff's `stow_path_frozen_design.csv`, audit appendix 1):

| Row | Plate clearance to the brace string |
|---|---|
| A | 7.87 mm |
| C | 6.18 mm |
| D | 7.78 mm |
| Today's cam at 0.77 % | 7.04 mm |
| B | 0, with 6 intersecting samples (tilt −3.5° to −2.1°) |
| Handoff brace, for reference (auditor) | 3.68 mm |

No brace is more than 9.2 mm behind the seat. The return-path check at a brace behind the seat (STR-03 line (b)) is not run.

**Strain sizing.** `delta_Lp` is root-found to 0.770 ± 0.0002 % at full draw. `delta_Ls` is 0.

**Anchor rules:**
- wall ≥ 2.0 mm from the bore to any groove; the lead is chosen for 2.5 mm, so the result is not tuned to the rule;
- lead ≥ 10 mm;
- cord-to-cord gap ≥ 0 to the grooved arc;
- ≥ 1.0 mm from the free cable to the hub eye and to the lobe outline, over every solved state.

**No threshold, check or test was edited.** Submission 1's own new test got the brace x in its fixture, because `valid` now needs it; its assertions are unchanged.

**Convergence** (`cam_proposal_convergence.json`; every step halved twice: draw step 0.5 → 0.125, RK4 60 → 240, polyline 0.025 → 0.00625, carriage samples 300 → 1200) for A, C and D at 30 mm:
- ΔU moves by at most 0.40 mJ;
- the hand force on the hooks by at most 1.4 mN;
- the peak by at most 0.14 mN;
- the rear-stop force by at most 0.2 mN;
- brace Tp and brace x by 1e-5.

Hand moves up and ΔU down: no one-way drift.

## 5. Knock-ons (noticed; not in this task's acceptance)

- **Cable tension rises.** At full draw, E 35:
  - 30 mm: A 432 N, C 466 N, D 502 N, against 356 N for today's build;
  - widened D: 651 N at E 35, 745 N at E 40.
  
  The cable, the new anchor hub and the CableKnob post on the Tensioner carry it, and so does the limb tip.
- **Load on the nut falls.** D latches 331 N at 30 mm, against 507 N for today's build. That is margin for the nut, sear and trigger, which are sized for 517 / 600 N.
- **Bore read.** The mesh gives R 4.967 at the cable groove's z. The auditor's 5.983 in the 20.5–23.0 band is the larger. The walls above use 5.983.
- **Hand force on today's build** on the CAD string and the hooks is 131.6 N at E 35 (125.7 inner), over Gabriel's 120 N, as STR-12 found on the handoff string (127.1 N). STR-03 judges this; it is not a cam matter.

## 6. Not checked

- **Cam stress**: the walls round the bore and the hub, the lobe's root, the M3 clamp screws. Not run. Cam mass and inertia (launch efficiency, dry fire) not run.
- **The cable from the cam to the post through the draw**: its wrap on the post and its clearance to the Tensioner and riser. Not run. Only the cam's own lobe is checked against the free span.
- **The return path** for a brace 2.9–4.7 mm behind the seat (STR-03 line (b)), and the stow plate against today's PlateSliderV3 in SolidWorks. The sweep above uses the 2026-11-29 snapshot outline.
- **Other states and sides**: the −y side, the two-support limb root (STR-10), and the nut kink on CAD-11's hook read.
- **6 mm limbs.** Not solved. At a fixed strain, energy scales with w·t and force with w·t² (`assumed`): 6 mm would give about +20 % energy for +44 % force and hand, and needs its own strings.
- **Rising and non-linear cable laws** were not searched. Neither were eccentric circles.
- **Where each new track meets the bearing**: not known. The 120° rotation limit is the lane brief's, `assumed`.
