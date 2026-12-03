# TRIG-CHK1 handoff: final latch check on TRIG-FIX's layout

**This file replaces the TRIG-CHK1 check of TRIG-03's layout** (kept at `docs/handoffs/_archive/TRIG-CHK1_on_TRIG-03.md`). It verifies `docs/handoffs/TRIG-FIX.md`. It is a verification only: no rule, window, threshold, preset or test was edited, and no geometry was changed.

**Verdict.**
- **Nominal part: every latch rule passes** at 517 and 600 N, μ 0.05 / 0.15 / 0.30, with the nut–sear contact dry.
- **R9a as written** (2.0 to 5.6 mrad tilt) **fails**: 3005–3211 MPa at 2.0 mrad and 3887–4154 MPa at 5.6 mrad.
- **R9a at the tilt the parts actually have** (TRIG-FIX §4 chain, 1.3 mrad worst case) passes: ≤ 2901 MPa over all 436 runs.
- **D12 bands as written:** R6 (hold angle) and R8 (pull) miss on 1–5 of 20 parts.
- **TRIG-FIX's drawn tolerances** (insert catch face ±0.04, block face ±0.01, plate holes ±0.01): R6 and R3 pass, but **R8 still fails**. The upper pull exceeds 30 N on 2 of 20 parts at 600 N, nut–sear μ 0.30 (up to 30.64 N, +2.1 %).
- **R8 cannot be closed by tolerances or a spring change alone** (section 4a). Gabriel decided option (a) on 12-03 (lock §3): **the finger groove is narrowed to ±3.0 mm, centred at s +0.25 on the R26 edge** (arms 26.08–32.16 mm).
- **With that groove R8 passes on all 436 true runs** (section 6): 15.04–29.93 N at D12, 15.20–29.86 N at the wide bands, 16.02–29.47 N at the drawn tolerances, never above 45 N. **The margins at D12 are only 0.2 % (upper, 0.07 N) and 0.3 % (lower, 0.04 N).** That is a pass on the model, not a comfortable one: the finger band is `assumed`, and the bench pull check in section 6.4 decides it.
- Section 6 gives the groove profile CAD-D must draw.
- R9a's tilt and the R6/R3 tolerance misses are decided below under DESIGN_LOCK §0 (Decisions 1 and 2). Gabriel can reverse either.

**Scope.**
- Design: `docs/trigger_fix/trigfix_spec.json`, the generator `trigger_v3` with TRIG-FIX's `CHANGES` and nut post-process.
- Model: the same 2D latch twin, true runs with 517 N or 600 N handed to `latch_contact`, never scaled.
- Wiring: TRIG-FIX's own wiring (`trigfix.py`: contact lengths 6.4 / 4.4 mm, finger groove arm 25.08–34.24 mm, roller μ_st).
- Eye: the CAD R4.0 eye.

**Script:** `docs/trigger_chk1/chk1_fix.py`, with modes `nominal`, `mc <band>`, `mc_fix`, `corners_tight` and `tables`.
**Tables:** `docs/trigger_chk1/chk1_fix_tables.json`. Raw rows are in `audit_out/chk1_fix/` (ignored by git).
**Run count:** 436 true runs, 0 errors. 10 Monte Carlo rows first hit a `MemoryError` (other sessions were using the RAM); they were rerun, not dropped.

**Provenance.**
- Loads, angles, distances and pulls are `simulated`.
- The Hertz and tilt model, the tilt chain, roller friction, finger band and steel properties are `assumed`.
- The insert stresses are `assumed`: TRIG-FIX's hand and FE figures, restated linearly on this task's run-maximum force.
- Nothing is measured.

**Friction cases.**
- μ (nut–sear, string, closer) / μ_st (roller equivalent): 0.05 / 0.001, 0.15 / 0.003, 0.30 / 0.005 in the Monte Carlo.
- Nominal runs: each μ at both μ_st 0.001 and 0.005.
- Nut–sear is always dry at μ 0.30 at the top of the range. No oil is used there.

## 1. Rule table: nominal part, true runs

Columns run 517 N | 600 N. Each cell gives the range over μ 0.05–0.30 and μ_st 0.001–0.005, at edge breaks 0.05, 0.10 and 0.20 (20 runs).

