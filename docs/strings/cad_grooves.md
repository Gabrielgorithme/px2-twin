# Draw curve on the cam grooves the part has (CAD-11), and the hook edge the string bears on

STR-15, 2026-12-02. Every force, energy, strain and angle from a solve is `simulated` (draw_force, whole mechanism
at every position). E is `assumed` (35 GPa, range 30–40), solved directly at 30, 35 and 40, not scaled. Which hook
seat applies is `assumed` (both are run). The cord diameter Ø3 is the CAD's. Bend-ratio figures are `assumed`
(literature, §5). Track geometry is CAD geometry from `data/cad_snapshots/2026-12-01_cam_grooves_hooks.json`
(CAD-11, merged), nothing measured.

Generator: `python -m px2_twin.sims.string_opt.cad_grooves_study --workers 4` →
`docs/strings/cad_grooves_metrics.json`, `docs/strings/cad_grooves_curve_E35.csv`. Track builder:
`px2_twin/sims/string_opt/cad_grooves.py`. Tests: `px2_twin/sims/string_opt/test_cad_grooves.py`.

## 0. Answer

- **Today's build never reaches the end of the R6 groove.** On the STR-11 build string the primary leaves the cam
  on R6 at 171.18° at brace, goes furthest round at **151.57° (draw 73.3 mm)**, and is back at 179.97° at full draw
  (hooks, E-independent). The groove ends at 132.079°: 19.5° of margin. The cable leaves R28 at 20.53° at most
  (R28 ends at 56.528°), so the R5 corner is never reached either.
- **So the CAD grooves change nothing on today's build.** CAD minus twin, whole curve brace to the rear stop:
  at most **+0.0026 N** (E 35, hooks), +0.0029 N at E 40; energy −0.00007 J; the length Lp −0.0001 mm. This is
  the rounding of the twin's centres (R33 (0.439, 0.493) against (0.4394, 0.4932), etc.), not the grooves.
- **Many map builds do reach it** (§3): 682 of STR-02's 914 valid rows, every STR-02 headline pick but today's and
  the strings-only pick, and 9 of the 16 STR-13 geometries other than today's, mostly in mid-draw. Re-solved on the
  CAD grooves (§4), they move by at most −0.019 J and ±0.003 N against the mesh track they were solved on: the
  picks stand. The brace moves forward up to 0.90 mm where it leaves on the hub, which puts STR-02's 1.2 % what-if pick forward of the catch (§4).

## 1. The tracks

| | Twin (frozen snapshot, HANDOFF 3.1) | CAD (CAD-11) | Key |
|---|---|---|---|
| Primary | R33 270→180°, flat 6.879, **R6 180→61.9°**; 71.083 mm | R33 270→180°, flat 6.879, R6 180→**132.079°**, **tangent straight 23.046**, **R8 hub 132.079→−21.794°**, groove end (−0.6867, 18.3618); **108.264 mm** | `cam.primary_track.pitch_curve_for_twin.segments_from_fixed_point` |
| | same curve to 63.733 mm (R6 at 132.079°) | | `length_cad_until_R6_ends_mm` |
| Cable | R8 204.1→326.7°, R28 −33.3→56.5° (rounded); 61.010 mm | R8 −155.882→−33.318°, R28 −33.318→**56.528°**, **R5 56.528→148.798°** (last seated cord, not the sweep end 166.119°); **69.073 mm** | `cam.cable_track.path_from_open_end`, `.R5_corner.a_to_deg`, `.length_fixed_point_to_last_seated_cord_mm` |

The CAD tracks are G1 and turn one way (primary 291.6°, cable 304.2°), so a string from an outside point has one
tangent point (tested). The straight is built straight; a string never leaves from inside it (its tangent point
jumps from the R6 end to the hub start when the string's line crosses the straight's line, length and lever arm
continuous). An R 400 / 1600 arc instead of the straight is in §4.3.

`cad_grooves.cad_track()` swaps draw_force's cam polyline builder for the solves inside the block, as
`mesh_track.primary_track("mesh")` does; neither the frozen snapshot nor draw_force is edited, and draw_force's memo
is off while it is swapped.

