# Cam redesign proposal: geometry in the twin (STR-14, close-out of audit STR-14.4)

2026-12-01, WINDER. **This is a proposal.** The frozen cam stays the baseline until Gabriel accepts it (North Star §3). No preset, snapshot or baseline is edited. Step 2, the CAD attempt, belongs to a later CAD task. Earlier versions: `_archive/cam_proposal_submission1_0523798.md`, `_archive/cam_proposal_rework1_2851367.md`, `_archive/cam_proposal_rework2_bc2acb5.md`. Audits STR-14.1, STR-14.2 and STR-14.3 are answered in the "What changed" lists of each version and below; STR-14.4 is answered in the list that follows.

**What changed in the close-out (audit STR-14.4; Gabriel 12-02 08:30 unfroze the cam and kept 0.77 %).** Only the primary end-eye post. Every force, energy, strain and position row is unchanged. The rework-3 text is in `_archive/cam_proposal_rework3_e64241d.md`.
- **F1. The post now holds over a stated band of string lengths** (§3, "The post over a string-length and creep band").
  - Band (`assumed`): each half string built within ±2 mm of nominal, plus up to 4 mm of primary creep. That is primary −2…+6 mm and cable −2…+2 mm, solved independently on a 7 × 5 grid.
  - Rework 3's post (today's R6.45 eye) holds only primary −1…0 and cable 0 mm. Its worst corner is −4.0 mm under the 1.0 mm minimum (`simulated`). No R6.45 placement holds ±2 mm: the best is 0.95 mm short.
  - **Geometry tweak:** the eye's post shrinks from R6.45 to an **R4.0 pitch, solid core** (no Ø6.97 hole), and is placed again on the whole band. D clears every minimum at every grid point, on every solved state. Its worst margin is **0.42 mm**: eye to free primary at primary +6 / cable −2. E's worst margin is **0.50 mm** (`simulated`).
  - Sensitivity on D, same band: an R5.0 eye fails by 0.41 mm, R4.5 passes by 0.014 mm and R4.0 passes by 0.42 mm, about 0.42 mm of margin per 0.5 mm of eye radius (0.85 mm per mm).
- **F2.** Two tests close the gap the audit found:
  - one asserts the lobe clearances against known values, so a lobe moved out of the way now fails;
  - a mutation test reverses the primary lobe (mirrored y → −y, and turned 180°), and the lobe check fails.
- **O1.** The lug figure now includes the out-of-plane term: the pull acts at the cord centre, 3.95 mm off the lug's mid-plane.
  - Rework 3's post at 301.9 N: 17.4 in-plane + 30.3 out-of-plane = **47.7 MPa**, 17 % of the assumed 276 MPa. The earlier "under 7 %" was wrong.
  - The R4.0 post at 330.5 N: **65.4 MPa** (24 %, `assumed`).
- **O2.** The solid-core boss is in the CAD list (§3, step 3). The R4.0 post has no hole, which also removes the 1.465 mm wall.

**What changed in rework 3 (audit STR-14.3, SUP 20:20):**
- **H2 is the post of the primary string's end eye.** CAD-02's string read shows it (`strings.Load.primary.sketch.Sketch2`): the eye's 6.450 construction line ends 0.0004 mm from H2, and its two 10.119 legs are tangent to the R6.45 pitch of Cut-Revolve1. Rework 2 had called H2's purpose unknown and assumed it removed. That was wrong, and it left D and E with no primary termination.
- H2 cannot stay where it is: its support at the cable layer is in the free cable's path (§3). So **the post moves**: the same boss, hole and eye go to a new point. For D that point is (13.4618, 10.5778), on a lug of the cable disc that the free cable never reaches (§3, "The primary's end-eye post").
- The cord still leaves the dead end's R10 groove, as it does today. It leaves at −5.15° instead of −19.8° and runs a 22.12 mm tail instead of 7.18. The primary is 17.50 mm longer to the eye's throat. Nothing in the solve changes: every force, energy and position row is bit-identical to rework 2.
- The "dead end to the axle hub" is not used, as on today's part. The wording that said the cord runs there is corrected.
- Request `CAD-1796146663` is closed by SUP; CAD-02's snapshot answers it (H1 = cable eye post, H2 = primary eye post).

Rework 2 (audit STR-14.2) is unchanged:
- The cable anchor is today's Cut-Revolve2 boss (H1), unchanged.
- A (R17) and C (R13) are rejected. The variants are **D (R11), the pick**, and **E (R12)**.
- 30 mm limbs are labelled outside Gabriel's allowance.

