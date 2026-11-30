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
