# The primary string as the CAD has it today (STR-11)

2026-12-01, WINDER. `draw_force` 1.2.0. Every force, energy and strain here is `simulated`; E is `assumed` (35 GPa, 30–40); the string path is geometry read from the CAD (CAD-02 merged snapshot `data/cad_snapshots/2026-12-01_asbuilt.json`); the hook bend y is `assumed` (plate band 8.1–10.0); nothing is measured.

Reproduce (repo root, one process, about 11 min on Winder):

```
python -m px2_twin.sims.string_opt.cad_path          # writes docs/strings/cad_string_path_metrics.json
python -m pytest -q px2_twin/sims/string_opt/test_cad_path.py
```

## 0. Answer first: what holds the string, how wide it is, which kink follows

| Phase | Holder | Width in y where the string bears | Kink arc centre y (R) | Provenance | Which of 5.352 / 3.5236 |
|---|---|---|---|---|---|
| Cocking, full draw, rear stop | carriage hooks: hook plates `PlateSliderV3` / `_M` | the string crosses the plates and leaves them at their outer face, \|y\| 10.0 (plate band \|y\| 8.1–10.0) | 10.0 (R 1.5); 8.1 as the lower bracket | `assumed`: `plates_sliders.plate_y_band`. CAD-11 (branch, **not audited**, request STR-1796117535) reads the string leaving each plate at \|y\| 10.000 over a sharp edge, R 1.5: the outer face used here | neither. A third kink, run here |
| Latched, the shot starts there (BAL-02) | NutV2 | 6.8 wide (side faces ±3.4, CAD; Gabriel 2026-12-01 "6.8 mm, decided recently") | 3.5236 (R 1.5): corner at y 4.900 = face 3.4 + string radius 1.5 (`D3@Sketch2`) | CAD (`strings.anchors.primary.kink_arc`, `strings.Load.primary.vs_handoff_2026-11-29.why`) | **3.5236**. The CAD string is drawn round today's nut |
| none in this build | (2026-11-29 CAD: something 10.5 wide, corner 6.750 = 5.250 + 1.5; 5.25 = half width of the sear and trigger stack) | — | 5.352 | CAD read of 2026-11-29 (handoff); its reference is not established (derived) | 5.352 is the kink every number before STR-11 used (`points`). No part of the build bends the string there |

So: **full draw and rear stop are judged on the hooks (kink 10.0, 8.1 as the bracket), the latched state on the nut (kink 3.5236).** 5.352 holds the string in no phase. It stays in the tables only as the baseline. The string in all of them is the build's: the CAD's path, 164.810 per half, + 20 per half (handoff 3.1 decision), **Lp 184.810**. Gabriel 2026-12-01 names today's CAD string as the build's. The CAD Load string was never lengthened by +20 (164.81 against 166.50 differs by the kink only, §1), so the +20 is applied on top (decision logged).

The build at E 30 / **35** / 40, CAD string (Lp 184.810):

| State | Holder | Force on the holder N | U above brace J | Strain bending / + membrane % | Tp / Ts N (E 35) | Cam rotation |
|---|---|---|---|---|---|---|
| Full draw −183.643 | hooks outer — inner | 513.0 / **598.5** / 684.0 — 489.1 / **570.6** / 652.1 | 19.569 / **22.830** / 26.092 — 18.745 / **21.869** / 24.994 | 1.0509 / 1.0613 — 1.0373 / 1.0473 | 301.8 / 406.6 — 288.9 / 390.3 | 91.32° — 89.22° |
| **Latched −183.135, the shot** | nut (3.5236) | 434.2 / **506.6** / 578.9 | 16.771 / **19.567** / 22.362 | 0.9999 / 1.0089 | 259.8 / 353.4 | 83.94° |
| Rear stop −185.440 | hooks outer — inner | 531.3 / **619.8** / 708.4 — 506.9 / **591.4** / 675.8 | 20.507 / **23.925** / 27.343 — 19.640 / **22.914** / 26.187 | 1.0681 / 1.0788 — 1.0546 / 1.0650 | 311.9 / 419.5 — 298.7 / 402.1 | 93.66° — 91.51° |
| Rear stop, hx seat −186.320 | hooks outer — inner | 540.3 / **630.3** / 720.4 — 515.5 / **601.4** / 687.3 | 20.978 / **24.475** / 27.971 — 20.090 / **23.438** / 26.787 | 1.0764 / 1.0873 — 1.0631 / 1.0736 | 317.0 / 425.9 — 303.4 / 408.2 | 94.81° — 92.63° |