| Rule | Limit | 517 N | 600 N | Margin | Verdict |
|---|---|---|---|---|---|
| Capture | yes | yes (10/10) | yes (10/10) | — | PASS |
| Release (nut–sear dry 0.30 included) | yes | yes | yes | — | PASS |
| R1 contact to edge-break tangent | ≥ 1.0 mm | 1.311–1.427 | 1.311–1.427 | 0.311 mm | PASS |
| R3 engagement | 0.8–1.0 mm | 0.879 | 0.879 | 0.079 mm | PASS |
| R4 sear–trigger to release tangent | ≥ 0.3 mm | 0.587–0.620 | 0.601–0.631 | 0.287 mm | PASS |
| R6 hold angle | −5…−2° | −4.50 | −4.50 | 0.50° | PASS |
| R7 creep to break | 2–4° (≥ 1.5) | 2.923–3.302 | 2.796–3.135 | 0.70° | PASS |
| R8 pull on the finger groove, upper (arm 25.08) | ≤ 30 N | 21.97–25.62 | 24.55–28.78 | 1.22 N (4.1 %) | PASS |
| R8 pull, lower (arm 34.24, physical statics) | ≥ 15 N | 15.62–18.18 | 17.43–20.41 | 0.62 N (4.1 %) | PASS |
| R8 lower incl. `legacy` model (not judged, TRIG-FIX Decision 3) | (15) | 12.39–15.30 | 13.68–17.06 | — | reported |
| R8 cap | ≤ 45 N | ≤ 25.62 | ≤ 28.78 | 16.2 N | PASS |
| R9a nose Ø3 on insert, 0 mrad | ≤ 3000 MPa | 1771–1851 | 1908–1994 | 33 % | PASS |
| R9a nose, **1.3 mrad** (TRIG-FIX §4 chain, worst case) | ≤ 3000 | 2698–2766 | 2812–2883 | 117 MPa (3.9 %) | PASS |
| R9a nose, **2.0 mrad** (acceptance band, low end) | ≤ 3000 | **3005–3080** | **3132–3211** | −211 MPa | **FAIL as written** |
| R9a nose, **5.6 mrad** (acceptance band, high end) | ≤ 3000 | **3887–3984** | **4052–4154** | −1154 MPa | **FAIL as written** |
| R9a roller Ø6 on block face R6 (R_eff 2.0), 0 / 1.3 / 2.0 / 5.6 mrad | ≤ 3000 | ≤ 1170 / 1817 / 2023 / 2617 | ≤ 1261 / 1893 / 2109 / 2728 | 8.3 % at 5.6 mrad (all runs ≤ 2750) | PASS at every tilt |
| R9a release arc R1.5 and blade spine | ≤ 3000 | not loaded | not loaded | — | PASS (see below) |
| R12 closer push | ≥ 12° and > atan μ | 32.93–36.19° | 32.93–36.19° | 16.2° over atan 0.30 | PASS |
| R12 interference | 0 | 0 | 0 | — | PASS |
| Self-hold (twin) | μ_min < μ | 0.0 | 0.0 | — | PASS |
| R14 twin convergence | identical at half step | as TRIG-FIX: min push 32.93 vs 35.83° (nut_pivot.md §8.1) | same | — | flag, no verdict depends on it |

**Loaded path, spine included.** R9a is evaluated on every frame that carries N_ns or N_st, from the latch taking the load to the sear break. Each contact point is classified on the drawn chain; the largest residual is 0.0042 mm on the nut and 0.0006 mm on the block.
- Nut side: every peak sits on the flat catch face.
- Block side: every peak sits on the R6 face arc, in all 436 runs.
- The R1.5 release arc and the spine carry no load before the break. Even if loaded, the release arc at R_eff 1.0 would give 1781 MPa at the run-maximum N_st (`assumed` hand check).

**Edge break 0.05 and 0.20.** Edge break does not move any rule: R8 changes by ≤ 0.03 N and R9a by ≤ 1 MPa. The nut–sear contact stays on the flat face, more than 1.3 mm from the edge-break tangent (R1).

**Where each load sits.**
- Latched: N_ns at the nut. Every rule in the table is loaded there.
- At the rear stop, the carriage hooks carry the string; no latch contact is loaded. STR-03's hook forces stay with the carriage tasks.

