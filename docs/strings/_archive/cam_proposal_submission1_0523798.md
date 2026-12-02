# Cam redesign proposal: geometry in the twin (STR-14)

2026-12-01, WINDER. **This is a proposal.** The frozen cam stays the baseline until Gabriel accepts it (North Star §3). No preset, snapshot or baseline is edited. Step 2, the CAD attempt, belongs to a later CAD task.

Provenance:
- Every force, energy, strain and hand force below is `simulated`. The solver is `draw_force` 1.3.0, which solves the whole limb, cam and string system at every hook position, with the cam tracks swapped through `cam_polylines`.
- E is `assumed`: 35 GPa, range 30–40. Forces, energies and hand force scale exactly with E.
- Also `assumed`: the grip at R 216.77 on the ArmSpacer, the 120° rotation limit, the 65 % bolt efficiency, and the 10 N brace-tension margin chosen here (§4).
- The primary track is CAD-11's read of LeftCam. CAD-11 is unaudited, on branch `task/CAD-11`.
- Nothing is measured.

Data: `docs/strings/cam_proposal_metrics.json` (variants), `cam_proposal_search{,2,3}.json` (the 210 searched cams).

Generator:
```
python -m px2_twin.sims.string_opt.cam_variants search | search2 | search3 | report
```

## 1. Answer

**At 0.77 % strain the limbs set the stored energy, not the cam.**
- Four 30 × 5 limbs at 0.77 % store **15.3–16.0 J** at E 35 with every cam searched, today's included.
- With 25 mm limbs they store **12.7–13.1 J**.