Beside it, the other (string, holder) pairs at the latched state, E 35: handoff string (Lp 186.496) on the frozen-design nut (3.3736) 489.0 N / 18.712 J; handoff string on today's nut 490.6 N / 18.770 J; handoff string on the 5.352 kink 511.7 N / 19.501 J; CAD string on the frozen-design nut 504.8 N / 19.506 J; **CAD string on today's nut 506.6 N / 19.567 J (the build)**. Every combination is in the JSON (`E_sweep.<E>.<string>.<holder>.positions`).

The latched x is −183.135 (live latch_contact today), not STR-09's −183.126: latch_contact moved by 0.009 mm with the TRIG-16 merge (3ae9fbb). At −183.126 the build reads 506.47 N / 19.5617 J (auditor's run below). With the nut pivot at the CAD bore z 16 (TRIG-14, preset `frozen_cad_nut_z16`) the latched x is −182.073: 495.7 N, 19.035 J.

## 1. The path: CAD today against draw_force's input

Per half, the twin's convention (straight along y from the centre plane, kink arc, span, cam wrap). CAD values from the snapshot, key `strings.Load.primary.vs_handoff_2026-11-29` (`.today.parts`, `.handoff_read.parts`) and `strings.anchors.primary`.

| Input | draw_force (2026-11-29 read; `hook_pin_y_B`, geom.py PIN_Y = CROSS) | CAD today | Δ | Snapshot key |
|---|---|---|---|---|
| Kink arc centre | (−182.143, 5.352), R 1.5 | (−182.1434, 3.5236), R 1.5 | y −1.828, x 0 | `strings.anchors.primary.kink_arc.c_B` |
| Corner of the two straights | (−183.643, 6.750) (derived) | (−183.6433, 4.900) | −1.850 | `…vs_handoff_2026-11-29.why.corner_point_B` |
| Straight (centre plane → arc) | 5.352 | 3.5236 | −1.8284 | `.parts.straight` |
| Kink arc | 2.251 (86.0°) | 2.2273 (85.079°) | −0.024 | `.parts.pin_arc` |
| Span to the cam | 115.175 | 115.8625 | +0.688 | `.parts.span` |
| Cam wrap spline | 43.717 | 43.1967 | −0.520 | `.parts.cam_spline` |
| Half length | 166.495 (handoff 166.50) | **164.810** | **−1.685** | `.half`, `difference_per_half_mm` |
| String z | 25.51 | 25.3888 | −0.121 | `strings.Load.primary.sketch.Sketch2` arcs `c_B[2]` |
| Meets the cam | (−67.343, 14.917) (twin closed form at the Load pose) | (−66.8367, 14.958) (twin at 3.5236: (−66.824, 14.958)) | 0.52 along the track | `strings.anchors.primary.meets_cam_at_B` |
| Secondary, handoff convention per side | Ls0 165.0199 (twin; = handoff model 165.0199) | 165.0165 = 116.3911 (post centre → cam end, construction) + 31.5124 + 13.9621 (cam splines) + 3.1509 (construction spline to the fixed end) | −0.0034 | `strings.Load.secondary.length_mm.handoff_convention_per_side` |
| Cable posts | `secondary_post_B` (−188.187, ±27.677) | CableKnob-1 (−188.1868, +27.6769), CableKnob-2 (−188.1868, −27.7769), R 7.5, z 18.0–22.0 | +Y 0.0002; −Y 0.100 further out | `strings.anchors.secondary.cable_posts` |