## 2. Today's build (STR-11 string) on the CAD grooves against the twin's track

Build: the CAD's Load string, half length measured at kink y 3.5236 (164.810), + delta_Lp 20 = Lp 184.810.
Hooks at kink y 10.000 (CAD-11, sharp edge, R1.5 rule) from brace to full draw and on to the rear stop; nut at
3.5236 (the CAD string's bend) for the latch. Positions: full draw −183.643 (engine), latched −183.135
(latch_contact), rear stop = rear pin −183.52 + seat C x.

**Rear stop seats (SUP 18:40, CAD-11):** notch bottom C(−2.656, 18.669) for μ < 0.1795 → string x −186.176;
no-sliding seat C(−2.785, 19.389) above it → −186.305. Which applies is `assumed`; both are run. The handoff's
C(−2.8, 19.5) (−186.320) and latch_contact's rear stop (−185.440) are beside them. The seats differ in z too
(0.72 mm); the plan-view solve has no z.

CAD grooves, E 30 / **35** / 40 (twin within 0.003 N and 0.0001 J everywhere, §0):

| State | Holder | Force N | U above brace J | Strain bend + membrane % | Cam rot. | Turn at kink |
|---|---|---|---|---|---|---|
| Full draw −183.643 | hooks 10.0 | 513.0 / **598.5** / 684.0 | 19.569 / **22.830** / 26.092 | 1.0613 | 91.32° | 82.54° |
| **Latched −183.135 (shot)** | nut 3.5236 | 434.2 / **506.6** / 578.9 | 16.771 / **19.567** / 22.362 | 1.0089 | 83.9° | 77.12° |
| Rear stop, notch-bottom seat −186.176 | hooks | 538.8 / **628.6** / 718.4 | 20.901 / **24.384** / 27.867 | 1.0859 | | 83.83° |
| Rear stop, no-sliding seat −186.305 | hooks | 540.1 / **630.2** / 720.2 | 20.970 / **24.465** / 27.960 | 1.0872 | | 83.90° |
| Rear stop, latch_contact −185.440 | hooks | 531.3 / 619.8 / 708.4 | 23.925 (E 35) | 1.0788 | | 83.46° |
| Rear stop, handoff seat −186.320 | hooks | 540.3 / 630.3 / 720.4 | 24.475 (E 35) | 1.0873 | | 83.91° |

Whole curve, E 35: stroke 145.784 mm; on the nut ΔU to full draw 19.825 J, peak 511.8 N, fill 0.2657; on the hooks
22.830 J, 598.5 N, fill 0.2617. Brace Tp / Ts 20.75 / 27.66 N (Tp > 0: not slack). W − ΔU ≤ 0.7 mJ. Monotonic.
Curve: `cad_grooves_curve_E35.csv` (both tracks, both holders).

Limits, listed, nothing changed: the hooks are over 600 N at the rear stop from **E 33.41 GPa** (notch-bottom
seat; 33.33 at the no-sliding seat) and over 517 N at every E on the rear-stop seats. Strain with membrane is over
1.0 % on the hooks everywhere and 1.0089 % on the nut at the latch. The nut carries 506.6 N at E 35 (517 N at
E 35.72).

## 3. Which STR-02 / STR-13 builds pass 132.079°

**STR-02 map** (`docs/strings/map_sweep.csv`, angle about the R6 centre where the primary leaves the cam, at brace,
full draw and the least over the draw; count by `str02_rows`):

| Rows | n | past 132.079° somewhere | at brace | at full draw | only mid-draw | of those past: twin / mesh track | cable past 56.528° |
|---|---|---|---|---|---|---|---|
| all solved with angles | 5 462 | 4 416 | 3 481 | 1 399 | 935 | 2 613 / 1 803 | 0 |
| status ok | 4 898 | 3 854 | 2 921 | 949 | 933 | 2 303 / 1 551 | 0 |
| **valid (t 5, 1.0 %, ≤ 30 mm)** | **914** | **682** | 462 | 195 | **220** | **190 / 492** | 0 |

- The mesh-track rows (492 valid) ran on a straight and corner read from the tessellation; §4 shows that track and
  the CAD's give the same result to 0.02 J.
- **188 valid twin-track rows pass 132.079° in mid-draw only.** STR-02's `track_ok` kept them because brace and
  full draw leave inside the groove: stored energy, peak, strain and fill depend on those two poses only, so they
  stand. Their mid-draw curve and hand force were solved on the twin's R6 arc, which the part does not have
  (§4 gives the size: up to 5 N on the curve, 1.6 N on the hand peak). 2 more valid twin rows leave at brace or
  full draw between 131.82° (the mesh read STR-02 used) and 132.079°: by CAD-11 they are past the groove end.
- No row's cable reaches the end of R28 (largest 52.3°, STR-02), so the R5 corner plays no part anywhere.

**Headline builds** (STR-02 `map_summary.json` details; STR-13 `buildable_summary.json` on branch task/STR-13,
not merged), solved again on the CAD grooves at E 35:

| Source | Build | Brace leaves on | Furthest (s from fixed point) | Past 132.079° over draw | Full draw leaves on |
|---|---|---|---|---|---|
| STR-02 | today's build | R6 169.9° | R6 151.4° (61.7 mm, at draw 73.1) | no | R6 177.3° |
| STR-02 | max energy, own side, <= 30 | R8 hub 126.7° | R8 hub 111.5° (89.7 mm, at draw 57.1) | **yes**, draw 0.0–116.1 mm | R6 153.8° |
| STR-02 | max energy, knob moved along x only (CAD y) | R6 134.6° | R8 hub 119.1° (88.6 mm, at draw 57.5) | **yes**, draw 6.0–104.0 mm | R6 160.4° |
| STR-02 | max energy, own side, primary not on the flat | R6 133.4° | R8 hub 117.9° (88.8 mm, at draw 57.6) | **yes**, draw 3.1–106.1 mm | R6 158.9° |
| STR-02 | max energy, own side, <= 25 (CAD stack) | R8 hub 123.0° | R8 hub 108.0° (90.1 mm, at draw 58.9) | **yes**, draw 0.0–125.9 mm | R6 145.3° |
| STR-02 | max energy, own side, not on the flat, <= 25 | R6 137.7° | R8 hub 122.3° (88.1 mm, at draw 58.2) | **yes**, draw 13.7–98.7 mm | R6 161.4° |
| STR-02 | max energy, any anchor (through the body) | R8 hub 128.3° | R8 hub 112.7° (89.5 mm, at draw 59.0) | **yes**, draw 0.0–117.0 mm | R6 152.4° |
| STR-02 | strings only (CAD anchor) | R6 157.4° | R6 139.8° (62.9 mm, at draw 73.3) | no | R6 164.3° |
| STR-02 | max energy, own side, hand <= today | R8 hub 111.9° | R8 hub 97.9° (91.6 mm, at draw 55.9) | **yes**, draw 0.0–135.9 mm | R6 138.9° |
| STR-02 | max energy, t6, own side | R8 hub 113.3° | R8 hub 100.0° (91.3 mm, at draw 54.3) | **yes**, draw 0.0–128.3 mm | R6 144.5° |
| STR-02 | max energy, 1.2 % (what-if), own side | R8 hub 118.9° | R8 hub 103.4° (90.8 mm, at draw 55.7) | **yes**, draw 0.0–123.2 mm | R6 152.1° |
| STR-13 | today | R6 169.9° | R6 151.4° (61.7 mm, at draw 73.1) | no | R6 177.3° |
| STR-13 | slot|P1_w30 | R6 159.9° | R6 142.1° (62.7 mm, at draw 73.5) | no | R6 166.8° |
| STR-13 | ear|P1_w30 | R6 158.8° | R6 141.2° (62.8 mm, at draw 73.0) | no | R6 166.1° |
| STR-13 | body|P1_w30 | R6 132.7° | R8 hub 117.2° (88.9 mm, at draw 56.6) | **yes**, draw 2.1–106.1 mm | R6 159.3° |
| STR-13 | body|P1_w25 | R6 145.5° | R8 hub 130.0° (87.1 mm, at draw 63.4) | **yes**, draw 42.9–83.4 mm | R6 163.7° |
| STR-13 | body|P2 | R6 173.4° | R6 158.3° (61.0 mm, at draw 63.4) | no | R33 189.2° |
| STR-13 | between|P1_w30 | R6 132.7° | R8 hub 117.4° (88.8 mm, at draw 55.8) | **yes**, draw 2.3–104.8 mm | R6 160.5° |
| STR-13 | between|P1_w25 | R6 138.8° | R8 hub 123.5° (88.0 mm, at draw 58.4) | **yes**, draw 17.4–95.9 mm | R6 162.7° |
| STR-13 | between|P2 | R6 153.3° | R6 139.5° (63.0 mm, at draw 61.7) | no | R6 167.8° |
| STR-13 | body|P2_w25 | R6 175.0° | R6 159.9° (60.8 mm, at draw 62.9) | no | R33 191.5° |
| STR-13 | between|P2_w25 | R6 163.1° | R6 148.9° (62.0 mm, at draw 61.4) | no | R6 178.8° |
| STR-13 | roomy_pair_for_B(-165,-15)|P1_w30 | R6 151.8° | R6 135.3° (63.4 mm, at draw 69.0) | no | R6 163.1° |
| STR-13 | B(-115,45)|P1_w30 | R6 134.0° | R8 hub 118.6° (88.7 mm, at draw 56.1) | **yes**, draw 4.6–102.6 mm | R6 161.7° |
| STR-13 | B(-115,45)|P2_w25 | R6 132.4° | R8 hub 118.7° (88.7 mm, at draw 55.3) | **yes**, draw 2.3–103.8 mm | R6 157.2° |
| STR-13 | B(-115,45)|P2 | R6 132.4° | R8 hub 118.7° (88.7 mm, at draw 55.3) | **yes**, draw 2.3–103.8 mm | R6 157.2° |
| STR-13 | nearest_to_B(-95,60)_whatif12_-95_60|P2_w25 | R6 133.7° | R8 hub 120.1° (88.5 mm, at draw 54.0) | **yes**, draw 4.0–99.5 mm | R6 160.6° |
| STR-13 | nearest_to_B(-95,60)_whatif12_-95_60|P2 | R6 133.7° | R8 hub 120.1° (88.5 mm, at draw 54.0) | **yes**, draw 4.0–99.5 mm | R6 160.6° |

- STR-02: every pick but today's build and the strings-only pick passes. All of them that pass were solved on the
  mesh track except "max energy, own side, not on the flat, ≤ 25", solved on the twin track and past in mid-draw.
- STR-13: 9 of its 16 geometries other than today's pass, all in mid-draw (brace on R6 at 132.4–145.5°, then the
  straight and the hub). STR-13 flags only a brace past 132.079° (its acceptance 14); **none of its picks is
  flagged, yet body P1 30 / 25 mm (24.82 / 22.22 J), between P1 30 / 25 mm and B(−115, 45) run over the straight
  and onto the R8 hub for 40–104 mm of the draw**. They were solved on the mesh track, so their numbers hold (§4). Its P2 picks (≤ 0.77 %) and the slot,
  ear and roomy-pair builds stay in the groove.

