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
python -m px2_twin.sims.string_opt.clamp_edge run --workers 4      # 16 full draw_force runs, ~2 min each; cached in C:/PX2work/run/STR.scratch/s08/raw
python -m px2_twin.sims.string_opt.clamp_edge tables docs/strings/clamp_edge_results.json
python -m pytest -q px2_twin/sims/string_opt/test_clamp_edge.py
```
Run log: `docs/strings/clamp_edge_study.log`. Code: `px2_twin/sims/string_opt/contact_line.py` (solver),
`clamp_edge.py` (cases, post-processing), `clamp_edge_tables.py`; `draw_force/root.py` gained
`RootOption.record_profile` (default off; default runs unchanged).

STR-03's pick is not merged (no STR-03 state on main on 2026-12-02), so every result is on the frozen build,
5 mm thickness, 20 mm stadium limbs (15 mm flat).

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

**Pick (NORTH_STAR 5.6, strong over minimal).**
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

## 4. CAD requirement for CAD-08 (frame B via the limb-root frame of CAD-09; all four limbs)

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