**The twin reproduces the CAD's path from geometry**: at the frozen CAD Load pose (axle, cam angle, kink x of the 2026-11-29 snapshot), with the kink at 3.5236 its closed form gives **164.8100** per half (CAD 164.810, −0.00003): arc 2.22736, span 115.8746, wrap 43.1844. Span and wrap each differ from the CAD by 0.012, in opposite directions: where the spline meets the line. At 5.352 it gives 166.4959 (read 166.495). **So the cam pose is unchanged and the whole −1.686 is the kink.** draw_force's secondary is Ls0 = span 116.404 + wrap 48.616 = 165.0199: post centre to the tangent point on the R 28 / R 8 track, then along the track to its fixed end. That is the CAD's four segments (two of them construction lines, so the model's string line and not the drawn cable, which goes round the post). It is unchanged, so no secondary variant is needed (`twin_path.vs_cad.secondary_minus_cad` +0.0034).

The handoff's 165.02 is that number rounded. "Cannot be recovered" in the 02:25 line was superseded by CAD-02.2 finding 1.

## 2. How the variant is solved

`DrawForceSim.solve_at_string_x(design, cad, xs, kink_y=..., length_kink_y=...)`:
- `length_kink_y`: the kink y of the path on which the string length is measured. The twin measures the half length at the CAD Load pose (snapshot `load_pose`) with the string bent there, then adds `delta_Lp`. None = the snapshot's `hook_pin_y_B` (5.352), the default. 3.5236 = the CAD's path today.
- `kink_y`: where the string bends in the solve (the holder). None = the same as `length_kink_y`.
- Whole mechanism at every point: the Load-pose state is solved on the length path, moved to the holder's kink at full draw in ≤ 0.5 mm steps, swept to brace and to the rear-stop end, then exact probes. Nothing is scaled from a slope (NORTH_STAR §7, lesson 2).

**Default unchanged**, bit for bit: `bit_identity` dump on all 6 presets × 3 section modes × 2 widths, old code (d08a84c) against new, **0 of 27 150 leaves differ per case**, files byte-identical. STR-09's holder runs (`kink_y` None / 3.5236 / 10.0 / 8.1, probes at −183.126 / −185.440 / −186.320) are byte-identical too (`docs/strings/bit_identity_STR-11.txt`). Frozen presets and the snapshot are untouched. A DesignSpec field and a dated preset are requested from CORE (CORE-1796118437). Until then the path is this argument.

## 3. Against STR-01's baseline, E 30 / 35 / 40

Whole-draw curve of each run, on its own holder. Brace has no holder, so it depends on the string only. Fill = ΔU / (F × stroke) at full-draw x.