## 4. Those builds on the CAD grooves against the mesh track

Same inputs as each build's source (E 35, `scaled_25mm`, its width, absolute cable length; Lp from STR-02/13 with
the handoff Lp0 166.496), mesh track (what they were solved on) against the CAD grooves. Hand force from
carriage_statics on each curve (frozen lever, as in STR-02). Positions and strains do not depend on E and forces and energies scale with it exactly (today's build, §2:
513.0 / 598.5 / 684.0 N = 30 / 35 / 40 × 17.10 N/GPa), so E 30 and 40 are these × 30/35 and × 40/35.

| Source | Build | Stored J mesh → CAD | Peak N | Fill | Hand N | Brace x mesh → CAD | Brace Tp N | Max \|ΔF\| over the curve N (at x) | W − ΔU mJ (CAD) |
|---|---|---|---|---|---|---|---|---|---|
| STR-02 | today's build | 19.762 → 19.762 (-0.0001) | 517.01 (+0.001) | 0.2625 (-0.0000) | 100.9 (-0.00) | -38.05 → -38.05 | 18.7 (+0.00) | 0.00 (-186.3) | -0.45 |
| STR-02 | max energy, own side, <= 30 | 24.782 → 24.777 (-0.0055) | 517.07 (+0.001) | 0.3325 (-0.0019) | 121.4 (-0.06) | -40.34 → -39.55 | 44.8 (-0.55) | 3.16 (-151.1) | -2.36 |
| STR-02 | max energy, knob moved along x only (CAD y) | 24.651 → 24.651 (-0.0001) | 516.99 (+0.001) | 0.3312 (-0.0000) | 119.0 (-0.00) | -39.65 → -39.65 | 45.6 (-0.00) | 1.87 (-138.1) | -2.73 |
| STR-02 | max energy, own side, primary not on the flat | 24.676 → 24.676 (-0.0001) | 516.98 (+0.001) | 0.3323 (-0.0000) | 119.8 (-0.00) | -40.01 → -40.01 | 45.0 (-0.00) | 2.09 (-140.6) | -2.13 |
| STR-02 | max energy, own side, <= 25 (CAD stack) | 21.870 → 21.863 (-0.0073) | 516.96 (-0.001) | 0.2939 (-0.0018) | 109.2 (-1.07) | -40.58 → -39.76 | 32.0 (-0.33) | 3.48 (-161.1) | -1.18 |
| STR-02 | max energy, own side, not on the flat, <= 25 | 21.583 → 21.583 (-0.0001) | 516.96 (-0.000) | 0.2886 (-0.0000) | 102.9 (-0.00) | -38.99 → -38.99 | 37.0 (-0.00) | 1.08 (-131.1) | -1.37 |
| STR-02 | max energy, any anchor (through the body) | 25.061 → 25.058 (-0.0033) | 516.97 (+0.001) | 0.3377 (-0.0019) | 125.0 (-0.35) | -40.89 → -40.11 | 42.0 (-0.52) | 3.23 (-152.1) | -2.19 |
| STR-02 | strings only (CAD anchor) | 19.799 → 19.799 (-0.0001) | 517.04 (-0.000) | 0.2635 (-0.0000) | 102.5 (-0.00) | -38.32 → -38.32 | 17.6 (-0.00) | 0.00 (-156.1) | -0.56 |
| STR-02 | max energy, own side, hand <= today | 20.654 → 20.636 (-0.0179) | 517.02 (-0.002) | 0.2754 (-0.0020) | 99.4 (-0.92) | -39.63 → -38.73 | 32.1 (-0.24) | 4.54 (-170.6) | -1.08 |
| STR-02 | max energy, t6, own side | 23.386 → 23.366 (-0.0194) | 517.04 (+0.002) | 0.3154 (-0.0022) | 114.0 (-1.31) | -41.25 → -40.36 | 37.6 (-0.14) | 5.10 (-165.1) | -2.74 |
| STR-02 | max energy, 1.2 % (what-if), own side | 27.440 → 27.420 (-0.0195) | 517.08 (+0.002) | 0.3627 (-0.0024) | 128.5 (-1.57) | -38.28 → -37.44 | 56.4 (-0.65) | 4.58 (-156.6) | -2.21 |
| STR-13 | today | 19.762 → 19.762 (-0.0001) | 517.01 (+0.001) | 0.2625 (-0.0000) | 100.9 (-0.00) | -38.05 → -38.05 | 18.7 (+0.00) | 0.00 (-186.3) | -0.45 |
| STR-13 | slot|P1_w30 | 19.814 → 19.814 (-0.0001) | 516.99 (-0.000) | 0.2635 (-0.0000) | 102.3 (-0.00) | -38.17 → -38.17 | 17.7 (-0.00) | 0.00 (-155.1) | -0.66 |
| STR-13 | ear|P1_w30 | 19.909 → 19.908 (-0.0001) | 517.00 (-0.000) | 0.2647 (-0.0000) | 102.7 (-0.00) | -38.17 → -38.17 | 18.2 (-0.00) | 0.00 (-154.6) | -0.70 |
| STR-13 | body|P1_w30 | 24.824 → 24.824 (-0.0001) | 517.00 (+0.001) | 0.3344 (-0.0000) | 119.8 (-0.00) | -40.06 → -40.06 | 46.9 (-0.00) | 2.18 (-141.1) | -2.22 |
| STR-13 | body|P1_w25 | 22.225 → 22.225 (-0.0001) | 517.01 (+0.001) | 0.2956 (-0.0000) | 109.3 (-0.00) | -38.22 → -38.22 | 32.3 (-0.00) | 0.15 (-115.6) | -1.64 |
| STR-13 | body|P2 | 15.412 → 15.412 (-0.0000) | 450.33 (+0.003) | 0.2386 (-0.0000) | 82.7 (+0.00) | -40.22 → -40.22 | 5.1 (-0.00) | 0.00 (-186.3) | -0.57 |
| STR-13 | between|P1_w30 | 24.652 → 24.652 (-0.0001) | 517.00 (+0.001) | 0.3317 (-0.0000) | 117.8 (-0.00) | -39.89 → -39.89 | 48.1 (-0.00) | 2.09 (-139.1) | -2.52 |
| STR-13 | between|P1_w25 | 21.772 → 21.772 (-0.0001) | 516.99 (+0.000) | 0.2906 (-0.0000) | 103.6 (-0.00) | -38.71 → -38.71 | 37.6 (-0.00) | 0.93 (-128.1) | -1.82 |
| STR-13 | between|P2 | 15.888 → 15.888 (-0.0001) | 531.53 (-0.001) | 0.2087 (-0.0000) | 86.4 (-0.00) | -40.41 → -40.41 | 5.1 (-0.00) | 0.00 (-186.3) | -0.20 |
| STR-13 | body|P2_w25 | 12.801 → 12.801 (-0.0000) | 369.36 (+0.003) | 0.2417 (-0.0000) | 68.4 (+0.00) | -40.23 → -40.23 | 5.1 (-0.00) | 0.00 (-186.3) | -0.54 |
| STR-13 | between|P2_w25 | 13.182 → 13.182 (-0.0001) | 438.75 (+0.000) | 0.2088 (-0.0000) | 71.0 (-0.00) | -39.74 → -39.74 | 5.3 (-0.00) | 0.00 (-143.1) | -0.25 |
| STR-13 | roomy_pair_for_B(-165,-15)|P1_w30 | 20.591 → 20.591 (-0.0001) | 516.99 (-0.000) | 0.2738 (-0.0000) | 104.4 (-0.00) | -38.18 → -38.18 | 23.0 (-0.00) | 0.00 (-155.6) | -1.01 |
| STR-13 | B(-115,45)|P1_w30 | 24.649 → 24.649 (-0.0001) | 517.00 (+0.002) | 0.3309 (-0.0000) | 117.5 (-0.00) | -39.56 → -39.56 | 48.1 (-0.00) | 1.88 (-136.6) | -2.16 |
| STR-13 | B(-115,45)|P2_w25 | 12.237 → 12.237 (-0.0001) | 295.43 (+0.000) | 0.2942 (-0.0000) | 62.5 (-0.00) | -42.83 → -42.83 | 14.3 (-0.00) | 1.01 (-141.1) | -1.09 |
| STR-13 | B(-115,45)|P2 | 14.685 → 14.684 (-0.0001) | 354.51 (+0.001) | 0.2942 (-0.0000) | 75.0 (-0.00) | -42.83 → -42.83 | 17.2 (-0.00) | 1.21 (-141.1) | -1.31 |
| STR-13 | nearest_to_B(-95,60)_whatif12_-95_60|P2_w25 | 12.074 → 12.074 (-0.0001) | 283.33 (+0.001) | 0.3012 (-0.0000) | 60.4 (-0.00) | -42.14 → -42.14 | 16.9 (-0.00) | 0.84 (-135.6) | -1.29 |
| STR-13 | nearest_to_B(-95,60)_whatif12_-95_60|P2 | 14.489 → 14.489 (-0.0001) | 340.00 (+0.001) | 0.3012 (-0.0000) | 72.4 (-0.00) | -42.14 → -42.14 | 20.3 (-0.00) | 1.01 (-135.6) | -1.54 |

