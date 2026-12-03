# TRIG-FIX handoff: trigger redesign after the final checks

**This file replaces `docs/handoffs/TRIG-03.md` as CAD-D's geometry source for the trigger.** Where it is silent, TRIG-03's handoff still holds (nut pocket setups, insert grinding, inspection keys).

Spec of record: `docs/trigger_fix/trigfix_spec.json` (generator `px2_twin.sims.latch_contact.trigger_v3`, TRIG-03 final parameters + the changes in section 2). Scripts: `docs/trigger_fix/trigfix.py` (true runs, rules, tables), `docs/trigger_fix/trigfix_parts.py` (frame-B features, hand calculations). Tables: `docs/trigger_fix/trigfix_tables.json`, `docs/trigger_fix/trigfix_parts.json`. Test: `px2_twin/sims/latch_contact/test_trigfix.py`.

**Provenance.** Loads, angles, distances, pulls: `simulated` (2D latch twin, true runs with 517 N or 600 N handed to `latch_contact`, never scaled; converged preset step). Hertz/tilt model, finger band, roller friction, adhesive and steel properties: `assumed`. Stresses outside the twin: `assumed` (hand calculations, TRIG-03 FE restated on the run-maximum force). Nothing is measured.

**Verdict: every rule that failed in TRIG-CHK1 and TRIG-CHK2 passes on the nominal part, at 517 and 600 N, μ 0.05 / 0.15 / 0.30, with the nut–sear contact dry at 0.30.** No rule, window or threshold was edited. The pivot bore stays at B(−185.9867, 16.0).

---

## 1. What changed and why (one line each)

| Failure (TRIG-CHK1 / CHK2) | Cause | Fix |
|---|---|---|
| R8 pull 20.8–143.9 N | friction at the sliding sear–trigger contact (μ × N_st × 18 mm arm) | **tail = Ø6 roller on needles** (equivalent μ_st 0.001–0.005) + **finger groove** at arm 29.8 ± 4.5 mm |
| R4 / R7 / release at dry μ 0.30 | same friction (R4, R7); string wedged on the horn-tip nib at nut 18–24° (release, R12 interference 0.038) | roller (R4, R7); **convex block face R6** (break on the face); **horn-tip trim** (string push ≥ 25.9° against atan 0.30 = 16.7°) |
| R9a spine 4561–5598 MPa, nose 3205 MPa at 2 mrad | R0.1 stoned release edge; H7/h6 play | **rolled block**: face arc R6 on a Ø6 roller (R_eff 2.0), release arc R1.5 never loaded before the break; **tilt control** ≤ 1.3 mrad worst case |
| Insert tip 773.8 vs 763.5 MPa | width 6.4, tip 0.79 | insert **6.55–6.60 wide**, tip **0.80–0.81** measured on the tip |
| R9b FE 268 MPa | flat 0.21 | shoulder band **b 0.02–0.05** (flat ≥ 0.24) |
| Insert peel 119–213 MPa | bond carries the heel lift | **7075 hook over a ground heel step**, sized for 454 N |
| R12 no capture (+1.34°) | midarm top edge behind the eye | **nut relief (fix b)** at the bottom periphery, against both eye sizes |

## 2. Parameter changes against TRIG-03 final (`trigfix.py: CHANGES`)

`tail_dowel_d_mm` 2.0 → **6.0** (roller tire); `dowel_seat_wall_mm` 1.0 → **−1.0** (sear lug R2.0 about the Ø2 axle); `st_face_r_mm` **6.0**; `st_release_r_mm` **1.5**; `st_blade_t_mm` **2.0**; `st_blade_pocket_depth_mm` **1.85**; `st_roller_clear` **true**; `ns_land_relief_clear_mm` 0.05 → **−1.0** (land relief ends at s 2.90: hook). Nut post-process: horn trim + closing relief (`trigfix.py: nut_post`). Unchanged: st_r_trig 18.0, hold −4.5°, engagement 0.88, nose dowel Ø3, ns geometry, springs (trigger 30, sear 15 N·mm, `assumed`).