| Run (string on holder) | Brace x | Brace Tp / Ts E 35 N | Stroke mm | F at full draw E 30 / 35 / 40 N | ΔU to full draw E 30 / 35 / 40 J | Fill | Strain bend / +memb % | Cam rotation to full draw |
|---|---|---|---|---|---|---|---|---|
| **STR-01 baseline**: handoff string on 5.352 (`points`) | −38.047 | 18.68 / 24.99 | 145.596 | 443.2 / 517.0 / 590.9 | 16.939 / 19.762 / 22.586 | 0.2625 | 1.0004 / 1.0096 | 85.52° |
| CAD string on 5.352 (length alone) | −37.859 | 20.75 / 27.66 | 145.784 | 457.7 / 534.0 / 610.3 | 17.657 / 20.600 / 23.543 | 0.2646 | 1.0177 / 1.0271 | 86.35° |
| handoff string on the nut 3.5236 (kink alone) | −38.047 | 18.68 / 24.99 | 145.596 | 424.9 / 495.7 / 566.5 | 16.303 / 19.020 / 21.737 | 0.2635 | 0.9874 / 0.9963 | 83.75° |
| **CAD string on its nut 3.5236 (the CAD's path)** | −37.859 | 20.75 / 27.66 | 145.784 | 438.7 / 511.8 / 584.9 | 16.993 / 19.825 / 22.658 | 0.2657 | 1.0049 / 1.0139 | 84.55° |
| **CAD string on the hooks, outer 10.0** | −37.859 | 20.75 / 27.66 | 145.784 | 513.0 / 598.5 / 684.0 | 19.569 / 22.830 / 26.092 | 0.2617 | 1.0509 / 1.0613 | 91.32° |
| CAD string on the hooks, inner 8.1 | −37.859 | 20.75 / 27.66 | 145.784 | 489.1 / 570.6 / 652.1 | 18.745 / 21.869 / 24.994 | 0.2629 | 1.0373 / 1.0473 | 89.22° |

Brace Tp / Ts at E 30 / 40: handoff 16.0 / 21.4 and 21.3 / 28.6 N; CAD string 17.78 / 23.71 and 23.71 / 31.61 N (× E/35). Positive in every case: no slack. Forces scale with E to 10⁻⁹ (`E_scaling_cad_today_hook_outer_rear_stop`). Positions, strains, stroke, fill and cam rotation are E-free.

At the latched x and the rear stop, the same pairs, E 35 (full rows at E 30 / 40 in the JSON):

| Run | Latched −183.135: F N, ΔU J | Rear stop −185.440: F N, ΔU J, strain bend / +memb % | Rear stop −186.320: F N |
|---|---|---|---|
| handoff on 5.352 (baseline) | 511.7, 19.501 | 536.3, 20.709, 1.0181 / 1.0276 | 546.0 |
| CAD string on 5.352 | 528.5, 20.330 | 553.9, 21.577, 1.0352 / 1.0450 | 563.3 |
| handoff on the nut | 490.6, 18.770 | 514.1, 19.928, 1.0051 / 1.0143 | 523.4 |
| CAD string on the nut | **506.6, 19.567** | 530.8, 20.762, 1.0224 / 1.0318 | 540.1 |
| handoff on hooks outer — inner (STR-09) | 572.7 — 546.3 | 600.8 — 572.9, 22.955 — 21.987 | 611.3 — 583.4 |
| CAD string on hooks outer — inner | 592.2 — 564.6 | **619.8 — 591.4**, 23.925 — 22.914, 1.0681 / 1.0788 — 1.0546 / 1.0650 | **630.3 — 601.4** |

## 4. Kink and length, separated (E 35, at full-draw x −183.643)

| Effect | Force | ΔU to full draw | |
|---|---|---|---|
| Length alone: −1.686 per half, kink held at 5.352 | **+16.99 N (+3.29 %)** | +0.838 J | the string "knob" |
| Kink alone: 5.352 → 3.5236, length held at 166.50 + 20 | **−21.29 N (−4.12 %)** | −0.742 J | the holder geometry |
| Both: the CAD path on its own nut | −5.18 N (−1.00 %) | +0.063 J | interaction −0.89 N |
| CAD string minus handoff string, holder fixed | +16.0 (nut) to +19.7 N (hooks outer); +3.25 to +3.40 % | | the same 1.686 mm costs more on a wider holder |

The same split at the latched x: +16.82 / −21.04 / −5.09 N; at the rear stop +17.58 / −22.19 / −5.50 N. Sensitivities: −1.686 mm of string = +10.1 N per mm of string shortening; kink y −11.6 N per mm on the 5.352 → 3.524 step (STR-09 measured +14 N/mm between the hook faces).

**The auditor's estimate** (audit CAD-02.1, `assumed`): +2.5 %, about +13 N on 517 N. **Simulated**: +3.29 % (+17.0 N) for the length alone. The estimate is low by 0.8 points. On the CAD's own path, string on the nut, it is −1.00 % (−5.2 N), because the shorter string comes with a narrower bend. On the holder that actually has the string at full draw, the hooks, the build gives 598.5 N, +15.8 % on 517. The +2.5 % estimate does not describe any state of the build.

## 5. Values above a limit (no limit, check or threshold changed; nothing fixed here)

Limits: 517 N nominal and 600 N overload on the holder (North Star §4); strain 1.0 % (the task's) and, listed beside it, Gabriel's 0.77 % of 2026-12-01; cam rotation 120° (`assumed`). Both force limits are checked at every row. Build string; `limit_table` in the JSON has every row (both strings, all holders, 3 E).

| Build state (CAD string) | E 30 | E 35 | E 40 | E where 517 N / 600 N is reached |
|---|---|---|---|---|
| Hooks outer, rear stop −185.440 | 531.3 (**+14.3** / under) | 619.8 (**+102.8 / +19.8**) | 708.4 (**+191.4 / +108.4**) | **29.19 / 33.88** |
| Hooks inner, rear stop −185.440 | 506.9 (under both) | 591.4 (**+74.4** / under) | 675.8 (**+158.8 / +75.8**) | 30.60 / 35.51 |
| Hooks outer, rear stop hx seat −186.320 | 540.3 (**+23.3** / under) | 630.3 (**+113.3 / +30.3**) | 720.4 (**+203.4 / +120.4**) | 28.71 / 33.32 |
| Hooks inner, rear stop hx seat −186.320 | 515.5 (under both) | 601.4 (**+84.4 / +1.4**) | 687.3 (**+170.3 / +87.3**) | 30.09 / 34.92 |
| Hooks outer, full draw −183.643 | 513.0 (under both) | 598.5 (**+81.5** / under) | 684.0 (**+167.0 / +84.0**) | 30.23 / 35.09 |
| Hooks inner, full draw | 489.1 (under both) | 570.6 (**+53.6** / under) | 652.1 (**+135.1 / +52.1**) | 31.71 / 36.80 |
| **Nut, latched −183.135** (nut, sear, trigger) | 434.2 (under) | 506.6 (under, by 10.4) | 578.9 (**+61.9** / under, by 21.1) | **35.72** / 41.46 |
| Nut, latched with pivot z 16 (−182.073) | 424.9 | 495.7 | 566.5 (**+49.5**) | 36.50 / 42.36 |

Strain (E-free), against 1.0 % and 0.77 %:
- Hooks outer: **1.0509 / 1.0613 %** (bending / with membrane) at full draw, **1.0681 / 1.0788 %** at the rear stop and **1.0764 / 1.0873 %** at −186.320.
- Hooks inner: 1.0373 / 1.0473, 1.0546 / 1.0650 and 1.0631 / 1.0736 % at the same three positions.
- Nut, latched: 0.9999 % bending (under 1.0 by 0.0001), **1.0089 %** with membrane.

Every one of these is over 1.0 % except the nut's bending value, and every one is over 0.77 %. Cam rotation is at most 94.81° (hx seat, outer face): 25.2° of margin to 120°.

Against the handoff string, the CAD string moves the E at which 600 N is reached on the hooks at the rear stop from 34.95 to **33.88 GPa** (outer face) and from 36.65 to 35.51 (inner). It also moves the nut's 517 N from E 36.89 to **35.72**: the nut, at the nominal E, is 10.4 N under the nominal it is sized for. Gabriel 2026-12-01: the carriage hooks, pins and sliders may be re-sized above 600 N; the nut, sear, trigger and latch are not relaxed. Nothing is decided here; the numbers go to the supervisor.

## 6. Where the move of the kink comes from

- **CAD change log.** `Handoff_2026-11-29/CAD_CHANGES_2026-11-29.md` (and the copy in `Claude outputs`) has no entry for the LoadPrimaryString sketch. The string is in context: its kink corner is dimensioned (`D3@Sketch2` = 1.5) from a NutV2 vertex (`strings.Load.primary.positioned_by.external_references`, status 3 in-context). So it moved with the nut without its own entry. The recorded change that moves that face is §4 "NutV2 boss: MidPlane, 6.8 mm" (2026-11-29 session); §10 (2026-11-30, groove narrowed 6.3 → 3.0) does not move the side faces. Whether the handoff read was taken before §4 cannot be told from the files. The relations of 2026-11-29 were not kept (CAD-02 `why.2026-11-29`).
- **Which part defines it.** The nut (NutV2 side face), not the string seat on the carriage. The carriage seat (TRIG-13, open) sets the string's x at the rear stop and is not in the string sketch.
- **Gabriel 2026-12-01:** the 6.8 mm NutV2 with a 3 mm groove is his recent, intended change, and today's CAD string is the build's.
- **The Parallel2 / LimbClamp-2 0.12 mm z fault** (CAD-03; `cam_and_string_z`): both Load strings sit 0.121 lower in z than on 2026-11-29. `draw_force` is a plan-view (x, y) model, so this has no effect on any length or force here. It cannot explain any of the 1.69 mm, which is all in y (§1).

## 7. CAD-10's "2.12 mm and 0.63° from the CAD Load pose"

It is the handoff's own validation gap (HANDOFF 3.1: "with the Load strings it lands within 2 mm / 0.6° of the CAD Load pose"), not the string change. The CAD draws the Load limbs as a constant-curvature arc (R 260.7, 40° tip), placed at Gabriel's FEA pose; it is not an elastica. The string lengths are measured on that drawn pose, and the elastica that carries those lengths settles elsewhere. Solved here on the CAD strings (delta 0, E-free):

| Path | Axle at full draw | Distance to the CAD Load axle (−69.259, 47.317) | Cam angle − CAD |
|---|---|---|---|
| 2026-11-29 (5.352) | (−68.773, 45.250) | 2.123 mm | −0.635° |
| today (3.5236) | (−68.762, 45.266) | 2.110 mm | −0.598° |

Identical at 20 and 25 mm limbs. With the +20 of the build the full-draw axle is 18 mm away (−65.80, 64.74): the CAD Load pose is the pose of the CAD Load string, which is 20 mm shorter than the build's.

## 8. Cable posts: +Y against −Y

The −Y cable is the mirror of the +Y one (`Mirror2`), the same length, but CableKnob-2 sits at \|y\| 27.7769 against 27.6769. Each side solved alone at E 35 with its own post, same Lp and Ls, then the two primary halves joined (one string, frictionless across its holder, linearised with each side's dTp/dLp of −4.56 to −5.42 N/mm):

| State | Fixed split: ΔTp, ΔTs (−Y minus +Y) | Equal tension: length moved to the −Y half | ΔTs (−Y − +Y) |
|---|---|---|---|
| Latched on the nut | −0.041 N, −0.131 N (−0.037 %) | −0.0044 mm | **−0.076 N (−0.022 %)** |
| Rear stop, hooks outer | −0.031 N, −0.049 N (−0.012 %) | −0.0028 mm | **−0.007 N (−0.002 %)** |

The post 0.1 mm further out puts the −Y cable 0.1 mm closer to straight-back, which lowers its lever ratio Ts/Tp by 2.9 × 10⁻⁴ latched (1.36024 → 1.35995) and 2 × 10⁻⁵ at the rear stop. The effect on cable tension is under 0.1 N: negligible against E (±14 %). The twin's `secondary_post_B` (−188.187, 27.677) equals CableKnob-1 to 0.0002.

## 9. Loaded or unstretched lengths, and the string stiffness

`draw_force` treats Lp and Ls as **fixed lengths in every state**: the string model is inextensible, EA = ∞ (rigid). The length constraint `pr["L"] - lp` is enforced exactly at brace and at every draw point (`sim.py`, `eqs`). The CAD sketch lengths (164.81 / 166.50 per half, 165.017 per cable) are drawn geometry in one static pose. No material strain is represented, so they are the length of the string as it lies in that pose, under whatever tension holds it. The model, the CAD and the handoff never say whether a string cut to them is measured slack or under load. If Gabriel makes the strings to these numbers **unstretched**, then at the latch each string is longer by T·L/EA and the bow is softer.

At the latched x, E 35. Fixed point on L(1 + T/EA), solved separately for the latched state and for brace; L = the convention lengths (`assumed`); one EA for string and cable (`assumed`). Stored energy = limb ΔU plus string strain energy (2 halves + 2 cables, T²L/2EA):

| EA (assumed) | Handoff string on 5.352: limb ΔU / strings / total J | **CAD string on the nut (build)**: limb ΔU / strings / total J | Build: nut force N, stretch per half / per cable mm |
|---|---|---|---|
| rigid (the model) | 19.501 / 0 / **19.501** | 19.567 / 0 / **19.567** | 506.6, 0 / 0 |
| 600 kN | 19.390 / 0.056 / 19.445 | 19.458 / 0.054 / **19.512** | 504.7, 0.080 / 0.097 |
| 300 kN | 19.279 / 0.111 / **19.390** | 19.350 / 0.108 / **19.458** | 502.9, 0.159 / 0.193 |
| 150 kN | 19.062 / 0.218 / 19.280 | 19.137 / 0.213 / **19.351** | 499.3, 0.316 / 0.383 |
| 75 kN | 18.640 / 0.425 / **19.065** | 18.725 / 0.415 / **19.140** | 492.3, 0.624 / 0.757 |

The auditor's estimate (19.39 J at 300 kN, 19.07 J at 75 kN, 19.497 J rigid; `assumed`, on the handoff string at −183.126) is reproduced: 19.390 / 19.065 / 19.501 J at −183.135. For the build, an unstretched-length convention takes 0.06 to 0.43 J off the shot (−0.3 to −2.2 %) and 2 to 14 N off the nut, across EA 600 to 75 kN. No existing mode changes. This answer goes to BAL by request.

## 10. Conservation and convergence (the variant, E 35)

Work on the holder = limb energy gain: to full draw +0.42 mJ (hooks outer) and +0.68 mJ (nut); from brace to the latched x on the nut −0.69 mJ; to the rear stop on the hooks −0.36 mJ. The STR-01 tolerance is 0.01 J. The study runs every (string, holder) pair, and the largest |W − ΔU| at full draw is 0.68 mJ (CAD string on the frozen-design nut). As in STR-01 §4, the remainder is the first ~2 mm of the draw that the sweep does not solve.

Step halving (exact solves, CAD string):

| Variant | Latched on nut: F N | ΔU J | strain bend / +memb % | W − ΔU mJ | Rear stop hooks outer: F N | ΔU J | Full draw (nut run): ΔU J, stroke, cam rot., brace Tp |
|---|---|---|---|---|---|---|---|
| nominal (0.5 mm, 60 RK4, 0.025 cam) | 506.5705 | 19.56671 | 0.999873 / 1.008890 | −0.69 | 619.8271 | 23.92475 | 19.82537, 145.7844, 84.5479°, 20.7479 |
| draw step 0.25 / 0.125 | 506.5705 / 506.5705 | 19.56671 / 19.56671 | same | −0.85 / −0.99 | 619.8271 / 619.8271 | 23.92475 / 23.92475 | identical |
| RK4 120 / 240 | 506.5705 / 506.5705 | 19.56671 / 19.56670 | same | −0.69 / −0.69 | 619.8270 / 619.8270 | 23.92502 / 23.92508 | 19.82537 / 19.82538 |
| cam polyline 0.0125 / 0.00625 | 506.5704 / 506.5704 | 19.56671 / 19.56671 | same | −0.69 / −0.69 | 619.8271 / 619.8271 | 23.92475 / 23.92475 | identical |
| all halved / all quartered | 506.5704 / 506.5704 | 19.56671 / 19.56671 | same | −0.84 / −0.98 | 619.8271 / 619.8271 | 23.92502 / 23.92508 | 19.82537 / 19.82538 |

Every value holds to 6 or 7 significant figures in both directions. The largest move is the rear-stop ΔU, +0.33 mJ with the RK4 count. The auditor's independent elastica (`indep.py`, DOP853 at rtol 10⁻¹², closed-form track geometry) run on this branch at delta_Lp 20 − 1.685 agrees with the twin to the digit on force and to 0.3 mJ on U at every holder and position (`STR.scratch/str11/indep35.out`).

## 11. Not done here

- **The nut bend per CAD-11's read** (unaudited, branch): the string's centreline arc about the NutV2 edge fillet, centre y 2.900, R 2.0, against the sketch's 3.5236, R 1.5. Not run. It needs the kink radius as a parameter (string x = kink x − R moves with it). The sketch's kink is what the CAD string is drawn on, and Gabriel named that string. For STR-12 / the next STR task once CAD-11 is audited.
- The hand-over from hooks to nut, the shot itself (string on the nock), string friction at the kinks, the serving's thickness, 3D effects.
- The CAD-11 cam track beyond the R6 corner (R6 → tangent straight → R8 hub arc): the twin's track (flat + R33) is unchanged. At the rear stop on the hooks the string is on the corner or the flat (STR-09 §8.3); whether the two tracks differ there is for STR-12.