**What a cam change does buy:**
1. **A build that exists at all.** With today's cam, 0.77 % at full draw leaves both strings slack at brace for every string split searched (Tp −8 to −35 N). The 0.77 % rows for today's cam in the table are therefore not buildable.
2. **A fatter curve.** Fill goes from 0.222 (today's cam at 0.77 %) to 0.265 (A) and 0.311 (B). At the same stored energy that means a lower peak: 428 and 325 N against 507 N with 30 mm limbs.
3. **Room under 517 N to turn into energy, but only with more limb:**
   - A needs **35.8 mm** limbs to reach 517 N, and then stores **19.3 J**.
   - B needs **46.5 mm** limbs, and then stores **24.5 J**.
   - Neither width is stock (25 and 30 mm), so either one means a wider stack or a third limb per cam.

**The 41 J aim is out of reach at 0.77 % with any cam of this family.** It needs a fill of 0.545 at 517 N over this stroke, and limbs holding 41 J at 0.77 %, about 2.6 times the capacity of four 30 × 5 limbs.

**The 11 J-at-the-bolt floor** needs 16.9 J stored at the assumed 65 % efficiency. Of the four valid rows with stock limbs, the best is A with 30 mm limbs at 15.97 J (10.4 J at the bolt). It reaches the floor only with wider limbs: A at 35.8 mm (12.5 J at the bolt) or B at 46.5 mm (16.0 J).

### Results

Strings sized so that the full-draw strain, bending plus membrane, is 0.77 %. Figures are given as E 30 / **35** / 40.

| Cam | Limbs | Peak at full draw N | Stored ΔU J | Fill (mean/peak) | Strain full draw % (bend / +membrane) | Hand force at ArmSpacer N (target 120) | Brace Tp / Ts at E 35 N | Cam rotation | Valid |
|---|---|---|---|---|---|---|---|---|---|
| Today's build (reference, 1.0 %) | 20 ripped | 439 / **512** / 585 | 16.99 / **19.83** / 22.66 | 0.266 | 1.005 / 1.014 | 97.2 / **113.4** / 129.6 | 20.7 / 27.7 | 84.5° | yes, but at 1.0 %, not 0.77 % |
| Today's cam, 0.77 % | 25 | 357 / **417** / 476 | 11.22 / **13.09** / 14.96 | 0.222 | 0.764 / 0.770 | 74.6 / **87.1** / 99.5 | **−8.1 / −11.1** | 74.7° | **no: slack at brace** |
| Today's cam, 0.77 % | 30 | 435 / **507** / 580 | 13.66 / **15.94** / 18.22 | 0.222 | 0.764 / 0.770 | 90.9 / **106.0** / 121.2 | **−9.8 / −13.5** | 74.7° | **no: slack at brace** |
| **A** | 25 | 301 / **352** / 402 | 11.24 / **13.11** / 14.99 | **0.265** | 0.764 / 0.770 | 68.3 / **79.7** / 91.1 | 9.6 / 17.1 | 87.8° | strings taut, but Tp 8.3 N at E 30 < 10 N margin |
| **A** | 30 | 367 / **428** / 489 | 13.69 / **15.97** / 18.25 | **0.265** | 0.764 / 0.770 | 83.2 / **97.1** / 110.9 | 11.7 / 20.8 | 87.8° | yes |
| **B** | 25 | 229 / **267** / 305 | 10.87 / **12.68** / 14.50 | **0.311** | 0.763 / 0.770 | 57.7 / **67.3** / 77.0 | 20.5 / 62.9 | 93.6° | yes |
| **B** | 30 | 279 / **325** / 372 | 13.24 / **15.45** / 17.65 | **0.311** | 0.763 / 0.770 | 70.3 / **82.0** / 93.7 | 25.0 / 76.6 | 93.6° | yes |

**Same cams with the limb widened until 517 N at E 35** (stadium section, exact EI scaling; positions and strain unchanged):

| Cam | Width for 517 N | ΔU at 517 N (E 35) | At the bolt, 65 % (`assumed`) | Peak at E 40 |
|---|---|---|---|---|
| Today's cam, 0.77 % | 30.5 mm | 16.2 J | 10.6 J | 591 N; slack at brace, **not buildable** |
| A | 35.8 mm | 19.3 J | 12.5 J | 591 N |
| B | 46.5 mm | 24.5 J | 15.9 J | 591 N |

### Other positions at E 35, 30 mm limbs

| Row | Latched on the nut (x −183.135) | Rear stop on the hooks (outer face, y 10) |
|---|---|---|
| Today's cam | 501.6 N / 15.69 J | 622.6 N, 0.848 % |
| A | 424.3 N / 15.75 J | 506.4 N, 0.834 % |
| B | 322.7 N / 15.28 J | 378.3 N, 0.820 % |
| Today's build | 506.6 N / 19.57 J | 630.3 N, 1.087 % |

**The strain is 0.77 % at full draw only.** The over-travel to the rear stop raises it to 0.82–0.85 %. Gabriel's 0.77 % is stated at full draw. Whether it must also hold at the rear stop is STR-03's to judge.

## 2. Why today's curve stacks, and which track can change it

The solve records where each string leaves its track over the whole draw.

| | Today's build, brace → full draw | What a profile can do |
|---|---|---|
| Primary | Leaves the R6 corner between 152.8° and 178.4° (about the R6 centre). The relative direction is **non-monotonic**: 171° → 153° (mid-draw) → 178°. dp stays 32.8–33.6 mm. | Early and late draw use the same part of the corner. A primary profile cannot give a different lever early and late. It can only change the mean lever. |
| Cable | The outward normal at the leaving point sweeps **monotonically**, −48.8° → +20.6° (including over-travel). ds runs 25.2 → 24.1. | This is the only track whose lever can be shaped along the draw. |

The hook force is 2·Tp·sin θ, and θ, the string angle, is 0 at brace. Tp rises 20.8 → 235 N (×11) because the limb force rises. A flat curve would need Tp to fall about 3.5× from 30 mm of draw to full draw. With a 33 mm primary lever, that means a cable lever falling by a factor of more than 10. That is not available in under 120° of rotation, so the fill is mainly set by the string geometry.

**The search confirms this:**

| Pass | Cams searched | Cable lever law | Primary scale s_p | Result at 0.77 % |
|---|---|---|---|---|
| 1 | 144 + today | falling, h 25–37 → 9–21 | 0.85 / 1.0 / 1.15 | **every row slack at brace.** The fattest (fill 0.288, h 25 → 9, s_p 1.15) has Tp −6 N |
| 2 | 54 | h 17–25 → 9–17 | 1.0 / 1.15 / 1.3 | **only the constant h 17 cams are taut** (Tp ≥ 11.7 N) |
| 3 | 9 | constant h 13 / 15 / 17 | 1.3 / 1.45 / 1.6 | all taut. Fill rises steadily as h / dp falls: 0.280 (17, 1.3) → 0.311 (13, 1.3) → 0.331 (13, 1.6). ΔU falls slightly: 15.96 → 15.45 → 15.33 J |

**Why a falling cable lever goes slack.**
1. The full-draw strain fixes the limb deflection at full draw.
2. The cable taken up over the draw, ∫ds dφ, fixes how far the limbs travel from brace.
3. If the take-up exceeds what 0.77 % allows, the brace state has negative deflection, which means a slack string.

A falling lever that starts high takes up more cable early, so it fails first. A low constant cable lever (h 13–17 against 25) with an equal or larger primary lever takes up less cable. It brings the brace state back into tension, and the lower ratio h / dp also gives the fatter curve.

**What limits it, hardest first:**
1. **Limb capacity at 0.77 %.** ΔU = η·(uniform-bending capacity). η stays 0.45–0.46 for every taut cam: the cam barely changes how evenly the limbs bend (STR-02 found the same for the cable anchor).
2. **Brace tension.** It rules out the falling-lever, let-off-type laws at 0.77 %.
3. **Cam size.** Fill keeps rising with a lower h / dp: at the edge of pass 3, s_p 1.6 and h 13 give fill 0.331. A larger primary (R43 for B, R53 at s_p 1.6) and a smaller cable circle (R13) are limited by:
   - the cam envelope against the limbs and limb clamps;
   - the axle hub (R7.5 on the primary layer, the R8 hub groove on the cable layer, CAD-11).

   Neither is checked here. B was chosen at s_p 1.3 so that it is not on the edge of the searched range.
4. **Peak force.** It only binds if the limbs are made wider than 30 mm (table above).

## 3. Machinable geometry

All dimensions are in the cam frame: the LeftCam part x-y of the snapshot, with its origin on the axle, as the twin uses it.
- Every track is a **pitch curve**. CAD-11 reads the groove as 3.0 wide and 1.5 deep with Fillet4 R1.49 at the bottom, so a Ø3 cord sits with its centre on the outline.
- The **axle bore is unchanged** at the cam-frame origin.
- **Layers are unchanged:** primary z_B 25.51, cable z_B 21.29.
- **To frame B:** B = axle_B + Rot(φ)·p_cam. The solved axle_B and φ are listed per variant.
- Angles are degrees about the arc's centre. CW and CCW give the direction from the fixed point.
- The JSON `geometry` block has the same values to 4 decimals, with start and end points.

### Variant A: cable track only

**Primary: today's track, unchanged** (CAD-11), from the fixed point (0.439, −32.507):

| # | Entity | Geometry |
|---|---|---|
| 1 | arc | R33, centre (0.4394, 0.4932), 270° → 180°, CW |
| 2 | line | (−32.5606, 0.4932) → (−32.5606, 7.3720) |
| 3 | arc | R6, centre (−26.5606, 7.3720), 180° → 132.079°, CW |
| 4 | line, tangent | (−30.5815, 11.8253) → (−13.4763, 27.2697) |
| 5 | arc | R8 hub, centre (−8.1149, 21.3320), 132.079° → −21.794°, CW |

In A the string leaves the primary between 62.0 and 89.7 mm from the fixed point. That covers the end of the R6, the 23.046 tangent straight and the first 2.9 mm of the R8 hub. **This uses CAD-11's track past 132.079°, which the twin did not have before.** CAD-11 reads it as grooved to 108.264 mm, so there is 18.6 mm of margin to the groove end.

**Cable: one arc.**
- R17, centred on the axle (0, 0), from −136.119° to 3.019°, CCW.
- Fixed point (−12.2533, −11.7838).
- Groove end (16.9764, 0.8952).
- Guided length 41.283 mm. The cable leaves it between 12.0 and 35.3 mm from the fixed point: 12 mm of wrap at brace, 6 mm of groove past the rear-stop leaving point.

**Strings (pitch lengths per half):**
- Primary 215.81 = today's CAD string 164.81 + 51.0.
- Cable 167.90 from the cam's fixed point, measured the twin's way, to the CAD knob B(−188.187, 27.677), which is unchanged.

**Poses:**
- Full draw: axle B(−65.083, 85.111), φ 146.678°.
- Brace: axle B(−72.819, 133.891), φ 234.504°.

### Variant B: larger primary and R13 cable circle

**Primary: CAD-11's track scaled ×1.3 about the axle.** All entities keep their angles:

| # | Entity | Geometry |
|---|---|---|
| 1 | arc | R42.9, centre (0.5712, 0.6412), 270° → 180° |
| 2 | line | (−42.3288, 0.6412) → (−42.3288, 9.5836) |
| 3 | arc | R7.8, centre (−34.5288, 9.5836), 180° → 132.079° |
| 4 | line | (−39.7560, 15.3729) → (−17.5192, 35.4506) |
| 5 | arc | R10.4 hub, centre (−10.5494, 27.7316), 132.079° → −21.794° |

- Fixed point (0.5707, −42.2591).
- The string leaves between 113.1 and 120.7 mm from the fixed point, on the R10.4 hub arc. The groove (×1.3) ends at 140.7 mm.

**Cable: one arc.**
- R13 about the axle, from −150° to −8°, CCW.
- Fixed point (−11.2583, −6.5000). Groove end (12.8735, −1.8093). Guided length 32.219 mm.
- The cable leaves between 6.6 and 26.2 mm from the fixed point. **Only 6.6 mm of wrap at brace.** The arc can be continued backwards on the same circle to give a termination more wrap; the solved forces do not change.

**Strings:**
- Primary 248.25 = 164.81 + 83.44 per half.
- Cable 159.69 to the CAD knob.

**Poses:**
- Full draw: axle B(−65.081, 84.946), φ 162.296°.
- Brace: axle B(−70.863, 126.862), φ 255.939°.

### What CAD-11's groove read constrains (branch `task/CAD-11`, `docs/cad/cam_grooves_hooks.md`, unaudited)

- **Section:** a 3.0 × 1.5 groove with a near-semicircular bottom, so the pitch curve is the outline. Both variants keep this section.
- **Primary groove ends:**
  - The R6 groove ends at 132.079°, then a 23.046 straight and the R8 hub. Guided length 108.264 mm.
  - Variant A depends on this read: its string runs on the straight and the hub.
  - The twin's former R6 continuation to 61.9° does not exist in the part. It is not used here.
- **Cable groove:** today's R28 ends at 56.528°, then an R5 corner, grooved, to (3.9540, 19.9565). Both variants replace this track entirely, so the R5 does not constrain them.
- **On the cable layer there is a full-circle groove round the R8 hub (Cut-Revolve2).** The R13 and R17 cable circles of B and A must clear it, or replace it. To be checked in CAD.

## 4. Rules used

- **Valid** means all of these hold:
  - brace Tp and Ts ≥ 10 N at E 30;
  - cam rotation ≤ 120°;
  - work on the hook = ΔU (|W − ΔU| ≤ 0.01 J + 0.1 %);
  - each string leaves ≥ 3 mm inside each end of its track, over brace, the draw and the over-travel to the rear stop.
- **The 10 N brace margin is this task's choice (`assumed`).** It is about half of today's build at E 30 (17.8 N). The twin's own check is Tp > 0. A at 25 mm passes Tp > 0 and fails the margin.
- **Strain sizing.** `delta_Lp` is root-found so that the full-draw strain, bending plus membrane (the larger), is 0.770 ± 0.0002 %. The cable change `delta_Ls` is a search axis (−8 / 0 / +8). The variants use 0.
- The section is stadium 25 × 5 / 30 × 5 (unripped stock). Thickness is 5 mm. 6 mm limbs were not solved: at a fixed strain they hold about t-proportionally more energy, but they need their own strings.
- **No threshold, check or test was edited.**

## 5. Not checked

**Cam envelope and other parts.** Not checked against the limbs, limb clamps, the other cam, the Tensioner or the bearings. B's primary (R42.9) is 30 % larger than today's.

**The catch test.**
- The brace string x moves: the stroke is 140.9 (A) and 152.6 (B) against 145.8 today.
- A braces 4.9 mm further rearward. Whether the carriage still picks the string up at the catch was not run.

**Cable on the post.** The cable exits at a different angle (normal −96° to −17° for A, −121° to −34° for B, against −49° to +21° today). The wrap round the post and clearance to the Tensioner were not checked.

**Hooks and the inner face.** The rear stop was solved with the string on the hook outer face (y 10) only, not the inner face (8.1).

**Not run:**
- the two-support limb root (STR-10);
- the −y side;
- the nut kink on CAD-11's read;
- convergence by step halving on the variants. The solver's own conservation, |W − ΔU| ≤ 1 mJ, holds on every row.

**Cam rotation.** A turns 87.8° and B 93.6°, under the assumed 120°. Where each track actually meets the bearing on the new geometry is not known.

**Search coverage.** The cable lever law was searched as linear in the normal angle, falling or constant; rising laws were not searched. A finer optimum may exist between the searched points.