- **Stored energy moves by at most −0.019 J, peak by ±0.003 N, strain by < 0.00001 %.** The mesh track reproduced
  the CAD's grooves for every pick; no pick, ranking or STR-13 conclusion changes.
- **Where the brace leaves on the hub, the brace moves forward 0.78–0.90 mm** (e.g. STR-02's main pick −40.34 →
  −39.55): the mesh corner (fitted bottom R6.51, centre fitted) is not exactly the R8 hub. Fill drops by up to
  0.0024 and brace Tp by up to 0.65 N. The catch margin of the main pick is 1.54 mm (brace −39.55 against the catch
  seat −38.01), down from 2.33. **STR-02's 1.2 % what-if pick (B(−115, 27.7)) braces at −37.44 on the CAD
  grooves, 0.57 mm forward of the catch seat**: by STR-02's own rule it is no longer valid. It is a what-if beyond
  the 1.0 % default, not a pick for the build.
- Mid-draw the curve differs by up to 5.1 N (t 6 pick, x −165.1) and the hand peak by up to −1.6 N.

### 4.3 Straight as an arc, cable track, solver steps (STR-02 main pick, B(−130, 25), on the CAD grooves)

| Variant | Stored J | Peak N | Fill | Hand N |
|---|---|---|---|---|
| straight (default) | 24.7767 | 517.0740 | 0.33254 | 121.44 |
| straight as R 1600 | 24.7767 | 517.0740 | 0.33254 | 121.39 |
| straight as R 400 | 24.7764 | 517.0740 | 0.33254 | 121.22 |
| CAD primary, twin cable | 24.7767 | 517.0745 | 0.33254 | 121.44 |
| all steps ÷ 2 | 24.7761 | 517.0740 | 0.33253 | 121.44 |
| all steps ÷ 4 | 24.7760 | 517.0739 | 0.33253 | 121.44 |
| mesh track | 24.7821 | 517.0733 | 0.33446 | 121.50 |