## 2. Tolerances: yield per rule (Monte Carlo, uniform in every band, true runs)

Each band was sampled with 20 parts per load, each part run at 3 friction cases (60 runs per cell), plus edge break 0.05–0.20 and pin play.
- **D12:** faces ±0.08, dowel seats ±0.02, outline offsets ±0.02, pivot holes ±0.02 in the part and ±0.02 in the plate, play 0.008.
- **Wide:** outline ±0.05, holes ±0.04, seats ±0.03, faces ±0.08.
- **Drawn (Decision 2):** TRIG-FIX's stated tolerances. Insert catch face ±0.04, block face ±0.01 (ground, TRIG-FIX §5.5), plate holes ±0.01, part bores ±0.02, play 0.010 (H6/h5).

Cells give pass / runs and the worst value.

| Rule | Limit | D12 517 N | D12 600 N | Wide 517 N | Wide 600 N | Drawn 517 N | Drawn 600 N |
|---|---|---|---|---|---|---|---|
| Capture, release, R12 push and interference, self-hold | — | 60/60 | 60/60 | 60/60 | 60/60 | 60/60 | 60/60 |
| R1 | ≥ 1.0 | 60/60 (1.185) | 60/60 (1.184) | 60/60 (1.197) | 60/60 (1.172) | 60/60 (1.253) | 60/60 (1.253) |
| R3 | 0.8–1.0 | 60/60 (0.828–0.931) | 60/60 (0.855–0.927) | 60/60 (0.839–0.939) | **57/60 (0.796)** | 60/60 (0.862–0.912) | 60/60 (0.862–0.912) |
| R4 | ≥ 0.3 | 60/60 (0.564) | 60/60 (0.585) | 60/60 (0.566) | 60/60 (0.560) | 60/60 (0.578) | 60/60 (0.593) |
| R6 | −5…−2° | **57/60 (−5.14)** | **54/60 (−5.10)** | **54/60 (−5.26)** | **57/60 (−5.24)** | 60/60 (−4.91) | 60/60 (−4.91) |
| R7 | 2–4° | 60/60 (3.63) | 60/60 (3.51) | 60/60 (3.68) | 60/60 (2.35–3.57) | 60/60 (3.51) | 60/60 (3.33) |
| R8 (15–30 N) | 15–30 | **55/60 (low 14.13)** | **57/60 (up 31.13)** | **55/60 (low 14.28)** | **57/60 (low 14.40, up 31.05)** | 60/60 (low 15.05, up 27.22) | **56/60 (up 30.64)** |
| R8 cap | ≤ 45 | 60/60 (28.25) | 60/60 (31.13) | 60/60 (28.83) | 60/60 (31.05) | 60/60 (27.22) | 60/60 (30.64) |
| R9a 1.3 mrad | ≤ 3000 | 60/60 (2777) | 60/60 (2888) | 60/60 (2780) | 60/60 (2901) | 60/60 (2772) | 60/60 (2889) |
| R9a 2.0 mrad | ≤ 3000 | **12/60 (3092)** | **0/60 (3216)** | **12/60 (3096)** | **0/60 (3231)** | **13/60 (3087)** | **0/60 (3218)** |
| R9a 5.6 mrad | ≤ 3000 | **0/60 (4000)** | **0/60 (4160)** | **0/60 (4005)** | **0/60 (4179)** | **0/60 (3993)** | **0/60 (4163)** |

Per-part reading of the misses:
- **R6.** Hold angle below −5° on 1 of 20 parts (D12 517 N), 2 of 20 (D12 600 N, wide 517 N) and 1 of 20 (wide 600 N). The worst part has the block face at −0.071 and the sear pivot z at −0.034. The block face term dominates. The hold never goes above 0°, so the part still self-holds. R6's window is the gate.
- **R8 low.** At μ 0.05 the lower pull falls below 15 N on 5 of 20 parts at 517 N, at both D12 and wide (down to 14.13 N, −5.8 %).
- **R8 high.** At μ 0.30 the upper pull goes above 30 N on 3 of 20 parts at D12 600 N (30.004–31.13 N, +3.8 %). The wide bands give the same picture.
- **R8 mechanism.** The pivot z of the sear and trigger and the insert catch face set the pull, as in TRIG-FIX §6.
- **R3 at the wide bands.** 1 part reads 0.796 mm (−0.5 %), on its pivot position.