Provenance:
- Every force, energy, strain and hand force is `simulated`. draw_force 1.3.0 solves the whole limb–cam–string system at every hook position, with the cam tracks swapped through `cam_polylines`. The hand force comes from carriage_statics.
- `assumed`:
  - E 35 GPa (30–40). Forces, energies and hand force scale exactly with E·I.
  - The grip at R 216.77 on the ArmSpacer, and μ 0.2.
  - The 120° rotation limit and the 65 % bolt efficiency.
  - Margins: brace 10 N, catch 1.0 mm, wall 2.0 mm, eye-leg clearance 1.0 mm, cord-to-part and cord-to-cord clearance 1.0 mm (`FREE_SPAN_CLEAR_MIN`). The lug edge is laid out for 1.5 mm and checked against 1.0.
  - 6061-T6 for LeftCam (the CAD's assignment, not confirmed), yield 276 MPa, for the post's hand formulas.
  - The 2.1 mm slot needed by the Ø2 end mill.
- The primary track is CAD-11's read (branch, unaudited). Its R8 hub was confirmed on the export mesh in rework 1.
- The holes and bosses are read here on the export mesh `data/cad_exports/2026-11-30_v1/meshes/LeftCam__Default.stl`. The mesh sections were cut at z_part −4.0 to +4.0 with a scratch script, quoted in the report.
- Nothing is measured.

Data: `cam_proposal_metrics.json` holds every row, the widened rows, the geometry and anchor checks for A, C, D and E (with the primary post: `geometry.<case>.primary.end_eye_post`), and the catch sweep. Generator, about 4.5 min on 4 processes:
```
python -m px2_twin.sims.string_opt.cam_variants report --procs 4
```
Close-out: `cam_post_band.json` holds the string-length band study of the primary end-eye post. It reads the metrics above, so run it second; it takes about 5 min on 10 processes:
```
python -m px2_twin.sims.string_opt.post_band --procs 10
```

**Conventions of every table.**
- **Strain.** The strings are sized so that the full-draw strain is 0.770 %. That strain is bending plus membrane, on the CAD Load kink at y 3.5236 (the build string of STR-11). Gabriel's 0.77 % is judged at full draw, as he wrote it.
  - The **rear-stop** strain is given beside it. At the rear stop the string is on the hooks, 1.8 mm further back.
  - No row is re-sized to the rear stop (SUP 14:55 (a)).
- **Hand force** is the cocking value at the ArmSpacer grip, over the whole travel to the rear stop, with the string on the hook plates. The outer face, y 10.0, is the worse and is quoted; the inner face, y 8.1, is in brackets.
  - STR-12, which does this in the engine, is not merged. This task computes the same thing with main's carriage_statics, plus its point solver over the over-travel.
  - On STR-12's case this gives 127.075 / 121.455 N, against STR-12's 127.07 / 121.5 (test `test_hand_on_hooks_reproduces_str12`).
- **Brace behind the catch** = −38.01 − brace x. The frozen carriage seats the string at x −38.01 (HANDOFF §3.3).
- **Rear-stop force**: the string on the hooks (outer face), at the rear stop.
- **Stack**: today's limbs are 25 mm wide in the stack. Gabriel allows about 4.5 mm of widening. **A 30 mm limb is +5.0 mm per limb: outside his allowance, by 0.5 mm.** He asked for 30 mm builds by name, so they are shown. CAD-10 §4: a wider strip grows outward only, and LimbClamp ×4, LimbClampSpacer ×4 and M4×12 ×8 change.

## 1. Answer

**The cam does not change the stored energy for a given limb.** At 0.77 % at full draw and E 35:
- four 25 × 5 limbs (no widening) store **12.5–12.7 J** with the proposed cams;
- four 30 × 5 limbs (+5.0 mm, **outside the allowance by 0.5 mm**) store **15.2–15.4 J**;
- over every cam that is valid in the solve (A and C included, though they fail on the part), the range is 12.5–12.8 J at 25 mm and 14.9–16.0 J at 30 mm.

The limbs set the energy, at 0.43–0.46 of their uniform-bending capacity. The cam only changes the shape of the curve.

**What a cam change buys:**
1. **A build that exists at all at 0.77 %.** With today's cam both strings are slack at brace (Tp −8 to −10 N at E 35). D and E are taut, and they brace behind the catch.
2. **A fatter curve: a lower peak and less hand force for the same energy.** At 30 mm:
   - today's cam, if it were taut: 507 N, 122.9 N of hand;
   - **D: 334 N** at the nut-side peak (331 N latched on the nut), **92.4 N** of hand;
   - that is 34 % off the nut, sear and latch load and 30 N off the hand, for 0.70 J less than today's cam.
3. **Energy only with more limb.** Widened until the first cap binds, **the hand force binds first for every cam, at every E**. Hand and peak both scale with E·I, so their ratio does not depend on E.
   - **D at 38.35 mm stores 19.80 J at 120 N.** That is today's build energy (19.83 J at 1.0 %) at 0.77 % strain, with less hand force (131.6 N today, on the hooks) and a lower peak (434 against 512 N).
   - It needs +13.4 mm of stack per limb, **outside Gabriel's ~4.5 mm by 8.9 mm**.

**Proposal: D, a one-track cam.**
- Today's primary track and its dead-end groove stay as they are.
- The cable track becomes an R11 circle on the axle.
- The cable's end eye goes over **today's Cut-Revolve2 boss (H1), unchanged**.
- The primary's end eye stays today's eye on today's boss (Cut-Revolve1), but **the boss moves from H2 to (13.4618, 10.5778)**, on a lug of the R11 disc. The cord leaves R10 at −5.15° and runs a 22.12 mm tail.
- E (R12) is the same cam with a 1 mm larger circle. It is the alternative.
- A (R17) and C (R13) store more at 30 mm (15.97 and 15.61 J). But their discs run into the Cut-Revolve2 boss: A overlaps it by 2.18 mm, and C leaves a 1.82 mm slot, which a Ø2 end mill cannot cut. Their rows stay, marked rejected.

**Floors and aims** (bolt energy at the assumed 65 %):
- **11 J at the bolt needs 16.9 J stored.** No row at 25 or 30 mm reaches it. The best proposed row is E at 30 mm with 15.44 J, which is 10.0 J at the bolt (D: 15.24 J, 9.9 J).
- Widened to the hand cap, two proposed rows reach it, both outside the stack allowance:
  - D: 19.80 J, 12.9 J at the bolt;
  - E: 19.57 J, 12.7 J at the bolt.
- **The 41 J aim (or 37 J on BAL-06's maker figures) is out of reach at 0.77 %.**
  - Under the hand cap, the energy per newton of hand saturates at 0.166 J/N. 41 J would need 247 N of hand.
  - At a fixed hand force, more energy needs more limb volume, not a different cam.

![Hook force over the draw for D, E, today's cam at 0.77 % and today's build, and the same curves normalised](cam_proposal_curves.png)

`cam_proposal_curves.png` is written by the generator from the rows below (E 35, simulated).
- Left: hook force over the draw.
- Right: the same curves divided by their peak and stroke.

D carries more force early for the same strain and stores its energy under a 334 N peak.

### Results at 25 and 30 mm (stock widths)

Figures are E 30 / **35** / 40. Stack per limb: 25 mm none; 30 mm +5.0 (OUTSIDE the ~4.5 mm, 0.5 over).

| Cam | Limbs | Peak at full draw N | ΔU J | Fill | Strain full / rear stop % | Hand on the hooks N [inner, E 35] | Brace Tp / Ts N, E 35 (Tp E 30) | Brace behind catch mm | Rotation | Rear-stop force N | Valid |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Today's build (reference, 1.0 %) | 20 ripped | 439 / **512** / 585 | 16.99 / **19.83** / 22.66 | 0.266 | 1.014 / 1.087 | 112.8 / **131.6** / 150.4 [125.7] | 20.7 / 27.7 (17.8) | −0.15 | 84.5° | 540 / **630** / 720 | at 1.0 %, not 0.77 %; braces 0.15 mm forward of the seat (plate clears by 3.57 mm) |
| Today's cam, 0.77 % | 25 | 357 / **417** / 476 | 11.22 / **13.09** / 14.96 | 0.222 | 0.770 / 0.848 | 86.5 / **100.9** / 115.4 [96.5] | **−8.1 / −11.1** | 3.84 | 74.7° | 438 / 511 / 584 | **no: slack** |
| Today's cam, 0.77 % | 30 | 435 / **507** / 580 | 13.66 / **15.94** / 18.22 | 0.222 | 0.770 / 0.848 | 105.4 / **122.9** / 140.5 [117.6] | **−9.8 / −13.5** | 3.84 | 74.7° | 534 / 623 / 712 | **no: slack** |
| **D (cable R11)** | 25 | 235 / **274** / 313 | 10.73 / **12.52** / 14.30 | **0.324** | 0.770 / 0.820 | 65.0 / **75.9** / 86.7 [73.6] | 26.3 / 66.6 (22.6) | 4.63 | 104.1° | 273 / 319 / 364 | yes |
| **D (cable R11)** | 30 | 286 / **334** / 382 | 13.06 / **15.24** / 17.42 | **0.324** | 0.770 / 0.820 | 79.2 / **92.4** / 105.6 [89.6] | 32.0 / 81.1 (27.5) | 4.63 | 104.1° | 333 / 388 / 444 | yes |
| E (cable R12) | 25 | 251 / **293** / 335 | 10.87 / **12.68** / 14.49 | 0.305 | 0.770 / 0.823 | 66.6 / **77.7** / 88.9 [75.3] | 23.1 / 56.9 (19.8) | 3.37 | 100.6° | 296 / 345 / 394 | yes |
| E (cable R12) | 30 | 306 / **356** / 407 | 13.24 / **15.44** / 17.65 | 0.305 | 0.770 / 0.823 | 81.2 / **94.7** / 108.2 [91.7] | 28.2 / 69.3 (24.1) | 3.37 | 100.6° | 360 / 420 / 480 | yes |
| A (cable R17), rejected on the part | 30 | 367 / 428 / 489 | 13.69 / 15.97 / 18.25 | 0.265 | 0.770 / 0.834 | 94.6 / 110.3 / 126.1 [106.2] | 11.7 / 20.8 (10.1) | 4.73 | 87.8° | 434 / 506 / 579 | solve yes (at 25 mm: no, Tp 8.3 N); **anchor no: the disc overlaps today's H1 boss by 2.18 mm** |
| C (cable R13), rejected on the part | 30 | 325 / 379 / 433 | 13.38 / 15.61 / 17.83 | 0.288 | 0.770 / 0.826 | 83.3 / 97.2 / 111.1 [93.9] | 24.5 / 57.4 (21.0) | 2.90 | 97.6° | 378 / 441 / 504 | solve yes; **anchor no: 1.82 mm slot to the boss** |
| B of submission 1 (primary ×1.3, cable R13) | 30 | 279 / 325 / 372 | 13.24 / 15.45 / 17.65 | 0.311 | 0.770 / 0.820 | 78.1 / 91.1 / 104.1 | 25.0 / 76.6 | **−7.01** | 93.6° | 324 / 378 / 432 | **no: braces 7.0 mm forward of the catch** |

Latched on the nut (x −183.135), E 35, 30 mm:

| Row | Force on the nut |
|---|---|
| Today's cam | 501.6 N |
| E | 353.2 N |
| D | 331.2 N |
| Today's build | 506.6 N |

### Widened to the first cap (517 N or 120 N hand at E 35; 0.77 % holds by construction)

Stadium section, exact E·I scaling from the 30 mm row. Positions and strains do not depend on E·I.

Each cell gives: peak at full draw N / ΔU J / hand on the hooks N [inner face, E 35 only] / rear-stop force N.

| Cam | Width (stack per limb) | Binds | E 30 | E 35 | E 40 | Cable tension at full draw, E 35 / 40 |
|---|---|---|---|---|---|---|
| Today's cam | 29.34 (+4.3, within) | hand | 425 / 13.34 / 102.9 / 521 | 495 / 15.56 / 120.0 [114.8] / 608 | 566 / 17.79 / 137.1 / 695 | 366 / 419 N. **Slack: not buildable** |
| **D** | **38.35 (+13.4, OUTSIDE by 8.9)** | hand | 372 / 16.97 / 102.9 / 432 | 434 / **19.80** / 120.0 [116.3] / 504 | 496 / 22.63 / 137.1 / 576 | 651 / 745 N |
| E | 37.47 (+12.5, OUTSIDE by 8.0) | hand | 387 / 16.78 / 102.9 / 456 | 452 / **19.57** / 120.0 [116.2] / 532 | 516 / 22.37 / 137.1 / **608** | 614 / 701 N |
| A (rejected on the part) | 32.45 (+7.5, OUTSIDE by 3.0) | hand | 399 / 14.89 / 102.9 / 472 | 466 / 17.37 / 120.0 [115.5] / 551 | 532 / 19.85 / 137.1 / **630** | 469 / 537 N |
| C (rejected on the part) | 36.56 (+11.6, OUTSIDE by 7.1) | hand | 401 / 16.51 / 102.9 / 467 | 468 / 19.27 / 120.0 [116.0] / 545 | 535 / 22.02 / 137.1 / **623** | 576 / 658 N |

- Rear-stop strain of the widened rows: D 0.820 %, E 0.823 % (the same as at 30 mm).
- At E 40, the hand force of every widened row is 137.1 N. That is over Gabriel's 120 N and under the 150 N fail limit.
- At E 40, widened E reaches 608 N at the rear stop, over the 600 N overload. D stays at 576 N.
- The nut sees the latched force: widened D carries 430 N at E 35 and 492 N at E 40.

### The one-track family at 30 mm (where the trend ends)

The anchor row is `cable_anchor_on_boss` run on each row's solved leaving range.

| Cable circle R | 17 (A) | 15 | 13 (C) | **12 (E)** | **11 (D)** | 10.5 | 9.5 |
|---|---|---|---|---|---|---|---|
| Fill | 0.265 | 0.275 | 0.288 | 0.305 | **0.324** | 0.335 | 0.361 |
| Peak at full draw N, E 35 | 428.1 | 405.5 | 379.1 | 356.5 | **334.0** | 323.0 | 302.2 |
| ΔU J, E 35 | 15.97 | 15.85 | 15.61 | 15.44 | **15.24** | 15.13 | 14.91 |
| Hand on the hooks N, E 35 | 110.3 | 103.4 | 97.2 | 94.7 | **92.4** | 91.4 | 90.0 |
| ΔU at 120 N of hand (× 120 / hand), J | 17.37 | 18.40 | 19.27 | 19.57 | **19.80** | 19.87 | 19.88 |
| Brace behind the catch mm | 4.73 | 3.33 | 2.90 | 3.37 | **4.63** | 5.69 | 9.15 |
| Brace Tp at E 30, N | 10.1 | 15.3 | 21.0 | 24.1 | **27.5** | 29.3 | 33.7 |
| Rotation (120° assumed) | 87.8° | 92.5° | 97.6° | 100.6° | **104.1°** | 106.3° | 111.7° |
| Wall from the bore R 5.983 to the groove, mm | 9.5 | 7.5 | 5.5 | 4.5 | **3.5** | 3.0 | **2.0** |
| Air gap from the disc to today's H1 boss mm (≥ 2.1) | **−2.18** | **−0.18** | **1.82** | 2.82 | **3.82** | 4.32 | 5.32 |
| Cable wrapped at brace on the circle mm (≥ 3) | 33.1 | 24.0 | 15.8 | 11.9 | **8.3** | 6.5 | **2.9** |
| Anchor on today's H1 boss | no | no | no | yes | **yes** | yes | no |
| Cable tension at full draw N, E 35 | 432 | 447 | 466 | 484 | **502** | 510 | 526 |

**Why D.**
- What decides, once the stack grows, is the energy per newton of hand. It saturates: R11 is within 0.4 % of R9.5.
- R9.5 fails the anchor: 2.9 mm wrapped at brace. It also sits on the 2.0 mm wall.
- Against R10.5, D keeps a thicker wall (3.5 against 3.0 mm), more wrap at brace (8.3 against 6.5 mm) and less rotation (104° against 106°), for 0.07 J less.
- Against E, D gives +0.23 J widened, 22 N less at the nut, 3.4 N more brace Tp and 1.3 mm more catch margin. It also allows a less splayed eye (83° against 97°, §3). E has 1 mm more wall.
- D's primary can creep **32 mm before the string goes slack** (audit O2). For today's build that figure is about 17 mm. Creep moves the brace rearward, 0.35 mm per mm of primary, so the catch margin grows.
  - **The end-eye post sets the tighter limit (close-out):** clearances are proven up to 4 mm of primary creep on top of a ±2 mm build (§3). Re-twist the primary back to length before it has grown 4 mm.

## 2. Why the curve stacks, and what limits a fatter one

| Track | Behaviour over the draw (today's build) | What a profile can do |
|---|---|---|
| Primary | Leaves the R6 corner between 152.8° and 178.4° about its centre. The direction is non-monotonic (171° → 153° → 178°). dp stays 32.8–33.6 | It can change only the mean primary lever, not early against late |
| Cable | The normal at the leaving point sweeps monotonically, −48.8° → +20.6°. ds runs 25.2 → 24.1 | The only track whose lever can be shaped along the draw |

Searches (`cam_proposal_search{,2,3}.json`, from submission 1; their `valid` flags predate the catch rule):
- Falling cable levers (let-off laws, h 25–37 → 9–21) are slack at 0.77 %.
- Constant low levers are taut. Fill rises as the ratio of cable lever to primary lever falls.

**Limits, hardest first:**
1. **Limb capacity at 0.77 %.** ΔU = η × uniform-bending capacity, with η 0.43–0.46 for every taut cam.
2. **Hand force at the grip, once the stack is widened.** A fatter curve puts force mid-stroke, where the crank's leverage is poorest. The ratio of hand to peak rises from 0.258 (R17) to 0.277 (D) and 0.298 (R9.5). So the hand cap binds before 517 N on every cam.
3. **The catch** rules out a larger primary. B (×1.3) braces 7.0 mm forward of the seat. With s_p 1.1 and R11 the brace is 1.23 mm behind, but that needs a second track redrawn. It is not proposed.
4. **The part.** Today's Cut-Revolve2 boss sits 22.82 mm from the axle, so the disc can be at most R12.7 for a 2.1 mm gap. That ends the family above R12.
5. **The bore wall, the wrap at brace and the rotation** end it below R10.5.

## 3. Machinable geometry (D, the pick; E, the alternative)

All dimensions are in the **cam frame**: the LeftCam part x-y, with the origin on the axle. The export mesh is in this frame. Every track is a **pitch curve**: CAD-11's groove is 3.0 × 1.5 with a Fillet R1.49, so a Ø3 cord sits with its centre on the outline.

- **Layers**, unchanged:
  - primary groove at z_B 25.51 (z_part 0.6–3.6);
  - cable groove at z_B 21.29 (z_part −3.6 to −0.6);
  - the part spans z_B 19.079–27.479 (z_B = z_part + 23.279).
- **To frame B**: B = axle_B + Rot(φ)·p_cam.
- **Axle bore**, unchanged. It is R 4.967 on the mesh. The walls below use the auditor's larger 5.983, so each wall gains 1.0 mm on the true bore.

### What is on today's part in this zone

From the export mesh and CAD-11's feature read:

| Feature | Where | Layer | How it is held |
|---|---|---|---|
| Primary lobe (R33, flat, R6, straight, R8 hub at H1) and the primary dead-end groove (R10 about (0.4394, −22.5068) from −90° to 27.492°, line 9.386, R4, R7.5 axle hub, open end (0.5638, 7.4788)). Today's cord uses only the R10, to −19.8° (CAD-02) | as CAD-11 | primary | the part |
| Cable lobe: R28, R5 corner, R8 corner about (12.8355, −11.4146), and the dead end past the fixed point (5.534, −14.684): line, R10, R7.5 axle hub, open end (−3.1519, 6.8056). Two pockets inside it, at (14.85, 6.79) and (7.85, 13.69) | cable side, −60° to +80° | cable | the part |
| **H1 boss = Cut-Revolve2**: R8 outline, full-circle groove (bottom R6.5), Ø6.97 hole through the whole part | (−8.1149, 21.3320), 22.82 from the axle | cable | a separate piece at the cable layer's z (z_part −4.0 to −0.3); it joins the **primary lobe** at z_part 0. Open on the cable face |
| **H2 boss = Cut-Revolve1**: R6.45 outline, full-circle groove (bottom R4.95), Ø6.97 hole through the whole part. **The post of the primary string's end eye** (CAD-02) | (16.351, −7.859), 18.14 from the axle | primary | a separate piece at the primary layer's z (z_part +0.3 to +4.0); it stands on today's **cable lobe**. Open on the primary face |

What the two bosses carry is in CAD-02's string read (`data/cad_snapshots/2026-12-01_asbuilt.json`, key `strings.Load`), mapped to the cam frame with LeftCam-1's Load transform. Test `test_cad02_primary_end_eye_is_on_h2_and_leaves_r10` checks it.
- **H1 carries the cable's end eye.** In `secondary.sketch["Sketch2 (cam plane, z 21.1689)"]`, the 8.000 + 6.000 construction lines run from H1 to the eye's throat, and the legs wrap an R8 pitch.
- **H2 carries the primary's end eye.** In `primary.sketch.Sketch2`:
  - the cord leaves the R10 groove at (9.847, −25.899), at −19.8° about (0.4394, −22.5068);
  - a 7.176 tail runs to the throat at (12.281, −19.148);
  - the 5.550 + 6.450 construction lines end 0.0004 mm from H2;
  - the two 10.119 legs are tangent to R6.45 (√(12.0² − 6.45²) = 10.119).

Neither cord follows its dead-end groove to the axle hub.

### What each variant does to them

| | D and E |
|---|---|
| Primary layer | Track and dead-end groove **unchanged**. The H2 boss goes and its copy stands at the new point. Nothing else on the primary layer changes. |
| H1 boss and hole (Cut-Revolve2) | **Kept unchanged, and used as the cable anchor.** The boss hangs from the primary lobe, which does not change. Hole to groove-bottom wall: 3.01 mm, as today. |
| H2 boss and hole (Cut-Revolve1), the primary's eye post | **Moved, unchanged, with today's eye** (next subsection). It cannot stay at H2:<br>• its only support is today's cable lobe, and the free cable of every concentric circle passes over H2's centre (within 0.002 mm for D and 0.023 mm for E, minimum over brace, draw and over-travel);<br>• it cannot be held from the primary side, because the eye is slipped on from the primary face and closes round the post, so no material at the primary layer's z may join it;<br>• above it there is only the 0.6 mm face flange and the 0.4 mm gap to the ExtLimbClamp. |
| Cable layer | **Re-cut to two pieces:**<br>(1) the disc of the circle (outline = pitch R; grooved 3.0 × 1.5 from the fixed point to the groove end, plain rim elsewhere), **with the primary post's pillar and lug**;<br>(2) the H1 boss as it is.<br>Everything else on the cable layer goes: the R28 track, the R5 and R8 corners, today's cable dead end with its R7.5 axle-hub groove and open end, the lobe with its two pockets, and the material under H2. |

### Anchor construction

The cord's end eye is slipped over the H1 boss from the cable face, into its full-circle groove, as the boss allows today.
- Under tension the eye is symmetric about the standing part. So the **lead**, the free cord from the circle's fixed point to the eye's throat, lies on the tangent to the circle through the boss centre.
- That tangent sets the fixed point.
- The eye's legs leave the boss's R8 pitch circle tangentially and meet at the throat on the lead.
- The throat must be close enough to the boss for the leg nearer the axle to clear the disc's plain rim by 1.0 mm (`assumed`). That fixes how far the eye may reach.
- Nothing new is machined for the anchor.

| | **D (R11)** | E (R12) |
|---|---|---|
| Cable arc | **R11 about (0, 0), −187.986° → −15.136°, CCW** | R12 about (0, 0), −190.893° → −10.871°, CCW |
| Fixed point → groove end | **(−10.8933, 1.5283) → (10.6184, −2.8723), 33.185 mm** | (−11.7838, 2.2678) → (11.7846, −2.2633), 37.704 mm |
| Cable leaves (mm from the fixed point), brace → rear stop | **8.26 → 27.18**; groove 6.0 past | 11.94 → 31.70; 6.0 past |
| Lead (free cord) | **(−10.8933, 1.5283) → boss centre (−8.1149, 21.3320), 19.998 mm** | (−11.7838, 2.2678) → boss centre, 19.414 mm |
| Eye: throat from the boss centre (from the fixed point) | **≤ 12.05 mm (≥ 7.95 mm); legs ≥ 83.2° apart at the throat** | ≤ 10.65 mm (≥ 8.76 mm); legs ≥ 97.4° apart |
| Air gap from the disc to the boss (≥ 2.1, Ø2 end mill) | **3.82** | 2.82 |
| Wall from the bore R 5.983 [mesh R 4.967] to the groove | **3.52 [4.53]** | 4.52 [5.53] |
| Free cable to the boss outline / to the eye (whole draw and over-travel) | **18.16 / 16.66** | 20.48 / 18.98 |
| Free cable to H2's centre (minimum) | 0.002: the H2 support goes, **the post moves** (next subsection) | 0.023: the post moves |
| Cable layer outer radius from the axle (the boss; today's part overall: 33.56) | 30.82 | 30.82 |
| Primary leaves (mm from its fixed point), margin to the groove end 108.264 | **88.03–95.39, 12.87, on CAD-11's R8 hub** | 87.08–94.12, 14.15, on the R8 hub |
| Strings, pitch | **primary half 230.55 (164.81 + 65.74) to the fixed point, 267.48 to the eye's throat on the moved post; cable from the post centre to the fixed point 160.87, to the boss centre 180.87** | primary half 227.07 (+62.27), 264.55 to the throat; cable 165.19, 184.61 |
| Full draw: axle B, φ; fixed point and boss centre in B | **(−65.081, 84.955), 174.581°; (−54.381, 82.405), (−59.017, 62.952)** | (−65.081, 84.988), 168.018°; (−54.025, 80.323), (−61.572, 62.436) |
| Brace: axle B, φ | **(−70.500, 125.427), 278.720°** | (−70.908, 127.036), 268.577° |

The cable post stays at the CAD knob B(−188.187, 27.677). Cable lengths are measured the twin's way, to the post centre and to the boss centre. The eye itself (throat to bearing) is the string maker's; the row above bounds it.

**Boss load** (a hand formula, `assumed`, not an FE run). Load case: the cable at 745 N (D widened, E 40), applied at the groove's mid-plane, 2.1 mm from the boss's root on the primary lobe. At the root (R8 outer, Ø6.97 hole):
- bending stress about 4.0 MPa;
- shear stress about 4.6 MPa.

These are small. The primary lobe round H1, which carries it on, was not checked.

### The primary's end-eye post (rework 3)

**Construction.** Today's eye and boss are kept, and only their place changes.
- The cord runs from the fixed point (0.439, −32.507) in the dead end's R10 groove, as today, and leaves it tangentially at angle α.
- A straight tail runs to the eye's throat. The throat sits 12.0 from the post centre on the tail's line.
- The legs (10.119) are tangent to the R6.45 pitch of the boss.
- The post is a copy of Cut-Revolve1: R6.45 outline, full-circle groove 3.0 × 1.5 (bottom R4.95) at z_part 0.6–3.6, Ø6.97 hole. It is open on the primary face, so the eye goes on from there as today.
- Under the boss a **pillar** (cylinder R6.45, the hole through it) runs through the cable layer, z_part −4.0 to +0.3. A **lug** of the same layer joins it to the disc:
  - the lower edge is tangent to the disc at an angle that keeps the cord radius + 1.5 mm from the last free-cable leaving point (checked ≥ 1.0);
  - a fillet R1.5 (≥ R1.05 for the Ø2 end mill) runs into the pillar;
  - the upper edge is the common tangent of pillar and disc.

**Placement.** `primary_post` searches α over the R10 groove and the post distance on a grid (1° / 0.5 mm, refined twice to 0.05° / 0.02 mm). It takes the point with the largest smallest margin over these checks, each over brace, the draw and the over-travel of the solved row:
- the cord of the eye, legs and tail against today's primary lobe (export mesh at z_part 3.8, H2 taken out);
- the eye, legs and tail against the primary's free string;
- the pillar and lug against the free cable;
- the lug against the H1 boss (≥ 2.1, end mill) and against H1's cable eye and lead;
- the whole inside today's cam radius 33.56.

The minimum is 1.0 mm of cord surface clearance, the doc's existing margin. The free spans are the solver's leaving points and directions, taken over 60 mm.

| | **D (R11)** | E (R12) |
|---|---|---|
| Post centre (cam frame) | **(13.4618, 10.5778)**, 17.12 from the axle | (12.9393, 11.1682), 17.09 |
| Post centre in B, full draw / brace | (−79.482, 75.696) / (−58.004, 113.724) | (−80.057, 76.749) / (−60.065, 113.823) |
| Cord leaves R10 at (today −19.8°) | **−5.15°, at (10.3990, −23.4044)** | −4.20°, at (10.4125, −23.2392) |
| Tail, leaving point → throat (today 7.176) | **22.12, throat (12.3846, −1.3737)** | 22.50, throat (12.0604, −0.7996) |
| Eye legs' tangent points on R6.45 | (18.5677, 6.6367), (7.7335, 7.6132) | (18.1098, 7.3123), (7.2609, 8.1089) |
| Lug lower edge (line) | (10.9865, −0.5444) → (11.1495, 2.7439), tangent to the disc at −2.84° (12.3° past the cable groove end) | (11.9927, 0.4194) → (11.8962, 3.1788), at 2.00° (12.9° past) |
| Fillet R1.5 | centre (12.6476, 2.6696), 177.16° → 84.12° | centre (13.3953, 3.2313), −178.00° → −266.71° |
| Pillar arc R6.45 (outer, CCW) | −95.88° → 112.75° about the post centre | −86.71° → 111.85° |
| Lug upper edge (line) | (10.9678, 16.5262) → (−4.2532, 10.1444), meets the disc at 112.75° | (10.5387, 17.1548) → (−4.4662, 11.1379), at 111.85° |
| Clearances, mm (min 1.0): eye / legs / tail to the primary lobe | 1.68 / **1.38** / 3.46 | 1.66 / 1.25 / 3.09 |
| eye / legs + tail to the free primary | **1.37** / 9.81 | 4.71 / 14.01 |
| pillar / lug to the free cable | **1.39 / 1.39** | 1.15 / 1.15 |
| lug to H1's cable eye and lead | 1.52 | **1.14** |
| Gaps, mm (min 2.1): pillar / lug to the H1 boss | 9.66 / 3.81 | 8.93 / 2.82 |
| Smallest margin over its minimum | **0.37** | 0.14 |
| Primary pitch length, fixed point → throat (today's eye: 19.43) | **36.93 (+17.50)**; → post centre 48.93 | 37.48 (+18.05); 49.48 |
| Primary half, nut → throat / → post centre (30 mm row, Lp 230.554 / 227.075) | **267.48 / 279.48** | 264.55 / 276.55 |

E's margins are thin (0.14 mm on its tightest clearance), which is one more reason D is the pick. Both meet every minimum, **at the nominal string lengths only** (audit STR-14.4 F1). For the CAD, this post is superseded by the R4.0 post in the next subsection.

**Load on the post** (hand formulas, `assumed`, not FE). The tail does not move on the cam, so the pull on the post keeps one direction in the cam frame, along the tail toward R10. Its size is at most the primary tension; wrap friction on R10 is not counted.

| | D | E |
|---|---|---|
| Primary tension, 30 mm E 35: full draw / rear stop (`simulated`) | 179.8 / 203.3 N | 192.2 / 220.2 N |
| Largest: widened to the hand cap, E 40, rear stop (`simulated`) | **301.9 N** | 319.0 N |
| Boss, groove-bottom annulus R4.95 / r3.487 as a cantilever, arm 1.8 mm: bending / shear | 7.6 / 15.6 MPa | 8.0 / 16.5 MPa |
| Lug, narrowest section between its edges (4.3 thick, clear of the hole by 1.70 / 0.43 mm): width, arm, in-plane stress | 12.78 mm, 4.62 mm, 17.4 MPa | 13.48 mm, 3.39 mm, 13.8 MPa |
| Lug, out-of-plane bending: the pull at the cord centre (z_part 2.1), 3.95 mm off the lug's mid-plane (z_part −1.85), 6·F·3.95 / (w·4.3²) | 30.3 MPa | 30.3 MPa |
| **Lug combined** (in-plane + out-of-plane + direct, summed at one fibre) | **47.7 MPa** | 44.2 MPa |
| Against 6061-T6 yield 276 MPa (`assumed`) | 17 % | 16 % |

Today's H2 carries the same boss on today's lobe. At today's build, on the hooks at E 35 (STR-11, `simulated`), it takes a primary tension of 301.8 N at full draw and 311.9 N at the rear stop. That is about what the moved post takes at its worst (301.9 N for D).

### The post over a string-length and creep band (close-out, audit STR-14.4 F1)

**Why.** Rework 3 placed the post on one solve at the sized lengths. Gabriel's strings are hand-made Dyneema with served eyes, tuned by twisting, and they creep. Each clearance moves by about 0.4–0.9 mm per mm of string length.

**Band (`assumed`).** Each half string is built within ±2 mm of nominal, and the primary may creep 4 mm more before it is re-twisted to length. That is about 1.5 % of D's primary half. So the band is primary −2…+6 mm and cable −2…+2 mm.

**Method.** `px2_twin/sims/string_opt/post_band.py` writes `cam_post_band.json`; run time is about 5 min on 10 processes.
- D and E (30 mm row) are re-solved on a grid: primary offsets −2, −1, 0, 1, 2, 4, 6 mm; cable offsets −2, −1, 0, 1, 2 mm. That is 35 solves per variant. All are valid, and the lowest brace tension is 19.8 N (D) and 15.7 N (E) at E 35.
- The post is placed by the same search (`primary_post`) on the union of the band's free spans, with the same minimums (`POST_MINS`, unchanged).
- The placed post is then checked at every grid point on every solved state.
- The clearances shift because the cam turns to a different angle for the same hook position, so each free span sweeps a wider fan.

**Rework 3's R6.45 post over the band** (smallest margin over the minimums, mm, `simulated`). Columns are cable offsets, rows are primary offsets:

| D, primary \ cable | −2 | −1 | 0 | +1 | +2 |
|---|---|---|---|---|---|
| −2 | −0.62 | 0.10 | −0.38 | −0.87 | −1.35 |
| 0 | −1.50 | −0.56 | **0.37** | −0.10 | −0.58 |
| +2 | −2.40 | −1.44 | −0.50 | 0.38 | 0.20 |
| +6 | −4.00 | −3.25 | −2.29 | −1.35 | −0.41 |

It holds only primary −1…0 mm and cable 0 mm. That reproduces audit STR-14.4 F1. E's post holds primary 0…+4 and cable −2…0, and its worst point is −1.53.

**What buys the room.** D's post sits in a channel. The free cable bounds it on the cable layer (pillar and lug), and the free primary and the primary lobe bound it on the primary layer (eye and legs). With R6.45, the best placement on the ±2 / ±2 band is about 0.95 mm short on all three sides at once (placement on every 4th state). Shrinking the post shrinks all three:

| D, eye pitch radius (post and pillar) | R6.45 (today) | R5.0 | R4.5 | **R4.0** |
|---|---|---|---|---|
| Best smallest margin over the band, mm (`simulated`) | −0.95 (±2 / ±2 only) | −0.41 | 0.014 | **0.42** |

**The R4.0 post (the proposal for the CAD).** Everything is in the cam frame (LeftCam part x-y, origin on the axle) and `simulated`; full geometry is in `cam_post_band.json`, `cases.<case>.band_post`.

| | **D (R11)** | E (R12) |
|---|---|---|
| Post centre | **(12.5805, 8.5594)**, 15.22 from the axle | (13.4518, 11.4885), 17.69 |
| Boss | **R4.0 outline, full-circle groove 3.0 × 1.5 (bottom R2.5), solid core (no hole)**, primary layer z_part 0.6–3.6, open on the primary face | same |
| Pillar | solid cylinder R4.0 through the cable layer, z_part −4.0 to +0.3 | same |
| Cord leaves R10 at | **−3.90°, at (10.4162, −23.1870)** | −5.00°, at (10.4013, −23.3784) |
| Tail to the throat | **19.82, throat (11.7643, −3.4129)** | 23.00, throat (12.4059, −0.4659) |
| Eye | throat 12.0 from the post centre (as today); legs 11.314, tangent to R4.0 at (16.2523, 6.9726) and (8.7273, 7.4856) | tangent at (17.0925, 9.8315), (9.5787, 10.4889) |
| Lug lower edge (line) | (10.9843, 0.5868) → (10.8563, 2.9840), tangent to the disc at 3.06° (18.2° past the cable groove end) | (11.8894, 1.6255) → (11.3154, 5.8238), at 7.79° (18.7° past) |
| Fillet R1.5 | centre (12.3541, 3.0640), −176.94° → −272.36° | centre (12.8016, 6.0270), −172.21° → −276.79° |
| Pillar arc R4.0 (outer, CCW) | −92.36° → 96.84° about the post centre | −96.79° → 103.61° |
| Lug upper edge (line) | (12.1041, 12.5309) → (−1.3102, 10.9217), meets the disc at 96.84° | (12.5104, 15.3761) → (−2.8241, 11.6630), at 103.61° |
| **Worst over the band**, mm (min 1.0; gaps min 2.1) | | |
| eye / legs / tail to the primary lobe | 2.22 / 1.43 / 3.22 | 4.71 / 2.91 / 3.40 |
| eye / legs + tail to the free primary | **1.42** / 4.91 | 2.60 / 6.87 |
| pillar / lug to the free cable | 1.46 / 1.46 | 1.67 / **1.50** |
| lug to H1's cable eye and lead | 2.84 | 1.52 |
| pillar / lug to the H1 boss (gap) | 12.32 / 4.44 | 11.71 / 3.02 |
| **Smallest margin, worst grid point** | **0.42** (eye to free primary, primary +6 / cable −2) | 0.50 (lug to free cable, primary −2 / cable +2) |
| Primary pitch, fixed point → throat (today 19.43) | **34.85 (+15.42)**; → post centre 46.85 | 37.84 (+18.41); 49.84 |
| Primary half, nut → throat (30 mm row, Lp 230.554 / 227.075) | **265.40** | 264.91 |

On the cable side, over the band the cable leaves its circle between 16.02 and 38.32 mm from the fixed point (D; nominal 18.25–37.17). That is still 4.85 mm inside the groove end, and the anchor's checks on H1 all pass on the band's states.

**Load on the R4.0 post** (hand formulas, `assumed`, not FE). Primary tension is rework 3's widened worst at E 40, ×1.095 for the band's worst rear-stop tension (D: 301.9 → **330.5 N**; E: 319.0 → 348.6 N).

| | D | E |
|---|---|---|
| Boss, solid groove-bottom Ø5.0 as a cantilever, arm 1.8 mm: bending / shear (2F/A) | 48.5 / 33.7 MPa | 51.1 / 35.5 MPa |
| Lug neck width, arm; in-plane / out-of-plane (arm 3.95) | 9.33 mm, 2.22 mm; 20.0 / 45.4 MPa | 9.00 mm, 3.06 mm; 27.4 / 49.6 MPa |
| **Lug combined** | **65.4 MPa** (24 % of 276) | 77.0 MPa (28 %) |

The cord bends round R4.0 pitch instead of R6.45, about 2.7 cord diameters instead of 4.3. That is assumed acceptable for a served Dyneema eye at about 330 N. Gabriel makes the eye (§6).

**For STR-03 (strings).** With the R4.0 post (close-out), Gabriel's primary half becomes 15.42 mm longer to the eye's throat than today's tail would make it (D; rework 3's R6.45 post: 17.50), because the tail is longer. The eye keeps today's throat distance (12.0) on a smaller pitch (R4.0, legs 11.314), so it is a new eye. Build each half within ±2 mm, and re-twist the primary before it has crept 4 mm (the band above). The twin's Lp, to the fixed point, is unchanged by the move.

**What CAD-11's groove read constrains** (branch `task/CAD-11`, unaudited):
- **Section**: 3.0 × 1.5 with a Fillet R1.49, so the pitch curve is the outline. Kept for the circle.
- **The primary groove ends at 108.264 mm.** D's string leaves on the R8 hub between 88.0 and 95.4 mm, which is 12.9 mm inside that end. The hub groove is confirmed on the mesh (bottom 6.517, flange 8.000).
- **Cable.** Today's R28 ends at 56.528°, followed by a grooved R5 corner. The dead end runs on the R7.5 axle hub to the open end at 114.85°, with a Fillet4 end round. D and E replace all of it.
- **The other grooves**: Cut-Revolve1 and Cut-Revolve2 (the table above).

**For the CAD attempt:**
1. Re-cut the cable layer to the R11 disc, with the pillar and lug of the primary post (lines and arcs above). Keep the H1 boss as it is.
2. Groove the arc from the fixed point to the groove end.
3. Remove Cut-Revolve1 (boss, groove and Ø6.97 hole) at H2 (16.351, −7.859) with the cable lobe under it. Cut a **new eye post at (12.5805, 8.5594)**: an R4.0 boss with a full-circle groove 3.0 × 1.5 (bottom R2.5) at z_part 0.6–3.6, on a solid R4.0 pillar through the cable layer.
   - **Solid core, no hole** (audit STR-14.4 O2). CAD-02 shows nothing through today's Ø6.97 hole. This replaces rework 3's copy of today's R6.45 boss at (13.4618, 10.5778).
4. Re-draw the primary string's end in the Load sketch: leave R10 at −3.90°, tail 19.82 to the throat; the eye has its throat 12.0 from the post centre, with legs tangent to R4.0.

The primary track and its dead-end groove are not touched.

## 4. Rules used

**Valid** (the solve) means all of these hold:
- brace Tp and Ts ≥ 10 N at E 30 (`assumed`; the twin's own check is > 0);
- rotation ≤ 120° (`assumed`);
- |W − ΔU| ≤ 0.01 J + 0.1 %;
- each string leaves ≥ 3 mm inside each end of its track, over brace, the draw and the over-travel;
- the brace is ≥ 1.0 mm behind the catch seat at x −38.01 (`assumed` margin).

**Anchor on the part** (rework 2; `anchor_ok` in each row of the JSON), all of these hold:
- an air gap ≥ 2.1 mm between the disc and today's H1 boss;
- ≥ 3 mm of cable wrapped on the circle at brace, counted from the fixed point set by the boss;
- a wall ≥ 2.0 mm from the bore to the groove;
- an eye throat position exists that keeps the legs 1.0 mm off the disc;
- the free cable ≥ 1.0 mm from the eye;
- (rework 3) the primary's end-eye post is placed with every clearance in §3 ("The primary's end-eye post") at or above its minimum, and the lug's lower edge starts past the cable groove's end. A and C fail this too: A has 0.34 mm of legs to the primary lobe and C has 0.75 mm of pillar to the free cable, both against 1.0.

**Catch sweep with the frozen stow plate.** The plate (`plate_outer_C`) was swept along the handoff's `stow_path_frozen_design.csv`.

| Row | Plate clearance to the brace string |
|---|---|
| D | 7.78 mm |
| E | 6.61 mm |
| Today's cam at 0.77 % | 7.04 mm |
| B | 0, with 6 hits |

**Strain sizing.** `delta_Lp` is root-found to 0.770 ± 0.0002 % at full draw. `delta_Ls` is 0.

**No threshold, check or test was edited.**
- The rework-1 anchor function (`cable_anchor`, a new R8 hub) and its test are kept unchanged, for the record.
- The new rules only add rejections.

**Convergence** (`cam_proposal_convergence.json`). Every step was halved twice: draw step 0.5 → 0.125, RK4 60 → 240, polyline 0.025 → 0.00625, carriage samples 300 → 1200. For D and E at 30 mm the largest change over the three runs is:
- ΔU 0.34 mJ;
- hand on the hooks 1.5 mN;
- peak 0.13 mN;
- rear-stop force 0.18 mN;
- brace Tp and brace x 2e-5.

|W − ΔU| ≤ 1.8 mJ on every run. Directions are mixed: ΔU falls as the step shrinks, while the peak rises, and E's hand goes down and then up.

## 5. Knock-ons (noticed; not in this task's acceptance)

- **Cable tension rises.** At full draw, E 35, 30 mm: D 502 N and E 484 N, against 356 N for today's build. Widened D reaches 651 N at E 35 and 745 N at E 40. The cable, the H1 boss and the CableKnob post on the Tensioner carry it, and so does the limb tip.
- **The load on the nut falls.** D latches 331 N at 30 mm, against 507 N for today's build.
- **The H2 boss is the primary's eye post** (CAD-02). Any cable law whose free cable sweeps the lower right of the cam has to move it, as D and E do.
- **A new cable is needed** (audit STR-14.3 O1). Today's cable eye has its throat 14.0 mm from H1 (CAD-02). D needs ≤ 12.05 (E ≤ 10.65), so today's cable cannot be reused as made.
- **E at E 40, widened, is 608 N at the rear stop**, over the 600 N overload (audit STR-14.3 O2). D is 576 N. If E is ever chosen, this goes with it.
- **Hand force on today's build**, on the CAD string and the hooks: 131.6 N at E 35 (125.7 N inner face). That is over Gabriel's 120 N, as STR-12 found. STR-03 judges it.

## 6. Not checked

- **Cam stress, beyond the boss-root hand formula above.** Not checked: the primary lobe round H1 under the new cable load, the disc's flange under the groove, and the M3 clamp screws. Cam mass and inertia were not computed.
- **The eye itself.** A served or spliced eye with legs 83° apart at the throat is assumed possible. The bury or serving must fit in the ≥ 7.95 mm of lead (D). Gabriel makes the strings.
- **The Preload strings** were not looked at. H1 and H2 are read from the Load strings only (CAD-02's sketch read, not the live model).
- **The post in FE, and the eye's fit.** The post is an R4.0 solid boss (close-out), and only hand formulas were run on it and its lug. Whether a served Dyneema eye sits well on R4.0 pitch (2.7 cord diameters) is for Gabriel's string test. The lug's thickness takes the cable layer's z band (4.3 mm) from the mesh.
- **The cable from the cam to the post through the draw**: its wrap on the post and its clearance to the Tensioner and riser. Only the cam's own parts are checked against the free span.
- **The return path** for a brace 3.4–4.6 mm behind the seat (STR-03 line (b)). The stow plate was not checked against today's PlateSliderV3 in SolidWorks.
- **String lengths between grid points, and outside the band.** The band is checked on a 7 × 5 grid. Clearances move smoothly, by 0.4–0.9 mm per mm of string, and the R4.0 post's worst points are at the band's corners. Beyond primary +6 mm, D's eye nears the free primary first.
- **Other cases**: the −y side, the two-support limb root (STR-10), the nut kink on CAD-11's hook read, 6 mm limbs, and rising or eccentric cable laws.
