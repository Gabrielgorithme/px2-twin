# Limb root and tip at the clamp edges (STR-08, fix list #16)

Every force, strain and position below is `simulated` on preset `frozen_2026_11_29`, snapshot
`2026-11-29_baseline`, with STR-10's two-support root and the CAD tip grip (`root + tip`). E is `assumed`
(35 GPa, range 30 to 40). Contact pressures are `simulated` by a 2D half-space line-contact solver on the
solved limb shape, with `assumed` elastic constants (limb transverse modulus E2 12 GPa, range 8 to 16; 6061
68.9 GPa). The tip-edge numbers are `assumed` (hand statics on the simulated exit loads). Nothing is measured
or validated.

Geometry (nominal CAD geometry, cited, not re-read): CAD-09 `data/cad_snapshots/2026-12-01_asbuilt_2.json`
keys `limb_root` and `limb_tip_clamp`, and `docs/cad/CAD-09_second_read.md`; CAD-13
`data/cad_snapshots/2026-12-01_CAD-13_limb_root_screw.json` and `docs/cad/CAD_CHANGES_2026-12-01_CAD-13.md`
(M3x8 from the FrontLimbHolder outer face, tip at n 4.5, cushion flat 29.66 mm²). Root frame: s along the
straight root axis from the twin clamp point B(−286.43, 72.74), +n toward the tension face, the cushion and the
holder.

Reproduce (section 3 is the verbatim output of the second command on the committed JSON):
```
python -m px2_twin.sims.string_opt.clamp_edge run --workers 4      # 16 full draw_force runs, ~2 min each; cached in D:/PX2_archive/2026-12_cleanup/PX2work/run/STR.scratch/s08/raw, or scratch/clamp_edge/raw without that archive
python -m px2_twin.sims.string_opt.clamp_edge tables docs/strings/clamp_edge_results.json
python -m pytest -q px2_twin/sims/string_opt/test_clamp_edge.py
```
Run log: `docs/strings/clamp_edge_study.log`. Code: `px2_twin/sims/string_opt/contact_line.py` (solver),
`clamp_edge.py` (cases, post-processing), `clamp_edge_tables.py`; `draw_force/root.py` gained
`RootOption.record_profile` (default off; default runs unchanged).

Sections 1 to 5 (Run 1): STR-03's pick was not merged then, so every result there is on the frozen build,
5 mm thickness, 20 mm stadium limbs (15 mm flat). Section 0 is on STR-03's build.

## 0. Run 2: on STR-03's build (cam D, 30 × 5 mm stadium limbs), and audit STR-08.1

Sections 1 to 5 below are Run 1's study on the frozen build. They are kept as the comparison row.
**This section and `docs/handoffs/STR-08.md` replace section 2's pick and section 4's CAD requirement.**

What was solved:
- 23 full draw_force runs on preset `str03_pick_camD_30x5`, with cam D passed as `cam_polylines` and the string length taken at the CAD Load kink 3.5236. This is the same call as STR-03's `build_pick._root`.
- STR-10's two-support root with the CAD tip grip.
- The limb bears over its 25 mm flat: the retainers grow to the full 30 mm (STR-03 L5).
- Results file: `docs/strings/clamp_edge_pick_results.json`. Reproduce with `python -m px2_twin.sims.string_opt.clamp_edge run --build pick --workers 4` (about 5 min), then `... tables docs/strings/clamp_edge_pick_results.json`.
- The as-drawn row reproduces STR-03's root + tip row: 334.6 N, 15.55 J, 0.7394 %.

Labels:
- `simulated`: forces, strains, positions and pressures;
- `assumed`: E (35 GPa; 40 GPa solved), E2, the TPU and liner moduli, μ, the 6061 yield, and every tip-clamp stress (hand statics).

**Findings on this build**

1. **As drawn, the limb still bears on the R 1.0 front blend at full draw and at the rear stop.**
   - The root turns 3.28° (full draw) and 3.51° (rear stop), against the R 100 crown's 2.65°.
   - Pressure on the blend: 224 / 247 MPa, and up to 284 MPa at E 40 with a stiff cushion.
   - R 80 is not enough either: 3.32° of crown, 124 / 176 MPa on the blend (table P2).
2. **Crown sweep R 100 → R 40 (table P2).**
   - R 60 holds the contact on the crown, but with only 1.0° / 0.6 mm to spare.
   - R 50 leaves 2.0° / 1.3 mm.
   - **R 40 leaves 3.4° / 2.0 mm at the rear stop**: the margin covers a root rotation twice the static rear-stop value.
   - Pressure at the rear stop: 33.9 MPa (R 60), 38.0 MPa (R 50), **43.5 MPa (R 40)**, against 247 MPa as drawn.
   - Cost of R 40 against as drawn: −4.5 N at the nut and −0.20 J stored (330.1 N, 15.35 J at E 35).
   - **Pick: R 40**, for the doubled rotation margin (shot and dry-fire loads are not modelled). It is also the crown that stays on the crown under the frozen build's larger rotation (4.60°, section 2.3), so it holds if the build changes.
3. **Peak strain ≤ 0.77 % at full draw on every crown and cushion case (table P3).**
   - R 40: 0.7340 %, and 0.7509 % with the stiffest cushion (E_TPU 100). The margin is 0.019 points: this is the input within 10 % of the limit, so it was run over its whole range.
   - At the rear stop: 0.7834 / 0.8006 %. The lock judges 0.77 % at full draw; STR-03's rigid clamp gives 0.819 % there.
   - The peak-strain section is over the contact (strain at last contact / peak 0.999) at s 17.6, on the R 40 crown. The contact ends 2.0 mm before the blend: on a smooth crown, not on a hard edge.
4. **Sensitivity, one input at a time (R 40):**
   - E 30 → 40: strain unchanged; pressure +7 % (√E), solved at E 40.
   - E_TPU 0 → 100 MPa: strain +0.017 points, pressure +47 %, rotation −0.36°; contact stays on the crown.
   - E2 8 → 16 GPa: pressure 36 → 49 MPa.
   - Negligible, checked: beam refine 2, elastica junction s 24, and contact strips 120 / 240 / 480 each change the result by 0.000 (table P7). W − ΔU is −2.4 mJ.
5. **Tip axial load path (audit F1).**
   - The axial force at the LimbClamp always points toward the root, i.e. into the clamp's a = 0 end: per limb, 39 N at brace, 281 N at full draw, 315 N at the rear stop (E 35), 367 N worst (E 40, cushion stiff).
   - Today nothing bears at a = 0. The slot faces are pressed on the limb only by the walls' bending, because the M4 screws seat the walls on the spacer beside the limb.
   - So a clearance fit gives **0 N of friction grip**. Friction alone needs 0.20 to 0.23 mm of interference at μ 0.15, which bends the 2.0 mm walls to 210 to 244 MPa against 276 MPa (`assumed`).
   - **Pick: a positive end stop.** The slot is blind, 17.0 deep, with a 3.0 mm end wall inside today's 20 mm block, and the limb is 3.0 mm shorter.
     - End-face pressure 3.7 MPa, end-wall bending 4.2 MPa (margin 66).
     - The exit, the axle and the twin's geometry do not move.
   - **No tape on the grip** (F1, option "no tape at the tip"). The spacer is as thick as the slot, so the clamp force stays metal on metal.
6. **Tip exit edges (table P8):**
   - R 1.5 on both walls: 146 MPa (E 35) and 159 MPa (worst), upper bound;
   - R 1.0: 179 / 195 MPa; sharp: 802 / 865 MPa.
   - R 1.5 is the strong choice (audit out-of-scope 7). The 2.0 mm walls see 106 MPa in bending on a 10 mm strip (margin 2.6).
7. **M3x8 (CAD-13) on this build:** at least 1.376 mm clear with R 40 and 1.305 mm as drawn. The head seats on 6061. No change.
8. **Root tape dropped from the CAD.** The crown apex stays at n −2.150, so the 0.85 mm preload is unchanged without any lowering.
   - Run 1's polyimide tape gave −14 % pressure on R 40 (42.7 → 36.1 MPa).
   - Its silicone PSA under a sliding line contact is unproven (audit out-of-scope 5), so it moves to the coupon test, as an option.