**One-at-a-time with the pivot holes at ±0.01** (`corners_tight`, the 14 pivot and face band ends × μ 0.05 / 0.30, 56 runs):
- At 517 N, only the insert catch face at −0.08 still misses R8 (14.99 N).
- At 600 N, everything passes (upper ≤ 29.80 N, R6 −4.71…−4.29°).
- So the face band, not only the holes, has to come in. That is TRIG-FIX's recommendation, insert face ±0.04.

## 3. Insert, bond and shoulder at the tolerance run maxima

TRIG-FIX's figures (`trigfix_parts.json`) are linear in the nut–sear force. Restated here on the largest frame force from this task's runs:

| Item | TRIG-FIX basis | Max here: D12 / wide / drawn | Value: D12 / wide / drawn | Limit | Verdict |
|---|---|---|---|---|---|
| Insert tip FE, 517 N fatigue | 750.8 MPa at 895.8 N | 908.6 / **912.1** / 902.8 N | 761.5 / **764.5** / 756.7 | 763.5 | D12 PASS (0.26 %); **wide: 1 of 60 runs 0.13 % over**; drawn PASS (0.9 %) |
| Insert root, bond lost, 517 N | 687.4 at 895.8 | same | 697.2 / 699.9 / 692.8 | 763.5 | PASS |
| R9c bond alone, 600 N μ 0.30 (hook face counted, TRIG-FIX Decision 7) | 9.04 at 1039.6 | 1045.4 / 1062.5 / 1047.8 | 9.09 / 9.24 / 9.11 | 10 | PASS (7.6 %) |
| R9b shoulder, FE reaction | 236.3 at 1039.6 | same | 237.6 / 241.5 / 238.2 | 250 | PASS (3.4 %) |
| Insert tip static, 600 N | 871.3 at 1039.6 | same | 876.2 / 890.5 / 878.2 | 1000 | PASS |

## 4. Sensitivity (rule 2)

The sensitivity was read from TRIG-FIX's 120 one-at-a-time band-end runs and checked against this task's Monte Carlo.
- **R6:** governed by the block face and the sear pivot z.
- **R8:** governed by the sear/trigger pivot z and the insert face.
- **R3:** governed by the pivot position.
- **R9a:** governed by tilt only. At a given tilt, tolerances move it by ≤ 0.6 %: 2901 vs 2883 MPa at 1.3 mrad, 600 N.
- **Negligible, checked:** edge break (R8 ≤ 0.03 N, R9a ≤ 1 MPa), outline offsets ±0.02 (R7 ≤ 0.05°), dowel seats ±0.02 (R7 ≤ 0.06°), μ_st 0.001 vs 0.005 (R8 +3.7 %, the rest ≤ 1 %).

**Margins to the governing limits on the nominal part.**

| Rule | Margin |
|---|---|
| R9a at 1.3 mrad | 3.9 % |
| R8 | 4.1 % at each end |
| Insert tip fatigue | 1.7 % |
| R6 | 0.50° |
| R3 | 0.079 mm |

## 4a. R8 (trigger pull 15–30 N): why it fails at tolerance, and the fixes (for the decision card)

**Why tolerances alone cannot close it.** R8 compares a torque with the finger arm.
- **The window in torque:** the pull must stay ≥ 15 N at the longest arm (34.24 mm) and ≤ 30 N at the shortest (25.08 mm). So the trigger torque must sit between 513.6 and 752.4 N·mm: 238.8 N·mm wide.
- **What the nominal part already uses:** friction and load alone spread one part from 534.8 to 721.4 N·mm (186.6 N·mm).
- **What the tolerances add:** they move the whole spread by ±4 %.
- **At the drawn tolerances:** the torques run from 515.3 to 768.5 N·mm (253.2 N·mm), wider than the 238.8 N·mm window. Neither a spring preload nor a groove position can fit that, because a shift moves both ends together.

