# Strings and limbs: baseline of today's target build (STR-01)

2026-11-30. Twin preset `frozen_2026_11_29`, snapshot `2026-11-29_baseline`, solver `draw_force` 1.0.0.
Every number here is `simulated` unless marked otherwise. E is `assumed` (35 GPa, range 30–40, fix #33 hang test pending); every force scales exactly with E·I, every position and strain does not.

Reproduce (repo root; 116 s alone on the PC in audit STR-01.1, longer when Winder is shared):

```
python -m px2_twin.sims.string_opt.baseline --handoff "<OneDrive PX2>/Handoff_2026-11-29"
python -m pytest -q px2_twin/sims/string_opt
```

Outputs: `docs/strings/baseline_metrics.json` (all metrics, E sweep, convergence, cross-checks), `docs/strings/baseline_curve_E35.csv` (the curve, 288 solved points plus brace). Since STR-06 the runner prints its run time instead of writing `runtime_s` into the JSON (audit STR-01.1 O8), so a rerun regenerates both files byte-identical.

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

Note added by STR-09 (2026-12-01): what sections 1 to 7 call the "hook pin" at y ±5.352 is the kink of the CAD Load string of 2026-11-29, not a pin, and "at the nut" means on that kink. Every number of sections 1 to 7 is on it and is unchanged. The carriage hooks and today's nut bend the string elsewhere; section 8 gives the values on each.

Load and Preload strings are not mixed: both lengths come from the Load configuration.

## 2. Metric definitions

Implemented in `px2_twin/sims/string_opt/metrics.py` (`curve_metrics`). Each is computed from the full solution at every hook position.

| Metric | Definition |
|---|---|
| Stroke | brace string x − full-draw string x |
| Stored energy ΔU | U(full) − U(brace); U = Σ sides ∫ M²/(2EI) ds |
| Work on hook W | ∫ F_hook d(draw), trapezoid over the solved points |
| **Fill factor** | ΔU / (F_peak × stroke) = mean hook force / peak. Linear spring 0.5, constant force 1.0 (both tested) |
| Peak strain | max over stroke of (t/2)·\|M\|max/(EI_single). **Bending only**: it leaves out the membrane strain of the column force along the limb, which adds **+0.0092 %** on the compression face at full draw (1.0004 → 1.0096 %; 614.9 N at the clamp on 2 × 95.7 mm²). Audit STR-01.1 O1; since STR-09 `draw_force` gives both (`strain_pct` bending, `strain_total_pct` with the membrane term, section 8) |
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
| — direction in B, **+Y cam** (LeftCam); the −Y cam is the mirror, **+158.9°** | −158.9° | −158.9° | −158.9° | yes |
| — axial (compression) / transverse | 488 / 208 N | **569 / 243 N** | 650 / 277 N | no |
| — column angle | 23.1° | 23.1° | 23.1° | yes |
| Axle load, brace (column angle) | 35 N (52.5°) | 41 N | 47 N | |
| Axial / Euler cantilever load π²EI/(2L)² | 0.57 | 0.57 | 0.57 | yes |

Forces scale with E to 1 × 10⁻⁶ (tested). The curve is monotonic: no let-off, the peak is at the nut.

Reading the table:
- **Fill factor 0.2625.** The mean draw force is 26 % of the peak. A linear spring would be 0.50. At the same peak and stroke, 41 J stored needs a fill factor of 41/(0.517 × 145.6) = 0.545, i.e. better than linear. Whether the fill factor alone, with the 145.6 mm stroke and 517 N, can reach 41 J (assumed target) is the open question for STR-02: 0.545 is above a linear spring's 0.50, which makes it unlikely with frozen cams, but that is an inference, not a simulated result (audit STR-01.1 O6). STR-02 (submitted, not audited at the time of STR-06) reports a best fill factor of 0.351.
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
| — ΔU | 19.762 J | 19.758 J | 4 mJ: **the handoff file's energy quadrature**, not the twin (traced by audit STR-01.1 O4). An independent DOP853 elastica at rtol 10⁻¹² gives U_full 20.047806 / U_brace 0.285387 J, ΔU **19.76242 J**; twin 20.047812 / 0.285410, ΔU 19.76240 J (19.76242 at quarter steps); handoff file 20.04546 / 0.28746, ΔU **19.75800 J** |
| CAD Load strings, 25 mm, E 40 (`cad_baseline`) | 1053.5 N, 44.41 J, 1.190 %, 147.4 mm, 95.7°, brace Tp 62.1 N | handoff 3.1: 1054 N, 44.4 J, 1.19 %, 147.4 mm, 95.7°, 62 N | match |
| Fill factor of that case | 0.286 | handoff "≈ 0.29" | match |

The handoff code and the twin share the physics and were ported from one another, so the first line checks the port, not the physics. The physics checks are the work–energy balance (section 4), the Preload/Load CAD pose reproduction recorded in the handoff (3.1), and the limiting cases in the tests.

## 6. Things found while doing this

1. **Section of a ripped strip.** `scaled_25mm` takes 0.8 × I of the 25 mm stadium = 191.2 mm⁴. A 25 mm stadium ripped to 20 mm is not that section:
   - one edge ripped (17.5 flat + one R2.5 end): 197.6 mm⁴, **+3.4 %** force. Closed form I = (w − t/2)·t³/12 + π·t⁴/128 (overall width w; corrected by STR-06: the form first written here, (w − 2.5)·t³/12 + π·t⁴/128, is the same at t 5 but describes a strip of width w − 2.5 + t/2 at other t, e.g. 346.81 instead of 337.81 mm⁴ at 20 × 6). The code is `px2_twin.core.sections` (CORE-08, merged; `docs/core/sections.md`), which `draw_force` now uses for every mode (section 9);
   - both rounded ends ripped off (centre 20 mm, rectangular): 208.3 mm⁴, **+9.0 %** force.
   At E 40 those give 611 N and 644 N at the nut, past the 600 N overload. Which rip Gabriel makes matters as much as the E uncertainty. Positions and strain are unchanged (strain uses t/2 and I consistently). The frozen preset is not touched. `section_mode` lives in `core/schema.py` (CORE lane); a request has been filed for a one-edge-ripped mode, and STR-02 carries the section as a variable.
2. **Fix #34 scaling is low for the cable.** "Scale the 1054 N case by 0.49" gives Ts 343 N (0.49 × 700.2); the solved value is 360.1 N (+5 %). Two causes (audit STR-01.1 O5): **2.7 %** is the lever ratio (1.3632 here against 1.3275, Ts/Tp at full draw), **2.2 %** is the string angle at the hook, which makes Tp scale by 264.17/527.48 = 0.5008, not 0.4907. Size the cable on **412 N** (E 40) and the primary on **302 N** per half, before any safety factor.
3. **The brace-slack check only looked at the primary.** The rule is "brace tension goes negative = slack" for either string. Added check `draw_brace_cable_tension` (Ts > 0) to `draw_force`; it passes on both presets (25.0 N and 80.4 N). Tightening only.
4. **Peak = full draw.** The curve has no maximum before the nut; all force sizing happens at the latch.

## 7. Interfaces for STR-02/03/04

- `from px2_twin.sims.string_opt.metrics import run_metrics, curve_metrics, with_overrides, with_solver`
- `run_metrics(with_overrides(load_preset("frozen_2026_11_29"), delta_Lp_mm=..., delta_Ls_mm=..., secondary_post_B=(x, y), limb_width_mm=..., E_GPa=...), load_snapshot())` returns `(DrawForceOutput, CurveMetrics)`. One run: about 2–4 s on Winder.
- `CurveMetrics.slack` is True when either brace tension ≤ 0: discard those combinations.
- Run at E 35 only and scale forces by E/35; positions, strain, fill factor and cam rotation are E-free (tested to 10⁻⁶).

## 8. Full draw, latched, rear stop (STR-09, reworked after audit STR-09.1)

2026-12-01. Same preset and snapshot as above; `draw_force` 1.1.0 (outputs added, `points` unchanged). Every number is `simulated`. E is `assumed` (30–40 GPa), so is the 120° cam limit, and so is where the string bears on the hook plates (8.1.2).

Reproduce (repo root, about 5 min on Winder, one process):

```
python -m px2_twin.sims.string_opt.positions
python -m pytest -q px2_twin/sims/string_opt/test_positions.py
```

Outputs: `docs/strings/positions_metrics.json` (holders, positions, E sweep, limit table, energy, convergence), `docs/strings/overtravel_curve_E35.csv` (the over-travel on the hooks) and `docs/strings/nut_hold_curve_E35.csv` (the string on the nut around the latched position).

### 8.0 What was wrong in the first issue, and what it changes

The first issue solved all three positions with the primary string bent on an R 1.5 arc centred at y ±5.352 and called that "the two Ø3 hook pins". It is not a pin. **y 5.352 is the kink of the CAD Load string as drawn on 2026-11-29** (corner at a face at 5.25 plus one string radius): a string-on-the-nut pose of that day's CAD, with the carriage stowed. The handoff calls it "the hook pin", and STR-01 inherited the name. The string length of every draw-force number is measured in that pose, which is why it stays in the model. But no part of the frozen build bends the string there:

- on the **carriage hooks** (cocking, rear stop) the string is in the hook plates `PlateSliderV3` / `_M`, |y| 8.1 to 10.0;
- on the **nut** (latched, the shot) it turns at the NutV2 side face: kink arc centre y 3.5236 in today's CAD (face 3.4), about 3.37 for the frozen design's 6.5 mm nut.

The same string on a wider holder has more of its length lying across the bow, so less is left for the cams: the cams are wound further and everything rises at the same string x. Sensitivity at E 35, between the hook faces: **+14.1 N per mm of kink y at full-draw x, +14.7 N/mm at the rear stop**; strain +0.0072 percentage points per mm; cam rotation +1.1° per mm.

| Holder (kink y), E 35 | Full-draw x −183.643 | Latched x −183.126 | Rear stop −185.440 | Rear stop −186.320 | Strain at −185.440, bend / +membrane % | Cam rot. at −186.320 |
|---|---|---|---|---|---|---|
| nut, frozen design (3.3736, derived) | 494.0 N, 18.962 J | 488.9 N, 18.708 J | 512.4 N, 19.866 J | 521.6 N, 20.321 J | 1.0041 / 1.0132 | 86.83° |
| **nut, as built (3.5236, CAD)** | 495.7 N, 19.020 J | **490.5 N, 18.766 J** | 514.1 N, 19.928 J | 523.4 N, 20.384 J | 1.0051 / 1.0143 | 86.98° |
| CAD Load kink 2026-11-29 (5.352) = `points`, first issue | 517.0 N, 19.762 J | 511.6 N, 19.497 J | 536.3 N, 20.709 J | 546.0 N, 21.185 J | 1.0181 / 1.0276 | 88.81° |
| hooks, inner face (8.1, assumed) | 552.1 N, 20.977 J | 546.2 N, 20.693 J | **572.9 N**, 21.987 J | 583.4 N, 22.496 J | 1.0378 / 1.0478 | 91.73° |
| hooks, middle (9.05, assumed) | 565.2 N, 21.427 J | 559.2 N, 21.137 J | 586.6 N, 22.462 J | 597.0 N, 22.983 J | 1.0446 / 1.0549 | 92.79° |
| **hooks, outer face (10.0, assumed)** | 578.8 N, 21.895 J | 572.6 N, 21.597 J | **600.8 N**, 22.955 J | **611.3 N**, 23.488 J | 1.0515 / 1.0619 | 93.88° |

Energies are limb energy above brace. Bold cells are states of the build; the others show what each holder would give at a position it does not hold the string at. The first-issue row is kept for comparison only.

What this changes, at E 35:
- **Rear stop, on the hooks: 572.9 to 600.8 N** (583.4 to 611.3 N with the hx seat), not 536.3 (546.0). 37 to 65 N higher.
- **Latched, on the nut: 490.5 N and 18.766 J**, not 511.6 N and 19.497 J. 0.731 J (3.7 %) less for the shot.
- **The hooks already carry 552 to 579 N when the string passes full-draw x**, against the 517.0 N of `points`. The "517 N" of the target build is a number of the 2026-11-29 CAD kink. With this string, neither the hooks nor the nut see it: the hooks see more over the whole end of the draw, the nut sees less.

### 8.1 Definitions

#### 8.1.1 String x in each sim

| Sim | Field | Reference point | Value used here |
|---|---|---|---|
| draw_force | `string_x_B` = `pin_x_B` − 1.5 | Where the centreline of the primary string crosses the centre plane y = 0. `pin_x_B` is the x of the kink arc centre (the face the string bears on, for a Ø3 string); the string runs straight along y between the two kinks. Full draw is the CAD Load pose, kink arc centre −182.143, string −183.643 (as-built snapshot `strings.anchors.primary.on_centreline_at_nut_B` −183.6434). | full draw −183.643 |
| latch_contact | frame `string_B` | Centre of the string, modelled in XZ as a circle of r 1.5 and carried at a seat offset from the rear pin: rear pin + (−1.920, 18.807) at the rear stop (snapshot `step_string_B − step_pin_lower_B` = (−1.914, 18.76)). | latched −183.126 (last pull_away frame, holder `nut`); rear stop −185.440 (rear_stop frame, rear pin −183.520) |
| carriage_statics (and the cycle contract's draw segment) | seat = rear pin + (`hx`, `zs`) | Hook seat, handoff C(−2.8, 19.5). | rear stop −183.520 − 2.800 = −186.320 |

All positions are on one definition of x: string centre x in B. Two things are not settled and are not resolved here. (a) The rear-stop string x = rear pin + seat dx, and the two sims carry seat dx −1.920 and −2.800 (TRIG-13, **open**). Both are solved; −185.440 is the one the task names. Audit STR-09.1 O2 adds that latch_contact with the handoff seat would itself put the string at −185.498, so −186.320 is a bound, not a prediction. (b) The latched x depends on the nut pivot height (TRIG-14): −183.126 on the frozen preset, −182.058 with the pivot at the CAD bore z 16.0 (`frozen_cad_nut_z16`, read from a live latch_contact run; audit O1). `positions.latch_positions` reads all of these from live runs.

#### 8.1.2 Where the string bends: the holder

`draw_force` models the primary string of one half as: straight along y from the centre plane to the kink, an R 1.5 arc (string centreline round the holder's edge), the span to the cam, the wrap on the cam track. "Kink y" is the y of the arc centre. It is now an input of the solve (`DrawForceSim.solve_at_string_x(design, cad, xs, kink_y=...)`); the string lengths never change with it.

| Holder | Kink y | Provenance | Holds the string |
|---|---|---|---|
| CAD Load kink | 5.352 | CAD of 2026-11-29 (handoff read) | never, in the frozen build. Defines the string length. `points` |
| nut, as built | 3.5236 | CAD: `2026-12-01_asbuilt.json` `strings.anchors.primary.kink_arc` (corner at NutV2 face 3.4 + 1.5, R 1.5) | latched, shot |
| nut, frozen design | 3.3736 | derived: same construction on a face at 3.25 (handoff 3.4, "about 6.5 wide") | latched, if the nut is narrowed as designed |
| hooks, inner / middle / outer | 8.1 / 9.05 / 10.0 | **assumed**: faces of `plates_sliders.plate_y_band`. The edge the string bears on and its break are not read from the CAD (CAD-11) | cocking, rear stop |

A string that crosses a flat-backed plate leaves it at the plate's outer edge, so my reading is that the outer face is the physical end and the inner face only a lower bound; with an edge break of radius ρ the centreline arc is larger than 1.5 and centred ρ further in, which moves the result by less than the 14.7 N/mm above times ρ. Until CAD-11 gives the edge, the hook case is a bracket and **limits are judged on the outer face** (SUP 2026-12-01 03:45).

**The string.** One string in every case: `Lp_mm` 186.496 per half in the twin's convention = the handoff's Load string 166.50 + 20 (measured in the CAD Load pose with the kink at 5.352), and the cable `Ls_mm` 165.020. A test rebuilds the half length in closed form from each solved state (straight + arc + span + wrap) and finds 186.496 within 0.002 mm on every holder. Brace is the same in every case (no holder there): x −38.047, U 0.2854 J. The CAD string of today is 164.81 per half, 1.69 shorter (STR-11): not used here; a shorter string raises every force further.

### 8.2 What `draw_force` now gives

- `points`, `peak_hook_N`, `stored_energy_J`, `stroke_mm`, `cam_rotation_deg` and the checks: unchanged, bit-identical to STR-01 (tested against `baseline_curve_E35.csv`; whole output compared field by field at the STR-01 commit and now on `frozen_2026_11_29`, `cad_baseline`, `asbuilt_2026_11_30` and `frozen_cad_nut_z16`, new keys stripped: identical). They are on the CAD Load kink; `kink_y_B` on the output and on every point says so. carriage_statics and latch_contact read `points` and do not move.
- `overtravel_points`: **the string on the hooks** (kink at the outer face of `plate_y_band`, `overtravel_kink_y_B` 10.0), from full-draw string x to `overtravel_end_string_x_B` = `carriage.rear_stop_x_B` + min(`carriage.hx`, latch_contact's seat dx) = **−186.320**, in `draw_step_mm` steps. Its first entry is the hook-held state at full-draw x (578.8 N), which is not `points[-1]` (517.0 N): the two lists are on different holders and must not be joined into one curve. `overtravel_note` states the end and the kink y, or why the list is empty (audit O6).
- `strain_total_pct` and `axial_clamp_N` on every point and on the brace: bending plus membrane strain, the max over the limb of |M|·(t/2)/(EI) + |N|/(EA), with N = −F·t(s) the column force (audit STR-01.1 O1). `strain_pct` stays bending only. A uses the same section model as I (`scaled_25mm`: 0.8 × (20·5 + π·2.5²) = 95.7 mm² per limb).
- `solve_at_string_x(design, cad, xs, kink_y=None)`: the whole system solved exactly at given string x. With `kink_y` the whole run (sweep from brace, over-travel, probes) is on that holder. The engine does not call it.
- `design_sections` and the cache slice now name what the sim reads (`carriage.hx`, `carriage.rear_stop_x_B`, `plates_sliders.plate_y_band`; audit O5).

No check was added or changed. The over-travel values are reported, not checked. The scorecard's `draw_strain` still reads the full-draw 1.000 % (audit O4; SUP gave the rear-stop strain row to STR-12).

### 8.3 Values at the three positions

Each position with the holder that has the string there. Full draw is the CAD Load pose that fixes the string length; it is the bit-identical STR-01 column.

| Quantity | Full draw x, CAD Load kink (y 5.352) | **Latched, on the nut (y 3.524)** | **Rear stop −185.440, hooks inner — outer** | Rear stop hx seat −186.320, hooks inner — outer |
|---|---|---|---|---|
| String x (mm) | −183.643 | −183.126 | −185.440 | −186.320 |
| Draw from brace (mm) | 145.596 | 145.079 | 147.393 | 148.273 |
| Holder force E 30 / **35** / 40 (N) | 443.2 / **517.0** / 590.9 | 420.5 / **490.5** / 560.6 | 491.1 / **572.9** / 654.8 — 515.0 / **600.8** / 686.6 | 500.0 / **583.4** / 666.7 — 523.9 / **611.3** / 698.6 |
| Limb energy above brace E 30 / **35** / 40 (J) | 16.939 / **19.762** / 22.586 | 16.085 / **18.766** / 21.446 | 18.846 / **21.987** / 25.129 — 19.675 / **22.955** / 26.234 | 19.282 / **22.496** / 25.710 — 20.133 / **23.488** / 26.843 |
| Peak strain, bending (%) | 1.0004 | 0.9823 | 1.0378 — 1.0515 | 1.0464 — 1.0600 |
| Peak strain, bending + membrane (%) | 1.0096 | 0.9911 | 1.0478 — 1.0619 | 1.0566 — 1.0706 |
| Column force at the clamp, 2 limbs, E 35 (N) | 614.9 | 587.5 | 672.4 — 701.1 | 682.9 — 712.2 |
| Tp per primary half E 30 / **35** / 40 (N) | 226.4 / **264.2** / 301.9 | 216.2 / **252.2** / 288.3 | 248.5 / **289.9** / 331.4 — 259.6 / **302.9** / 346.1 | 252.8 / **294.9** / 337.0 — 263.9 / **307.8** / 351.8 |
| Ts per cable E 30 / **35** / 40 (N) | 308.7 / **360.1** / 411.6 | 295.6 / **344.9** / 394.1 | 335.8 / **391.8** / 447.8 — 349.8 / **408.1** / 466.4 | 340.5 / **397.2** / 454.0 — 355.1 / **414.2** / 473.4 |
| Axle load, one cam E 30 / **35** / 40 (N) | 530.1 / **618.4** / 706.8 | 507.5 / **592.1** / 676.7 | 577.7 / **674.0** / 770.3 — 601.7 / **702.0** / 802.3 | 586.5 / **684.3** / 782.0 — 611.1 / **712.9** / 814.8 |
| — column angle (E-free) | 23.1° | 23.7° | 21.9° — 21.3° | 21.8° — 21.2° |
| Cam rotation from brace (margin to 120°) | 85.52° (34.5°) | 83.14° (36.9°) | 90.61° (29.4°) — 92.73° (27.3°) | 91.73° (28.3°) — 93.88° (26.1°) |
| String leaves the cam on | R6 corner, 177.31° | R6 corner, 176.53° | R6 corner, 179.40° — 179.94° | flat — R33 arc |

Forces scale with E to 6 × 10⁻¹³ and the strains are identical across E (`E_scaling_rear_stop_hook_outer`). Positions, strains and cam rotation are E-free. On the hooks the slope up to the rear stop is 12.4 N/mm at E 35 (outer face); the curve is still rising at the rear stop, so the over-travel peak sits at the rear stop.

**The cam track changes segment inside the over-travel** (audit O3). The primary string peels off the R6 corner as the cam winds; the corner meets the flat at 180°. On the hooks at the outer face the tangent point is at 179.94° at −185.440, on the flat by −185.643 and on the R33 arc from −186.143. From there the slope drops from 12.4 to 11.7 N/mm (E 35): the force keeps rising, more slowly. The solver follows it, and the values hold under step halving (8.6). On the nut and on the CAD Load kink the string stays on the corner over the whole range. Whether the real groove is cut as the twin's track there is CAD-11's read (request CAD-1796092216).

### 8.4 Values above a limit

The limits are the ones the task gives: 517 N nominal and 600 N overload at the carriage hook (North Star §4), 1.0 % strain (North Star default) and 120° cam rotation (assumed). Nothing is fixed here and no limit, check or threshold is changed. Both limits on force are tested at every row (case law B5). The bracket is the hook plates' inner and outer face; judge on the outer.

| On the hooks | E 30 | E 35 | E 40 | E at which 517 N is reached | E at which 600 N is reached |
|---|---|---|---|---|---|
| Hook force, rear stop −185.440, inner face (N; over 517 / over 600) | 491.1 (under both) | 572.9 (**+55.9** / under) | 654.8 (**+137.8 / +54.8**) | 31.58 | 36.65 |
| Hook force, rear stop −185.440, **outer face** | 515.0 (under both, by 2.0) | 600.8 (**+83.8 / +0.8**) | 686.6 (**+169.6 / +86.6**) | **30.12** | **34.95** |
| Hook force, rear stop −186.320 (hx seat), inner face | 500.0 (under both) | 583.4 (**+66.4** / under) | 666.7 (**+149.7 / +66.7**) | 31.02 | 36.00 |
| Hook force, rear stop −186.320 (hx seat), **outer face** | 523.9 (**+6.9** / under) | 611.3 (**+94.3 / +11.3**) | 698.6 (**+181.6 / +98.6**) | **29.60** | **34.35** |
| Hook force passing full-draw x −183.643, inner face | 473.2 (under both) | 552.1 (**+35.1** / under) | 631.0 (**+114.0 / +31.0**) | 32.78 | 38.04 |
| Hook force passing full-draw x −183.643, outer face | 496.1 (under both) | 578.8 (**+61.8** / under) | 661.5 (**+144.5 / +61.5**) | 31.26 | 36.28 |
| Strain vs 1.0 %, rear stop −185.440, inner — outer | bending **1.0378 — 1.0515**; with membrane **1.0478 — 1.0619** | same | same | | |
| Strain vs 1.0 %, rear stop −186.320, inner — outer | bending **1.0464 — 1.0600**; with membrane **1.0566 — 1.0706** | same | same | | |
| Cam rotation vs 120°, −185.440 / −186.320 | 90.61° — 92.73° / 91.73° — 93.88°, under | same | same | | |

On the nut at the latched position (the load the nut, sear and trigger hold): 420.5 / 490.5 / 560.6 N at E 30 / 35 / 40 as built (419.0 / 488.9 / 558.7 N on the frozen-design nut), strain 0.9823 % bending and 0.9911 % with membrane. That is over 517 N at E 40 only (+43.6 N) and under 600 N across the range; 517 N is reached at E 36.89. With the nut pivot at z 16 (latched x −182.058) the nut force is 411.4 / 480.0 / 548.5 N. `limit_table` in the JSON has all 165 rows (86 over).

What the table says:
- **The frozen build does not stay under the 600 N overload at the rear stop at the nominal E.** On the outer face the hook force is 600.8 N at E 35 with latch_contact's seat and 611.3 N with the handoff seat; the 600 N line is crossed at E 34.95 and 34.35. On the inner face it is crossed at E 36.65 and 36.00. The first issue said E 39.15 and 38.46; that was on the wrong holder. At E 40 the overload is exceeded by 55 to 99 N.
- **The 517 N nominal is exceeded at the rear stop for every E above 29.6 to 31.6**, by 56 to 94 N at E 35. The hooks are over it before the rear stop too: 552 to 579 N at full-draw x.
- **Strain at the rear stop is 1.038 to 1.060 % bending, 1.048 to 1.071 % with the membrane term**, once per cycle during cocking, against the 1.0 % default. STR-05's fatigue limit is the measure for it.
- Cam rotation keeps 26° of margin to the assumed 120°.
- The carriage, hooks, pins and sliders were sized at 517 and 600 N. Nothing is re-sized or relaxed here: SUP 2026-12-01 03:45 has STR-03 show the pick as drawn, with the over-travel shortened, and with a re-sized carriage as a what-if; STR-04 reruns carriage statics, slider and pin bending at these forces.

### 8.5 Energy: what the shot uses and what the hand puts in

The shot starts with the string on the nut at the latched position (SUP 2026-12-01 00:45). **The number BAL uses is the limb energy above brace in that state: 18.766 J at E 35 (16.085 / 21.446 J at E 30 / 40).** The first issue's 19.497 J and STR-01's 19.762 J at full draw belong to the CAD Load kink, which holds the string in no state of this build.

| E | Shot: U(latched, on the nut) − U(brace) | Nut force there = dU/dx | Nut pivot at z 16 (latched x −182.058) | Frozen-design nut (y 3.374) | Hand work at the string, brace → rear stop −185.440, hooks inner — outer | Same, to −186.320 | Given back during pull-away (rear stop −185.440 → latched), inner — outer |
|---|---|---|---|---|---|---|---|
| 30 | 16.085 J | 420.5 N | 15.641 J | 16.035 J | 18.846 — 19.675 J | 19.282 — 20.133 J | 2.762 — 3.591 J |
| 35 | **18.766 J** | 490.5 N | 18.247 J | 18.708 J | 21.987 — 22.955 J | 22.496 — 23.488 J | 3.222 — 4.189 J |
| 40 | 21.446 J | 560.6 N | 20.854 J | 21.380 J | 25.129 — 26.234 J | 25.710 — 26.843 J | 3.682 — 4.788 J |

- **The latched x is an input, not a constant** (audit O1). It moves the shot energy by the nut force: 0.49 J per mm at E 35. −183.126 (frozen preset) gives 18.766 J; −182.058 (nut pivot at the CAD bore, TRIG-14) gives 18.247 J; the open seat question moves it by 0.007 mm (audit O1, not rerun here). BAL should read the latched x from latch_contact and take the energy from the nut-held curve: `nut_hold_curve_E35.csv` (−181 to −186 in 0.25 mm steps, forces and energies × E/35) or `solve_at_string_x(design, cad, [x], kink_y=3.5236)`.
- **The hand work is no longer a difference on one curve.** The hooks draw the string from brace to the rear stop on the hook-held curve: 21.99 to 22.95 J at E 35 at the string (work on the hooks = limb energy gain, checked in 8.6). The string then changes holder: the carriage runs forward, the string narrows from the hook plates onto the nut, and the limbs give back U(rear stop, hooks) − U(latched, nut) = **3.22 to 4.19 J** at E 35 through the hooks. Of that, 1.16 J is the 2.314 mm of travel on the nut-held curve (U_nut(−185.440) − U_nut(−183.126)) and 2.06 to 3.03 J is the change of holder at the rear stop. The first issue gave 1.212 J for the whole.
- This is work at the string, not at the lever. Slot friction and the lever ratio are carriage_statics', which stops at rear pin −180.843 and reads `points` (CAD Load kink), so its hook load over the end of the draw is 7 to 12 % low (517.0 against 552 to 579 N at full-draw x). Not changed in this task; reported for STR-04.
- The hand-over itself (string on hooks and nut at once, sliding from one kink to the other) is not modelled. Its end states are.

### 8.6 Conservation and convergence

**Work = energy, per holder.** For each holder the whole draw is solved from brace on that holder; the work on the holder (trapezoid on the list, exact probe appended) is compared with U − U_brace at E 35:

| Holder | To latched x | To rear stop −185.440 | To −186.320 |
|---|---|---|---|
| nut, as built | −0.518 mJ | −0.449 mJ | −0.420 mJ |
| hooks, inner face | −0.368 mJ | −0.274 mJ | −0.235 mJ |
| hooks, outer face | −0.286 mJ | −0.179 mJ | −0.138 mJ |

Against the STR-01 tolerance of 0.01 J all pass by a factor of 19 or more. Pointwise over the engine's hook-held over-travel, dU/d(draw) matches the mean hook force of each step to < 0.05 N (tested), across the change of track segment. The engine's over-travel (kink moved from 5.352 to 10.0 at full-draw x, then swept back) and a whole draw on the hooks from brace give the same states to 10⁻⁵ N (tested): the result does not depend on the path taken to it.

**Step halving** (E 35; exact solves at the positions):

| Variant | Latched on the nut: N | ΔU J | Rear stop −185.440, hooks outer: N | ΔU J | strain bend / total % | W − ΔU mJ | −186.320, hooks outer: N | −185.440 from the list (interp) N | Over-travel points |
|---|---|---|---|---|---|---|---|---|---|
| nominal (0.5 mm, 60 RK4, 0.025 mm cam) | 490.5360 | 18.76554 | 600.8053 | 22.95471 | 1.051473 / 1.061939 | −0.179 | 611.2679 | 600.8125 | 6 |
| draw step 0.25 | 490.5360 | 18.76554 | 600.8053 | 22.95471 | 1.051473 / 1.061939 | −0.368 | 611.2679 | 600.8065 | 11 |
| draw step 0.125 | 490.5360 | 18.76554 | 600.8053 | 22.95471 | 1.051473 / 1.061939 | −0.502 | 611.2679 | 600.8058 | 22 |
| RK4 120 | 490.5360 | 18.76550 | 600.8053 | 22.95491 | 1.051473 / 1.061939 | −0.384 | 611.2679 | 600.8125 | 6 |
| RK4 240 | 490.5360 | 18.76549 | 600.8053 | 22.95497 | 1.051473 / 1.061939 | −0.436 | 611.2679 | 600.8125 | 6 |
| cam polyline 0.0125 | 490.5359 | 18.76554 | 600.8052 | 22.95471 | 1.051473 / 1.061939 | −0.181 | 611.2679 | 600.8124 | 6 |
| cam polyline 0.00625 | 490.5359 | 18.76554 | 600.8052 | 22.95471 | 1.051473 / 1.061939 | −0.181 | 611.2679 | 600.8124 | 6 |
| all three ×2 coarser (1.0 / 30 / 0.05) | 490.5361 | 18.76569 | 600.8057 | 22.95389 | 1.051474 / 1.061939 | +1.693 | 611.2678 | 600.8245 | 3 |
| all three halved | 490.5359 | 18.76550 | 600.8052 | 22.95491 | 1.051473 / 1.061939 | −0.574 | 611.2679 | 600.8064 | 11 |
| all three quartered | 490.5359 | 18.76549 | 600.8052 | 22.95497 | 1.051473 / 1.061939 | −0.760 | 611.2679 | 600.8056 | 22 |

The exact solves hold to 6 significant figures over a factor 8 in every step, taken one at a time and all together, in both directions (ΔU at the rear stop moves by 0.26 mJ with the RK4 count, up; the force by 0.0001 N, down). The 600 N overload is exceeded by 0.8 N at the nominal E on the outer face at −185.440, which is far inside the uncertainty of E and of the bearing edge and far outside the solver's: the result there is "on the line", not "over" or "under". Linear interpolation in the 0.5 mm list is 0.007 N high at −185.440. W − ΔU settles near −0.8 mJ at fine steps for the reason given in section 4: the first 2 mm of the draw are not in the trapezoid.

### 8.7 Not modelled at these positions

- The edge of the hook plates the string bears on, and its break: assumed as the band 8.1 to 10.0 (CAD-11 reads it). The numbers on the hooks are a bracket.
- The hand-over from hooks to nut during pull-away (two kinks at once, sliding). Only its two end states.
- The shot itself: after release the string is held by the bolt nock (kink near y 0), neither by the nut nor at y 5.352. The energy at release, U(latched on the nut) − U(brace), does not depend on that; the force along the power stroke does (about 12 N per mm of kink y at E 35 near full draw). Not computed: the nock width is not in the twin. BAL has been told.
- The CAD string of today, 164.81 per half (STR-11). Every number here is on the handoff string 166.50 + 20.
- The seat offset (TRIG-13, open), the nut pivot height (TRIG-14) and the string diameter in XZ. Both seats and both latched x are solved.
- String and cable stretch, the serving's thickness on the R 1.5 arc, friction at the kink, the −y side (audit STR-01.1 O2), 3D effects.
- Hand force at the lever beyond rear pin −180.843, and with the hook-held force (carriage_statics, unchanged).
- Interference of limbs, cams and strings at the over-travel pose (cams 5 to 8° past the CAD Load pose on the hooks): nobody has that pose in the CAD (SUP put a line on CAD-04).
- Whether the cam's primary groove exists where the string lies at the rear stop (on the flat and the R33 arc on the hooks): CAD-11.

## 9. Baseline per section mode (STR-06)

2026-12-01. Same preset (`frozen_2026_11_29`: 4 limbs 20 × 5 mm, Load strings, `delta_Lp` +20), same snapshot, `draw_force` 1.1.1. Only `section_mode` changes. Every number is `simulated`; E is `assumed` (30–40 GPa); which rip Gabriel makes is `assumed` (that is the point of the table); the hook bearing y is `assumed` (section 8.1.2). Each (mode, E) is solved, not scaled; the latched and rear-stop string x come from a live latch_contact run for each.

Reproduce (repo root, about 5 min on Winder with 3 worker processes):

```
python -m px2_twin.sims.string_opt.sections_baseline --workers 3
python -m px2_twin.sims.string_opt.sections_baseline --tables
python -m pytest -q px2_twin/sims/draw_force
```

Output: `docs/strings/sections_metrics.json` (every value below, the E sweep, the work–energy check per holder, the 288-row limit table).

### 9.1 Sections

| Mode | What Gabriel cuts | I one limb (mm⁴) | A one limb (mm²) | vs `scaled_25mm` |
|---|---|---|---|---|
| `scaled_25mm` (preset) | nothing real: 0.8 × the 25 mm stadium | 191.21 | 95.71 | — |
| `ripped_one_edge` | 25 mm stadium strip, one edge sawn off at 20 mm: 17.5 flat + one R 2.5 end | **197.63** | 97.32 | +3.36 % |
| `rectangular` | both round edges sawn off, 20 mm from the middle | 208.33 | 100.00 | +8.95 % |

I = (w − t/2)·t³/12 + π·t⁴/128 for the one-edge rip, from `px2_twin.core.sections.limb_second_moment` (CORE-08, merged; `docs/core/sections.md`). `draw_force` now takes I from that function for every mode (`_compute_I` is a call to it). The area for the membrane strain is (w − t/2)·t + π·t²/8 (`_compute_A`). Tested in `px2_twin/sims/draw_force/test_sections_ripped.py`: the closed form, the mean of stadium and rectangular, and a strip integration of the section over the thickness (scipy quad on the width at each height; independent of the closed form and of CORE's Green's-theorem test) for six (w, t) pairs, I and A to 10⁻⁹; out-of-range widths raise.

### 9.2 Values

Positions and bending strain depend on neither E nor I (forces scale with E·I): stroke 145.596 mm and cam rotation 85.52° in every mode. The membrane term differs slightly because A grows less than I.

| Quantity | E | `scaled_25mm` (I 191.21) | `ripped_one_edge` (I 197.63) | `rectangular` (I 208.33) |
|---|---|---|---|---|
| Peak hook, full draw, CAD Load kink (N) = STR-01 "at the nut" | 30 | 443.2 | 458.0 | 482.8 |
| Peak hook, full draw, CAD Load kink (N) = STR-01 "at the nut" | 35 | 517.0 | 534.4 | 563.3 |
| Peak hook, full draw, CAD Load kink (N) = STR-01 "at the nut" | 40 | 590.9 | 610.7 | 643.8 |
| Stored energy above brace, full draw (J) | 30 | 16.939 | 17.508 | 18.456 |
| Stored energy above brace, full draw (J) | 35 | 19.762 | 20.426 | 21.532 |
| Stored energy above brace, full draw (J) | 40 | 22.586 | 23.344 | 24.608 |
| Peak strain, full draw, bending / + membrane (%) | 30 | 1.0004 / 1.0096 | 1.0004 / 1.0097 | 1.0004 / 1.0100 |
| Peak strain, full draw, bending / + membrane (%) | 35 | 1.0004 / 1.0096 | 1.0004 / 1.0097 | 1.0004 / 1.0100 |
| Peak strain, full draw, bending / + membrane (%) | 40 | 1.0004 / 1.0096 | 1.0004 / 1.0097 | 1.0004 / 1.0100 |
| Latched, on the nut as built: nut force (N) | 30 | 420.5 | 434.7 | 458.2 |
| Latched, on the nut as built: nut force (N) | 35 | 490.6 | 507.1 | 534.6 |
| Latched, on the nut as built: nut force (N) | 40 | 560.7 | 579.5 | 610.9 |
| Latched, on the nut: energy for the shot (J) | 30 | 16.089 | 16.629 | 17.529 |
| Latched, on the nut: energy for the shot (J) | 35 | 18.770 | 19.400 | 20.451 |
| Latched, on the nut: energy for the shot (J) | 40 | 21.451 | 22.172 | 23.372 |
| Latched, on the nut: strain bending / + membrane (%) | 30 | 0.9824 / 0.9912 | 0.9824 / 0.9913 | 0.9824 / 0.9916 |
| Latched, on the nut: strain bending / + membrane (%) | 35 | 0.9824 / 0.9912 | 0.9824 / 0.9913 | 0.9824 / 0.9916 |
| Latched, on the nut: strain bending / + membrane (%) | 40 | 0.9824 / 0.9912 | 0.9824 / 0.9913 | 0.9824 / 0.9916 |
| Hooks passing full-draw x, inner — outer face (N) | 30 | 473.2 — 496.1 | 489.1 — 512.8 | 515.6 — 540.5 |
| Hooks passing full-draw x, inner — outer face (N) | 35 | 552.1 — 578.8 | 570.6 — 598.2 | 601.5 — 630.6 |
| Hooks passing full-draw x, inner — outer face (N) | 40 | 631.0 — 661.5 | 652.1 — 683.7 | 687.5 — 720.7 |
| Rear stop (latch seat), hooks inner — outer (N) | 30 | 491.1 — 515.0 | 507.6 — 532.3 | 535.0 — 561.1 |
| Rear stop (latch seat), hooks inner — outer (N) | 35 | 572.9 — 600.8 | 592.1 — 621.0 | 624.2 — 654.6 |
| Rear stop (latch seat), hooks inner — outer (N) | 40 | 654.8 — 686.6 | 676.7 — 709.7 | 713.4 — 748.1 |
| Rear stop (latch seat), hooks inner — outer (J) | 30 | 18.846 — 19.675 | 19.479 — 20.336 | 20.534 — 21.437 |
| Rear stop (latch seat), hooks inner — outer (J) | 35 | 21.987 — 22.955 | 22.726 — 23.726 | 23.956 — 25.010 |
| Rear stop (latch seat), hooks inner — outer (J) | 40 | 25.129 — 26.234 | 25.972 — 27.115 | 27.379 — 28.583 |
| Rear stop (latch seat), strain bending / + membrane, outer (%) | 30 | 1.0515 / 1.0619 | 1.0515 / 1.0621 | 1.0515 / 1.0624 |
| Rear stop (latch seat), strain bending / + membrane, outer (%) | 35 | 1.0515 / 1.0619 | 1.0515 / 1.0621 | 1.0515 / 1.0624 |
| Rear stop (latch seat), strain bending / + membrane, outer (%) | 40 | 1.0515 / 1.0619 | 1.0515 / 1.0621 | 1.0515 / 1.0624 |
| Rear stop (hx seat), hooks inner — outer (N) | 30 | 500.0 — 523.9 | 516.8 — 541.5 | 544.8 — 570.9 |
| Rear stop (hx seat), hooks inner — outer (N) | 35 | 583.4 — 611.3 | 603.0 — 631.8 | 635.6 — 666.0 |
| Rear stop (hx seat), hooks inner — outer (N) | 40 | 666.7 — 698.6 | 689.1 — 722.1 | 726.4 — 761.2 |
| Rear stop (hx seat), strain bending / + membrane, outer (%) | 30 | 1.0600 / 1.0706 | 1.0600 / 1.0708 | 1.0600 / 1.0710 |
| Rear stop (hx seat), strain bending / + membrane, outer (%) | 35 | 1.0600 / 1.0706 | 1.0600 / 1.0708 | 1.0600 / 1.0710 |
| Rear stop (hx seat), strain bending / + membrane, outer (%) | 40 | 1.0600 / 1.0706 | 1.0600 / 1.0708 | 1.0600 / 1.0710 |

E at which a force limit is reached (forces scale exactly with E; from the E 35 solution):

| Holder, position | `scaled_25mm`: 517 / 600 N | `ripped_one_edge`: 517 / 600 N | `rectangular`: 517 / 600 N |
|---|---|---|---|
| CAD Load kink, full draw (STR-01 "at the nut") | 35.00 / 40.62 | 33.86 / 39.30 | 32.12 / 37.28 |
| nut as built, latched | 36.88 / 42.80 | 35.68 / 41.41 | 33.85 / 39.28 |
| hooks inner, passing full-draw x | 32.78 / 38.04 | 31.71 / 36.80 | 30.08 / 34.91 |
| hooks outer, passing full-draw x | 31.26 / 36.28 | 30.25 / 35.10 | 28.69 / 33.30 |
| hooks inner, rear stop (latch seat) | 31.58 / 36.65 | 30.56 / 35.46 | 28.99 / 33.64 |
| **hooks outer, rear stop (latch seat)** | 30.12 / **34.95** | 29.14 / **33.82** | 27.64 / **32.08** |
| hooks inner, rear stop (hx seat) | 31.02 / 36.00 | 30.01 / 34.83 | 28.47 / 33.04 |
| hooks outer, rear stop (hx seat) | 29.60 / 34.35 | 28.64 / 33.24 | 27.17 / 31.53 |

### 9.3 Every case over 517 N nominal or 600 N overload

No limit, check or threshold is changed. 86 of the 144 force rows are over a limit (24 for `scaled_25mm`, 27 for `ripped_one_edge`, 35 for `rectangular`). The `scaled_25mm` E 35 row at the CAD Load kink is 517.012 N, over 517 by 0.012 N: the inherited target, reported as it is. Strain rows (1.0 % default) are in the JSON: every row of the hooks and of the CAD Load kink is over 1.0 %, the nut rows are under (0.9824 % bending, 0.9912 to 0.9916 % with the membrane term).

| Over a force limit | mode | E | holder | position | value N | excess N |
|---|---|---|---|---|---|---|
| 517 N nominal | scaled_25mm | 30 | hook_outer | rear_stop_hx_seat | 523.9 | +6.9 |
| 517 N nominal | scaled_25mm | 35 | cad_load_kink | full_draw | 517.0 | +0.0 |
| 517 N nominal | scaled_25mm | 35 | hook_inner | full_draw | 552.1 | +35.1 |
| 517 N nominal | scaled_25mm | 35 | hook_inner | rear_stop | 572.9 | +55.9 |
| 517 N nominal | scaled_25mm | 35 | hook_inner | rear_stop_hx_seat | 583.4 | +66.4 |
| 517 N nominal | scaled_25mm | 35 | hook_outer | full_draw | 578.8 | +61.8 |
| 517 N nominal | scaled_25mm | 35 | hook_outer | rear_stop | 600.8 | +83.8 |
| 600 N overload | scaled_25mm | 35 | hook_outer | rear_stop | 600.8 | +0.8 |
| 517 N nominal | scaled_25mm | 35 | hook_outer | rear_stop_hx_seat | 611.3 | +94.3 |
| 600 N overload | scaled_25mm | 35 | hook_outer | rear_stop_hx_seat | 611.3 | +11.3 |
| 517 N nominal | scaled_25mm | 40 | cad_load_kink | full_draw | 590.9 | +73.9 |
| 517 N nominal | scaled_25mm | 40 | nut_asbuilt | latched | 560.7 | +43.7 |
| 517 N nominal | scaled_25mm | 40 | hook_inner | full_draw | 631.0 | +114.0 |
| 600 N overload | scaled_25mm | 40 | hook_inner | full_draw | 631.0 | +31.0 |
| 517 N nominal | scaled_25mm | 40 | hook_inner | rear_stop | 654.8 | +137.8 |
| 600 N overload | scaled_25mm | 40 | hook_inner | rear_stop | 654.8 | +54.8 |
| 517 N nominal | scaled_25mm | 40 | hook_inner | rear_stop_hx_seat | 666.7 | +149.7 |
| 600 N overload | scaled_25mm | 40 | hook_inner | rear_stop_hx_seat | 666.7 | +66.7 |
| 517 N nominal | scaled_25mm | 40 | hook_outer | full_draw | 661.5 | +144.5 |
| 600 N overload | scaled_25mm | 40 | hook_outer | full_draw | 661.5 | +61.5 |
| 517 N nominal | scaled_25mm | 40 | hook_outer | rear_stop | 686.6 | +169.6 |
| 600 N overload | scaled_25mm | 40 | hook_outer | rear_stop | 686.6 | +86.6 |
| 517 N nominal | scaled_25mm | 40 | hook_outer | rear_stop_hx_seat | 698.6 | +181.6 |
| 600 N overload | scaled_25mm | 40 | hook_outer | rear_stop_hx_seat | 698.6 | +98.6 |
| 517 N nominal | ripped_one_edge | 30 | hook_outer | rear_stop | 532.3 | +15.3 |
| 517 N nominal | ripped_one_edge | 30 | hook_outer | rear_stop_hx_seat | 541.5 | +24.5 |
| 517 N nominal | ripped_one_edge | 35 | cad_load_kink | full_draw | 534.4 | +17.4 |
| 517 N nominal | ripped_one_edge | 35 | hook_inner | full_draw | 570.6 | +53.6 |
| 517 N nominal | ripped_one_edge | 35 | hook_inner | rear_stop | 592.1 | +75.1 |
| 517 N nominal | ripped_one_edge | 35 | hook_inner | rear_stop_hx_seat | 603.0 | +86.0 |
| 600 N overload | ripped_one_edge | 35 | hook_inner | rear_stop_hx_seat | 603.0 | +3.0 |
| 517 N nominal | ripped_one_edge | 35 | hook_outer | full_draw | 598.2 | +81.2 |
| 517 N nominal | ripped_one_edge | 35 | hook_outer | rear_stop | 621.0 | +104.0 |
| 600 N overload | ripped_one_edge | 35 | hook_outer | rear_stop | 621.0 | +21.0 |
| 517 N nominal | ripped_one_edge | 35 | hook_outer | rear_stop_hx_seat | 631.8 | +114.8 |
| 600 N overload | ripped_one_edge | 35 | hook_outer | rear_stop_hx_seat | 631.8 | +31.8 |
| 517 N nominal | ripped_one_edge | 40 | cad_load_kink | full_draw | 610.7 | +93.7 |
| 600 N overload | ripped_one_edge | 40 | cad_load_kink | full_draw | 610.7 | +10.7 |
| 517 N nominal | ripped_one_edge | 40 | nut_asbuilt | latched | 579.5 | +62.5 |
| 517 N nominal | ripped_one_edge | 40 | hook_inner | full_draw | 652.1 | +135.1 |
| 600 N overload | ripped_one_edge | 40 | hook_inner | full_draw | 652.1 | +52.1 |
| 517 N nominal | ripped_one_edge | 40 | hook_inner | rear_stop | 676.7 | +159.7 |
| 600 N overload | ripped_one_edge | 40 | hook_inner | rear_stop | 676.7 | +76.7 |
| 517 N nominal | ripped_one_edge | 40 | hook_inner | rear_stop_hx_seat | 689.1 | +172.1 |
| 600 N overload | ripped_one_edge | 40 | hook_inner | rear_stop_hx_seat | 689.1 | +89.1 |
| 517 N nominal | ripped_one_edge | 40 | hook_outer | full_draw | 683.7 | +166.7 |
| 600 N overload | ripped_one_edge | 40 | hook_outer | full_draw | 683.7 | +83.7 |
| 517 N nominal | ripped_one_edge | 40 | hook_outer | rear_stop | 709.7 | +192.7 |
| 600 N overload | ripped_one_edge | 40 | hook_outer | rear_stop | 709.7 | +109.7 |
| 517 N nominal | ripped_one_edge | 40 | hook_outer | rear_stop_hx_seat | 722.1 | +205.1 |
| 600 N overload | ripped_one_edge | 40 | hook_outer | rear_stop_hx_seat | 722.1 | +122.1 |
| 517 N nominal | rectangular | 30 | hook_inner | rear_stop | 535.0 | +18.0 |
| 517 N nominal | rectangular | 30 | hook_inner | rear_stop_hx_seat | 544.8 | +27.8 |
| 517 N nominal | rectangular | 30 | hook_outer | full_draw | 540.5 | +23.5 |
| 517 N nominal | rectangular | 30 | hook_outer | rear_stop | 561.1 | +44.1 |
| 517 N nominal | rectangular | 30 | hook_outer | rear_stop_hx_seat | 570.9 | +53.9 |
| 517 N nominal | rectangular | 35 | cad_load_kink | full_draw | 563.3 | +46.3 |
| 517 N nominal | rectangular | 35 | nut_asbuilt | latched | 534.6 | +17.6 |
| 517 N nominal | rectangular | 35 | hook_inner | full_draw | 601.5 | +84.5 |
| 600 N overload | rectangular | 35 | hook_inner | full_draw | 601.5 | +1.5 |
| 517 N nominal | rectangular | 35 | hook_inner | rear_stop | 624.2 | +107.2 |
| 600 N overload | rectangular | 35 | hook_inner | rear_stop | 624.2 | +24.2 |
| 517 N nominal | rectangular | 35 | hook_inner | rear_stop_hx_seat | 635.6 | +118.6 |
| 600 N overload | rectangular | 35 | hook_inner | rear_stop_hx_seat | 635.6 | +35.6 |
| 517 N nominal | rectangular | 35 | hook_outer | full_draw | 630.6 | +113.6 |
| 600 N overload | rectangular | 35 | hook_outer | full_draw | 630.6 | +30.6 |
| 517 N nominal | rectangular | 35 | hook_outer | rear_stop | 654.6 | +137.6 |
| 600 N overload | rectangular | 35 | hook_outer | rear_stop | 654.6 | +54.6 |
| 517 N nominal | rectangular | 35 | hook_outer | rear_stop_hx_seat | 666.0 | +149.0 |
| 600 N overload | rectangular | 35 | hook_outer | rear_stop_hx_seat | 666.0 | +66.0 |
| 517 N nominal | rectangular | 40 | cad_load_kink | full_draw | 643.8 | +126.8 |
| 600 N overload | rectangular | 40 | cad_load_kink | full_draw | 643.8 | +43.8 |
| 517 N nominal | rectangular | 40 | nut_asbuilt | latched | 610.9 | +93.9 |
| 600 N overload | rectangular | 40 | nut_asbuilt | latched | 610.9 | +10.9 |
| 517 N nominal | rectangular | 40 | hook_inner | full_draw | 687.5 | +170.5 |
| 600 N overload | rectangular | 40 | hook_inner | full_draw | 687.5 | +87.5 |
| 517 N nominal | rectangular | 40 | hook_inner | rear_stop | 713.4 | +196.4 |
| 600 N overload | rectangular | 40 | hook_inner | rear_stop | 713.4 | +113.4 |
| 517 N nominal | rectangular | 40 | hook_inner | rear_stop_hx_seat | 726.4 | +209.4 |
| 600 N overload | rectangular | 40 | hook_inner | rear_stop_hx_seat | 726.4 | +126.4 |
| 517 N nominal | rectangular | 40 | hook_outer | full_draw | 720.7 | +203.7 |
| 600 N overload | rectangular | 40 | hook_outer | full_draw | 720.7 | +120.7 |
| 517 N nominal | rectangular | 40 | hook_outer | rear_stop | 748.1 | +231.1 |
| 600 N overload | rectangular | 40 | hook_outer | rear_stop | 748.1 | +148.1 |
| 517 N nominal | rectangular | 40 | hook_outer | rear_stop_hx_seat | 761.2 | +244.2 |
| 600 N overload | rectangular | 40 | hook_outer | rear_stop_hx_seat | 761.2 | +161.2 |

What it says:
- **A real 20 mm limb is stiffer than the preset assumes.** One edge ripped adds 3.4 % to every force and every energy, a rectangular rip 9.0 %. At E 35 on the outer hook face the rear stop sees 600.8 N (`scaled_25mm`), **621.0 N** (one edge) or **654.6 N** (rectangular); the 600 N overload is crossed at E 34.95, 33.82 and 32.08.
- **On the nut (latched, the shot)**: 507.1 N (one edge) and 534.6 N (rectangular) at E 35, against 490.6 N. Under 600 N across E 30–40 except rectangular at E 40 (610.9 N, +10.9). Over 517 N from E 35.68 (one edge) and E 33.85 (rectangular).
- **Energy for the shot** (latched on the nut, above brace, E 35): 18.770 / 19.400 / 20.451 J. The rip that gives more energy is the one that overloads first; it is the same trade as a higher E.
- Bending strain does not move with the section (1.0004 % at full draw, 1.0515 % at the rear stop on the outer face); the membrane term moves the 4th decimal.
- STR-03 must hold 600 N at E 40 with the stiffest section (SUP 2026-11-30 21:31): on the frozen build with the rectangular rip the worst row is 761.2 N (outer face, hx seat, E 40).

Change since section 8: latch_contact's latched string x is now −183.135 (TRIG-01, merged after STR-09), not −183.126. The nut-held values above are at −183.135; on `scaled_25mm` they read 490.63 N and 18.770 J at E 35 against 490.54 N and 18.766 J in section 8 (0.49 N/mm × 0.009 mm). Section 8 and `positions_metrics.json` are not regenerated here.

### 9.4 Limbs from the 30 mm strip

STR-02's best points use limbs of 21 to 29.5 mm. A rip from the 25 mm strip can only give w ≤ 22.5 (t 5) with one round edge kept; anything wider comes from the 30 mm strip. How each is sectioned (t 5, I in mm⁴):

| w | one edge ripped, from the 30 mm strip | rectangular (both edges off; w ≤ 25 from the 25 mm strip, ≤ 30 from the 30 mm) | `scaled_25mm` (what the preset would use) |
|---|---|---|---|
| 21 | 208.05 | 218.75 | 200.77 |
| 22.5 | 223.67 | 234.38 | 215.11 |
| 25 | 249.72 | 260.42 | 239.01 |
| 27.5 | 275.76 (last width with a full-thickness flat) | 286.46 | 262.91 |
| 28 / 29 / 29.5 | the rip cuts into the far round end: 280.86 / 288.73 / 290.63 (strip integration) | 291.67 / 302.08 / 307.29 | 267.70 / 277.26 / 282.04 |
| 30 | the uncut strip, 291.10 (`stadium` mode) | 312.50 | 286.82 |

- A one-edge rip from the 30 mm strip has the same closed form as from the 25 mm strip; only the valid range changes, to t/2 ≤ w ≤ 30 − t/2 = 27.5. `core.sections.ripped_one_edge_I(w, t, stock_width=30.0)` computes it.
- The schema has no stock-width field, so `section_mode = "ripped_one_edge"` in a preset always uses the 25 mm stock and **raises for w > 22.5**: `draw_force` cannot be run today with a one-edge-ripped limb of 22.5 to 27.5 mm. Request **CORE-1796104925** asks for `limbs_strings.stock_width_mm` (default 25, every preset bit-identical) and a rule for 27.5 < w < 30. Until then a wide limb from the 30 mm strip can be bracketed with `rectangular` (above) and `scaled_25mm` (below, 3.4 to 4.9 % under the one-edge rip).
- At every width `scaled_25mm` is under the real one-edge rip, by 3.4 % (w 20) to 4.9 % (w 27.5): STR-02's forces at its best points are low by that much if the limbs are ripped on one edge.

### 9.5 Code changes and bit-identity

- `draw_force/sim.py`: `_compute_I` calls `core.sections.limb_second_moment`; `_compute_A` gains `ripped_one_edge`; version 1.1.0 → 1.1.1.
- The checks `draw_brace_tension` and `draw_brace_cable_tension` are labelled `validation_level = "simulated"` whatever `E_provenance` is (SUP 2026-12-01 06:55, request STR-1796100134, audit CORE-03.1 O4): a computed force is not a measurement. The provenance of E stays in the first check's note and in CORE's per-check input map. Values, limits and pass/fail do not move. A new test pins the new label (`test_brace_tension_checks_are_simulated_whatever_E_provenance`). An unmerged test on `task/CORE-03` pins the old one; parked as `STR-06-label`, not edited.
- **Bit-identity**: `python -m px2_twin.sims.string_opt.bit_identity dump <file>` on the code before and after, then `compare`. 36 cases: the 6 presets in `data/presets` × `scaled_25mm`, `stadium`, `rectangular` × the preset's width and 20 mm. Every output field, every point and over-travel point, every check; floats compared by repr; 27 150 to 27 600 leaves per case. **Exactly two leaves differ in every case, the two labels `assumed` → `simulated`; nothing else.** Log: `docs/strings/bit_identity_STR-06.txt`. `tests/test_sections.py` (CORE) still holds `limb_second_moment == _compute_I` for the three old modes.
- Which `draw_force` checks read which calibration item (for CORE-18, request CORE-1796104919): only `limbs_strings.E_GPa`. `draw_strain` reads none (E-free); `draw_brace_tension`, `draw_brace_cable_tension` and `draw_work_energy` read E.

## 10. Hand force and carriage loads to the rear stop (STR-12)

2026-12-01, WINDER. `carriage_statics` 1.0.0 → 1.1.0, then 1.2.0 in the rework (10.8); `draw_force` 1.2.0 → 1.3.0 in the rework (`hook_points` added, every other output unchanged). Every number is `simulated` unless marked. E `assumed` 30–40 GPa; μ `assumed` 0.1 / 0.2 / 0.3; grip radius `assumed` (point on the ArmSpacer, Gabriel 2026-12-01); hook kink y: 10.0 = CAD-11 branch read (`hooks.kink_construction`, not merged), 8.1 = inner face, lower bound.

Reproduce:

```
python -m px2_twin.sims.carriage_statics.rear_stop_study        # ~6 min on WINDER; writes the two files below
python -m pytest -q px2_twin/sims/carriage_statics
```

Outputs: `docs/strings/carriage_rear_stop_metrics.json` (every case, convergence, plate), `docs/strings/carriage_rear_stop_hand_E35.csv` (hook-held curve, outer face, μ 0.2, handoff seat, both levers, brace → rear stop).

### 10.1 What changed in `carriage_statics`

- Before: it stopped at rear pin −180.843 (string at full draw −183.643). The carriage travels to the rear stop −183.520, so the last **2.677 mm** were not solved.
- Now: a second list, `overtravel_points`, from full-draw string x to the rear stop (rear pin `carriage.rear_stop_x_B`, string at rear pin + `hx` = −186.320). Same carriage/lever solve, same sample spacing (0.4876 mm on the frozen preset), last sample exactly at the rear stop. The force is draw_force's `overtravel_points`: string on the hook plates, bent at y 10.0. Its first entry, at the full-draw carriage position, therefore carries 578.8 N, not the 517.0 N of `points[-1]` (E 35). **The two lists are on different holders; do not join them.**
- New scalars: `rear_stop`, `rear_stop_string_x_B`, `rear_stop_lever_deg`, `worst_*_overtravel_*`, `jam_overtravel`, `overtravel_strain_pct` / `_total_pct`, and `hand_peak_whole_travel_N` with `hand_peak_xR_B` and `hand_peak_list`. In the first submission that peak was a max across two holders (`points` then `overtravel_points`) and read 114.0 N as-built where the cocking value is 127.1 N (audit STR-12.1 finding 1). Since the rework it is taken on the hooks only; see 10.8.
- New check rows beside the old ones, with the same limits and rules: `carriage_flank_pressure_rear_stop`, `carriage_pin_bending_rear_stop`, `carriage_hand_force_rear_stop`, `carriage_no_jam_rear_stop`, `draw_strain_rear_stop`. No rear-stop row is emitted when there is no over-travel.
- `draw_strain_rear_stop` is emitted by `carriage_statics`, not `draw_force`. In `draw_force` it would WARN on `cad_baseline` (1.258 % against the 1.2 % warn). The existing test `draw_force/test_sim.py::test_draw_force_cad_baseline` asserts that every draw_force row passes, and I may not edit it. The WARN shows on the scorecard either way. `draw_strain` (row, value, limits) is untouched.
- `lever_full_draw_angle` (request STR-1796117553): the status was always set by `usable_angle_deg` 112, but the limit and margin columns showed `max_cad_angle_deg`. They now show 112, and the note gives the 135 and its margin. The value, the status rule and both preset values are unchanged. Frozen: 140.5 / 112 / −28.5 / WARN (was 140.5 / 135 / −5.5 / WARN).
- **Bit identity** (`python -m px2_twin.sims.carriage_statics.bit_identity`, six presets in `data/presets`): 5 508 leaf values per preset, exact equality. Every field over the old range and every field of every existing row is identical, except the three display fields of `lever_full_draw_angle` above. No draw_force row changed or was added. Log: `docs/strings/bit_identity_STR-12.txt`.
- The 0.65 N at the catch (STR-04 line of 01:00) is explained. draw_force has no point at the brace: its point nearest the brace is at string x −40.143 (0.648 N), 2.1 mm behind the brace at −38.047. `carriage_statics` samples from the brace, and `np.interp` holds the edge value forward of the last point. Its first samples (draw 0 to 2.1 mm) therefore carry 0.648 N where the string force is 0 to 0.65 N. Effect on any result: none above 1 N. Not changed, because the old range must stay bit-identical; a comment in the code says so.

### 10.2 Engine output (what the scorecard shows), E 35, μ 0.2

| Preset (lever R / L, grip) | Hand, brace → full draw (`points`, row `carriage_hand_force`) | Hand peak, whole travel on the hooks, at rear pin (row `carriage_hand_force_hooks`, rework) | Hand at the rear stop | String force at the rear stop | Lever at rear stop | Flank / pin bending, full draw → rear stop |
|---|---|---|---|---|---|---|
| `frozen_2026_11_29` (85 / 126.75, 228.96) | 100.9 N | 112.4 N at −160.39 (`hook_points`) | 62.6 N | 611.3 N | 148.07° (past the CAD reach, 10.7) | 20.24 / 112.4 MPa |
| `asbuilt_2026_12_01` (86.4 / 125.4, 216.77) | 114.0 N | 127.1 N at −161.85 (`hook_points`) | 84.8 N | 611.3 N | 139.69° | 20.18 / 112.1 MPa |

**The hand force does not peak at the rear stop.** Over the last 2.677 mm the string force rises from 517 N (`points`), or 579 N on the hooks, to 611 N. Over the same travel the crank nears toggle (lever 140.5° → 148.1° frozen, 133.7° → 139.7° as-built), and the moment it needs falls faster than the string force rises. The hand-force peak is at rear pin −156 to −162 (string draw about 121 to 127 mm of 145.6), on a flat top: on the hook-held curve, within 1 % of the peak from rear pin −166.2 to −155.0 (as-built, μ 0.2) and −164.3 to −156.0 (frozen); 10.5.

### 10.3 Hand force on the hook-held curve (the task's case)

The string is on the hooks for the whole cocking stroke. The hand force is therefore solved on the curve with the string bent at the plate face over the whole draw (`DRAW_SIM.solve_at_string_x(..., kink_y=8.1 | 10.0)`), with E solved directly, not scaled. Seat: handoff C(−2.8, 19.5). Worse face (10.0) first, inner face (8.1) in brackets. Grip: as-built lever at 216.77 (ArmSpacer centroid, Gabriel); frozen lever at its preset 228.96, and at 216.77 in the last column.

| Lever | E | μ 0.1 / 0.2 / 0.3 | Hand peak N, outer (inner) | Peak at rear pin | Hand at full-draw x | Hand at the rear stop | Frozen lever at the ArmSpacer grip, peak |
|---|---|---|---|---|---|---|---|
| as-built | 30 | | 99.2 / 108.9 / 122.1 (94.8 / 104.1 / 116.7) | −161.4 / −161.9 / −158.0 | 73.5 / 82.8 / 92.5 | 64.1 / 72.7 / 81.8 | |
| as-built | **35** | | 115.7 / **127.1** / 142.4 (110.6 / 121.5 / 136.2) | −161.4 / −161.9 / −158.0 | 85.7 / 96.6 / 108.0 | 74.7 / 84.8 / 95.4 | |
| as-built | 40 | | 132.2 / 145.2 / **162.8** (126.4 / 138.8 / 155.6) | −161.4 / −161.9 / −158.0 | 98.0 / 110.4 / 123.4 | 85.4 / 96.9 / 109.0 | |
| frozen | 30 | | 87.4 / 96.4 / 105.6 | −159.4 / −160.4 / −160.9 | 57.7 / 65.6 / 74.0 | 46.7 / 53.6 / 61.0 | 92.3 / 101.8 / 111.6 |
| frozen | 35 | | 101.9 / 112.4 / 123.3 | same | 67.3 / 76.5 / 86.3 | 54.5 / 62.6 / 71.1 | 107.7 / 118.7 / 130.2 |
| frozen | 40 | | 116.5 / 128.5 / 140.9 | same | 76.9 / 87.4 / 98.6 | 62.3 / 71.5 / 81.3 | 123.0 / 135.7 / 148.8 |

Against the limits (as-built lever, ArmSpacer grip, worse face):
- **100 N** (North Star default): exceeded at every E for μ ≥ 0.2, and at E ≥ 35 for μ 0.1.
- **120 N** (Gabriel 2026-12-01): **exceeded at the nominal E 35, μ 0.2: 127.1 N** (121.5 N on the inner face). Also exceeded at E 30 μ 0.3 (122.1) and in every E 40 case.
- **150 N** (`LimitsSpec` fail): **exceeded at E 40 μ 0.3: 162.8 N** (155.6 N inner). Nothing else crosses it.
- Every one of these peaks is mid-draw, not at the rear stop; there the hand force is 64 to 109 N.

On the engine's `points` curve (CAD Load kink y 5.352) the same case gives 114.0 N. **The hook-held curve raises the hand-force peak by 11.5 % at E 35 μ 0.2** (127.1 / 114.0), at the same position: the 7 to 12 % that request SUP-1796099306 announced. The engine row `carriage_hand_force` (100.9 / 114.0 N) is low by that much. It is unchanged (it reads `points`, which must stay bit-identical). Since the rework the engine also carries the hook-held curve (`hook_points`) and the row `carriage_hand_force_hooks` (112.4 / 127.1 N), equal to this table's outer-face value; 10.8. Moving `points` themselves onto the hooks would move every full-draw result and is not done.

Seat at CAD-11's notch bottom C(−2.656, 18.669) instead of the handoff C(−2.8, 19.5) (CAD-11 branch): the hand peak is 0.5 % lower (126.5 against 127.1 N, as-built, E 35, μ 0.2), and the rear-stop string x is −186.176 (hook 609.6 against 611.3 N). Every seat case is in the JSON under `carriage.<E>.<lever>|cad11_notch_bottom|mu<μ>`.

### 10.4 Carriage, pin and slot loads at the rear stop (hook-held, outer face, handoff seat)

| Lever | E | μ | String F N | Midarm C N | Slot N1 (front) ; N2 (rear) N | Flank max MPa (limit 60, target 30) | Pin bending max MPa (limit 500) | Jam |
|---|---|---|---|---|---|---|---|---|
| frozen | 30 / 35 / 40 | 0.2 | 523.9 / 611.3 / 698.6 | 746.6 / 871.0 / 995.5 | 567.7 / 662.4 / 757.0 ; −303.0 / −353.4 / −403.9 | 17.3 / 20.2 / 23.1 | 96.4 / 112.4 / 128.5 | no |
| frozen | 35 | 0.1 / 0.3 | 611.3 | 759.2 / 990.6 | 627.7 / 700.5 ; −358.4 / −349.2 | 19.2 / 21.4 | 106.6 / 118.9 | no |
| as-built | 30 / 35 / 40 | 0.2 | 523.9 / 611.3 / 698.6 | 762.3 / 889.3 / 1016.4 | 566.0 / 660.3 / 754.6 ; −226.2 / −263.9 / −301.6 | 17.3 / 20.2 / 23.1 | 96.1 / 112.1 / 128.1 | no |
| as-built | 40 | 0.3 | 698.6 | 1143.5 | 796.5 ; −286.8 | 24.3 | 135.2 | no |

The flank and pin values in this table are carriage_statics' **concept rows** (pin bending with the calibrated constant a = 1.8, flank as mean pressure). Over the whole draw on the hooks they peak at the rear stop. They are not the twin's best pin and flank model: see 10.9, where the merged `slider_beam` (Winkler dowel) gives 1.4 to 2.0 × the pin bending and turns its flank row from PASS to WARN at the rear stop.

**Checks that pass at full draw and do not pass at the rear stop** (none goes to FAIL):
- `slider_beam` `beam_flank_peak` (target 30, limit 60 MPa), on the shipped presets, scorecard input (`points`) → rear stop (`overtravel_points`), PASS → WARN in six cases: **as-built E 35 μ 0.2 (nominal) 28.91 → 33.11**, as-built E 30 μ 0.3 27.78 → 30.44, as-built E 35 μ 0.1 26.98 → 30.87; **frozen E 35 μ 0.2 (nominal) 27.44 → 31.36**, frozen E 35 μ 0.3 29.44 → 33.49, frozen E 40 μ 0.1 29.26 → 33.64. At the rear stop it WARNs in 12 of 18 lever × E × μ cases. Table and point-by-point values in 10.9.
- `cad_baseline`: `draw_strain` PASS 1.190 % → `draw_strain_rear_stop` WARN 1.258 %.
- carriage_statics' own rows (flank, pin bending, jam, 150 N hand) and `beam_dowel_bending`: no status change in any preset or study case.

Frozen strain: 1.000 % → 1.060 % bending (1.071 % with membrane), PASS. Both are over Gabriel's 0.77 %; that is STR-05/STR-03's question. Hook force above 600 N at the rear stop is STR-09's finding (611.3 N at E 35). Gabriel (2026-12-01) said hooks, pins and sliders are resized above 600 N if needed. **This task draws no conclusion on whether the pins and sliders need it.** The flank WARN of `slider_beam` says the sliders are past their target at the rear stop at nominal E and μ. The rear pin's bending from the midarm pull along x is not modelled anywhere in the twin (audit STR-12.2 O1; the auditor's `assumed` hand estimate is 575 to 1169 MPa at the rear stop, as-built, nominal, against 500): request SUP-1796142351.

### 10.5 Convergence

Frozen lever, handoff seat, μ 0.2, E 35. Draw step 0.5 / 0.25 / 0.125 mm together with carriage samples 300 / 600 / 1200:

| | 0.5 / 300 | 0.25 / 600 | 0.125 / 1200 |
|---|---|---|---|
| Rear stop F, hand, N1, N2, C (engine and hook-held, outer) | 611.267857, 62.562503, 662.358406, −353.445085, 871.046102 | identical to 9 digits | identical to 9 digits |
| Engine `carriage_hand_force` N (`points`, brace → full draw) | 100.9300 | 100.9300 | 100.9299 |
| Engine `hand_peak_whole_travel_N` since the rework (hooks) N (rear pin) | 112.4193 (−160.391) | 112.4213 (−160.183) | 112.4211 (−160.200) |
| Hook-held hand peak N (rear pin) | 112.4193 (−160.391) | 112.4213 (−160.183) | 112.4211 (−160.200) |

The rear-stop values are solved end points, not interpolations, so they do not move. The peak moves by 0.002 N and its position by at most 0.2 mm, within one sample, on a flat top. `hand_peak.within_1pct_xR_B` in the JSON gives the rear-pin range over which the hand force is within 1 % of its peak. Linearity: carriage forces scale exactly with F (test). Frictionless limit: C·|u_x| = F (test).

### 10.6 Side load on the hook plates (audit STR-09.2 O3)

At the kink each 1.9 mm PlateSliderV3 takes Tp (1 − |u_y|) along y towards the centre plane, and hook/2 along x (no friction). Simulated, from the hook-held solves:

| E | Position (string x) | Inner face 8.1: side / along x per plate N | Outer face 10.0: side / along x per plate N |
|---|---|---|---|
| 30 | full draw −183.643 | 199.5 / 236.6 | 215.0 / 248.1 |
| 30 | rear stop −186.320 | 215.5 / 250.0 | 232.3 / 262.0 |
| 35 | full draw | 232.8 / 276.0 | 250.9 / 289.4 |
| 35 | rear stop −185.440 (latch seat) | 245.2 / 286.5 | 264.3 / 300.4 |
| 35 | rear stop −186.176 (CAD-11 seat) | 250.4 / 290.8 | 269.9 / 304.8 |
| 35 | rear stop −186.320 (handoff seat) | 251.4 / 291.7 | **271.0** / 305.6 |
| 40 | full draw | 266.0 / 315.5 | 286.7 / 330.7 |
| 40 | rear stop −186.320 | 287.3 / 333.4 | **309.7** / 349.3 |

These reproduce the auditor's 245–264 N (E 35, −185.440), 271 N (−186.320) and 280–310 N (E 40).

**What backs the plate at seat height.** Source: CAD-11 branch, `between_and_behind_hook_plates.side_load_backing_at_seat_height` (CAD geometry, not merged).
- The SliderSpacer compression strut (gap 0 to the plate inner faces, clamped by the M3×20) has its nearest edge 4.84 mm forward of the seat and its lower edge 2.89 mm above it.
- The body MidPlate is 0.6 mm inside the plate inner face, with its top 1.669 mm below the notch bottom.
- Gabriel: nothing between the plates at string height.

So the load enters the plate as an out-of-plane edge load at the notch, carried to the strut.

**Plate bending, `assumed` hand formula.** Cantilever strip of span L from the support line to the load, width b = k·L (45° spread to one side, k = 1, or both sides, k = 2):
- σ = 6PL/(b t²) = 6P/(k t²), independent of L;
- tip deflection δ = 4PL²/(k E t³).

Spans bracketed by CAD-11: 1.669 (body top), 2.5 (handoff seat), 2.89 (spacer lower edge), 5.64 (spacer corner).

Audit CAD-11.1 F2 (read from the STEP by the auditor) puts the SliderSpacer lower edge at 2.728 above the notch bottom, not 2.89, and its corner at 5.56, not 5.64 (audit STR-12.2 O2). σ does not depend on L; the deflection at the corner becomes 0.081 mm instead of 0.083. Nothing concluded below changes. The spans here stay CAD-11's until its rework merges.

| E, position | P per plate N | σ k = 2 / k = 1 MPa, t 1.9 | δ at L 5.64, 6061, k = 1 |
|---|---|---|---|
| 35, full draw | 250.9 | 208.5 / 417.0 | 0.068 mm |
| 35, rear stop −186.320 | 271.0 | 225.2 / 450.5 | 0.073 mm |
| 40, rear stop −186.320 | 309.7 | 257.4 / 514.8 | 0.083 mm |

Yield, `assumed` (handbook, not tested). Sources: ASM Aerospace Specification Metals / MatWeb data sheets, ASTM B209.
- 6061-T6: 276 MPa typical; T651 plate minimum 240 MPa.
- 7075-T6: 503 MPa typical; about 455 MPa minimum for T651 plate 6–12 mm.

**The CAD assigns 6061-T6 to PlateSliderV3** (docs/cad/CAD_CHANGES_2026-12-01.md §10, "as assigned, not corrected").

- **Deflection is not the risk.** It is at most 0.083 mm, against a 3.0 mm notch and the 0.6 mm gap to the MidPlate. The string cannot ride off the seat through plate deflection, and the MidPlate is never reached, so it gives no backing.
- **Stress is.** On 6061-T6, the upper bound (417–515 MPa) is past yield at every E, even at full draw. The lower bound (209–257 MPa) is under the typical yield but reaches the 240 MPa minimum at E 40. On 7075-T6, the upper bound is 450 MPa at E 35 (minimum 455) and 515 MPa at E 40, past the 503 typical. **On the material the CAD assigns, the notch edge may yield locally at the nominal E.** This is a hand bracket with a factor 2 between its bounds. It needs either a better model (plate FE) or margin that covers the upper bound.

Alternatives at E 40, rear stop:

| Option | σ upper / lower MPa | 6061-T6 (276) | 7075-T6 (503) | Cost |
|---|---|---|---|---|
| As is, t 1.9, 6061 | 514.8 / 257.4 | yields (upper), 0.93 (lower) | — | — |
| 7075-T6, t 1.9 | 514.8 / 257.4 | — | upper 1.02 × typical yield, lower 0.51 | material only, no geometry change |
| t 2.5 outward (outer face 10.6) | 297.4 / 148.7 | upper 1.08 × yield | 0.59 | kink y +0.6: hook force about +8 N (+14 N per mm kink y, STR-09). Outer face 10.6 against `out_inner_y_mm` 10.5 in the preset: **interferes by 0.1** unless the outer body plate moves |
| t 2.5 inward (inner face 7.5) | same | same | same | closes the 0.6 mm gap to the MidPlate: impossible with a sliding fit |
| t 3.0 | 206.5 / 103.2 | 0.75 | 0.41 | same y-stack problem, larger |
| Spacer between the plates at seat height | — | — | — | rejected: Gabriel, nothing between the plates at string height |
| Backing face on a neighbouring part (MidPlate) | — | — | — | does not act: gap 0.6 mm, deflection 0.08 mm |
| Raise the seat | — | — | — | rejected by Gabriel for side loads |

**Pick: PlateSliderV3 in 7075-T6 at t 1.9, plus a plate FE check of the notch.** It is the only option that needs no change to the y stack. On 7075, the lower bound leaves a factor 2 and the upper bound is at yield at E 40. The FE decides whether 7075 at 1.9 is enough, or whether the outer body plate's inner face must move out to make room for a thicker plate. Request filed to CAD. No check row is added: the formula and spans are `assumed`, and a check that cannot be computed properly must not exist (audit standard F).

### 10.7 Not modelled here

- The hand-over of the string from the hooks to the nut during pull-away. The carriage is solved with the string on the hooks, up to the rear stop.
- Carriage tilt: carriage_statics solves the carriage at tilt 0.
- Friction at the hook kink: the side load is frictionless.
- Today's CAD string (164.81 per half, STR-11). It raises every force, and the hand force with it, by about 3 % (audit STR-09.2 O1: 619.8 against 600.8 N at the rear stop).
- The rear pin's bending from the midarm pull along x (audit STR-12.2 O1): in no model of the twin; request SUP-1796142351.
- The frozen lever past its CAD reach (148°, beyond the 140° cap). It is solved there because the linkage closes; the core row `lever_rear_stop_angle` FAILs it.

### 10.8 Rework (audit STR-12.1 finding 1): the whole-travel hand peak on one holder

The finding: the engine field `hand_peak_whole_travel_N` (with `hand_peak_xR_B`, `hand_peak_list`) was the max over `points` (string bent at the CAD Load kink, y 5.352) and `overtravel_points` (hooks, y 10.0). The two lists meet at rear pin −180.843 with a step of 517.0 → 578.8 N (E 35). On `asbuilt_2026_12_01` it read 114.0 N, under Gabriel's 120 N, where the cocking value (10.3) is 127.1 N, over it. A test pinned the low value. CORE was told to carry the field towards the viewer.

What changed:
- **draw_force 1.2.0 → 1.3.0.** New list `hook_points`: the whole draw with the string on the hooks, solved exactly at the string x of every entry of `points`. Same string lengths. Same holder as the over-travel (outer face of `plates_sliders.plate_y_band`, y 10.0). It is marched forward from the hook-held full-draw state, so its full-draw entry is the same state as `overtravel_points[0]`. New scalars: `hook_note`, `hook_kink_y_B`. The block runs after everything else in the solve and nothing reads it, so every other output is unchanged (bit identity below). When `solve_at_string_x` is given a `kink_y`, `points` are already on that holder and the list stays empty. Cost: one more sweep. A draw_force run goes from about 3 s to about 7 s on WINDER; the engine caches it.
- **carriage_statics 1.1.0 → 1.2.0.**
  - New lists and scalars: `hook_points` (on the same samples as `points`), `worst_hand_hook_N`, `hook_note`, `hook_kink_y_B`.
  - The `hand_peak_*` fields are now taken over `hook_points` then `overtravel_points` only, and carry `hand_peak_kink_y_B` and `hand_peak_note`.
  - If the hook-held draw is missing, the over-travel is needed but not solved, or the two lists are on different holders, the peak is `None` and its note says why.
  - If draw_force's `hook_points` do not cover the string-x range of `points` (a sweep that stopped short), `hook_points` stays empty rather than holding the edge force over the unsolved part. This never happens on the seven presets: the x lists are identical. A max across holders is not a hand force anybody applies.
- **New row `carriage_hand_force_hooks`**, "Max lever hand force, brace to rear stop, string on the hooks". Same limit (`hand_force_limit_N`) and rule as `carriage_hand_force`, which is unchanged. No row is emitted when the peak is `None`.

Engine values, E 35, μ 0.2, simulated (grip and μ `assumed`):

| Preset | `carriage_hand_force` (`points`, unchanged) | `carriage_hand_force_hooks` | Peak at rear pin | Hook force at full draw: `points` / hooks |
|---|---|---|---|---|
| `frozen_2026_11_29`, `frozen_cad_nut_z16`, `trigger_v3_candidate` | 100.9 N PASS | 112.4 N PASS | −160.39 | 517.0 / 578.8 N |
| `asbuilt_2026_11_30` | 108.7 N PASS | 121.1 N PASS | −161.85 | 517.0 / 578.8 N |
| `asbuilt_2026_12_01`, `..._gabriel_limits` | 114.0 N PASS | 127.1 N PASS (limit 150) | −161.85 | 517.0 / 578.8 N |
| `cad_baseline` | 653.2 N FAIL | 737.3 N FAIL | −166.55 | 1053.5 / 1192.2 N |

On every preset the peak is in `hook_points`, mid-draw, not at the rear stop. The new row is judged against `hand_force_limit_N` (150 N), the same limit as the row beside it. Gabriel's 120 N is the core row `hand_force_target`, which is CORE's and still reads `points` (114.04 N PASS on `asbuilt_2026_12_01_gabriel_limits`). On the hooks the same case gives 127.07 N, over 120. Request **CORE-1796132778** asks CORE to read the hook-held peak, and to take the cycle contract's cocking samples from `hook_points` + `overtravel_points`.

How it was checked:
- **Same solve as the study.** `hook_points` equals `DRAW_SIM.solve_at_string_x(..., kink_y=10.0).points` within 2.4e-9 N at all 288 string x (as-built). The engine's `hand_peak_whole_travel_N` equals the study's `hook_outer.hand_peak.hand_N` within 4.8e-13 N in all 36 study cases (E × lever × seat × μ). As-built: 127.0745 N; frozen: 112.4193 N.
- **Conservation on the new curve.** The work of the hook force from the brace equals the limb energy rise within 0.3 mJ: frozen, 21.8948 J of work against 21.8950 J. On `points` the same check gives 0.4 mJ (19.7620 against 19.7624 J). On the hooks the limbs hold 2.13 J more at full draw (22.180 against 20.048 J total). That is the bend at y 10.0 against 5.352: same string, more deflection.
- **Convergence** (10.5): 112.4193 / 112.4213 / 112.4211 N as the draw step and carriage spacing are halved twice. It moves in both directions, by 0.002 N; the position stays within one sample.
- **Bit identity, against `origin/main` 829606e**, seven presets (`asbuilt_2026_12_01_gabriel_limits` added). The dump now includes draw_force's full output: 32 614 values per preset (33 064 on `cad_baseline`). Only the three display fields of `lever_full_draw_angle` (10.1) differ. draw_force adds `hook_points`, `hook_note` and `hook_kink_y_B`; carriage_statics adds the fields above; the only new row is `carriage_hand_force_hooks`, beside the five rear-stop rows. Log: `docs/strings/bit_identity_STR-12_rework.txt`.
- **Tests.** `px2_twin/sims/draw_force/test_hook_points.py`, four tests: same x and holder, equal to the whole run on the hooks, work = energy, `points` untouched. In `carriage_statics/test_rear_stop.py`, the test that pinned `hand_peak_list == "points"` is replaced by `test_hand_peak_is_mid_draw_on_the_hooks` (frozen 112.42 N on `hook_points`, more than 1.08 × the `points` value). New: `test_hook_points_are_the_cocking_curve`, `test_no_peak_across_holders`, `test_partial_hook_draw_is_not_used` and `test_asbuilt_hand_peak_on_the_hooks` (127.07 against 114.04 N).

Not changed: `points`, `carriage_hand_force` and every row over the old range. Moving `points` onto the hooks would move the stored energy, the nut force and every full-draw result. That is STR-09's split and is not done here.

### 10.9 Rework 2 (audit STR-12.2 finding 1): the twin's pin and flank model at the rear stop

The finding: 10.4 and the report concluded "no status change except `cad_baseline`" and "pins and sliders within limits" from carriage_statics' concept rows only. The twin's Winkler model, `slider_beam` (TRIG, merged), reads only one point of `carriage_statics.points`, so it never saw the rear stop.

What I did: `rear_stop_study` now runs the **unedited** `slider_beam` with its input list replaced (the carriage_statics output with `points` swapped by `model_copy`), on the two shipped presets with their own plates_sliders, lever and grip, E 30 / 35 / 40, μ 0.1 / 0.2 / 0.3. JSON key `slider_beam_presets.<preset>.E<E>|mu<μ>`. Lists:
- `points`: what the scorecard runs today (CAD Load kink y 5.352, brace → full draw);
- `overtravel_points`: full draw → rear stop on the hooks. slider_beam takes the largest |N| of it, which is the rear stop;
- `hook_points` + `overtravel_points`: the whole cocking path on the hooks. Same result as the line above in every case;
- point by point: slider_beam called on each point alone, max of flank and of dowel bending over the list, and where (`path_max_points`, `path_max_hooks`).

The study's lever-only cases (frozen build with the as-built lever) also carry slider_beam, under `carriage.<E>.<lever>|handoff|mu<μ>.engine.slider_beam` and `.hook_outer|hook_inner.slider_beam`. They differ from the as-built preset because the preset also changes `mid_bore_inner_y_mm` (3.2 → 4.5) and `t_midarm_mm` (3.0 → 2.5). The table is from the presets.

`beam_flank_peak` MPa (target 30 → WARN, limit 60 → FAIL) / `beam_dowel_bending` MPa (limit 500). P / W = PASS / WARN. Simulated; E and μ `assumed`. **Bold W**: PASS on `points`, WARN at the rear stop.

| Preset | E | μ | Scorecard (`points`) | Rear stop | Point by point on `points`: flank @ rear pin / dowel @ rear pin | Point by point on the hooks: flank @ / dowel @ | Concept rows, full draw → rear stop: flank / pin |
|---|---|---|---|---|---|---|---|
| as-built | 30 | 0.1 | 23.13 P / 144.7 | 26.46 P / 154.1 | 23.99 @ −172.08 / 148.9 @ −175.97 | 26.79 P @ −172.08 / 166.5 @ −175.97 | 13.87 → 16.42 / 77.1 → 91.2 |
| as-built | 30 | 0.2 | 24.78 P / 160.7 | 28.38 P / 171.8 | 26.81 @ −173.05 / 164.4 @ −176.46 | 29.95 P @ −173.05 / 183.8 @ −176.46 | 14.60 → 17.29 / 81.1 → 96.1 |
| as-built | 30 | 0.3 | 27.78 P / 177.5 | **30.44 W** / 190.6 | 29.75 @ −173.54 / 180.6 @ −176.95 | 33.24 W @ −174.03 / 201.9 @ −177.43 | 15.39 → 18.25 / 85.5 → 101.4 |
| as-built | 35 | 0.1 | 26.98 P / 168.8 | **30.87 W** / 179.7 | 27.99 @ −172.08 / 173.7 @ −175.97 | 31.25 W @ −172.08 / 194.2 @ −175.97 | 16.18 → 19.15 / 89.9 → 106.4 |
| as-built | **35** | **0.2** | 28.91 P / 187.5 | **33.11 W** / 200.4 | 31.28 W @ −173.05 / 191.7 @ −176.46 | 34.94 W @ −173.05 / 214.4 @ −176.46 | 17.03 → 20.18 / 94.6 → 112.1 |
| as-built | 35 | 0.3 | 32.41 W / 207.1 | 35.51 W / 222.3 | 34.71 @ −173.54 / 210.7 @ −176.95 | 38.78 W @ −174.03 / 235.6 @ −177.43 | 17.96 → 21.30 / 99.8 → 118.3 |
| as-built | 40 | 0.1 | 30.83 W / 192.9 | 35.28 W / 205.4 | 31.98 @ −172.08 / 198.5 @ −175.97 | 35.72 W @ −172.08 / 221.9 @ −175.97 | 18.50 → 21.89 / 102.8 → 121.6 |
| as-built | 40 | 0.2 | 33.04 W / 214.3 | 37.84 W / 229.1 | 35.75 @ −173.05 / 219.1 @ −176.46 | 39.93 W @ −173.05 / 245.0 @ −176.46 | 19.46 → 23.06 / 108.1 → 128.1 |
| as-built | 40 | 0.3 | 37.04 W / 236.7 | 40.59 W / 254.1 | 39.67 @ −173.54 / 240.8 @ −176.95 | 44.32 W @ −174.03 / 269.2 @ −177.43 | 20.52 → 24.34 / 114.0 → 135.2 |
| frozen | 30 | 0.1 | 21.94 P / 117.5 | 25.23 P / 119.8 | 21.94 @ −180.84 / 126.3 @ −173.54 | 25.23 P @ −183.52 / 141.0 @ −173.54 | 13.89 → 16.44 / 77.2 → 91.3 |
| frozen | 30 | 0.2 | 23.52 P / 131.0 | 26.88 P / 134.0 | 23.52 @ −180.84 / 139.6 @ −174.03 | 26.88 P @ −183.52 / 156.0 @ −174.03 | 14.64 → 17.35 / 81.3 → 96.4 |
| frozen | 30 | 0.3 | 25.23 P / 145.4 | 28.71 P / 149.3 | 26.07 @ −171.10 / 153.6 @ −174.51 | 29.11 P @ −171.10 / 171.7 @ −175.00 | 15.46 → 18.35 / 85.9 → 101.9 |
| frozen | 35 | 0.1 | 25.60 P / 137.1 | 29.44 P / 139.7 | 25.60 @ −180.84 / 147.3 @ −173.54 | 29.44 P @ −183.52 / 164.6 @ −173.54 | 16.20 → 19.18 / 90.0 → 106.6 |
| frozen | **35** | **0.2** | 27.44 P / 152.9 | **31.36 W** / 156.3 | 27.44 @ −180.84 / 162.9 @ −174.03 | 31.36 W @ −183.52 / 182.0 @ −174.03 | 17.08 → 20.24 / 94.9 → 112.4 |
| frozen | 35 | 0.3 | 29.44 P / 169.7 | **33.49 W** / 174.2 | 30.42 W @ −171.10 / 179.2 @ −174.51 | 33.96 W @ −171.10 / 200.3 @ −175.00 | 18.03 → 21.40 / 100.2 → 118.9 |
| frozen | 40 | 0.1 | 29.26 P / 156.7 | **33.64 W** / 159.7 | 29.26 @ −180.84 / 168.3 @ −173.54 | 33.64 W @ −183.52 / 188.1 @ −173.54 | 18.52 → 21.92 / 102.9 → 121.8 |
| frozen | 40 | 0.2 | 31.37 W / 174.7 | 35.84 W / 178.7 | 31.37 @ −180.84 / 186.1 @ −174.03 | 35.84 W @ −183.52 / 207.9 @ −174.03 | 19.52 → 23.13 / 108.4 → 128.5 |
| frozen | 40 | 0.3 | 33.64 W / 193.9 | 38.28 W / 199.1 | 34.76 @ −171.10 / 204.8 @ −174.51 | 38.81 W @ −171.10 / 228.9 @ −175.00 | 20.61 → 24.46 / 114.5 → 135.9 |

What it says:
- **Six PASS → WARN at the rear stop**, both shipped presets at the nominal E 35 μ 0.2 among them. 12 of 18 cases WARN at the rear stop. None reaches the 60 MPa FAIL; the worst is 40.59 MPa at the rear stop and 44.32 MPa point by point on the hooks (as-built, E 40, μ 0.3).
- `beam_dowel_bending` passes everywhere (max 269.2 MPa against 500), at 1.4 to 2.0 × the concept row. It does not include the pull along x on the rear pin (O1), so it is not a pin verdict.
- **slider_beam's point choice under-reports its own peak.** It evaluates only the point with the largest |N1|, |N2|. Called point by point, its flank peak on the as-built preset is late in the draw (rear pin −172 to −174), not at full draw or the rear stop, and higher: E 35 μ 0.2, 28.91 PASS as the scorecard shows it, 31.28 WARN point by point on `points`, 34.94 WARN point by point on the hooks. The dowel bending peak is at rear pin −174 to −177 on both presets. slider_beam is TRIG's and is not edited: requests **TRIG-1796142341** (evaluate over the cocking path, or add rear-stop rows) and **TRIG-1796143254** (the point choice).
- The study reproduces the auditor's figures to the printed digit: as-built 28.91 → 33.11 / 187.5 → 200.4, frozen 27.44 → 31.36 / 152.9 → 156.3, worst 40.59 / 254.1.
- Test: `test_slider_beam_flank_warns_at_the_rear_stop` (frozen, E 35, μ 0.2: PASS on `points`, WARN 31.36 on `overtravel_points`, same value on the whole hook path).
- No row is added for this: slider_beam is TRIG's (lane paths), and a rear-stop slider_beam row belongs beside its existing rows.
- Caveat (audit STR-12.3 O1): the **frozen** rows' rear-stop and hook-path values are at a pose the frozen lever cannot reach (148.07° at the rear stop, past the 140° cap; see 10.7). The as-built lever reaches the stop at 139.69° and WARNs there too, so no conclusion above rests on the frozen rows.
- On the cocking path the as-built flank WARNs before the rear stop (audit STR-12.3 O2): point by point on the hooks, 34.94 MPa at rear pin −173.05 against 33.11 at the stop (E 35, μ 0.2). Whoever takes TRIG-1796142341 should treat the flank target as exceeded over the late draw on the as-built lever, not only at the stop.