Steps ÷ 2 and ÷ 4 (draw step, RK4 steps, cam polyline step together) move the energy by −0.0006 and −0.0007 J,
less than a tenth of the mesh–CAD difference; both directions of change are small and monotone with the step. The
cable's R5 corner and its CAD rounding change nothing (cable leaves R28 at ≤ 41° on every build here).

## 5. Hook edge: the bend the cord needs and the load on the edge

**Geometry (CAD-11):** the string leaves each 1.9 mm PlateSliderV3 at its outer face, |y| 10.000, over a **sharp
90° edge** (no fillet or chamfer on either plate, `hooks.edge_break`), at either seat. The cord turns there by the
solved angle: 82.54° at full draw, 83.46–83.91° at the rear stop (geometry, E-independent; CAD-11's 83° drawn
figure was illustrative).

**Load per plate edge** (simulated, CAD grooves): resultant 2 Tp sin(turn/2), i.e. the side load Tp (1 − |u_y|)
and the along-x load hook/2 together. Line load = resultant over a contact the width of the Ø3 cord
(`assumed`, no flattening). Bearing pressure on an edge radius r: Tp / ((r + 1.5) · 3).

| E | State | Tp N | Turn | Resultant per edge N | Side / along x N | Line load N/mm | Pressure, sharp / R1.5 / R3 / R4.5 MPa |
|---|---|---|---|---|---|---|---|
| 30 | full draw | 258.7 | 82.54° | 341.3 | 225.1 / 256.5 | 113.8 | 57.5 / 28.7 / 19.2 / 14.4 |
| 30 | rear stop, notch bottom | 271.0 | 83.83° | 362.0 | 241.9 / 269.4 | 120.7 | 60.2 / 30.1 / 20.1 / 15.1 |
| 35 | full draw | 301.8 | 82.54° | 398.1 | 262.6 / 299.3 | 132.7 | 67.1 / 33.5 / 22.4 / 16.8 |
| **35** | **rear stop, notch bottom** | **316.1** | 83.83° | **422.4** | 282.2 / 314.3 | **140.8** | 70.3 / 35.1 / 23.4 / 17.6 |
| 35 | rear stop, no-sliding seat | 316.9 | 83.90° | 423.6 | 283.2 / 315.1 | 141.2 | 70.4 / 35.2 / 23.5 / 17.6 |
| 40 | full draw | 344.9 | 82.54° | 455.0 | 300.1 / 342.0 | 151.7 | 76.7 / 38.3 / 25.6 / 19.2 |
| **40** | **rear stop, no-sliding seat** | **362.1** | 83.90° | **484.2** | 323.7 / 360.1 | **161.4** | 80.5 / 40.2 / 26.8 / 20.1 |