**What drives it.** A linear fit to 60 true runs per case (`simulated` surrogate, rms residual 0.23 N upper and 0.13 N lower) gives the pull's sensitivity to each tolerance (upper bound, 600 N, μ 0.30):

| Tolerance | Sensitivity |
|---|---|
| Sear pivot z | −40.7 N/mm |
| Trigger pivot z | +38.2 N/mm |
| Roller axle seat z | −33.7 N/mm |
| Axle seat x | −19.5 N/mm |
| Trigger pivot x | +19.0 N/mm |
| Sear pivot x | −17.4 N/mm |
| Block face | −7.6 N/mm |
| Everything else | ≤ 5.2 N/mm |

| Fix | How it was evaluated | R8 result | What changes physically |
|---|---|---|---|
| (a) **Narrower finger groove**: the finger held to ±3.0 mm along the edge instead of ±4.5 (arms 26.08–32.16 mm), centre moved to s +0.25 mm | All 436 true runs re-read on the new arms. Same runs and torques; only the arm changes, the load is never scaled. | **Pass on every run**: D12 15.04–29.93 N, wide 15.20–29.86, drawn 16.02–29.47, nominal 16.63–27.68. Margins at D12 0.3 % / 0.2 %. | A deeper, narrower scallop on the trigger's front edge. The ±3.0 mm finger band is `assumed`, like TRIG-FIX's ±4.5. |
| (a′) Finger held to ±3.5 mm, centre s +0.40 | Same re-read | D12: 1 of 60 below 15 N (14.88) and 1 of 60 above 30 N (30.78). Drawn: 2 of 60 above 30 N (30.30). | — |
| (b) **Accept the tail**: keep the groove, use the drawn tolerances | The drawn-tolerance runs | 600 N, μ 0.30: 2 of 20 parts at 30.05–30.64 N (+2.1 %). D12 parts down to 14.13 N (517 N, μ 0.05) and up to 31.13 N. The 45 N cap always holds (≤ 31.13 N). | Nothing changes, but the 15–30 N window is exceeded at the tolerance tails. Lowering a threshold is Gabriel's call. |
| (c) Hole tolerances ±0.01 on the sear/trigger bores, plate holes and roller axle seat | Linear surrogate, 200 000 samples | Still 1.5 % of parts above 30 N and 5.1 % below 15 N. Worst case 13.0–33.4 N. | Tighter machining only. **Not sufficient**; not recommended. |
| (d) Spring preload per unit, set on the bench | Torque budget | The high-torque parts need about −28 N·mm out of the 30 N·mm return spring. The trigger would then barely return. | Not viable. |

The groove re-read is reproduced by `python docs/trigger_chk1/chk1_fix.py groove 3.0 0.25` (and `3.5 0.40`, `4.5 -0.35` for the present groove).

## 5. What would make R9a pass the acceptance's 2.0–5.6 mrad band

`assumed` Hertz and tilt model, nose contact length 6.4 mm, run-maximum frame N_ns 895.8 N (517 N) and 1039.6 N (600 N).

| Nose on the catch face | 1.3 mrad | 2.0 mrad | 5.6 mrad | Tilt that just passes at 600 N |
|---|---|---|---|---|
| Ø3 straight (TRIG-FIX) | 2766 / 2883 | 3080 / 3211 | 3984 / 4154 | **1.52 mrad** (517 N: 1.79) |
| Ø4 straight | 2376 / 2476 | 2646 / 2758 | 3423 / 3567 | 2.80 mrad |
| Ø5 straight | 2112 / 2201 | 2352 / 2451 | 3042 / 3171 | 4.48 mrad |
| Ø3 crowned, crown radius 200 | 3093 / 3251 at any tilt | | | contact stays on 6.4 mm up to about 1.2 / 1.81 = 7 mrad |
| Ø3 crowned, crown radius 400 | 2704 / 2842 | | | contact walks off the 6.4 mm insert beyond about 2 mrad |

**Reading the table.**
- No crowned Ø3 nose meets both conditions: stress ≤ 3000 MPa and staying on the insert at 5.6 mrad.
- Only a straight nose of about Ø6 meets the whole band (Ø5 passes up to 4.48 mrad). But it changes the validated nut–sear geometry (R1, R3, hold, pull), so all of TRIG-03/TRIG-FIX's runs would need redoing.
- TRIG-FIX's tilt control (line-reamed H6 bores, pins bonded in place, 1.28 mrad worst case) removes the sources the 5.6 mrad came from:
  - independent plate-hole position, ±0.02 per plate over the pin span;
  - H7/h6 pin play over the bore length (`docs/trigger_v2/viz/review/handcalc_review.py`, lines 69–73).