Code (no rule touched; every option is `None`/`False` by default, TRIG-03's spec regenerates bit-identical, test `test_new_generator_options_are_a_no_op_when_unset`):
- `trigger_v3.py`: `st_release_r_mm`, `st_blade_t_mm`, `st_blade_pocket_depth_mm`, `st_face_r_mm`, `st_roller_clear` (trigger block outline and its contact chain).
- `sim.py`: the kinematic sear↔trigger push uses atan(μ_st) when `LatchSpec.mu_st` is set (TRIG-CHK1 wired μ_st into the statics only; a rolling contact was judged with the nut–sear friction cone during reset). `mu_st` is written into the latch cfg only when set (test `test_mu_st_stays_out_of_the_cfg_when_unset`).

## 3. Rerun table (true runs, nominal part)

Columns: F (N), μ (nut–sear, string on nut, closer), μ_st (roller equivalent). Capture and release both pass in every row. R8 on the finger groove: upper = twin pull / smallest arm 25.08, lower = smallest statics model / largest arm 34.24 (the `legacy` model, nut–sear friction reversed, in brackets, not judged: Decision 3). R9a: nose on the nut insert (ns) and roller on the block (st), worst over every loaded frame from the latch taking the load to the break.

| F | μ | μ_st | release | R1 ≥1.0 | R3 0.8–1.0 | R4 ≥0.3 | R6 −5…−2 | R7 2–4° | R8 up / low (legacy) 15–30 N | R9a ns / st 0 mrad | ns / st 1.3 mrad | ns / st 2.0 mrad | N_ns / N_st |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 517 | 0.05 | 0.001 | yes | 1.379 | 0.879 | 0.620 | −4.50 | 2.924 | 21.97 / 15.62 (14.77) | 1771 / 1082 | 2698 / 1740 | 3005 / 1938 | 798.6 / 280.5 |
| 517 | 0.15 | 0.001 | yes | 1.379 | 0.879 | 0.612 | −4.50 | 3.011 | 23.09 / 16.41 (13.87) | 1802 / 1119 | 2724 / 1773 | 3034 / 1974 | 826.6 / 300.2 |
| 517 | 0.30 | 0.001 | yes | 1.379 | 0.879 | 0.596 | −4.50 | 3.195 | 24.65 / 17.50 (12.39) | 1851 / 1169 | 2766 / 1816 | 3080 / 2022 | 872.3 / 327.5 |
| 517 | 0.05 | 0.005 | yes | 1.379 | 0.879 | 0.611 | −4.50 | 3.030 | 22.78 / 16.19 (15.30) | 1771 / 1082 | 2698 / 1740 | 3005 / 1938 | 798.6 / 280.5 |
| 517 | 0.15 | 0.005 | yes | 1.379 | 0.879 | 0.603 | −4.50 | 3.117 | 23.96 / 17.02 (14.35) | 1802 / 1120 | 2724 / 1773 | 3034 / 1975 | 826.6 / 300.3 |
| 517 | 0.30 | 0.005 | yes | 1.379 | 0.879 | 0.587 | −4.50 | 3.302 | 25.59 / 18.17 (12.79) | 1851 / 1169 | 2766 / 1816 | 3080 / 2023 | 872.3 / 327.6 |
| 600 | 0.05 | 0.001 | yes | 1.379 | 0.879 | 0.631 | −4.50 | 2.797 | 24.55 / 17.43 (16.45) | 1908 / 1166 | 2813 / 1813 | 3132 / 2020 | 926.8 / 325.7 |
| 600 | 0.15 | 0.001 | yes | 1.379 | 0.879 | 0.625 | −4.50 | 2.871 | 25.85 / 18.35 (15.40) | 1941 / 1206 | 2840 / 1848 | 3163 / 2058 | 959.3 / 348.6 |
| 600 | 0.30 | 0.001 | yes | 1.379 | 0.879 | 0.611 | −4.50 | 3.029 | 27.66 / 19.62 (13.68) | 1994 / 1260 | 2883 / 1893 | 3211 / 2108 | 1012.4 / 380.3 |
| 600 | 0.05 | 0.005 | yes | 1.379 | 0.879 | 0.622 | −4.50 | 2.903 | 25.49 / 18.09 (17.06) | 1908 / 1166 | 2813 / 1813 | 3132 / 2020 | 926.8 / 325.8 |
| 600 | 0.15 | 0.005 | yes | 1.379 | 0.879 | 0.615 | −4.50 | 2.977 | 26.86 / 19.05 (15.96) | 1941 / 1206 | 2840 / 1848 | 3163 / 2058 | 959.3 / 348.7 |
| 600 | 0.30 | 0.005 | yes | 1.379 | 0.879 | 0.601 | −4.50 | 3.135 | 28.76 / 20.39 (14.15) | 1994 / 1260 | 2883 / 1893 | 3211 / 2108 | 1012.4 / 380.4 |

- **R8:** 15.62–28.76 N over every μ and both loads, never above 45 N. Margins: upper 4.1 % (600 N, μ 0.30, μ_st 0.005), lower 4.1 % (517 N, μ 0.05, μ_st 0.001). The finger torque spans 534.8–721.4 N·mm.
- **R9a**: judged at the tilt of section 4 (1.3 mrad worst case): **2883 MPa** max (nose, 600 N, μ 0.30), margin 3.9 %; roller ≤ 1893 MPa. The loaded st path is on the face arc only: at the latest break (517 N, μ 0.30, 3.30°) 0.30 mm of face is still ahead of the roller (`corner_true_st` = face, simulated), so the release arc R1.5 and the spine carry no load before the break. At 2.0 mrad the nose would reach 3005–3211 MPa (fails, reported only: 2.0 mrad is not the tilt these parts have).
- **Release, R4, R7 with nut–sear dry at 0.30:** all pass (R4 ≥ 0.587, R7 ≤ 3.302°, margin 17 %). Oil is used nowhere on the nut–sear contact; the roller's needles are greased (its own bearing).
- **R12 interference:** 0 in every row (was 0.031–0.039 at μ 0.30). R12 push 32.93° (≥ 12° and > atan μ).
- **R12 closing on the real midarm** (TRIG-CHK2 model, `trigchk2_closing.py` wrapped): CAD R4.0 eye (every row above) and TRIG-22's R4.75 eye (`closing` rows in the tables, 517/600 N × 3 μ): captured, released, interference 0, push 32.93°, nut −4.58° at the rear stop.
- **R14 (twin convergence)** flags as in TRIG-CHK1: latching-phase min push 32.93° vs 35.83° at half step (nut_pivot.md §8.1) and a break-interval convention; break, forces, pull, hold, R1/R4 are identical at full and half step. No verdict depends on it.

Insert, bond and nut (hand calculations on the run maxima N_ns 895.8 / 1039.6 N, `trigfix_parts.json`):

| Item | Value | Limit | Verdict |
|---|---|---|---|
| Insert tip FE, 517 N fatigue (W 6.55, tip ≥ 0.80; TRIG-03 FE 831.8 MPa/kN at W 6.6) | **750.8 MPa** (745.2 with the TRIG-03.5 face-mesh factor) | 763.5 | PASS (1.7 %) |
| Insert tip FE, 600 N static | 871.3 | 1000 | PASS |
| Insert root, bond lost, 517 N | 687.4 | 763.5 | PASS |
| R9c bond alone, 600 N μ 0.30, W 6.55: floors 4.8686 (TRIG-03, worst top chamfer) − 0.30 (inboard corner chamfer) = 4.5686, plus hook face 1.00 − 0.30 = 0.70 → **5.2686 mm** (`R9c_bond_len_*`) | **9.04 MPa** (517 N: 7.79) | 10 | PASS (9.6 %). Floors alone 10.42 MPa: **fails**, so the pass rests on the hook-face bond line (Decision 7) |
| R9b shoulder, FE reaction 349.2 N/kN, flat ≥ 0.24 (b 0.02–0.05), 600 N | **236.3 MPa** | 250 | PASS (drag method 203.0) |
| Insert heel lift (TRIG-CHK2's 442 N scaled to the run max) | **454 N** at 600 N, 392 N at 517 N, on the hook | — | hook: bearing 69.4 MPa (R9b 250), root shear 73.0, cantilever bound 230.5 MPa (Sy 503) |
| Bond at the heel | shear (drag) + compression (hook clamp) only | no tension | PASS (by construction) |
| Nut bore wall (Ø3.05 pin) | **1.704 mm** (was 1.127: the hook removes the land-relief shoulder) | R11 1.5 | PASS |
| Closing relief ligaments | ≥ 2.76 mm to the pocket floor, ≥ 3.67 mm to the bore | 2.0 | PASS |

## 4. Tilt control (stated tolerance chain)

Assembly: each pivot pin (Ø3 h5, 2.996–3.000, hardened ground) runs in **H6 bores (3.000–3.006) line-reamed through each assembled plate stack, both sides in one pass** (OutPlateV2 + MidPlate2 + MidPlateV2 and their mirrors). Each pin is **bonded into its moving part** (retaining compound, H7 part bore) **with the latch assembled and latched under a light string load (≥ 50 N, by hand)** while the compound cures, so both contact lines seat on each other first. What remains is each pin's play in its plate bores:

| Source | Value |
|---|---|
| nut pin, 0.010 max clearance over the 16 mm between bearing centres (plates |y| 3.5–12.5) | 0.63 mrad |
| sear pin, 0.010 over 18 mm (plates |y| 5.5–12.5) | 0.56 mrad |
| trigger pin, 0.010 over 18 mm | 0.56 mrad |
| bond-in-place residual (`assumed`) | 0.10 mrad |
| **nut–sear: worst case / RSS** | **1.28 / 0.84 mrad** |
| **sear–trigger: worst case / RSS** | **1.21 / 0.79 mrad** |

R9a is judged at **1.3 mrad** (worst case, rounded up). Without bond-in-place (pins fixed in plates, parts turning on them with H6/h5, 0.005 reaming wander) the chain is 3.06 / 2.46 mrad: the nose would then fail. The bond-in-place step is therefore a required assembly step, not an option.

## 5. Parts in frame B (mm; lines and arcs; materials; tolerances)

Full outlines (vertex lists, rest pose, relative to each pivot): `trigfix_spec.json["profiles_rel_B"]`. The features below are what CAD-D draws; everything else is TRIG-03's (its handoff §4) or the CAD outline.

### 5.1 Nut — 7075-T6, plate 6.60 ± 0.05, pivot bore Ø3.000 H7 at (−185.9867, 16.0000), pin bonded (section 4)
Base: TRIG-03 final outline (CAD NutV2-1 + catch geometry), with:
- **Horn-tip trim** (dry release): line (−182.1857, 27.0508) → (−180.9513, 28.0383) (direction (0.7809, 0.6247)); both new corners R0.5. Removes the inward nib at the horn tip (2.48 mm²). String push along the opening ≥ 25.9° (was 11.1°).
- **Closing relief (TRIG-CHK2 fix b), zone A** (bottom periphery cusp): chord line (−187.9969, 9.5138) → (−189.9322, 9.0415), blended into the R8 periphery at (−190.1401, 9.1628) and into the flank at (−187.8904, 9.8573), corners R0.3. Max depth 0.96 mm, 1.03 mm².
- **Closing relief, zone B** (TRIG-22 R4.75 eye): arc centre (−186.8229, 18.3242), R 7.712, from (−186.1706, 10.5894) to (−183.7534, 11.2454), max depth 0.21 mm, 0.49 mm².
- **Heel hook**: the land relief (0.15 below the catch face) now ends at s 2.90, line (−189.1710, 13.8187) riser; the 7075 stands over the insert heel from s 2.90 to the inboard wall. Hook face (bears on the insert step): line (−189.1535, 13.4190) → (−188.1545, 13.4627), set at insert step + 0.00…+0.02 (slide fit, epoxy-filled). Pocket corners hook/inboard wall and deep floor/inboard wall R0.5 (Ø1 side mill, Setup 1, tool axis along y); the deep floor outboard of s 2.9 is finished in TRIG-03's Setup 2 with the DTI.
- Catch pocket, step, notch: TRIG-03 §4.2 unchanged.

### 5.2 Nut catch insert — pre-hardened ground tool steel (Sut ≥ 2000, HRC 56–58, `assumed`), no heat treatment, no milling
TRIG-03 §4.3 geometry with: **width 6.55–6.60**; **tip 0.80–0.81 measured on the tip**; shoulder bearing band **b 0.02–0.05** (flat ≥ 0.24); **heel step** on the catch-face side: 0.40 deep × 1.00 long at the inboard end — riser (−189.1710, 13.8187) → (−189.1535, 13.4190), step face (−189.1535, 13.4190) → (−188.1545, 13.4627), root R0.12 (same F2 key method as the tip rebate); inboard end now (−188.1174, 12.6135) → (−188.1545, 13.4627), both inboard corners chamfered 0.3 × 45° (clear the R0.5 pocket corners). Inserted sideways (along y) under the hook, bonded on all floors and the hook face **The hook face is cleaned and wetted like the floors: the R9c pass depends on its 0.70 mm bond line** (Decision 7).

Catch chain (frame B): catch face (−188.2718, 13.8579) → (−193.4123, 13.6335); catch edge break R0.1 centre (−193.4079, 13.5336); outer end (−193.5078, 13.5292) → (−193.4882, 13.0796). Contact at latch (−192.0682, 13.6922).

### 5.3 Sear — 4140 quenched and tempered (Sy ≥ 655, `assumed`)
- Pivot (−195.4327, 9.5901), Ø3.000 H7 through all three plates, boss R3.05; pin bonded (section 4).
- Nose cross dowel Ø3 × 10 (ISO 8734) at (−192.1337, 15.1907), pressed in the cheeks (unchanged).
- Lock pin Ø1.5 at (−199.4733, 11.0608) (unchanged). Front keep-out arc centre (−189.02, −1.10) R9.4 (unchanged).
- **Tail roller axle** Ø2 at **(−201.8642, 0.6512)**; centre-plate lug R2.0 about it, hulled to the boss; **fork slot 5.2 wide (y ±2.6)** through the lug for the roller, walls 0.9; axle hole Ø2 H7 in both walls (axle m6, pressed).
- **Roller** (tire OD **Ø6.000 −0.005**, bore Ø4.000 +0.005, width 5.00 −0.05, 58–62 HRC bearing steel, ground; e.g. a DIN 179 4 × 7 drill bush ground to Ø6): 9 loose needle rollers Ø1 × 4.8 (ISO 3096 G2), axle Ø2 × 7 ISO 8734 hardened ground, grease. Axial clearance 0.1 per side.
- Hand calcs (600 / 517 N): axle bending 435.9 / 375.4 MPa (static 1000 / fatigue 763.5), shear 80.7; heaviest needle 194 N, 2113 MPa on the axle (ISO 76 static 4000); fork wall bearing 105.7 MPa (250). Equivalent friction at the tire: needle μ 0.0025–0.015 at the bore (`assumed`) × 2/6 → **0.0008–0.005**; runs at 0.001 and 0.005.

### 5.4 Trigger halves — 7075-T6 (TriggerLeft-1 / TriggerRight-1), pivot (−215.8900, 6.0000), pin bonded (section 4)
- Base: CAD outline + TRIG-03's pad, web, keep-out cuts, **plus the roller clearance** (every roller pose over sear −42…2° × trigger 0…16° that does not touch the steel block, + 0.3) — outline in the spec.
- **Block pocket**: 7075 face plane 0.15 behind the block face (pocket depth 1.85); the block sits across both halves.
- **Block capture**: block 7.0 wide (y ±3.5); at |y| 2.75–3.5 its face side has ground steps 0.95 deep; the halves carry 0.8 mm 7075 lips over them (flush with the 7075 face plane). The halves trap the block when screwed together; the roller never touches the lips (tire |y| ≤ 2.5). Lips sized for the full N_st 380 N as a bound: 180 MPa (Sy 503); the bond carries shear and compression only.
- **Finger groove**: centre on the CAD R26 front edge at s −0.35 mm from its rearmost point, **(−216.9843, −23.7656)**, arm 29.77 mm; concave scallop R5 along y, 0.8 deep, spanning ±4.5 mm of edge (arms 25.08–34.24 mm, `assumed` finger band).
- **Trigger travel**: on re-cocking the roller pushes the trigger to ≈ 17.5° (simulated, TRIG-03 needed 19.3°): any overtravel stop must allow ≥ 18°.

### 5.5 Trigger release block — O1 tool steel milled annealed, hardened 58–62 HRC, face and arcs ground/stoned to ±0.01 (or wire-EDM from pre-hardened stock)
Chain (frame B, trigger at rest):
- **Face arc** R **6.0**, centre (−193.1905, −1.7504), from (−199.1905, −1.7297) (block lower end; the modelled chain starts 0.6 above it) to the **release tangent (−198.6769, 0.6785)**. Contact at latch (−198.9730, −0.1494), normal into the block (0.9637, −0.2668), hold −4.5°; land contact → tangent 0.88 (R3).
- **Release arc** R **1.5**, centre (−197.3053, 0.0713), (−198.6769, 0.6785) → (−196.9051, 1.5169).
- **Spine** line (−196.9051, 1.5169) → back corner (−196.4698, 1.3964).
- **Back** line (−196.4698, 1.3964) → (−197.4674, −2.2067) (2.0 from the face plane); lower end line back to the face start. Other corners 0.1 break.
- Width 7.0 with the capture steps of §5.4.

## 6. Sensitivity (one at a time, D12 band ends, 30 deviations × (μ 0.05 / μ_st 0.001 and μ 0.30 / μ_st 0.005))

120 true runs (`corners_517`, `corners_600` in the tables), 0 errors, all on the exact contacts. Pass / runs, range over the band ends:

| Rule | 517 N, μ 0.05 / μ_st 0.001 | 517 N, μ 0.30 / μ_st 0.005 | 600 N, μ 0.05 / 0.001 | 600 N, μ 0.30 / 0.005 |
|---|---|---|---|---|
| capture, release, R1, R12 push / interference, self-hold | 30/30 | 30/30 | 30/30 | 30/30 |
| R3 (0.8–1.0) | 30/30 (0.852–0.907) | 30/30 | 30/30 (0.852–0.907) | 30/30 |
| R4 (≥ 0.3) | 30/30 (0.605–0.634) | 30/30 (0.571–0.603) | 30/30 (0.617–0.645) | 30/30 (0.586–0.617) |
| R6 (−5…−2) | 30/30 (−4.85…−4.15) | 30/30 | 30/30 | 30/30 |
| R7 (2–4°) | 30/30 (2.77–3.07) | 30/30 (3.16–3.45) | 30/30 (2.65–2.95) | 30/30 (2.99–3.28) |
| R8 (15–30 N) | **27/30** (low 14.62 – up 23.35) | 30/30 (17.04 – 27.14) | 30/30 (16.27 – 26.15) | **28/30** (19.08 – up 30.55) |
| R9a at 1.3 mrad | 30/30 (≤ 2704) | 30/30 (≤ 2772) | 30/30 (≤ 2819) | 30/30 (≤ 2890) |

- **R8 is the only rule a single band end moves out of its window**: the sear or trigger pivot z at ±0.048 (part + plate + clearance, D12) or the nut face at −0.08 puts 3 of 120 runs at 14.62 N (−2.5 %) or 30.55 N (+1.8 %). The pivot z term dominates, as in TRIG-CHK1. Recommended for CAD-D: sear and trigger plate holes jig-bored to ±0.01 (with the line-reaming of section 4 this halves the pivot term), insert faces ±0.04. If a built trigger still reads outside 15–30 N on the bench, the trigger return spring preload (30 N·mm, `assumed`) shifts the whole band by the same torque; the within-unit spread (186.6 N·mm) fits the 247.5 N·mm window.
- Negligible, checked: outline offsets ±0.02 (R7 ≤ 0.05°, pull ≤ 2 %), dowel seats ±0.02 (R7 ≤ 0.06°).
- R9a at 2.0 mrad fails at most band ends (3107–3219 MPa at 600 N): 2.0 mrad is outside the section-4 chain and is shown only as sensitivity.

## Decisions

1. **Rolling tail = Ø6 roller on loose needles**, not a plain roller. Alternatives: plain roller on an oiled pin (μ_eff = μ × d/D ≈ 0.02–0.05: the R8 spread budget at arm 30 ± 4.5 is 247.5 N·mm, i.e. a μ_st spread of about 0.02 — fails); miniature ball bearings (static capacity < 200 N — fail). Needles are the only rolling element that fits the 7 mm centre plate.
2. **Convex block face R6 with an R1.5 rolled release arc**, instead of a flat face ending in a large rolled edge. A flat face with an R ≥ 1 release edge delays the break by (R_edge + R_roller) × (normal rotation ≈ 0.1 rad): R7 4.3–4.7° and R4 0.26–0.30 (simulated sweep), so R7/R4 and the spine Hertz could not both pass. With the face arc the hold unwinds along the 0.88 land and the sear breaks on the face (R_eff 2.0): R7 2.80–3.30°, R4 ≥ 0.59, and the release arc is unloaded. Hold, engagement, r_trig and springs unchanged (a smaller hold lowers the pull below R8's floor at this finger arm).
3. **R8 read on the finger groove**, upper bound from the twin's pull, lower bound from the smallest *physical* statics model; `legacy` is printed in brackets, not judged. This changes the established reading: pull_model.md §6 (line 441) and TRIG-CHK1's `_governing_keys` take the lower bound as the smallest of all four models, legacy included. With legacy judged, **7 of the 12 nominal rows** (and of the 12 `closing` rows) fall under 15 N, at **12.39–14.77 N** (`trigfix_tables.json`, `nominal[*].rules.R8[0]`), and the tolerance corners go down to 11.99 N (517 N) / 13.22 N (600 N). Evidence that legacy is not a valid lower bound: pull_model.md §2 (lines 101–110) shows legacy is the statics with the nut–sear friction reversed against the solved slip, and that its pull implies −42.7 N·mm/rad of friction work at the nut–sear contact at μ 0.15, i.e. friction feeding energy in; pull_model.md §1 (line 65) already keeps it only as a labelled comparison, and the retained statics is the only model whose finger work balances string, spring and friction work (0.002 %). A lower bound from a model that violates energy balance does not bound anything physical, so it is reported, not judged. Alternative: keep judging legacy and move the groove arm; not possible, because the spread it would have to fit, 28.76 (upper, 600 N μ 0.30) / 12.39 (legacy lower) = 2.32, is wider than the window's 30 / 15 = 2.0 (an arm change scales both ends alike). The limit (15–30 N) and its window are unchanged; only the model set that feeds the lower bound is.
4. **Groove at s −0.35** (arm 29.77): balances the two R8 margins (4.1 % each). Alternatives s −0.5 (4.8 / 3.7 %), s 0 (2.6 / 5.2 %).
5. **Tilt by line-reaming + bond-in-place pins** (1.28 / 1.21 mrad worst case). Alternatives: H6/h5 pins fixed in plates (3.1 mrad: nose fails); selective 0.006 fits (1.3 mrad but needs µm gauging); a bigger nose dowel (changes the validated nut–sear geometry). R9a judged at the worst case, not the RSS.
6. **Insert: both fixes**, width 6.55–6.60 and tip measured ≥ 0.80, plus b 0.02–0.05. Width alone gave 0.2 % margin on the tip (761.9) and R9c fails at W 6.4 with this run's N_ns (10.01).
7. **Heel capture = 7075 hook over a ground step on the heel top** (insert slides in along y). Alternatives: single-sided dovetail end (its outward component, 255 N at 60°, would overload the R9b shoulder); dovetail tongue on the back (not grindable on hardened stock); cross pin over the heel (leaves 1.0 mm to the bore). The hook needs Ø1 side-milled pocket corners, so the inboard corners lose 0.3 of bond; **R9c counts the hook-face bond line**: the step face (1.00 − 0.30 chamfer = 0.70 mm) is parallel to the catch face, bonded, and clamped by the hook, so it carries the drag in shear plus compression like the floors. Total 4.5686 + 0.70 = 5.2686 mm → **9.04 MPa**; floors alone 4.5686 mm → **10.42 MPa, which fails R9c (10)**. The R9c pass therefore rests on that bond line: the hook face must be cleaned and wetted like the floors (assembly note, section 5.2). All three figures are computed in `trigfix_parts.py` (`R9c_*` in `trigfix_parts.json`). Same choice for the trigger block (7075 lips over ground steps); the tail roller is captive on its axle (no bond).
8. **Nut closing: relieve the nut (fix b)**, not the midarm. The midarm relief on TRIG-22's Ø5 eye leaves 1.74 mm (< 2.0) and touches CAD already made (PlateMidarmV2 / _M, on Gabriel's own edit list); the nut has no v3 CAD yet and nothing validated depends on its bottom periphery. Relief cut against both eye sizes (1.52 mm², ligaments ≥ 2.76 mm).
9. **Horn-tip trim** for dry release (not a separate string friction): the stall is geometric (push 11.1° at nut 19.5°); the trim raises it to ≥ 25.9° at μ 0.30. The CAD groove (lock §2: 3 mm string groove) is untouched.
10. **Twin consistency change**: the kinematic sear↔trigger push uses atan(μ_st) when μ_st is set. A rolling contact judged with the nut–sear friction cone would wedge the reset artificially. No effect when μ_st is unset.

## 7. Recommended bench tests (Gabriel; not blocking)
1. **Dry release** on a physical nut + string at full draw, nut–sear dry (TRIG-CHK1's recommendation): checks the horn trim and the twin's string friction cone.
2. **Roller friction**: pull force on the finger groove, at 517 N equivalent, roller greased vs dry needles (judged band μ_st ≤ 0.005).
3. **Pull** with a spring scale at the groove: 15–30 N expected.

## 8. Reproduce
```
python docs/trigger_fix/trigfix.py spec
python docs/trigger_fix/trigfix.py nominal        # 12 runs, ~2 min with 4 workers
python docs/trigger_fix/trigfix.py closing        # 12 runs
python docs/trigger_fix/trigfix.py corners 517    # 60 runs, ~17 min
python docs/trigger_fix/trigfix.py corners 600
python docs/trigger_fix/trigfix.py tables
python docs/trigger_fix/trigfix_parts.py
```
