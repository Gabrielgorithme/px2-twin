# Strings and limbs: baseline of today's target build (STR-01)

2026-11-30. Twin preset `frozen_2026_11_29`, snapshot `2026-11-29_baseline`, solver `draw_force` 1.0.0.
Every number here is `simulated` unless marked otherwise. E is `assumed` (35 GPa, range 30–40, fix #33 hang test pending); every force scales exactly with E·I, every position and strain does not.

Reproduce (repo root, ~40 s):

```
python -m px2_twin.sims.string_opt.baseline --handoff "<OneDrive PX2>/Handoff_2026-11-29"
python -m pytest -q px2_twin/sims/string_opt
```

Outputs: `docs/strings/baseline_metrics.json` (all metrics, E sweep, convergence, cross-checks), `docs/strings/baseline_curve_E35.csv` (the curve, 288 solved points plus brace).

## 1. Inputs

| Input | Value | Provenance |
|---|---|---|
| Limbs | 4 (2 per cam), 20 × 5 mm, free length 182, clamp B(−286.43, 72.74) at 15° | CAD (handoff 3.1) / width: Gabriel's decision |
| Section | `scaled_25mm`: I = 0.8 × I(25 × 5 stadium) = 191.2 mm⁴ per limb | assumed (see 6.1) |
| E | 35 GPa (30–40) | assumed |
| EI, 2 limbs | 1.338 × 10⁷ N·mm² at E 35 | derived |
| Cam | LeftCam pitch curves, frozen | CAD |
| Primary half | Lp = 186.50 (Load string 166.50 + 20) | CAD + decision |
| Secondary | Ls = 165.02 from post centre B(−188.187, ±27.677) (Load string, unchanged) | CAD |
| Full draw | hook pin x −182.143, string x −183.643 | CAD |

Load and Preload strings are not mixed: both lengths come from the Load configuration.

## 2. Metric definitions

Implemented in `px2_twin/sims/string_opt/metrics.py` (`curve_metrics`). Each is computed from the full solution at every hook position.

| Metric | Definition |
|---|---|
| Stroke | brace string x − full-draw string x |
| Stored energy ΔU | U(full) − U(brace); U = Σ sides ∫ M²/(2EI) ds |
| Work on hook W | ∫ F_hook d(draw), trapezoid over the solved points |
| **Fill factor** | ΔU / (F_peak × stroke) = mean hook force / peak. Linear spring 0.5, constant force 1.0 (both tested) |
| Peak strain | max over stroke of (t/2)·\|M\|max/(EI_single) |
| Axle load | F = Tp·u_p + Ts·u_s on one cam axle (its 2 limbs). Magnitude, direction in B, split along the clamp→axle chord into axial (+ = compression) and transverse. *Column angle* = angle between F and the chord toward the clamp: 0° pure column, 90° pure bending |
| Cam rotation | \|φ(full) − φ(brace)\| against the ~120° track/bearing limit (assumed, lane brief) |
| Brace tension | Tp and Ts at brace; either ≤ 0 = slack = invalid |
| String / cable tension | Tp per primary half (one string across both cams), Ts per cable; max over stroke; lever ratio Ts/Tp = −d_p/d_s |

## 3. Baseline across E

| Quantity | E 30 | **E 35** | E 40 | E-free? |
|---|---|---|---|---|
| Peak hook force (at the nut, full draw) | 443.2 N | **517.0 N** | 590.9 N | no |
| Stored energy ΔU | 16.94 J | **19.76 J** | 22.59 J | no |
| Mean hook force | 116.3 N | 135.7 N | 155.1 N | no |
| Fill factor | 0.2625 | **0.2625** | 0.2625 | yes |
| Stroke | 145.60 mm | **145.60 mm** | 145.60 mm | yes |
| Brace string x | −38.05 | −38.05 | −38.05 | yes |
| Peak strain / stress | 1.0004 % / 300 MPa | **1.0004 % / 350 MPa** | 1.0004 % / 400 MPa | strain yes |
| Strain at brace | 0.135 % | 0.135 % | 0.135 % | yes |
| U at brace (preload energy) | 0.245 J | 0.285 J | 0.326 J | no |
| Cam rotation (margin to 120°) | 85.5° (34.5°) | 85.5° | 85.5° | yes |
| Brace Tp / Ts | 16.0 / 21.4 N | **18.7 / 25.0 N** | 21.3 / 28.6 N | no |
| Full draw Tp / Ts (= max over stroke) | 226.4 / 308.7 N | **264.2 / 360.1 N** | 301.9 / 411.6 N | no |
| Lever ratio Ts/Tp brace → full | 1.338 → 1.363 | | | yes |
| Axle load, full draw | 530 N | **618 N** | 707 N | no |
| — direction in B | −158.9° | −158.9° | −158.9° | yes |
| — axial (compression) / transverse | 488 / 208 N | **569 / 243 N** | 650 / 277 N | no |
| — column angle | 23.1° | 23.1° | 23.1° | yes |
| Axle load, brace (column angle) | 35 N (52.5°) | 41 N | 47 N | |
| Axial / Euler cantilever load π²EI/(2L)² | 0.57 | 0.57 | 0.57 | yes |

Forces scale with E to 1 × 10⁻⁶ (tested). The curve is monotonic: no let-off, the peak is at the nut.

Reading the table:
- **Fill factor 0.2625.** The mean draw force is 26 % of the peak. A linear spring would be 0.50. At the same peak and stroke, 41 J stored needs a fill factor of 41/(0.517 × 145.6) = 0.545, i.e. better than linear. Through the fill factor alone, with the 145.6 mm stroke and 517 N, the bow cannot reach 41 J (assumed target). This is the question for STR-02.
- **The limb is a column.** At full draw 92 % of the axle load is axial (569 of 618 N), 23° off the chord; the transverse (bending) component is 243 N, pointing inward. The cable alone (360 N, post at B(−188, ±27.7)) pulls almost straight back. This is fix #36 in numbers.
- The axial/Euler ratio (0.57) is an indicator, not a check: the Euler formula is for a straight linear column and the limb is curved and large-deflection.
- **E 40 puts the nut at 591 N**, 9 N under the 600 N overload the trigger and carriage are sized for. With E unmeasured, the nominal 517 N has 16 % margin to the overload on E alone (see 6.1 for the section).

## 4. Conservation and convergence

**Work = energy.** W = 19.7620 J against ΔU = 19.7624 J: −0.45 mJ (−0.002 %). Tolerance used in the tests: 0.01 J. The difference is the first 2.1 mm of stroke, which the sweep does not solve (the last converged point is at draw 2.10 mm, hook 0.65 N; bound 0.65 × 2.1 / 2 ≈ 0.7 mJ). Pointwise, dU/d(draw) by central difference matches the hook force to 0.020 N everywhere (E 35; 0.10 N on the 1054 N case).

**Step halving** (each solver step halved twice, E 35):

| Variant | Peak N | ΔU J | W − ΔU mJ | Strain % | Stroke mm | Fill | Brace Tp N |
|---|---|---|---|---|---|---|---|
| nominal (0.5 mm, 60 RK4, 0.025 mm cam) | 517.0122 | 19.7624 | −0.45 | 1.00039 | 145.5957 | 0.26254 | 18.6753 |
| draw step 0.25 | 517.0122 | 19.7624 | −0.78 | 1.00039 | 145.5957 | 0.26254 | 18.6753 |
| draw step 0.125 | 517.0122 | 19.7624 | −0.82 | 1.00039 | 145.5957 | 0.26254 | 18.6753 |
| RK4 120 | 517.0122 | 19.7624 | −0.46 | 1.00039 | 145.5957 | 0.26254 | 18.6753 |
| RK4 240 | 517.0122 | 19.7624 | −0.46 | 1.00039 | 145.5957 | 0.26254 | 18.6753 |
| cam polyline 0.0125 | 517.0121 | 19.7624 | −0.45 | 1.00039 | 145.5957 | 0.26254 | 18.6753 |
| cam polyline 0.00625 | 517.0121 | 19.7624 | −0.45 | 1.00039 | 145.5957 | 0.26254 | 18.6753 |

Every metric holds to the 5th significant figure. The only change is W − ΔU growing by 0.4 mJ at finer draw steps, because the first solved point moves from 2.10 to 2.35 mm.

## 5. Cross-checks

| Check | Twin | Reference | Difference |
|---|---|---|---|
| Handoff solver target curve (`data/draw_curve_TARGET_20mm_E35_primary+20.json`, 72 rows) | | | max \|Δhook\| 0.0004 N, \|ΔTp\| 0.0002 N, \|ΔTs\| 0.0004 N, \|Δstrain\| 6 × 10⁻⁸ % |
| — brace x / Tp | −38.0473 / 18.6753 N | −38.0474 / 18.6754 N | < 0.001 |
| — ΔU | 19.762 J | 19.758 J | 4 mJ (brace U 0.2854 vs 0.2875 J while brace x and Tp agree to 10⁻⁴; cause not traced, 0.02 % of ΔU) |
| CAD Load strings, 25 mm, E 40 (`cad_baseline`) | 1053.5 N, 44.41 J, 1.190 %, 147.4 mm, 95.7°, brace Tp 62.1 N | handoff 3.1: 1054 N, 44.4 J, 1.19 %, 147.4 mm, 95.7°, 62 N | match |
| Fill factor of that case | 0.286 | handoff "≈ 0.29" | match |

The handoff code and the twin share the physics and were ported from one another, so the first line checks the port, not the physics. The physics checks are the work–energy balance (section 4), the Preload/Load CAD pose reproduction recorded in the handoff (3.1), and the limiting cases in the tests.

## 6. Things found while doing this

1. **Section of a ripped strip.** `scaled_25mm` takes 0.8 × I of the 25 mm stadium = 191.2 mm⁴. A 25 mm stadium ripped to 20 mm is not that section:
   - one edge ripped (17.5 flat + one R2.5 end): 197.6 mm⁴, **+3.4 %** force;
   - both rounded ends ripped off (centre 20 mm, rectangular): 208.3 mm⁴, **+9.0 %** force.
   At E 40 those give 611 N and 644 N at the nut, past the 600 N overload. Which rip Gabriel makes matters as much as the E uncertainty. Positions and strain are unchanged (strain uses t/2 and I consistently). The frozen preset is not touched. `section_mode` lives in `core/schema.py` (CORE lane); a request has been filed for a one-edge-ripped mode, and STR-02 carries the section as a variable.
2. **Fix #34 scaling is low for the cable.** "Scale the 1054 N case by 0.49" gives Ts 343 N; the solved value is 360 N (+5 %) because the lever ratio differs (1.363 vs 1.328 at full draw). Size the cable on **412 N** (E 40) and the primary on **302 N** per half, before any safety factor.
3. **The brace-slack check only looked at the primary.** The rule is "brace tension goes negative = slack" for either string. Added check `draw_brace_cable_tension` (Ts > 0) to `draw_force`; it passes on both presets (25.0 N and 80.4 N). Tightening only.
4. **Peak = full draw.** The curve has no maximum before the nut; all force sizing happens at the latch.

## 7. Interfaces for STR-02/03/04

- `from px2_twin.sims.string_opt.metrics import run_metrics, curve_metrics, with_overrides, with_solver`
- `run_metrics(with_overrides(load_preset("frozen_2026_11_29"), delta_Lp_mm=..., delta_Ls_mm=..., secondary_post_B=(x, y), limb_width_mm=..., E_GPa=...), load_snapshot())` returns `(DrawForceOutput, CurveMetrics)`. One run: about 2–4 s on Winder.
- `CurveMetrics.slack` is True when either brace tension ≤ 0: discard those combinations.
- Run at E 35 only and scale forces by E/35; positions, strain, fill factor and cam rotation are E-free (tested to 10⁻⁶).

## 8. Full draw, latched, rear stop (STR-09)

2026-12-01. Same preset, snapshot and solver as above. Every number is `simulated`. E is `assumed` (30–40 GPa) and so is the 120° cam limit.

Reproduce (repo root, about 1 min on Winder):

```
python -m px2_twin.sims.string_opt.positions
python -m pytest -q px2_twin/sims/string_opt/test_positions.py
```

Outputs: `docs/strings/positions_metrics.json` (positions, E sweep, limit table, energy, convergence) and `docs/strings/overtravel_curve_E35.csv` (full draw and the over-travel points).

What changed in `draw_force` (version unchanged, outputs added, nothing removed):
- `overtravel_points`: the whole system solved past full draw in `draw_step_mm` steps, to `overtravel_end_string_x_B` = `carriage.rear_stop_x_B` + min(`carriage.hx`, latch_contact's seat dx) = −183.520 − 2.800 = **−186.320**. It is a separate list. `points`, `peak_hook_N`, `stored_energy_J`, `stroke_mm`, `cam_rotation_deg` and the checks are still full-draw values, bit-identical to STR-01. This is tested against `baseline_curve_E35.csv`, and the whole output was compared field by field on `frozen_2026_11_29` and `cad_baseline`. carriage_statics and latch_contact read `points` and are unaffected.
- `strain_total_pct` and `axial_clamp_N` on every point and on the brace: bending plus membrane strain, the max over the limb of |M|·(t/2)/(EI) + |N|/(EA), with N = −F·t(s) the column force (audit STR-01.1 O1). `strain_pct` stays bending only. A uses the same section model as I (`scaled_25mm`: 0.8 × (20·5 + π·2.5²) = 95.7 mm² per limb).
- `DrawForceSim.solve_at_string_x(design, cad, xs)` solves the whole system exactly at the given string x values, starting from the nearest solved point. It is used for the positions below. The engine does not call it.

No check was added or changed. The over-travel values are reported, not checked.

### 8.1 What "string x" means in each sim

| Sim | Field | Reference point | Value used here |
|---|---|---|---|
| draw_force | `string_x_B` = `pin_x_B` − 1.5 | Where the primary string crosses the centre plane y = 0. The string is a zero-thickness line behind the two Ø3 hook pins (y ±5.352), so this is the string centre for a string of negligible diameter. Full draw is the CAD Load pose hook pin −182.143 − 1.5. | full draw −183.643 |
| latch_contact | frame `string_B` | Centre of the string, modelled in XZ as a circle of r 1.5 and carried at a seat offset from the rear pin: rear pin + (−1.920, 18.807) at the rear stop (snapshot `step_string_B − step_pin_lower_B` = (−1.914, 18.76)). | latched −183.126 (last pull_away frame, holder `nut`); rear stop −185.440 (rear_stop frame, rear pin −183.520) |
| carriage_statics (and the cycle contract's draw segment) | seat = rear pin + (`hx`, `zs`) | Hook seat, handoff C(−2.8, 19.5). | rear stop −183.520 − 2.800 = −186.320 |

draw_force takes string x as its input coordinate and does not know where the rear pin is. The three positions −183.643, −183.126 and −185.440 are therefore on one definition: string centre x in B. What is not settled is the rear-stop string x. It equals rear pin + seat dx, and the two sims carry seat dx −1.920 and −2.800, 0.880 mm apart. That is the seat question of TRIG-13. It is **open** and is not resolved here. Both rear-stop values are solved. −185.440 is the one the task names, and −186.320 is the bound if the handoff seat turns out to be right. `positions.latch_positions` reads the latched and rear-stop x from a live latch_contact run. They are not copied.

### 8.2 Values at the positions

| Quantity | Full draw −183.643 | **Latched −183.126** | **Rear stop −185.440** | Rear stop, hx seat −186.320 | E-free? |
|---|---|---|---|---|---|
| Draw from brace (mm) | 145.596 | 145.079 | 147.393 | 148.273 | yes |
| Hook force E 30 / **35** / 40 (N) | 443.2 / **517.0** / 590.9 | 438.5 / **511.6** / 584.7 | 459.7 / **536.3** / 612.9 | 468.0 / **546.0** / 624.0 | no |
| Limb energy U, absolute, E 35 (J) | 20.048 | 19.782 | 20.994 | 21.470 | no |
| U above brace E 30 / **35** / 40 (J) | 16.939 / **19.762** / 22.586 | 16.711 / **19.497** / 22.282 | 17.750 / **20.709** / 23.667 | 18.158 / **21.185** / 24.211 | no |
| Peak strain, bending (%) | 1.0004 | 0.9953 | 1.0181 | 1.0267 | yes |
| Peak strain, bending + membrane (%) | 1.0096 | 1.0044 | 1.0276 | 1.0363 | yes |
| Column force at the clamp, 2 limbs, E 35 (N) | 614.9 | 609.3 | 634.8 | 644.6 | no |
| Tp per primary half E 30 / **35** / 40 (N) | 226.4 / **264.2** / 301.9 | 224.3 / **261.6** / 299.0 | 234.2 / **273.2** / 312.3 | 238.1 / **277.8** / 317.5 | no |
| Ts per cable E 30 / **35** / 40 (N) | 308.7 / **360.1** / 411.6 | 306.1 / **357.1** / 408.2 | 317.6 / **370.5** / 423.5 | 322.0 / **375.6** / 429.3 | no |
| Axle load, one cam E 30 / **35** / 40 (N) | 530.1 / **618.4** / 706.8 | 525.4 / **613.0** / 700.5 | 546.5 / **637.5** / 728.6 | 554.6 / **647.1** / 739.5 | no |
| — direction in B (+Y cam; the −Y cam is mirrored) | −158.9° | −158.7° | −159.7° | −160.0° | yes |
| — axial / transverse, E 35 (N) | 568.8 / −242.6 | 563.5 / −241.3 | 587.8 / −247.0 | 597.2 / −249.1 | no |
| — column angle | 23.1° | 23.2° | 22.8° | 22.7° | yes |
| Cam rotation from brace (margin to 120°) | 85.52° (34.5°) | 84.89° (35.1°) | 87.73° (32.3°) | 88.81° (31.2°) | yes |

Forces scale with E to 2 × 10⁻¹⁵, and the strains are identical across E (`E_scaling_rear_stop`). Near full draw the slope is 10.6 N/mm at E 35. The curve is still rising at the rear stop, so the over-travel peak sits at the rear stop. CORE-04 read 511.6 N and 19.78 J (absolute U) at the latched position; the twin reproduces them as 511.57 N and 19.782 J.

### 8.3 Values above a limit at the rear stop

The limits are the ones the task gives: 517 N nominal and 600 N overload at the carriage hook (North Star §4), 1.0 % strain (North Star default) and 120° cam rotation (assumed). Nothing is fixed here and no limit is changed.

| Rear stop | E 30 | E 35 | E 40 |
|---|---|---|---|
| Hook vs 517 N nominal, −185.440 | 459.7 (under) | **536.3 (+19.3 N)** | **612.9 (+95.9 N)** |
| Hook vs 600 N overload, −185.440 | under | under (63.7 N margin) | **612.9 (+12.9 N)** |
| Hook vs 517 / 600 N, −186.320 (hx seat) | 468.0 (under both) | **546.0 (+29.0)** / under | **624.0 (+107.0 / +24.0)** |
| Strain, bending, vs 1.0 %, −185.440 / −186.320 | **1.0181 / 1.0267** | same | same |
| Strain, bending + membrane, vs 1.0 %, −185.440 / −186.320 | **1.0276 / 1.0363** | same | same |
| Cam rotation vs 120° | 87.73° / 88.81°, under | same | same |

For comparison, at full draw the bending strain is already 1.0004 % (the inherited target, STR-01) and 1.0096 % with the membrane term. At the latched position it is 0.9953 % and 1.0044 %. At E 40 the hook force is over 517 N at all three positions (590.9 N at full draw, 584.7 N latched).

What the table says:
- **At E 40 the hook force at the rear stop is over the 600 N overload**: 612.9 N with latch_contact's seat, 624.0 N with the handoff seat. This happens only at the top of the E range. With −185.440 the line is crossed at E 39.15, with −186.320 at E 38.46. E is unmeasured (hang test #33), so the twin cannot say that the frozen build stays under 600 N at the carriage hook.
- **At E 35 the 517 N nominal is exceeded by 19.3 N (3.7 %)** at the rear stop. The carriage hook and the rear-stop rules were sized at full draw. STR-04 reruns carriage statics, slider and pin bending at these forces.
- At the rear stop −185.440 the strain is 0.018 (bending) to 0.028 (with membrane) percentage points over the 1.0 % default, up to 0.036 at −186.320. Each cycle reaches it once, during cocking. STR-05's fatigue limit is the measure for it.
- Cam rotation keeps 32° of margin. The string track is not a limit here.

### 8.4 Energy: what the shot uses and what the hand adds

At the latched position the string rests on the nut, not at full draw (SUP 2026-12-01 00:45). **The number BAL uses is the limb energy above brace at the latched position: 19.497 J at E 35 (16.711 / 22.282 J at E 30 / 40).** It is 0.266 J (1.3 %) below the 19.762 J at full draw.

The hand puts in more work than the shot keeps. That extra work is the hook force integrated over the over-travel, which equals U(rear stop) − U(latched), checked against the trapezoid on the points:

| E | Latched → rear stop −185.440 | Latched → rear stop −186.320 | Full draw → rear stop −185.440 |
|---|---|---|---|
| 30 | 1.039 J | 1.447 J | 0.811 J |
| 35 | **1.212 J** | 1.688 J | 0.946 J |
| 40 | 1.385 J | 1.930 J | 1.081 J |

This is work at the string, not at the lever. The carriage's slot friction and the lever ratio over the last 2.7 mm of rear-pin travel belong to carriage_statics, which stops at rear pin −180.843 (cycle contract §7). The limbs return the 1.212 J as the string runs forward onto the nut during pull-away.

### 8.5 Conservation and convergence

Work on the hook from the first solved point to each position (trapezoid on the list, with the exact probe appended) is compared with U − U_brace at E 35. The differences are −0.448 mJ to full draw, −0.465 mJ to latched, −0.387 mJ to the rear stop and −0.354 mJ to −186.320. Against the STR-01 tolerance of 0.01 J, all pass by a factor of 20. Pointwise over the over-travel, dU/d(draw) matches the mean hook force of each step to < 0.05 N (tested).

Each step halved twice (E 35):

| Variant | Latched hook N | Latched ΔU J | Rear stop hook N | Rear stop ΔU J | Rear stop strain bend / total % | Rear stop W − ΔU mJ | Rear stop from the list (interp) N | Over-travel points |
|---|---|---|---|---|---|---|---|---|
| nominal (0.5 mm, 60 RK4, 0.025 mm cam) | 511.5697 | 19.49653 | 536.3178 | 20.70867 | 1.018080 / 1.027555 | −0.387 | 536.3236 | 6 |
| draw step 0.25 | 511.5697 | 19.49653 | 536.3178 | 20.70867 | 1.018080 / 1.027555 | −0.723 | 536.3187 | 11 |
| draw step 0.125 | 511.5697 | 19.49653 | 536.3178 | 20.70867 | 1.018080 / 1.027555 | −0.765 | 536.3181 | 22 |
| RK4 120 | 511.5697 | 19.49653 | 536.3178 | 20.70873 | 1.018080 / 1.027555 | −0.440 | 536.3236 | 6 |
| RK4 240 | 511.5697 | 19.49653 | 536.3178 | 20.70874 | 1.018080 / 1.027555 | −0.453 | 536.3236 | 6 |
| cam polyline 0.0125 | 511.5696 | 19.49653 | 536.3177 | 20.70867 | 1.018080 / 1.027555 | −0.388 | 536.3236 | 6 |
| cam polyline 0.00625 | 511.5696 | 19.49653 | 536.3176 | 20.70867 | 1.018080 / 1.027555 | −0.388 | 536.3235 | 6 |

The exact solves hold to 6–7 significant figures. Linear interpolation in the 0.5 mm list gives a value 0.006 N high at −185.440 (0.0005 N at 0.125 mm). W − ΔU grows by 0.4 mJ at finer steps for the reason given in section 4: the first solved point moves from 2.10 to 2.35 mm.

### 8.6 Not modelled at these positions

- At the latched position the nut holds the string, but draw_force still wraps it on the two hook pins at y ±5.352. The width of the nut's own string contact is not modelled. The cycle contract flags the same thing.
- The seat offset (TRIG-13, open) and the string diameter. With latch_contact's seat the over-travel is 1.797 mm past full draw; with the handoff's it is 2.677 mm.
- Hand force at the lever beyond rear pin −180.843 (outside carriage_statics' range).
- The −y side (audit STR-01.1 O2), string stretch and 3D effects, as in STR-01.