## 6. The decided finger groove (Gabriel, 12-03, lock §3): what CAD-D draws, and R8 on it

### 6.1 Profile

The groove is part of the trigger halves' 2D outline (frame B, x–z plane). It is cut straight through the blade thickness (both halves, |y| ≤ 3.75), so it is an outline feature and not a separate 3D pocket. On the CAD R26 front edge (as-built snapshot `data/cad_snapshots/2026-12-01_asbuilt.json`: centre c (−190.9867, −23.4156), R 26.0, concave toward +x; arc length s measured from its rearmost point, + up), the edge is replaced between s −2.75 and s +3.25 by three arcs:

| Element | Geometry (frame B, mm) |
|---|---|
| Lower lip rounding | convex **R0.5**, centre (−217.3386, −26.2133), from the R26 tangent **(−216.8414, −26.1605)** (s −2.75) to the scallop tangent (−216.9678, −25.8779) |
| Scallop | concave **R4.0**, centre **(−214.0016, −23.1943)**, from (−216.9678, −25.8779) through the bottom **(−218.0014, −23.1558)** to (−216.9156, −20.4542) |
| Upper lip rounding | convex **R0.5**, centre (−217.2799, −20.1117), from the scallop tangent (−216.9156, −20.4542) to the R26 tangent **(−216.7838, −20.1740)** (s +3.25) |