Audit STR-08.1 out-of-scope items, where each is closed:
- 1 (sagitta): handoff §2 check (b), 0.2005 at ±4.0 inside the face.
- 2 (apex target, not the post radius): handoff R2.
- 3 (R 0.5 break at the crown's width ends): handoff R4.
- 4 (R 2.6 inside fillet tooling): handoff R6.
- 5 (root tape): finding 8.
- 6 (both faces at brace): table P5.
- 7 (R 1.5 tip): finding 6.
- 8 (cushion pilot hole and thread): the cushion range 25 to 100 MPa brackets both. The hole makes the flat 14 % smaller (softer); the thread makes it locally stiffer. Even the 100 MPa case keeps the contact on the crown (table P3).

### Tables on STR-03's build (verbatim output of clamp_edge_tables on clamp_edge_pick_results.json)

#### Table P1. Draw curve per retainer crown, STR-03 build (cam D, 30 x 5), root + tip, E 35 (E 40 rows: solved)

| Case | Peak at nut, N | vs rigid x E/35 | Stored, J | Strain at full draw, bending / +membrane, % | Rear stop: N, strain +membrane % | W − ΔU, mJ | Valid |
|---|---|---|---|---|---|---|---|
| asis_E35: retainer as drawn: crown R 100, apex s 15.34, blends R 1.0, squeeze 0.35 | 334.6 | +0.7 | 15.55 | 0.7328 / **0.7394** | 387.1, 0.7893 | -2.40 | True |
| R80_E35: crown R 80 on the same face (apex s 15.34, blends R 1.0) | 334.1 | +0.2 | 15.49 | 0.7315 / **0.7381** | 386.7, 0.7881 | -2.40 | True |
| R60_E35: crown R 60 on the same face (apex s 15.34, blends R 1.0) | 332.0 | -1.9 | 15.42 | 0.7294 / **0.7360** | 384.7, 0.7858 | -2.39 | True |
| R50_E35: crown R 50 on the same face (apex s 15.34, blends R 1.0) | 331.0 | -2.9 | 15.39 | 0.7284 / **0.7349** | 383.5, 0.7846 | -2.38 | True |
| R40_E35: crown R 40 on the same face (apex s 15.34, blends R 1.0) | 330.1 | -3.8 | 15.35 | 0.7275 / **0.7340** | 382.4, 0.7834 | -2.38 | True |
| asis_E40: retainer as drawn: crown R 100, apex s 15.34, blends R 1.0, squeeze 0.35 | 382.4 | +0.8 | 17.77 | 0.7328 / **0.7394** | 442.4, 0.7893 | -2.75 | True |
| R60_E40: crown R 60 on the same face (apex s 15.34, blends R 1.0) | 379.4 | -2.2 | 17.62 | 0.7294 / **0.7360** | 439.7, 0.7858 | -2.73 | True |
| R40_E40: crown R 40 on the same face (apex s 15.34, blends R 1.0) | 377.2 | -4.4 | 17.55 | 0.7275 / **0.7340** | 437.0, 0.7834 | -2.72 | True |

Rigid clamp reference (STR-03, E 35): 333.9 N, 15.24 J, 0.77 %.

#### Table P2. Where the limb bears on the retainer (bare 6061, compression face), E 35; line load on the 25 mm flat

| Case | State | Root rotation, deg | Front tangent, deg | Margin, deg / mm of crown | Contact s from..to | On | p max, MPa (n 120 / 240 / 480) | Line load, N/mm | Strain at last metal contact, % (/ peak) |
|---|---|---|---|---|---|---|---|---|---|
| asis | brace | 0.56 | 2.65 | +2.09 / +3.35 | 16.02..16.61 | crown | 15.2 / 15.2 / 15.2 | 7.0 | 0.1978 (0.270) |
| asis | full | 3.28 | 2.65 | -0.63 / -0.05 | 19.78..20.01 | blend | 224.5 / 224.1 / 224.2 | 22.3 | 0.7317 (0.998) |
| asis | rear_stop | 3.51 | 2.65 | -0.87 / -0.06 | 19.83..20.02 | blend | 246.9 / 247.0 / 247.0 | 23.4 | 0.7806 (1.065) |
| R80 | brace | 0.55 | 3.32 | +2.76 / +3.60 | 15.85..16.37 | crown | 17.2 / 17.2 / 17.2 | 7.0 | 0.1978 (0.270) |
| R80 | full | 3.29 | 3.32 | +0.02 / -0.03 | 19.36..20.00 | blend | 127.2 / 124.7 / 123.6 | 22.3 | 0.7306 (0.999) |
| R80 | rear_stop | 3.53 | 3.32 | -0.22 / -0.04 | 19.58..20.01 | blend | 178.4 / 176.7 / 176.4 | 23.3 | 0.7793 (1.065) |
| R60 | brace | 0.55 | 4.44 | +3.90 / +3.85 | 15.69..16.14 | crown | 20.0 / 20.0 / 20.0 | 7.0 | 0.1977 (0.271) |
| R60 | full | 3.17 | 4.44 | +1.27 / +0.90 | 18.23..19.09 | crown | 33.4 / 33.4 / 33.4 | 22.6 | 0.7288 (0.999) |
| R60 | rear_stop | 3.43 | 4.44 | +1.01 / +0.62 | 18.49..19.37 | crown | 33.9 / 33.9 / 33.9 | 23.6 | 0.7778 (1.066) |
| R50 | brace | 0.54 | 5.35 | +4.81 / +3.99 | 15.61..16.02 | crown | 22.0 / 22.0 / 22.0 | 7.0 | 0.1977 (0.271) |
| R50 | full | 3.11 | 5.35 | +2.24 / +1.57 | 17.67..18.44 | crown | 37.4 / 37.4 / 37.4 | 22.8 | 0.7279 (0.999) |
| R50 | rear_stop | 3.36 | 5.35 | +1.99 / +1.34 | 17.88..18.67 | crown | 38.0 / 38.0 / 38.0 | 23.8 | 0.7767 (1.066) |
| R40 | brace | 0.54 | 6.73 | +6.19 / +4.13 | 15.54..15.90 | crown | 24.7 / 24.7 / 24.7 | 7.1 | 0.1977 (0.272) |
| R40 | full | 3.05 | 6.73 | +3.68 / +2.21 | 17.13..17.82 | crown | 42.7 / 42.7 / 42.7 | 22.9 | 0.7270 (0.999) |
| R40 | rear_stop | 3.29 | 6.73 | +3.43 / +2.04 | 17.29..17.99 | crown | 43.5 / 43.5 / 43.5 | 24.0 | 0.7756 (1.066) |

#### Table P3. Cushion preload (TPU 95A, 0.50 mm squeeze, E_TPU assumed 25 / 50 / 100 MPa, 5 mm wide) and E 40

| Case | Peak at nut, N | Strain full draw +membrane, % | Rear stop strain, % | Cushion reaction full, N/limb | p max full / rear stop, MPa | On (full / rear) | Margin at rear stop, deg / mm | M3x8 gap min, mm |
|---|---|---|---|---|---|---|---|---|
| asis_E35 | 334.6 | 0.7394 | 0.7893 | 0 | 224.2 / 247.0 | blend / blend | -0.87 / -0.06 | 1.305 |
| asis_tpu25w5_E35 | 337.6 | 0.7462 | 0.7961 | 203 | 234.5 / 262.7 | blend / blend | -0.74 / -0.06 | 1.326 |
| asis_tpu50w5_E35 | 340.5 | 0.7527 | 0.8027 | 399 | 236.4 / 270.1 | blend / blend | -0.61 / -0.06 | 1.346 |
| asis_tpu100w5_E35 | 346.0 | 0.7649 | 0.8150 | 771 | 222.2 / 267.3 | blend / blend | -0.38 / -0.06 | 1.383 |
| asis_E40 | 382.4 | 0.7394 | 0.7893 | 0 | 235.5 / 259.8 | blend / blend | -0.87 / -0.06 | 1.305 |
| asis_tpu100w5_E40 | 393.9 | 0.7620 | 0.8120 | 777 | 240.5 / 284.0 | blend / blend | -0.44 / -0.07 | 1.374 |
| R60_E35 | 332.0 | 0.7360 | 0.7858 | 0 | 33.4 / 33.9 | crown / crown | +1.01 / +0.62 | 1.353 |
| R60_tpu25w5_E35 | 334.3 | 0.7414 | 0.7914 | 194 | 38.3 / 38.7 | crown / crown | +1.14 / +0.68 | 1.368 |
| R60_tpu50w5_E35 | 336.4 | 0.7464 | 0.7966 | 384 | 42.4 / 42.8 | crown / crown | +1.25 / +0.75 | 1.381 |
| R60_tpu100w5_E35 | 340.3 | 0.7557 | 0.8061 | 753 | 49.6 / 49.9 | crown / crown | +1.47 / +0.87 | 1.406 |
| R60_E40 | 379.4 | 0.7360 | 0.7858 | 0 | 35.8 / 36.3 | crown / crown | +1.01 / +0.59 | 1.353 |
| R60_tpu100w5_E40 | 387.9 | 0.7535 | 0.8038 | 757 | 51.2 / 51.6 | crown / crown | +1.42 / +0.80 | 1.400 |
| R40_E35 | 330.1 | 0.7340 | 0.7834 | 0 | 42.7 / 43.5 | crown / crown | +3.43 / +2.04 | 1.376 |
| R40_tpu25w5_E35 | 332.0 | 0.7385 | 0.7880 | 190 | 48.7 / 49.4 | crown / crown | +3.53 / +2.05 | 1.387 |
| R40_tpu50w5_E35 | 333.9 | 0.7428 | 0.7924 | 378 | 54.0 / 54.7 | crown / crown | +3.63 / +2.08 | 1.397 |
| R40_tpu100w5_E35 | 337.3 | 0.7509 | 0.8006 | 744 | 63.1 / 63.7 | crown / crown | +3.80 / +2.13 | 1.415 |
| R40_E40 | 377.2 | 0.7340 | 0.7834 | 0 | 45.6 / 46.5 | crown / crown | +3.43 / +2.01 | 1.376 |
| R40_tpu100w5_E40 | 384.5 | 0.7489 | 0.7986 | 746 | 65.2 / 65.8 | crown / crown | +3.76 / +2.08 | 1.411 |

#### Table P4. Peak pressure on the crown, E 35: limb transverse modulus E2 and liners (assumed moduli), MPa

| Case | State | bare, E2 8 / 12 / 16 GPa | polyimide 0.08, E 1.0 / 2.5 / 3.0 GPa | UHMW-PE 0.25, E 0.5 / 0.7 / 1.0 GPa | TPU 1.0, E 25 / 50 / 100 MPa |
|---|---|---|---|---|---|
| asis | full | 179.2 / 224.2 / 260.7 | 77.0 / 106.6 / 113.0 | 53.5 / 61.2 / 70.4 | 9.8 / 11.8 / 15.4 |
| asis | rear_stop | 197.8 / 247.0 / 286.4 | 87.9 / 121.2 / 128.4 | 61.0 / 69.8 / 80.3 | 10.5 / 12.9 / 17.2 |
| R40 | full | 35.7 / 42.7 / 48.1 | 31.2 / 36.1 / 36.9 | 25.4 / 27.5 / 29.7 | 6.7 / 8.4 / 10.5 |
| R40 | rear_stop | 36.4 / 43.5 / 49.0 | 31.9 / 36.9 / 37.7 | 26.0 / 28.2 / 30.5 | 6.9 / 8.7 / 10.8 |

#### Table P5. Surface strain on both faces along the root, R 40 (bending + membrane, %; + tension)

R40_E35, brace: tension face max 0.1970 % at s 15.74; compression face min -0.1987 %; peak-strain section s 15.74 (root segment); last metal contact s 15.90.

| s, mm | -56 | -52 | -48 | -44 | -40 | -36 | -32 | -28 | -24 | -20 | -16 | -12 | -8 | -4 | 0 | 4 | 8 | 12 | 16 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tension face | -0.001 | -0.001 | -0.001 | -0.001 | 0.007 | 0.021 | 0.035 | 0.048 | 0.062 | 0.076 | 0.089 | 0.103 | 0.116 | 0.130 | 0.144 | 0.157 | 0.171 | 0.184 | 0.197 | 0.193 |
| compression face | -0.001 | -0.001 | -0.001 | -0.001 | -0.009 | -0.023 | -0.036 | -0.050 | -0.064 | -0.077 | -0.091 | -0.105 | -0.118 | -0.132 | -0.145 | -0.159 | -0.172 | -0.186 | -0.198 | -0.195 |

R40_E35, full: tension face max 0.7210 % at s 17.60; compression face min -0.7340 %; peak-strain section s 17.60 (root segment); last metal contact s 17.82.

| s, mm | -56 | -52 | -48 | -44 | -40 | -36 | -32 | -28 | -24 | -20 | -16 | -12 | -8 | -4 | 0 | 4 | 8 | 12 | 16 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tension face | -0.006 | -0.005 | -0.004 | -0.003 | 0.014 | 0.064 | 0.114 | 0.164 | 0.214 | 0.264 | 0.313 | 0.363 | 0.412 | 0.461 | 0.510 | 0.558 | 0.607 | 0.654 | 0.702 | 0.716 |
| compression face | -0.007 | -0.008 | -0.009 | -0.010 | -0.027 | -0.077 | -0.127 | -0.177 | -0.227 | -0.277 | -0.326 | -0.376 | -0.425 | -0.474 | -0.523 | -0.571 | -0.619 | -0.667 | -0.715 | -0.729 |

R40_E35, rear_stop: tension face max 0.7688 % at s 17.78; compression face min -0.7834 %; peak-strain section s 17.78 (root segment); last metal contact s 17.99.

| s, mm | -56 | -52 | -48 | -44 | -40 | -36 | -32 | -28 | -24 | -20 | -16 | -12 | -8 | -4 | 0 | 4 | 8 | 12 | 16 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tension face | -0.007 | -0.005 | -0.004 | -0.003 | 0.014 | 0.067 | 0.121 | 0.174 | 0.227 | 0.280 | 0.333 | 0.386 | 0.438 | 0.490 | 0.542 | 0.594 | 0.645 | 0.696 | 0.746 | 0.764 |
| compression face | -0.008 | -0.009 | -0.011 | -0.012 | -0.028 | -0.082 | -0.135 | -0.188 | -0.242 | -0.295 | -0.348 | -0.400 | -0.453 | -0.505 | -0.557 | -0.608 | -0.660 | -0.711 | -0.761 | -0.778 |

R40_tpu100w5_E35, brace: tension face max 0.2097 % at s 15.62; compression face min -0.2115 %; peak-strain section s 15.62 (root segment); last metal contact s 15.98.

| s, mm | -56 | -52 | -48 | -44 | -40 | -36 | -32 | -28 | -24 | -20 | -16 | -12 | -8 | -4 | 0 | 4 | 8 | 12 | 16 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tension face | -0.001 | -0.001 | -0.001 | -0.001 | 0.006 | 0.016 | 0.026 | 0.037 | 0.047 | 0.058 | 0.068 | 0.078 | 0.089 | 0.099 | 0.110 | 0.120 | 0.132 | 0.163 | 0.209 | 0.203 |
| compression face | -0.001 | -0.001 | -0.001 | -0.001 | -0.007 | -0.018 | -0.028 | -0.039 | -0.049 | -0.059 | -0.070 | -0.080 | -0.091 | -0.101 | -0.111 | -0.122 | -0.134 | -0.164 | -0.210 | -0.205 |

R40_tpu100w5_E35, full: tension face max 0.7376 % at s 17.35; compression face min -0.7509 %; peak-strain section s 17.35 (root segment); last metal contact s 17.74.

| s, mm | -56 | -52 | -48 | -44 | -40 | -36 | -32 | -28 | -24 | -20 | -16 | -12 | -8 | -4 | 0 | 4 | 8 | 12 | 16 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tension face | -0.008 | -0.007 | -0.006 | -0.005 | 0.012 | 0.056 | 0.100 | 0.143 | 0.187 | 0.230 | 0.274 | 0.317 | 0.360 | 0.403 | 0.446 | 0.488 | 0.534 | 0.604 | 0.700 | 0.732 |
| compression face | -0.006 | -0.007 | -0.008 | -0.009 | -0.025 | -0.069 | -0.113 | -0.157 | -0.200 | -0.244 | -0.287 | -0.330 | -0.373 | -0.416 | -0.459 | -0.501 | -0.547 | -0.617 | -0.713 | -0.745 |

R40_tpu100w5_E35, rear_stop: tension face max 0.7857 % at s 17.51; compression face min -0.8006 %; peak-strain section s 17.51 (root segment); last metal contact s 17.90.

| s, mm | -56 | -52 | -48 | -44 | -40 | -36 | -32 | -28 | -24 | -20 | -16 | -12 | -8 | -4 | 0 | 4 | 8 | 12 | 16 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tension face | -0.008 | -0.007 | -0.006 | -0.005 | 0.012 | 0.059 | 0.105 | 0.152 | 0.199 | 0.245 | 0.292 | 0.338 | 0.384 | 0.429 | 0.475 | 0.520 | 0.569 | 0.642 | 0.742 | 0.780 |
| compression face | -0.006 | -0.008 | -0.009 | -0.010 | -0.027 | -0.074 | -0.120 | -0.167 | -0.214 | -0.260 | -0.306 | -0.353 | -0.399 | -0.444 | -0.490 | -0.535 | -0.584 | -0.657 | -0.757 | -0.795 |

#### Table P6. Rear holder (6061, tension face) and the M3x8 tip gap, E 35

| Case | State | Rear reaction, N/limb | Contact s | On | p max, MPa (n 120 / 240 / 480) | M3x8 tip gap, mm |
|---|---|---|---|---|---|---|
| asis | brace | 137.1 | -42.56..-42.21 | blend | 20.3 / 20.3 / 20.3 | 1.611 |
| asis | full | 482.5 | -41.67..-40.98 | blend | 35.7 / 35.7 / 35.7 | 1.336 |
| asis | rear_stop | 515.2 | -41.58..-40.86 | blend | 36.7 / 36.7 / 36.7 | 1.305 |
| R40 | brace | 138.4 | -42.55..-42.21 | blend | 20.4 / 20.4 / 20.4 | 1.613 |
| R40 | full | 498.9 | -41.71..-41.01 | blend | 36.3 / 36.3 / 36.3 | 1.398 |
| R40 | rear_stop | 531.2 | -41.62..-40.89 | blend | 37.3 / 37.3 / 37.3 | 1.376 |

#### Table P7. Checks on R 40: beam mesh, elastica junction, E scaling

| Case | Peak N | Strain +membrane, % | Contact s to (full) | p max full, MPa | Rear-stop rotation, deg |
|---|---|---|---|---|---|
| R40_E35 | 330.08 | 0.7340 | 17.817 | 42.7 | 3.295 |
| R40_refine2_E35 | 330.08 | 0.7340 | 17.817 | 42.7 | 3.295 |
| R40_sj24_E35 | 330.08 | 0.7340 | 17.817 | 42.7 | 3.295 |
| R40_E40 | 377.23 | 0.7340 | 17.838 | 45.6 | 3.295 |
| R40_E35 x 40/35 (p x sqrt) | 377.23 | – | – | 45.6 | – |

#### Table P8. Tip: exit loads (both limbs of a cam, simulated) and the LimbClamp per limb (hand statics, assumed method)

| Case | State | M, N·mm | Shear V, N | Axial, N (− = toward the root) | Axial per limb, N | Friction grip with a clearance fit, N | Interference for friction alone, mm (μ 0.15 / 0.30) | Wall σ at that interference, MPa (μ 0.15) | End-face p, MPa | End wall σ, MPa (margin to yield) |
|---|---|---|---|---|---|---|---|---|---|---|
| R40_E35 | brace | 220 | 83.2 | -78.8 | 39.4 | 0 | 0.024 / 0.012 | 26 | 0.39 | 0.4 (618) |
| R40_E35 | full | 647 | 371.1 | -561.4 | 280.7 | 0 | 0.174 / 0.087 | 187 | 2.81 | 3.2 (87) |
| R40_E35 | rear_stop | 836 | 406.3 | -630.9 | 315.5 | 0 | 0.195 / 0.098 | 210 | 3.15 | 3.6 (77) |
| R40_E40 | brace | 252 | 95.1 | -90.1 | 45.0 | 0 | 0.028 / 0.014 | 30 | 0.45 | 0.5 (541) |
| R40_E40 | full | 740 | 424.1 | -641.6 | 320.8 | 0 | 0.199 / 0.099 | 214 | 3.21 | 3.6 (76) |
| R40_E40 | rear_stop | 955 | 464.4 | -721.1 | 360.5 | 0 | 0.223 / 0.112 | 240 | 3.61 | 4.1 (68) |
| R40_tpu100w5_E40 | brace | 266 | 99.7 | -94.2 | 47.1 | 0 | 0.029 / 0.015 | 31 | 0.47 | 0.5 (517) |
| R40_tpu100w5_E40 | full | 731 | 433.9 | -653.0 | 326.5 | 0 | 0.202 / 0.101 | 218 | 3.27 | 3.7 (75) |
| R40_tpu100w5_E40 | rear_stop | 936 | 474.9 | -733.2 | 366.6 | 0 | 0.227 / 0.114 | 244 | 3.67 | 4.2 (66) |
| asis_tpu100w5_E40 | brace | 268 | 100.4 | -94.9 | 47.4 | 0 | 0.029 / 0.015 | 32 | 0.47 | 0.5 (513) |
| asis_tpu100w5_E40 | full | 704 | 447.1 | -667.5 | 333.7 | 0 | 0.207 / 0.103 | 222 | 3.34 | 3.8 (73) |
| asis_tpu100w5_E40 | rear_stop | 919 | 488.5 | -747.7 | 373.8 | 0 | 0.232 / 0.116 | 249 | 3.74 | 4.2 (65) |

R40_E35, rear stop: exit edge, upper bound (rigid slot, line contact on the 25 mm flat)

| Variant | Grip, mm | Exit-edge force, N | Far-end force, N | Line load, N/mm | p max on limb, MPa | Wall bending, MPa (strip 10 / 20 mm) |
|---|---|---|---|---|---|---|
| as drawn: sharp edge (R 0.05 as machined, assumed) | 20 | 224.1 | 20.9 | 8.96 | 802 | 90 / 45 |
| edge R 1.0 | 20 | 224.1 | 20.9 | 8.96 | 179 | 90 / 45 |
| edge R 1.5 | 20 | 224.1 | 20.9 | 8.96 | 146 | 90 / 45 |
| edge R 2.0 | 20 | 224.1 | 20.9 | 8.96 | 127 | 90 / 45 |
| blind slot, grip 17, edge R 1.0 | 17 | 227.7 | 24.6 | 9.11 | 181 | 91 / 46 |
| blind slot, grip 17, edge R 1.5 | 17 | 227.7 | 24.6 | 9.11 | 148 | 91 / 46 |

R40_tpu100w5_E40, rear stop: exit edge, upper bound (rigid slot, line contact on the 25 mm flat)

| Variant | Grip, mm | Exit-edge force, N | Far-end force, N | Line load, N/mm | p max on limb, MPa | Wall bending, MPa (strip 10 / 20 mm) |
|---|---|---|---|---|---|---|
| as drawn: sharp edge (R 0.05 as machined, assumed) | 20 | 260.9 | 23.4 | 10.43 | 865 | 104 / 52 |
| edge R 1.0 | 20 | 260.9 | 23.4 | 10.43 | 193 | 104 / 52 |
| edge R 1.5 | 20 | 260.9 | 23.4 | 10.43 | 158 | 104 / 52 |
| edge R 2.0 | 20 | 260.9 | 23.4 | 10.43 | 137 | 104 / 52 |
| blind slot, grip 17, edge R 1.0 | 17 | 265.0 | 27.5 | 10.60 | 195 | 106 / 53 |
| blind slot, grip 17, edge R 1.5 | 17 | 265.0 | 27.5 | 10.60 | 159 | 106 / 53 |

## 1. What touches the limb, as drawn

| Where | Face | Part, material | Geometry | Load (E 35, per limb) |
|---|---|---|---|---|
| s = 0 (twin clamp point) | – | **nothing** (CAD-09 `at_s0`) | rear holder flat ends at s −43.0, retainer blend starts at 9.77, cushion flat at 8.43 | – |
| s −42.6 … −40.2 | tension | RearLimbHolder 6061, on its blend (not the flat) | variable blend R 4…15 | 66 N brace, 423 N full draw, 452 N rear stop; p max 18 / 42 / 43 MPa (table 5); strain there ≤ 0.012 % |
| s 15.6 … 20.05 | compression | CylLimbRetainer 6061: crown R 100, apex 15.34, end blends R 1.0 | crown spans root rotation up to 2.65° | 457 N full draw (30.5 N/mm on the 15 mm flat) |
| s 8.43 … 15.43 | tension | LimbCushion TPU 95A, 0.50 mm squeeze (intended preload) | flat 29.66 mm² with a Ø2.5 open hole | 0 in the base case; 228 / 444 / 843 N at E_TPU 25 / 50 / 100 MPa (table 8) |
| s 10.43 … 13.43 | tension | M3x8 tip (steel), n 4.5, head on 6061 | not in contact | gap 1.63 / 1.19 / 1.15 mm at brace / full draw / rear stop (table 7) |

The twin's rigid clamp puts the peak strain at s = 0, where nothing touches the limb. In the CAD's root the
limb is a beam in three-point bending between the rear holder and the retainer, and the peak strain sits on the
section over the retainer contact.

## 2. Findings

1. **As drawn, the limb bears on the retainer's R 1.0 front blend from about 110 mm of draw to the rear stop.**
   The R 100 crown spans only 2.65° of root rotation; the root turns 4.41° at full draw and 4.73° at the
   rear stop. Contact at full draw: s 19.90…20.05 on the blend, **p max 317 MPa** (258 to 364 over E2 8 to
   16 GPa); rear stop 329 MPa; brace 13.8 MPa on the crown (tables 2, 4).
2. **The peak strain sits at the last metal contact in every variant**: strain at the last contact / limb peak
   = 0.998 to 1.000 at full draw (table 2). The retainer is the fulcrum, and the moment is largest at the
   fulcrum. No crown, blend or liner moves the peak strain off the contact. What the geometry can change is
   the surface it bears on: an R 1 edge at 317 to 329 MPa, or a smooth crown at 38 to 49 MPa.
3. **A crown of R 40 on the same face keeps the contact on the crown through the rear stop.** Its front
   tangent is 6.73°, against a root rotation of 4.60° at the rear stop: 2.1° and 1.07 mm of crown left before
   the blend. p max 48.7 MPa at full draw, 49.0 at the rear stop (×6.5 lower). Force at the nut −4.3 N
   (506.3 against 510.5), stored energy −0.24 J (19.74), peak strain 0.9645 % against 0.9715 % (table 1).
   The contact point moves back 1.3 mm, which shortens the support span and lengthens the free span.
4. **A larger end blend alone is not enough, and it eats crown length.** R 3 blends: contact on the blend
   (192.6 MPa). R 2 blends with the R 40 crown: no change at these loads, but the crown's front tangent drops
   to 5.39°: 0.79° and 0.14 mm of margin at the rear stop instead of 2.1°. The blend stays R 1.0.
5. **R 60 with the apex 2.0 mm behind the post axis** also works: 38.0 MPa, 6.39° front tangent (1.8°
   margin), but −6.3 N and −0.41 J. It needs an asymmetric crown sketch; R 40 is symmetric about the post
   axis and keeps more of the stored energy.
6. **Liners** (table 3). On the as-drawn blend: polyimide tape 0.08 mm 172 MPa, UHMW-PE 0.25 mm 102 MPa, TPU
   1.0 mm 18 MPa. On the R 40 crown: 42.1 / 32.6 / 10.3 MPa. UHMW-PE (compressive yield about 20 MPa,
   assumed) and TPU 95A (creep, fix list #17) would cold-flow at those pressures and lose squeeze. Polyimide
   tape carries 42 MPa and its thickness can be taken off the crown, so the 0.35 mm squeeze is kept. It
   lowers the pressure by 14 % only. Its job is to keep glass fibre off aluminium (fretting), as a
   replaceable sacrificial layer. That is fix list #16's "optional sacrificial layer".
7. **Crown tangent to the limb (G-05, no squeeze):** as drawn −4.3 N, −0.53 J, 0.957 %, still on the blend
   (321 MPa). With R 40 −8.4 N against as drawn, on the crown (48.3 MPa). Gabriel answered that the 0.35 mm is
   intended preload, so the pick keeps it.
8. **Elastically supported root** (TPU cushion as preload, table 8). The cushion pushes the limb harder onto
   the retainer. As drawn at E 35: 515.9 / 520.9 / 530.1 N and 0.982 / 0.992 / 1.010 % at E_TPU 25 / 50 /
   100 MPa (rigid clamp 517.0 N, 1.000 %). The peak-strain section stays at s 20.13 to 20.17, over the
   retainer contact. Retainer p max 359 / 383 / 399 MPa. With R 40 and E_TPU 50: 513.4 N, 0.979 %, 65 MPa;
   at E 40, 585.8 N and 67.7 MPa. TPU creep is not modelled. It is bounded: a fully crept cushion is the
   no-cushion case (510.5 N, R 40 506.3 N), and the stiffest assumed cushion is the 100 MPa case.
9. **M3x8 screw (CAD-13).** The head seats on 6061 and back-out moves the tip away from the limb. The tension
   face comes closest at the rear stop: 1.145 mm as drawn, 1.252 with R 40, 1.18 to 1.30 with the cushion
   stiff (table 7). No variant here brings the screw nearer: the crown changes are on the other face, and
   tape on the retainer does not touch the tension side. The smallest gap is the no-cushion case, which is
   also the fully crept cushion.
10. **Tip (LimbClamp exit), hand statics, assumed** (table 10). The exit loads are simulated. Full draw: M
    347 N·mm, shear 353 N, axial 499 N, for the two limbs of a cam. Rear stop: 541 N·mm, 395 N, 578 N. The
    edge carries mostly shear: rigid-slot statics give 185 N per limb at full draw and 211 N at the rear stop
    on one exit edge, and 9 to 14 N at the far end. Put as a line on the edge (upper bound), the pressure is:
    - sharp edge (R 0.05 assumed as machined): 941 / 1004 MPa;
    - R 0.5: 297 / 317 MPa;
    - R 1.0: 210 / 224 MPa;
    - R 2.0: 149 / 159 MPa;
    - R 1.0 with polyimide tape: 114 / 124 MPa.

    An elastic grip spreads the shear instead. A Hetényi semi-infinite beam on the limb's transverse
    stiffness (k = E2 × 15 / 2.5 = 72 000 N/mm², β 0.228 /mm, decay length 4.4 mm, assumed) gives a
    nominal pressure at the exit of 98 N/mm / 15 = 6.6 MPa at full draw and 7.9 MPa at the rear stop. The
    true edge pressure lies between the two estimates. It is not resolved here. A longer grip barely helps
    (30 mm: 209 MPa), because the moment is small. 2.0 mm walls in bending: 25 to 58 MPa (hand, clamped
    over 22 mm, strip 10 to 20 mm) against a 6061-T6 yield of about 276 MPa (assumed, handbook).
11. **Beam and contact discretisation converge.** The contact solver reproduces Hertz to 0.2 % (test).
    Halving the strip width twice (n 120 / 240 / 480) changes p max by ≤ 0.1 % on every case. Root mesh
    refine 2 (0.2 / 1.0 mm) gives the same force, strain, contact end and pressure to every printed digit.
    Moving the elastica junction from s 22 to 24 gives the same. E 40 equals E 35 × 40/35 for the force, and
    the pressure scales as √(40/35): 52.0 MPa (table 9). W − ΔU is −1.2 to −1.6 mJ in every case, against
    STR-01's 10 mJ.

**Pick on the frozen build (Run 1; superseded by section 0: no tape, positive tip stop, R 1.5 at the tip).**
- Root: an R 40 crown on CylLimbRetainer, symmetric about the post axis, keeping the R 1.0 end blends. It
  takes the peak-strain contact off the R 1.0 edge with 2.1° of rotation margin at the rear stop, and
  lowers the contact pressure from 317–329 to 49 MPa.
- On it, a 0.08 mm polyimide tape as a replaceable anti-fretting layer, with the crown lowered by the tape
  thickness so the 0.35 mm squeeze is unchanged.
- Cost: −4.3 N at the nut, −0.24 J stored, peak strain −0.007 %.
- Tip: R 1.0 on both exit edges of the LimbClamp slot, the same polyimide tape on both slot faces, and the
  slot sized for a sliding fit (section 4).
- The losers stay in the JSON and on this branch (cases `blendR3`, `R40_blendR2`, `R60_apex13.34`).

**Machining the crown (Genmitsu 3030, Ø2 mm smallest end mill; nothing here needs less than Ø4).**
- The crown is Boss-Extrude1 of Sketch4, a profile in the plane normal to the post axis, extruded along the
  post axis over the limb width. It is therefore a 2.5D contour.
- Fixturing: hold the retainer by its post in a collet block or soft jaws, post axis vertical, flange down.
- Cutting: cut the R 40 arc and the two R 1.0 blends with the side of a Ø6 end mill, 22 mm flute, over the
  full 20 mm boss height. Rough with 0.3 mm left, then a climb finish pass of 0.1 mm.
- Every edge of the profile is convex, so there is no inside-corner limit. The crown-to-flange edge stays
  R 2.6 (≥ R 1.05).
- Check: an R 40 template printed or cut from sheet, against light. The sagitta over the 11.5 mm face is
  0.41 mm (0.17 for R 100), so a wrong radius is visible.
- Tip edges R 1.0: the clamp is a U extruded 20 mm along the limb. Laid with w vertical, the slot mouth
  edges are vertical lines in the a–m plane. A Ø4 end mill fits the 5 mm slot with its centre at m ±0.5 and
  rounds both mouth corners as a 2D contour, 25 mm deep from the open side of the U, so it needs a
  long-reach Ø4. The fallback is a file and an R 1 gauge.

## 3. Tables (verbatim output of clamp_edge_tables)

### Table 1. Draw curve per retainer variant (root + tip, E 35 simulated; E 30 / 40 = E 35 x E/35, exact without the cushion)

| Case | Peak at nut, N (E 30 / 35 / 40) | vs rigid | vs as drawn | Stored, J | Fill | Peak strain bending / +membrane, % | Rear stop N (E 35), strain % | W − ΔU, mJ | Valid |
|---|---|---|---|---|---|---|---|---|---|
| asis: retainer as drawn: crown R 100, apex s 15.34, blends R 1.0, squeeze 0.35 | 437.6 / **510.5** / 583.5 | -6.5 | +0.0 | 19.98 (+0.00) | 0.2687 | 0.9715 / 0.9806 | 599.6, 1.0387 | -1.34 | True |
| asis_tangent: as drawn, crown lowered 0.35 (tangent to the straight limb) | 433.9 / **506.2** / 578.5 | -10.8 | -4.3 | 19.45 (-0.53) | 0.2639 | 0.9570 / 0.9660 | 596.2, 1.0252 | -1.21 | True |
| blendR3: crown R 100, end blends R 3.0 | 434.3 / **506.7** / 579.1 | -10.3 | -3.9 | 19.84 (-0.13) | 0.2689 | 0.9666 / 0.9756 | 595.7, 1.0330 | -1.33 | True |
| R40: crown R 40 on the same face (apex s 15.34, blends R 1.0) | 433.9 / **506.3** / 578.6 | -10.8 | -4.3 | 19.74 (-0.24) | 0.2678 | 0.9645 / 0.9735 | 595.8, 1.0314 | -1.33 | True |
| R40_blendR2: crown R 40, blends R 2.0 | 433.9 / **506.3** / 578.6 | -10.8 | -4.3 | 19.74 (-0.24) | 0.2678 | 0.9645 / 0.9735 | 595.8, 1.0314 | -1.33 | True |
| R60_apex13.34: crown R 60, apex 2.0 rear of the post axis (s 13.34), blends R 1.0 | 432.2 / **504.2** / 576.3 | -12.8 | -6.3 | 19.57 (-0.41) | 0.2665 | 0.9600 / 0.9689 | 594.2, 1.0271 | -1.32 | True |
| R40_tangent: crown R 40, lowered 0.35 (tangent) | 430.4 / **502.1** / 573.9 | -14.9 | -8.4 | 19.20 (-0.77) | 0.2627 | 0.9499 / 0.9588 | 592.7, 1.0179 | -1.20 | True |

Rigid clamp reference (STR-10, E 35): 517.012 N, 19.762 J, 1.0004 %.

### Table 2. Where the limb bears on the retainer (metal on the compression face), E 35

| Case | State | Root rotation, deg | Crown front tangent, deg | Contact s (part), from..to | On | p max, MPa (n 120 / 240 / 480) | Line load, N/mm (15 mm flat) | Strain at last metal contact, % | / peak |
|---|---|---|---|---|---|---|---|---|---|
| asis | brace | 0.30 | 2.65 | 15.61..16.13 | crown | 13.8 / 13.8 / 13.8 | 5.6 | 0.1433 | 0.148 |
| asis | full | 4.41 | 2.65 | 19.90..20.05 | blend | 317.3 / 317.3 / 317.3 | 30.5 | 0.9695 | 0.998 |
| asis | rear_stop | 4.73 | 2.65 | 19.91..20.05 | blend | 328.6 / 328.6 / 328.6 | 31.4 | 1.0364 | 1.067 |
| asis_tangent | brace | 0.55 | 2.65 | 16.07..16.55 | crown | 12.7 / 12.7 / 12.7 | 4.7 | 0.1215 | 0.127 |
| asis_tangent | full | 4.68 | 2.65 | 19.92..20.05 | blend | 321.1 / 321.0 / 321.1 | 29.9 | 0.9549 | 0.998 |
| asis_tangent | rear_stop | 5.01 | 2.65 | 19.93..20.06 | blend | 330.3 / 330.3 / 330.3 | 30.9 | 1.0227 | 1.069 |
| blendR3 | brace | 0.30 | 1.52 | 15.61..16.13 | crown | 13.8 / 13.8 / 13.8 | 5.6 | 0.1433 | 0.148 |
| blendR3 | full | 4.17 | 1.52 | 18.03..18.23 | blend | 192.5 / 192.6 / 192.6 | 31.1 | 0.9654 | 0.999 |
| blendR3 | rear_stop | 4.49 | 1.52 | 18.04..18.25 | blend | 195.4 / 195.5 / 195.5 | 32.1 | 1.0315 | 1.067 |
| R40 | brace | 0.29 | 6.73 | 15.39..15.71 | crown | 22.2 / 22.2 / 22.2 | 5.6 | 0.1434 | 0.149 |
| R40 | full | 4.25 | 6.73 | 17.90..18.71 | crown | 48.6 / 48.7 / 48.7 | 31.0 | 0.9640 | 1.000 |
| R40 | rear_stop | 4.60 | 6.73 | 18.14..18.96 | crown | 49.0 / 49.0 / 49.0 | 31.8 | 1.0311 | 1.069 |
| R40_blendR2 | brace | 0.29 | 5.39 | 15.39..15.71 | crown | 22.2 / 22.2 / 22.2 | 5.6 | 0.1434 | 0.149 |
| R40_blendR2 | full | 4.25 | 5.39 | 17.90..18.71 | crown | 48.6 / 48.7 / 48.7 | 31.0 | 0.9640 | 1.000 |
| R40_blendR2 | rear_stop | 4.60 | 5.39 | 18.14..18.96 | crown | 49.0 / 49.0 / 49.0 | 31.8 | 1.0311 | 1.069 |
| R60_apex13.34 | brace | 0.26 | 6.39 | 13.41..13.81 | crown | 18.2 / 18.2 / 18.2 | 5.8 | 0.1427 | 0.149 |
| R60_apex13.34 | full | 4.24 | 6.39 | 17.25..18.30 | crown | 37.9 / 37.9 / 38.0 | 31.1 | 0.9593 | 0.999 |
| R60_apex13.34 | rear_stop | 4.61 | 6.39 | 17.63..18.70 | crown | 38.0 / 38.0 / 38.0 | 31.8 | 1.0265 | 1.069 |
| R40_tangent | brace | 0.55 | 6.73 | 15.58..15.87 | crown | 20.4 / 20.4 / 20.4 | 4.7 | 0.1214 | 0.128 |
| R40_tangent | full | 4.56 | 6.73 | 18.12..18.92 | crown | 48.3 / 48.3 / 48.3 | 30.3 | 0.9494 | 1.000 |
| R40_tangent | rear_stop | 4.92 | 6.73 | 18.36..19.18 | crown | 48.6 / 48.6 / 48.6 | 31.2 | 1.0176 | 1.071 |

### Table 3. Liner on the retainer (contact on the liner; nothing metal touches the limb), E 35, peak pressure MPa (n 240)

| Case | State | bare 6061 | polyimide tape 0.08 mm, E 1.0 / 2.5 / 3.0 GPa | UHMW-PE 0.25 mm, E 0.5 / 0.7 / 1.0 GPa | its contact s from..to | TPU 95A 1.0 mm, E 25 / 50 / 100 MPa | its contact s from..to |
|---|---|---|---|---|---|---|---|
| asis | full | 317.3 | 126.7 / 171.8 / 181.3 | 89.2 / 101.7 / 116.3 | 19.59..20.14 | 14.3 / 18.3 / 24.9 | 17.48..20.41 |
| asis | rear_stop | 328.6 | 135.0 / 181.9 / 191.8 | 95.4 / 108.6 / 124.0 | 19.63..20.15 | 15.1 / 19.7 / 26.8 | 17.54..20.44 |
| asis_tangent | full | 321.1 | 130.8 / 176.5 / 186.1 | 92.4 / 105.2 / 120.1 | 19.64..20.14 | 14.6 / 19.1 / 25.9 | 17.58..20.42 |
| asis_tangent | rear_stop | 330.3 | 138.3 / 185.5 / 195.4 | 98.2 / 111.6 / 127.2 | 19.67..20.16 | 15.4 / 20.4 / 27.7 | 17.69..20.44 |
| blendR3 | full | 192.6 | 105.9 / 132.8 / 137.9 | 79.8 / 88.9 / 99.0 | 17.83..18.38 | 14.4 / 19.2 / 25.6 | 16.06..18.90 |
| blendR3 | rear_stop | 195.5 | 108.4 / 135.3 / 140.4 | 82.3 / 91.4 / 101.5 | 17.86..18.40 | 15.1 / 20.1 / 26.8 | 16.15..18.93 |
| R40 | full | 48.7 | 36.7 / 42.1 / 42.9 | 30.2 / 32.6 / 35.1 | 17.60..18.99 | 8.7 / 10.3 / 12.7 | 16.00..20.20 |
| R40 | rear_stop | 49.0 | 37.1 / 42.5 / 43.3 | 30.5 / 33.0 / 35.5 | 17.85..19.26 | 9.1 / 10.7 / 13.0 | 16.19..20.26 |
| R40_blendR2 | full | 48.7 | 36.7 / 42.1 / 42.9 | 30.2 / 32.6 / 35.1 | 17.61..18.99 | 9.9 / 11.7 / 14.0 | 15.85..19.54 |
| R40_blendR2 | rear_stop | 49.0 | 37.2 / 42.5 / 43.3 | 31.1 / 33.3 / 35.7 | 17.84..19.16 | 10.7 / 12.5 / 15.2 | 16.04..19.58 |
| R60_apex13.34 | full | 38.0 | 29.9 / 33.7 / 34.3 | 24.9 / 26.8 / 28.7 | 16.94..18.61 | 7.5 / 8.7 / 10.7 | 15.27..20.16 |
| R60_apex13.34 | rear_stop | 38.0 | 30.1 / 33.8 / 34.4 | 25.1 / 27.0 / 28.9 | 17.31..19.02 | 8.0 / 9.1 / 10.9 | 15.66..20.22 |
| R40_tangent | full | 48.3 | 36.3 / 41.7 / 42.5 | 29.8 / 32.2 / 34.7 | 17.84..19.21 | 8.8 / 10.4 / 12.6 | 16.20..20.25 |
| R40_tangent | rear_stop | 48.6 | 36.8 / 42.1 / 42.9 | 30.2 / 32.6 / 35.2 | 18.07..19.46 | 9.3 / 10.9 / 13.1 | 16.39..20.29 |

### Table 4. Sensitivity of the bare-metal peak pressure to the limb's transverse modulus (assumed 12 GPa; 8 / 16), full draw, MPa

| Case | E2 8 GPa | 12 GPa | 16 GPa |
|---|---|---|---|
| asis | 257.8 | 317.3 | 363.6 |
| asis_tangent | 262.5 | 321.1 | 366.2 |
| blendR3 | 161.2 | 192.6 | 217.2 |
| R40 | 40.7 | 48.7 | 54.9 |
| R40_blendR2 | 40.7 | 48.7 | 54.9 |
| R60_apex13.34 | 31.8 | 38.0 | 42.8 |
| R40_tangent | 40.4 | 48.3 | 54.4 |

### Table 5. Rear holder (metal on the tension face), E 35

| Case | State | Reaction per limb, N | Contact s from..to | On | p max, MPa (n 120 / 240 / 480) | Strain at that section, % |
|---|---|---|---|---|---|---|
| asis | brace | 65.7 | -42.64..-42.33 | blend | 18.3 / 18.3 / 18.3 | 0.001 (grid s -42) |
| asis | full | 422.6 | -41.21..-40.36 | blend | 42.1 / 42.2 / 42.2 | 0.011 (grid s -40) |
| asis | rear_stop | 452.3 | -41.07..-40.19 | blend | 43.4 / 43.4 / 43.4 | 0.009 (grid s -40) |
| R40 | brace | 66.1 | -42.63..-42.33 | blend | 18.4 / 18.4 / 18.4 | 0.001 (grid s -42) |
| R40 | full | 431.1 | -41.29..-40.43 | blend | 42.7 / 42.7 / 42.7 | 0.012 (grid s -40) |
| R40 | rear_stop | 459.7 | -41.16..-40.27 | blend | 43.9 / 43.9 / 43.9 | 0.011 (grid s -40) |

### Table 6. Surface strain along the root, full draw, E 35 (bending + membrane, %; + tension)

asis: peak tension face 0.9625 % at s 20.18; compression face min -0.9806 %.

| s, mm | -56 | -52 | -48 | -44 | -40 | -36 | -32 | -28 | -24 | -20 | -16 | -12 | -8 | -4 | 0 | 4 | 8 | 12 | 16 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tension face | -0.008 | -0.006 | -0.004 | -0.002 | 0.011 | 0.076 | 0.141 | 0.206 | 0.271 | 0.335 | 0.400 | 0.464 | 0.527 | 0.591 | 0.653 | 0.716 | 0.778 | 0.839 | 0.900 | 0.960 |
| compression face | -0.010 | -0.012 | -0.014 | -0.016 | -0.029 | -0.094 | -0.159 | -0.224 | -0.289 | -0.353 | -0.418 | -0.482 | -0.545 | -0.609 | -0.672 | -0.734 | -0.796 | -0.857 | -0.918 | -0.978 |

R40: peak tension face 0.9555 % at s 18.49; compression face min -0.9735 %.

| s, mm | -56 | -52 | -48 | -44 | -40 | -36 | -32 | -28 | -24 | -20 | -16 | -12 | -8 | -4 | 0 | 4 | 8 | 12 | 16 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tension face | -0.008 | -0.006 | -0.004 | -0.002 | 0.012 | 0.078 | 0.144 | 0.211 | 0.277 | 0.342 | 0.408 | 0.473 | 0.538 | 0.602 | 0.667 | 0.730 | 0.793 | 0.856 | 0.917 | 0.952 |
| compression face | -0.010 | -0.012 | -0.014 | -0.016 | -0.030 | -0.096 | -0.162 | -0.229 | -0.295 | -0.360 | -0.426 | -0.491 | -0.556 | -0.620 | -0.684 | -0.748 | -0.811 | -0.874 | -0.935 | -0.970 |

### Table 7. Distance from the limb's tension face to the M3x8 tip (CAD-13: tip n 4.5, s 10.43..13.43), mm (E-free without the cushion)

| Case | brace | full draw | rear stop |
|---|---|---|---|
| asis_E35 | 1.631 | 1.187 | 1.145 |
| asis_tangent_E35 | 1.956 | 1.488 | 1.445 |
| blendR3_E35 | 1.631 | 1.236 | 1.202 |
| R40_E35 | 1.632 | 1.286 | 1.252 |
| R40_blendR2_E35 | 1.632 | 1.286 | 1.252 |
| R60_apex13.34_E35 | 1.639 | 1.365 | 1.333 |
| R40_tangent_E35 | 1.958 | 1.595 | 1.559 |
| R40_E40 | 1.632 | 1.286 | 1.252 |
| R40_refine2_E35 | 1.632 | 1.286 | 1.252 |
| asis_sj24_E35 | 1.631 | 1.187 | 1.145 |
| asis_tpu25w5_E35 | 1.637 | 1.222 | 1.181 |
| asis_tpu50w5_E35 | 1.642 | 1.255 | 1.216 |
| asis_tpu100w5_E35 | 1.649 | 1.316 | 1.279 |
| R40_tpu50w5_E35 | 1.642 | 1.326 | 1.296 |
| R40_tpu50w5_E40 | 1.641 | 1.321 | 1.291 |
| asis_tpu50w5_E40 | 1.641 | 1.247 | 1.207 |

### Table 8. Elastically supported root: the TPU cushion's 0.50 mm squeeze as preload (E_TPU assumed, width 5 mm)

| Case | Peak at nut, N | vs rigid 517.0 x E/35 | Peak strain bending / +membrane, % | Peak-strain section s | Cushion reaction per limb, full draw, N | Retainer p max full draw, MPa | Stored, J | W − ΔU, mJ | Valid |
|---|---|---|---|---|---|---|---|---|---|
| asis_E35 | 510.5 | -6.5 | 0.9715 / 0.9806 | 20.18 (root segment) | 0.0 | 317.3 | 19.98 | -1.34 | True |
| asis_tpu25w5_E35 | 515.9 | -1.1 | 0.9822 / 0.9913 | 20.17 (root segment) | 228.3 | 359.1 | 20.26 | -1.36 | True |
| asis_tpu50w5_E35 | 520.9 | +3.9 | 0.9921 / 1.0014 | 20.15 (root segment) | 443.9 | 383.1 | 20.52 | -1.39 | True |
| asis_tpu100w5_E35 | 530.1 | +13.1 | 1.0103 / 1.0197 | 20.13 (root segment) | 842.6 | 399.4 | 20.97 | -1.42 | True |
| asis_tpu50w5_E40 | 594.0 | +3.1 | 0.9897 / 0.9989 | 20.16 (root segment) | 447.0 | 398.1 | 23.38 | -1.58 | True |
| R40_E35 | 506.3 | -10.8 | 0.9645 / 0.9735 | 18.49 (root segment) | 0.0 | 48.7 | 19.74 | -1.33 | True |
| R40_tpu50w5_E35 | 513.4 | -3.6 | 0.9792 / 0.9883 | 18.23 (root segment) | 410.0 | 65.0 | 20.12 | -1.38 | True |
| R40_tpu50w5_E40 | 585.8 | -5.0 | 0.9775 / 0.9866 | 18.26 (root segment) | 411.7 | 67.7 | 22.95 | -1.57 | True |

### Table 9. Checks: beam discretisation, junction position, E scaling

| Pair | Peak N | Peak strain % | Contact s to (full) | p max full, MPa |
|---|---|---|---|---|
| R40_E35 | 506.26 | 0.9645 | 18.711 | 48.7 |
| R40_refine2_E35 | 506.26 | 0.9645 | 18.711 | 48.7 |
| asis_E35 | 510.54 | 0.9715 | 20.047 | 317.3 |
| asis_sj24_E35 | 510.54 | 0.9715 | 20.047 | 317.3 |
| R40_E35 x 40/35 | 578.58 | 0.9645 | 18.711 | 48.7 |
| R40_E40 | 578.58 | 0.9645 | 18.738 | 52.0 |

### Table 10. Tip grip (LimbClamp exit), hand statics on the simulated exit loads, per limb, as-drawn root, E 35 (assumed method)

full: exit loads (both limbs of a cam, simulated) M 347 N·mm, shear 352.8 N, axial -499.3 N, |F| 611.4 N.

| Variant | Grip, mm | Exit-edge force, N | Far-end force, N | Line load, N/mm | p max on limb, MPa | Wall bending, MPa (strip 10 / 20 mm) |
|---|---|---|---|---|---|---|
| as drawn: sharp edge (R 0.05 as machined, assumed) | 20 | 185.1 | 8.7 | 12.34 | 941 | 51 / 25 |
| edge R 0.5 | 20 | 185.1 | 8.7 | 12.34 | 297 | 51 / 25 |
| edge R 1.0 | 20 | 185.1 | 8.7 | 12.34 | 210 | 51 / 25 |
| edge R 2.0 | 20 | 185.1 | 8.7 | 12.34 | 149 | 51 / 25 |
| edge R 1.0 + UHMW-PE 0.25 liner | 20 | 185.1 | 8.7 | 12.34 | 74 | 51 / 25 |
| edge R 1.0 + polyimide tape 0.08 | 20 | 185.1 | 8.7 | 12.34 | 114 | 51 / 25 |
| grip 30 mm, edge R 1.0 | 30 | 182.2 | 5.8 | 12.15 | 209 | 50 / 25 |

rear_stop: exit loads (both limbs of a cam, simulated) M 541 N·mm, shear 394.6 N, axial -578.1 N, |F| 699.9 N.

| Variant | Grip, mm | Exit-edge force, N | Far-end force, N | Line load, N/mm | p max on limb, MPa | Wall bending, MPa (strip 10 / 20 mm) |
|---|---|---|---|---|---|---|
| as drawn: sharp edge (R 0.05 as machined, assumed) | 20 | 210.8 | 13.5 | 14.05 | 1004 | 58 / 29 |
| edge R 0.5 | 20 | 210.8 | 13.5 | 14.05 | 317 | 58 / 29 |
| edge R 1.0 | 20 | 210.8 | 13.5 | 14.05 | 224 | 58 / 29 |
| edge R 2.0 | 20 | 210.8 | 13.5 | 14.05 | 159 | 58 / 29 |
| edge R 1.0 + UHMW-PE 0.25 liner | 20 | 210.8 | 13.5 | 14.05 | 80 | 58 / 29 |
| edge R 1.0 + polyimide tape 0.08 | 20 | 210.8 | 13.5 | 14.05 | 124 | 58 / 29 |
| grip 30 mm, edge R 1.0 | 30 | 206.3 | 9.0 | 13.75 | 222 | 57 / 28 |

## 4. CAD requirement for CAD-08 (Run 1, frozen build): SUPERSEDED by `docs/handoffs/STR-08.md`

Kept for the record; do not build from this table. The handoff drops the tape (R2, R5, T2), keeps the apex at
n −2.150, sizes the slot without tape, adds the positive axial stop and takes R 1.5 at the tip.


Root frame as in `2026-12-01_asbuilt_2.json` `limb_root.limbs.*.limb_frame`: s along the straight root axis
(15.000° in B for the left limbs) from B(−286.43, ±72.74); n normal, +n toward the cushion. Every
dimension below is in that frame, in mm. The frame's B transform is in the snapshot.

| # | Part | Feature | Now | Required | Why |
|---|---|---|---|---|---|
| R1 | CylLimbRetainerStock (master; Top/Bottom follow) | D1@Sketch4, crown radius | R 100.0 | **R 40.0**, both arcs, centre on the line through the post axis normal to the limb (apex still at s 15.3429) | contact stays on the crown to the rear stop: front tangent 6.73° against 4.60° rotation |
| R2 | same | crown apex height (D1@Sketch2 4.85, post radius) | apex n −2.150 | **n −2.150 − t_tape = −2.230** for 0.08 mm tape (crown lowered by the tape so the squeeze stays 0.35) | intended preload kept (Gabriel 2026-12-01) |
| R3 | same | D1@Fillet2 end blends | R 1.0 | **R 1.0, unchanged** (a larger blend shortens the crown: R 2 leaves 0.79° of margin) | |
| R4 | same | crown face ends (side lines D2@Sketch4 20°) | ±5.75 from the apex | unchanged; the R 40 arc ends 0.41 mm lower than the R 100 arc at ±5.75 | |
| R5 | same, all four | tape | – | 0.08 mm polyimide tape over the crown, full face width; a note in the part, not a body | anti-fretting, replaceable |
| T1 | LimbClamp, ExtLimbClamp if it forms a slot wall | edge between each slot wall (m ±2.5) and the end face a = −20.0 | sharp | **R 1.0**, both walls, along the full slot width | edge p 941 → 210 MPa (rigid-slot bound) |
| T2 | LimbClamp | D2@Sketch1 slot width | 5.00 (no clearance, no squeeze) | **measured strip thickness + 2 × tape + 0.05 … 0.10**; for a 5.00 strip with 0.08 tape on both faces: **5.21 + 0.05 / 0** (5.05 + 0.05 / 0 without tape) | sliding fit; the two M4 clamp screws close the clearance; 0.05 to 0.10 of closure bends a 2.0 mm wall (22 mm cantilever from the U) to 21 to 43 MPa (hand, assumed boundary conditions). Unclamped, 0.10 of play lets the grip turn 0.29°: ±0.1 N at the nut (STR-10 table 8) |
| T3 | LimbClamp | D3@Sketch1 wall thickness | 2.0 | **2.0, or more where the cam allows**; 25 to 58 MPa in bending at the rear stop (hand) | at the 2.0 mm line of the audit standard; stress is low, but free strength is welcome |
| S1 | FrontLimbHolder / M3x8 (CAD-13) | screw tip | tip n 4.5 | no change; the limb's tension face stays ≥ 1.145 mm away (rear stop, cushion crept) | |

After CAD-08: re-read the retainer crown in the snapshot and rerun
`python -m px2_twin.sims.string_opt.clamp_edge run --force --only R40`.

## 5. What remains unknown, and the test that settles it

- **No fatigue allowable exists for this contact.** STR-05 finds none published. Nothing here is a life
  number. The result is a geometry:
  - the peak-strain section (strain / peak 1.000) bears on an R 40 crown at 49 MPa, behind a polymer film;
  - instead of an R 1.0 aluminium edge at 317 to 329 MPa.
- Not known:
  - what 49 MPa of line contact under cyclic slip does to the glass at 0.96 to 1.04 % surface strain;
  - the slip amplitude (frictionless model);
  - the limb's transverse modulus (8 to 16 GPa gives 41 to 55 MPa on the R 40 crown);
  - the tape's wear life;
  - the real edge pressure at the tip (between 7 and 210 MPa).
- **Coupon test.** Four-point-bend coupons cut from Gabriel's own strip, 20 mm wide.
  - The inner loading roller is the real retainer: the R 40 crown, with and without tape. The as-drawn
    R 100 + R 1 retainer is run as a control.
  - The outer supports are flat, as the rear holder.
  - Cycle to 1.0 % surface strain at the contact, R ≈ 0.1, until 10⁵ cycles or failure.
  - Inspect the contact under magnification every 10⁴ cycles.
  - Three coupons per retainer.
  - This turns the root's life from "upper bound" (STR-05) into `measured`.
  - The same rig with a LimbClamp slot as the support tests the tip edges.
- The 2D model hides the width direction:
  - the crown's far end is a sharp edge 0.1 mm inside the limb flat (CAD-09). An R 0.5 break there is
    part of R1;
  - the 20 mm limb on a 25 mm-wide crown sits off-centre in the CAD (CAD-09 `twenty_mm_limb`). The line
    load used here is spread over the 15 mm flat, the worst case.