"Sharp" is the CAD's own kink rule (cord centreline R1.5 about the edge, i.e. the cord bent round a zero radius);
the real contact is a line on a sharp corner, and its pressure has no finite value.

**What the cord needs** (`assumed`, literature; HMPE / Dyneema, D = bend diameter at the cord's inner face,
d = cord diameter):
- RYA, HMPE rope guidance: about 50 % of breaking strength at D/d 1:1, 65 % at 2:1; about 8:1 or more to keep
  full strength. Knots and sharp bends cut HMPE strength by up to 80 %.
- Cortland, Plasma (UHMWPE) slings: 65 % at 1:1, 72.5 % at 2:1, 75 % at 3:1, 80 % at 5:1, 82.5 % at 8:1.
- Seahorse (rope fatigue): doubling D/d roughly triples bending-fatigue life.
- A sharp 90° edge is D/d = 0, below every chart: treat it as a cutting edge under 340–480 N per plate.
- On the cam the cord already bends at the R6 primary pitch (groove bottom R4.5, D/d 3.0) and the cable R5 corner
  (bottom R3.5, D/d 2.3). The hook edge should not be the worst bend in the string.

**Proposal for CAD-06** (not a CAD change; geometry to be checked by CAD):

| Option | Edge / saddle radius | D/d | Strength kept (charts) | Fits? | Cost |
|---|---|---|---|---|---|
| As is | sharp | 0 | unknown, cutting | — | — |
| A. Edge break on the plate | R1.5 on the outer notch edge (the most a 1.9 mm plate takes with a 0.4 mm land) | 1.0 | 50–65 % | yes, inside the plate | radius-corner tool or file; bend moves inward: on the CAD rule the kink becomes R3.0 about the edge's centre at y 8.5, so the string path and the hook force change and must be re-solved (draw_force has no kink-radius argument yet) |
| **B. Rounded saddle outside each plate** | **R ≥ 3.0** (D/d 2), R4.5 to match the cam's R6 groove (D/d 3) | 2–3 | 65–75 % | **needs y room**: the cord leaves at y 10.0 and the outer sliders sit at y 10.5–14.5 (CAD-11, interference at the rear stop not checked, CAD-04) | a new part or a boss on the plate; the kink moves outward (≈ +14 N hook force per mm of kink y, STR-09), so the hook force rises |
| C. Thicker plate, R ≥ 3 edge | t ≥ 3.0 outward | ≥ 2 | 65–75 % | outer face 11.1 against the outer body plate's inner face 10.5: interferes (baseline.md §10.6) | y stack change |

Pick: **B with R4.5 if the y stack can give about 4.5 mm beyond the plate face; A as the minimum** that every
option should include (no build should run a loaded Dyneema string over a sharp 6061 edge). Either way the hook
kink and the hook force are re-solved after the change.

## 6. What this does not do

- The nut on CAD-11's rule (y 2.900, R2.0) is not run: draw_force has one kink radius (1.5). The nut here is the CAD
  string's 3.5236, R1.5, as in STR-11.
- The seat z (0.72 mm between the two seats) and the cord's own thickness across the plate are not in the plan
  solve.
- The cord is the CAD's Ø3; the real string diameter, strand count and serving are not in the CAD.
- No CAD read of my own; every track value is CAD-11's snapshot.

Sources (bend ratio, `assumed`): [RYA, HMPE rope](https://www.rya.org.uk/knowledge/safety/look-after-yourself/hmpe-rope);
[Cortland slings](https://cdn.shopify.com/s/files/1/0513/4935/6723/files/Cortland_Slings.pdf);
[Seahorse, rope fatigue](https://www.seahorsemagazine.com/article/december-2016/fatigue).