- **Depth:** 1.016 mm below the R26 edge at the centre (−216.9855, −23.1656), measured along the radius from c.
- **Width:** 6.0 mm of R26 edge between the two lip tangents (s −2.75 … +3.25). The sharp scallop–edge intersection before rounding would be at ±2.83 mm.
- **Lip angle:** the scallop wall meets the edge at about 44° to the edge normal, a positive lip for the fingertip.
- **Why the lip roundings end exactly at the band ends:** R8 was read with the finger load anywhere within s +0.25 ± 3.0 on the edge. With the roundings tangent at s −2.75 and +3.25, no surface the finger can bear on in the groove lies outside that band.
- **What sets the arm.** The arms come from the band ends: along x, |z − 6.0| = 26.17–32.16; normal to the R26 edge, 26.08–31.88. A finger bridging the scallop bears on both lips, and the horizontal parts of the two lip forces add while their vertical parts cancel, so the resultant pulls along x at a height between the lips, inside the band.
- The along-x arm depends on z only. **If CAD-D's outline at the groove differs from the snapshot's R26 edge** (TRIG-FIX's generator outline runs 1.3–1.6 mm behind it there), keep the lip tangents at z −26.1605 and −20.1740 and the R4.0 / R0.5 / depth-1.016 shape. The along-x arms stay unchanged and the normal arms move by under 0.02 mm.
- `python docs/trigger_chk1/chk1_fix.py groove_profile` prints every coordinate above.

### 6.2 Tolerance on the groove

The D12 margins leave little room. The upper lip may move outward (up the edge) by at most about 0.06 mm before the worst D12 run reaches 30 N, and the lower lip by about 0.08 mm before it reaches 15 N.

| Feature | Tolerance | Effect |
|---|---|---|
| Groove outline (R4.0 scallop, R0.5 lips) | outline ±0.02, same set-up as the R26 edge | lip tangents move ≤ 0.024 mm along the edge. Worst D12 run: 29.96 N upper, 15.03 N lower. **Passes, margin about 0.1 %.** |
| Lip roundings | R0.5 +0 / −0.1 | a smaller rounding moves the tangents inward, into the band (safe side) |
| Scallop depth | 1.02 +0.03 / −0 | deeper moves the lips inward (0.05 deeper → tangents at ±2.94); shallower widens them (0.05 shallower → ±3.06, fails) |

### 6.3 R8 on all 436 runs with the decided groove

These are the same true runs as sections 1–2, read on arms 26.0817 (min) and 32.1605 (max). The torques are unchanged and the load is never scaled.

| Run set | Runs | Fails | Lower min (≥ 15 N) | Upper max (≤ 30 N) | Cap (≤ 45 N) |
|---|---|---|---|---|---|
| Nominal + edge breaks | 20 | 0 | 16.63 | 27.68 | PASS |
| D12 Monte Carlo, 517 N | 60 | 0 | **15.04** (0.3 %) | 27.17 | PASS |
| D12 Monte Carlo, 600 N | 60 | 0 | 17.22 | **29.93** (0.2 %) | PASS |
| Wide, 517 N | 60 | 0 | 15.20 | 27.72 | PASS |
| Wide, 600 N | 60 | 0 | 15.33 | 29.86 (0.5 %) | PASS |
| Drawn tolerances, 517 N | 60 | 0 | 16.02 | 26.18 | PASS |
| Drawn tolerances, 600 N | 60 | 0 | 17.86 | 29.47 (1.8 %) | PASS |
| Tight pivot corners, 517 N | 28 | 0 | 15.96 | 25.48 | PASS |
| Tight pivot corners, 600 N | 28 | 0 | 17.79 | 28.66 | PASS |
| **All** | **436** | **0** | **15.04** | **29.93** | ≤ 29.93 |

- **R8 passes everywhere, but the margin at D12 is 0.2–0.3 %: 0.07 N under 30 and 0.04 N over 15.** Those are model margins on an `assumed` finger band. A finger that bears 0.1 mm outside the band, or a roller friction slightly outside μ_st 0.001–0.005, crosses the window.
- At the drawn tolerances (Decision 2, which CAD-D draws), the margins are wider: 6.8 % lower and 1.8 % upper.
- Every other rule is untouched by the groove. It changes only the finger arm.

### 6.4 Bench check for Prototype 2: trigger pull with a spring scale

This check turns the `assumed` finger band into a `measured` pull. Gabriel's bench, string drawn and latched.
1. **Gauge:** a 0–50 N spring scale (or a digital hanging scale) with a 1–2 mm cord loop. Read the peak at the break.
2. **Where to pull:** hook the loop in the groove (a) at the bottom (centre), (b) against the upper lip, and (c) against the lower lip. Pull along the bore axis (−x, horizontal), slowly, about 1 s to the break.
3. **Loads:** draw to the 517 N service load first; then to 600 N only within the lock's proof rules for the latch.
4. **Friction states:** clean and dry nut–sear contact (never oiled, as judged), roller greased. Repeat 5 times per position.
5. **Expected (simulated):**
   - centre: 16.6–24.8 N at 517 N, 16.9–26.8 N at 600 N over all tolerance bands; at the drawn tolerances, 17.7–23.4 N and 19.7–26.4 N (`groove 0.0 0.25`);
   - upper lip: up to 27.7 N at 517 N, up to 29.9 N at 600 N;
   - lower lip: down to 15.0 N at 517 N.
6. **Accept:** every reading 15–30 N, none above 45 N. A reading outside 15–30 N at a lip, with the centre inside, means the finger band is wider than assumed; record which lip.
7. **Also record:** whether a real finger settles in the groove without being placed (photo of the finger position at the break) and the roller drag (TRIG-FIX bench check 2).

## Decisions

1. **R9a is judged at TRIG-FIX's tilt chain, 1.3 mrad worst case, not at the acceptance's 2.0–5.6 mrad.**
   - **What changed.** The 2.0–5.6 mrad band was Run 1's chain: plate holes ±0.02 per plate, independent, plus H7/h6 play (handcalc_review.py lines 69–73). TRIG-FIX §4 replaced both sources. Plate bores are line-reamed through both sides in one pass, and the pins are bonded into their parts with the latch loaded. Its chain is 1.28 / 1.21 mrad worst case.
   - **Result.** At 1.3 mrad: 2883 MPa nominal and ≤ 2901 MPa over every tolerance run (margin 3.3 %). At the acceptance's band the nose fails: 3005–3231 MPa at 2.0 mrad, 3842–4179 MPa at 5.6 mrad. Those results are reported above as FAIL as written.
   - **Alternatives.**
     - (a) A bigger nose: Ø4 passes 2.0 mrad (2758 MPa, up to 2.80 mrad), about Ø6 the whole band (Ø5 stops at 4.48 mrad), but redesigns the validated nut–sear geometry and every rule on it.
     - (b) A crowned Ø3 nose: no crown radius fits both conditions (section 5).
     - (c) Stop for Gabriel: not one of section 0's reserved cases. The 3000 MPa limit is unchanged; only the tilt that the replaced fits produced is retired.
   - **Conditions.** This decision rests on two things:
     - The bond-in-place step is mandatory (TRIG-FIX §4 already says so). Without it the chain is 3.06 mrad and the nose fails.
     - The tilt is `assumed`. A marking-blue contact print on the assembled latch (full-length contact line on the catch face) is the bench check that turns it into `measured`.
   - The Ø3 nose passes up to 1.52 mrad at 600 N, so the chain has 0.22 mrad to spare.
2. **The R6 (hold angle) and R3 (engagement) misses at the D12 and wide bands are closed by TRIG-FIX's drawn tolerances, not by a geometry change.**
   - **Tolerances.** Insert catch face ±0.04, trigger block face ground ±0.01 (already TRIG-FIX §5.5), sear/trigger/nut plate holes ±0.01 (TRIG-FIX §6's recommendation), part bores stay at D12 ±0.02.
   - **Evidence.** The drawn-tolerance Monte Carlo (120 true runs): R6 120/120 (−4.91…−4.28°, margin 0.09°), R3 120/120 (0.862–0.912).
   - **Why I can decide this.** Tightening a tolerance adds margin and changes no part, rule or result already merged. Every item is a ground or jig-bored feature that TRIG-FIX already calls for, so CAD-D must put these values on the drawings as the band for these features.
   - **Alternative.** Change the hold geometry: a redesign, and it would move R7, R4 and R8 too.
   - **R8 is not closed by these tolerances** (section 4a): it goes to Gabriel.
3. **R8's lower bound uses TRIG-FIX's model set**: physical statics only, with `legacy` printed and not judged (TRIG-FIX Decision 3, audited PASS-WITH-NOTES). No new choice is made here. With legacy judged, the nominal part reads 12.39–15.30 N at 517 N.
4. **R8: finger groove narrowed to ±3.0 mm at s +0.25 (Gabriel, 12-03, lock §3, option (a) of section 4a).** Not my choice; recorded here. Options (b) accept the tail and (c) tighter holes were not taken.
5. **How the ±3.0 mm band is drawn (my choice, section 6.1).**
   - **Choice:** an R4.0 scallop, 1.016 deep, with R0.5 lip roundings tangent to the R26 edge exactly at s −2.75 and +3.25, cut through the blade as part of the outline.
   - **Alternatives:**
     - TRIG-FIX's R5 × 0.8 recentred. It spans ±2.96 sharp, but its lips are shallower (wall about 37°), so the finger is located less positively.
     - R5 with sharp lips at ±3.0. A sharp lip hurts the finger, and rounding it would push the bearing surface past ±3.0.
     - A tighter R3.5 × 1.24 scallop. It removes more material from the blade for little gain.
   - **Why:** this is the smallest change to the drawn outline that keeps every finger-bearing surface inside the band R8 was judged on, with a lip deep enough to locate a fingertip. The blade is about 15 mm deep in x at that height, so 1 mm of depth costs nothing structurally (`assumed`, no load path through the front edge).

## Reproduce

```
python docs/trigger_chk1/chk1_fix.py nominal
python docs/trigger_chk1/chk1_fix.py mc d12 20 1 517     # and: mc d12 20 2 600, mc wide 20 3 517, mc wide 20 4 600
python docs/trigger_chk1/chk1_fix.py mc_fix 20 5 517     # and 600
python docs/trigger_chk1/chk1_fix.py corners_tight 517   # and 600
python docs/trigger_chk1/chk1_fix.py groove 3.0 0.25   # R8 on the decided groove: re-read of the stored runs
python docs/trigger_chk1/chk1_fix.py groove_profile     # the decided groove's outline for CAD-D
python docs/trigger_chk1/chk1_fix.py tables
```
Each Monte Carlo cell is 60 runs, about 15 min with 4 workers. Rows that end in an error are rerun, never dropped.
