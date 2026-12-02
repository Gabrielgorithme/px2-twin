# TRIG-03 rework 5: nut catch insert A7 (SUP 2026-12-01 22:45)

2026-12-01/02, TRIG lane, Winder. Direction from SUP 22:45, after the park of 21:07:
- option A (1.0 / 0.35 / 0.65) cannot pass the bond-lost root check, and the check stays;
- carry A7 (insert 1.2 / rebate 0.45 / tip 0.75, root radius 0.10, ground from stock bought hardened) through every check of this task;
- report option A's failing numbers beside A7's.

Gabriel's manufacturing answers (request SUP-1796142134) still apply:
- the insert is bought hardened and ground to shape; nothing in it is milled or heat treated;
- radii and reliefs go in the 7075 where possible;
- the wifi microscope may be used to see, not to measure, unless a reference of known size is in the same view.

Loads are `simulated`: 2D latch twin, legacy true runs 823.8 / 956.0 N, TRIG-12 run maximum 847.7 / 983.8 N, TRIG-12 envelope 985.3 N, all at μ 0.30 (dry). Every stress is `assumed`, from a hand calc or a 2D FE. The steel grade and hardness are `assumed`. Nothing is validated.

| What | Command | Time on a loaded Winder |
|---|---|---|
| geometry, R5/R11, R9b flat, R9c | `python docs/trigger_v3/trig03_A7.py fast` | 30 s |
| FE screening, every combination, mesh 0.002 (not converged at the root, kept for the record) | `python docs/trigger_v3/trig03_A7.py fe 2` | 15 min |
| FE, every combination, mesh 0.001 (converged) | `python docs/trigger_v3/trig03_A7.py fe_fine "<variant>|<variant>" 3` | 5 min per variant |
| mesh convergence, 4 levels | `python docs/trigger_v3/trig03_A7.py conv "<variant>" 3` | 6 min |
| true latch runs, μ 0.05 / 0.15 / 0.30 × 517 / 600 N | `python docs/trigger_v3/r9c_runs.py audit_out/trig03_A7/r9c_runs_A7.json 4 docs/trigger_v3/trig03_optA7_params.json` | 3 min |
| spec, latch audit, render | `python docs/trigger_v3/trig03_optA_spec_and_render.py optA7` | 3 min |
| tests | `python -m pytest -q px2_twin/sims/latch_contact/test_trig03_A7.py` | 30 s |

Tables: `trig03_A7_tables.json` (`fast`; `fe.variants` at 0.002; `fe.variants_h0.001`; `fe.convergence_by_variant`). Variant names in the tables are quoted below in `code`.

## 0. Result

**A7 passes every line of the task with root radius 0.12–0.13** (SUP's 0.10 is marginal, section 5). The insert is 1.2 / 0.45 / 0.75, ground first from bought-hardened stock; the 7075 step is skimmed to it.

| Check (run-maximum N_ns, μ 0.30, w 6.4) | Option A (A6, 1.0 / 0.35 / 0.65) | A7, r 0.10 (SUP) | **A7, r 0.12–0.13 (candidate)** | Limit |
|---|---|---|---|---|
| Root, bond lost, 517 N | **973.8** | 737.0 (0.001 mesh); 755.8 (0.0005, nominal tip) | **692.7** | 763.5 fatigue |
| Root, bond lost, 600 N | **1130.1** | 855.3 | 804.0 | 1000 static |
| Root, bond intact, 517 / 600 | 493.2 / 572.4 | 304.2 / 353.0 | 267.5 / 310.4 | 763.5 / 1000 |
| Tip face, bond intact, 517 N | **836.1** | 752.4 | **754.2** (tip 0.74), 743.6 (tip 0.75) | 763.5 |
| Tip face, bond intact, 600 N | 970.3 | 873.1 | 875.3 | 1000 |
| R9b shoulder flat, worst band | 242.7 | 243.1 | 243.1 | 250 |
| R9c bond alone (reliefs credited) | 9.71 | 9.88 | 9.88 | 10 |
| R11 bore wall | 1.5586 | 1.5586 | 1.5586 | ≥ 1.5 |
| R5 7075 behind the heel | ≥ 2.98 | 2.824 | 2.824 | ≥ 1.0 |
| Latch: break / pull / push / hold, μ 0.15 517 N | 3.759° / 27.14 N | identical | identical | |

A6's FE is `trig03_root_fe_tables.json` (mesh 0.001, its drawn chamfer 0.05 and edge 0.01 only). A7's FE sweeps the chamfer 0.08 / 0.13, the heel edge 0 / 0.02, the tip gap 0.02 / 0.10, both deep bond lines, both shoulder films and both foundations.

**The governing number is the tip face, not the root.** With the bond intact, the dowel at the catch end of the path and no 7075 under the last 0.3 of the tip (`no_wedge`), the face fibre about 0.5 inboard of the contact reaches 754.2 MPa at 517 N on the thinnest tip, 1.2 % under the fatigue allowable. It is mesh-stable (889.4–890.8 MPa per kN over four meshes). It is the same mechanism that puts the released 0.65 blade at about 838 (TRIG-09 / TRIG-21).

## 1. A7 geometry (`trig03_optA7_params.json`)

| Feature | A7 candidate | Made by |
|---|---|---|
| Insert | 1.20–1.21 thick × 6.6 × 4.845, s_in 3.4 | surface ground, bought-hardened stock |
| Rebate | tip 0.75–0.76 (micrometer), rebate = thickness − tip ≈ 0.45, 2.4 long; shoulder at s −0.955, 0.94 inboard of the contact path | ground: periphery = tip back, side = shoulder face |
| Rebate root | radius 0.12–0.13, drawn 0.12; gauge in section 4 | dressed wheel corner |
| End-back chamfer | 45°, 0.20–0.25, on the outboard end, tip-back side | ground |
| 7075 step | skimmed to the insert's rebate − 0.01 (DTI), accepted by feelers on the dry fit (rebate − step 0.00..0.02) | milled |
| 7075 step-top chamfer | 45°, 0.11–0.13, drawn 0.12 | filed |
| Floor reliefs | 0.04 (0.02–0.05) below the milled floor, 0.8 in front of the step face and 1.05 in front of the inboard wall | filed |
| Unchanged vs A4 / A6 | contact features (test), latch runs bit-identical, R11 1.5586 | |

**End-back chamfer (found here).** A tip thicker than the released 0.65 puts the insert's outboard back corner outside the released outline: 8.088 from the nut pivot against 8.055 on A4 / released. Nobody had checked what passes there. A 0.20 chamfer brings it to 8.050. No point of A7 is now more than 0.0016 outside A4. The chamfer is on the back, beyond s 1.245; the contact path ends at 1.345, where the tip is still 0.65 thick, as released.

**Generator** (`trigger_v3.py`, opt-in keys, nothing else changes):
- `fit: insert_first` with `tip_read_mm`, `root_r_band_mm` and `chamfer_band_mm`: the feature texts state the A7 sequence and gauges;
- `end_back_chamfer_mm`: the chamfer above.

Released, A4 and A6 outlines and texts are unchanged (tests).

## 2. R9b: shoulder bearing flat with the heel bond line

Same model as rework 4: flat = min(h − c − b − e, h + d − r − e), with h = step = rebate − d.

Bands:
- rebate 0.44 / 0.45 / 0.46 (two micrometer readings);
- d 0 / 0.02 (feelers);
- b 0.02 / 0.05 / 0.08 (D12);
- c 0.11 / 0.12 / 0.13;
- e 0 / 0.01 / 0.02;
- r 0.12 / 0.125 / 0.13.

That is 486 cases. None fouls (c ≥ r − 0.02 everywhere).

| | flat | 286.8 N | 295.1 N (run max) | 295.6 N (envelope) | 517 N, 254.3 N |
|---|---|---|---|---|---|
| worst: rebate 0.44, d 0.02 (h 0.42), b 0.08, c 0.13, e 0.02 | 0.19 | 235.9 | 242.7 | **243.1** | 209.1 |
| worst with b 0.05 | 0.22 | | | 209.9 | |
| nominal: h 0.45, b 0.05, c 0.12, e 0.01 | 0.27 | | | 171.1 | |

All at w 6.4. Limit 250. At the worst stack, every tolerance sits at its extreme at once; the margin there is 2.8 %.

- **Polygons.** The generator's outline, drawn h 0.45 and c 0.12, gives 0.3254 / 0.3054 / 0.2754 / 0.2454 at b 0 / 0.02 / 0.05 / 0.08. The analytic flat is 0.32 / 0.30 / 0.27 / 0.24; the probe sits 0.005 inside the 0.01 edge round, as in A6.
- **Clearance rule** c ≥ r − g: checked on the polygons for 12 (r, c, g) cases. They agree with the circle within 0.0006.
- **The 7075 step as a stub** (hand calc, `assumed`): 295.6 N on a 2.4 × 6.4 base, at most 0.355 above the deep floor. Base shear 19.2 MPa, bending 17.1 MPa, both far below 7075-T6 limits.
- **Inboard drag (creep in).** The pocket's inboard wall backs the heel over at least 0.65 of its depth: R9b ≤ 295.6 / (6.4 × 0.65) = 71 MPa (hand calc, `assumed`).

## 3. R9c, both directions, both N_ns

Bond alone, no wall credited, so the reading is the same for an outboard drag (release, creep out) and an inboard drag (creep in). Bonded length counts every station where the 7075 is within 0.05 under the insert's back: milled floor, step top and the filed reliefs. That is 4.666 mm. The end-back chamfer's 0.05–0.2 gap is not counted.

| N_ns (μ 0.30) | w 6.6 | w 6.5 | w 6.4 |
|---|---|---|---|
| 956.0 legacy, 600 N | 9.31 | 9.46 | 9.60 |
| **983.8 TRIG-12 run max, 600 N** | 9.58 | 9.73 | **9.88** |
| 985.3 TRIG-12 envelope | 9.60 | 9.75 | 9.90 |
| 847.7 run max, 517 N | 8.26 | 8.38 | 8.52 |

**What the pass rests on.** The filed reliefs (1.85 mm of the 4.666) carry bond shear through lines of b + 0.02..0.05 = 0.04–0.13. Without them, the seated length is 2.774 and the reading is 16.6 MPa. Structural-epoxy lap-shear data are usually taken on lines of about 0.1–0.2, so the 30 MPa basis of R9c is not outside its range there (`assumed`, no test).

**The rework-2 "segment rule" is not a consistent measure.** It reads 10.35 / 10.65 at 956.0 / 983.8 (w 6.4). It counts an outline segment when the segment's midpoint lies on the 7075:
- it credits all of the wall-side relief, which sits under one long back segment whose midpoint is seated;
- it drops 0.24 of the step-side relief and the root zone.

The rework 4 note says it "drops the reliefs". That is wrong (the A6 difference was 0.26 mm, not 1.85).

Elastic shear-lag with the walls (sensitivity, not the rule): average 8.7–9.4 MPa. The walls take only 1.5–9 % of the drag, because the bond is much stiffer than a wall behind a film.

## 4. Fit sequence, build and inspection spec (A7), with Gabriel's means

**Means** (`assumed` until Gabriel confirms):
- surface grinder with magnetic chuck (school workshop);
- 0–25 micrometer, 0.01;
- DTI 0.01 on the mill;
- metric 32-blade feeler set, 0.02–1.00 (it has 0.02, 0.05, 0.07, 0.10, 0.13, 0.15, 0.20);
- a ground parallel;
- needle files and a fine stone;
- the wifi microscope, used only to see, always with a feeler blade in the same view when a size is judged.

No feature needs a ±0.01 inspection.

**Insert steel** (`assumed`), bought hardened, no heat treatment.
- **Preferred:** M2 HSS parting-blade or tool-bit blank, HRC 62–65. M2 is tempered near 550 °C, so grinding heat with coolant shows as colour before it softens the part.
- **Alternative:** hardened and tempered ground tool-steel flat, HRC 56–60.
- **Not:** spring steel or feeler stock. Its Sut 1700 allowables (850 static, 746.7 fatigue) fail the tip face at tip 0.74 (754.2).
- **Hardness check:** a new file skates.
- **Allowables used:** Sut 2000 (`assumed`). 1000 static at 600 N; 763.5 fatigue at 517 N (ground-surface factor, Goodman, R = 0).

**Insert, in order (it is made first):**
1. Cut a blank of at least 1.4 × 7.0 × 5.2 with a thin abrasive disc, wet.
2. Grind both faces flat and parallel to 1.20–1.21 (micrometer). Grind the width to 6.55–6.60 and the length to 4.85, the ends square against a fence.
3. Wheel: white Al₂O₃ vitrified, 100–120 grit (CBN for HSS). Dress the periphery and the side with a single-point diamond. Round the corner with a few strokes of a SiC dressing stick held at 45°. Tune the corner on an offcut with the gauge of step 5 before touching the insert.
4. Grind the rebate across the full width, 2.40 from the outboard end, in 0.01 passes. The periphery makes the tip back, the side makes the shoulder face. Stop when the tip reads 0.75–0.76. Measure it with the micrometer anvils overhanging the end by at least 0.8, so they touch the tip only (Ø6.35 anvils, 2.4 tip).
5. **Root-radius gauge, on the insert itself:**
   - Lay the insert face down on the surface plate, lay a ground parallel on the tip back and push it against the shoulder.
   - The parallel's edge stops on the root arc, so the gap between the parallel and the shoulder face equals the radius.
   - **A 0.12 stack (0.05 + 0.07) must enter; a 0.13 blade must not.**
   - Any break on the parallel's edge lets it closer and makes the gap smaller. So "0.12 enters" proves r ≥ 0.12, whatever the parallel.
   - Too small: round the wheel corner more and regrind the shoulder face only (wheel side, 0.01 inboard).
   - Too large: redress sharper and regrind the shoulder face.
   - The 7075 step is not cut yet, so moving the shoulder 0.01–0.02 costs nothing.
6. End-back chamfer, 45°, 0.20–0.25, on the outboard end, tip-back side. Grind it with the insert in a 45° V-block on the chuck, or on the stone. Under the microscope it must be no narrower than a 0.20 blade held edge-on beside it.
7. Stone the burr off the faces with flat strokes on the faces, not on the edges. The shoulder-bottom edge stays as ground (e ≤ 0.02).
8. Record the readings: thickness T, tip t, rebate R = T − t.

**Pocket (7075), after the insert:**
1. Ø2 flat end mill. Cut the profile through the full 6.6 plate width with the tool tip 0.2 beyond the far face. The tool's corner never forms a pocket surface, so any corner works (sharp, chamfered, or radiused up to 0.1).
2. Deep floor: the insert stands 0.15 proud of the land as drawn, so the floor goes T − 0.15 below the land (DTI against the land).
3. Step top, same setup and same tool: programme it 0.03 high. Skim in 0.01 passes until the DTI (step top against the deep floor) reads R − 0.01.
4. File the floor reliefs 0.02–0.05 below the milled floor: 0.8 in front of the step face, 1.05 in front of the inboard wall. File the step face and the inboard wall square down into them.
   - The Ø2 pass leaves an uncut strip 0.835 long in front of a 0.45 step face. At 0.8 it is less than 0.001 high.
   - At the inboard wall the strip is 1.0 long.
5. Step-top inboard chamfer, needle file at 45°: one stroke at a time, between dry fits. Under the microscope it must be no wider than a 0.13 blade held edge-on beside it.

**Dry fit.** Accept when all of these hold:
- the insert does not rock;
- a 0.02 feeler enters neither under the heel at the step end nor under the tip (rebate − step 0.00..0.02; the root radius clears the chamfer);
- a 0.02 feeler enters the reliefs from the plate side, and a 0.05 does not.

If it does not:
- **Heel lifts while the tip is down:** the root radius is sitting on the chamfer. File one more stroke on the chamfer (it stays ≤ 0.13).
- **Tip rocks while the heel is down:** the step is higher than the rebate. Skim the step 0.01 more.

**Bond.** Degrease. Butter the floors, the reliefs and the walls. Seat the insert and push it outboard against the step face while the bond cures (clamp). Squeeze-out at both ends.

**Why insert first.** The tip is the thickness that decides the root and the tip face. It is measured directly, with a micrometer, on the hardened part. The 7075 then follows in 0.01 skims, which are easy. Pocket first (A6) made the tip follow the step's DTI error, and the tip study then had to run 0.04 under nominal.

## 5. Root and tip on the 2D FE

**Model.** As `trig03_root_fe.py`:
- plane strain, CST, graded mesh of the generator's insert;
- Winkler bond line under the back, compression only when the bond is lost;
- compression-only shoulder springs on the bearing band z ∈ [tb − rebate + g + c, tb − e];
- Hertz-width load, μ 0.30 drag outboard;
- unit load, scaled.

**Sweep, every combination per variant:**
- bond lost / intact;
- `drawn` / `no_wedge` foundation;
- deep line 0.02 (E_a 3 GPa) / 0.08 (2 GPa);
- tip gap g 0.02 / 0.10;
- shoulder film 3 GPa / 0.05 or rigid;
- chamfer c 0.08 / 0.13;
- heel edge e 0 / 0.02;
- dowel at s −0.015 / 0.3 / 0.6 / 0.94 / 1.2 / 1.345.

**Tipping.** With the bond lost and the dowel at s ≥ 0.94, the insert has no equilibrium: the heel lifts. The solver either runs away or its compression-only active set does not settle in 20 iterations. Those positions are listed in the tables as a peel case for TRIG-21 and give no stress.

The first 0.001 sweep counted one unsettled case as a result: tip 783 MPa. The classifier now excludes it, and the sweep was rerun.

**Results on the converged mesh** (0.001, `fe.variants_h0.001`; MPa at run-max N_ns 847.7 / 983.8 N):

| Variant | root lost 517 / 600 | root intact 517 / 600 | tip face intact 517 / 600 | tip lost 517 / 600 |
|---|---|---|---|---|
| `A7 nominal tip 0.75, r 0.12` | 681.8 / 791.2 | 265.4 / 308.0 | 743.6 / 863.0 | 437.7 / 508.0 |
| `A7 tip 0.74, r 0.12` | **692.7** / 804.0 | 267.5 / 310.4 | **754.2** / 875.3 | 454.2 / 527.1 |
| `A7 nominal: rebate 0.45 (tip 0.75), r 0.10` | 725.6 / 842.1 | 301.9 / 350.3 | 743.3 / 862.6 | 443.3 / 514.4 |
| `A7 thinnest tip: rebate 0.46 (tip 0.74), r 0.10` | 737.0 / 855.3 | 304.2 / 353.0 | 752.4 / 873.1 | 463.9 / 538.3 |
| `A7 tip 0.74, r 0.08 (sensitivity, below the spec band)` | **798.7** / 926.9 | 319.3 / 370.5 | 754.9 / 876.0 | 454.2 / 527.1 |

Tip 0.74 is the thinnest the sequence allows: a 0.75 reading, minus 0.005 for the reading, rounded down.

**Where the root peaks.**
- On the root arc near the tip-back tangent (s −0.872, z 0.75).
- Dowel at the inboard end of the contact path (s −0.015).
- Bond lost, `drawn` foundation, soft shoulder film.
- Deepest bearing band: c 0.13, e 0, g 0.10, so the band is z 0.97–1.20 and its centroid sits about 0.71 below the tip axis.

**Sensitivity of the bond-lost root** (`A7 tip 0.74`, MPa at 517 N run max, 0.001 mesh):

| | r 0.08 | r 0.10 | r 0.12 |
|---|---|---|---|
| worst | **798.7** | 737.0 | 692.7 |
| deep bond line 0.02 / 0.08 | 794.0 / 798.7 | 732.2 / 737.0 | 687.2 / 692.7 |
| tip gap g 0.02 / 0.10 (b + d) | 756.5 / 798.7 | 698.8 / 737.0 | 657.1 / 692.7 |
| chamfer c 0.08 / 0.13 | 772.5 / 798.7 | 712.8 / 737.0 | 670.3 / 692.7 |

The deep bond line hardly matters (0.7 %). The tip gap and the chamfer matter through the depth of the shoulder reaction (5–6 % and 3–4 %). The root radius matters most: 3–4 % per 0.01 of radius (798.7 / 737.0 / 692.7 at r 0.08 / 0.10 / 0.12).

**Mesh convergence and why the candidate is r 0.12.** The root peak is not monotone in the mesh, because the generator's arc is a polygon and the peak moves between facets. Bond-lost root, MPa per kN, worst combinations, at h_root 0.004 / 0.002 / 0.001 / 0.0005:

| Variant | 0.004 | 0.002 | 0.001 | 0.0005 | tip face intact (same levels) | root intact |
|---|---|---|---|---|---|---|
| `A7 nominal tip 0.75, r 0.12` | 734.0 | 904.3 | 804.2 | 806.8 | 874.5 / 878.4 / 877.2 / 877.5 | 308.0 / 323.6 / 309.4 / 308.5 |
| `A7 tip 0.74, r 0.12` | 785.7 | 865.2 | 817.2 | 820.1 | 890.8 / 890.5 / 889.7 / 889.4 | 323.9 / 350.9 / 315.6 / 349.1 |
| `A7 nominal: rebate 0.45 (tip 0.75), r 0.10` | 840.7 | 947.5 | 855.9 | 891.6 | 876.8 / 877.9 / 876.9 / 873.6 | 325.9 / 370.8 / 356.1 / 401.8 |

×0.8477 for 517 N run max, ×0.9838 for 600 N. `fe.convergence_by_variant`. The 0.002 mesh is the one that overshoots: for r 0.12 at tip 0.75 it reads 766.6 MPa at 517 N, 0.4 % over the allowable. That mesh is not the basis; the two finest are, and they agree within 0.4 %.

- **r 0.12:** the two finest meshes agree within 0.4 % on the bond-lost root and 0.2 % on the tip face. The 0.002 mesh overshoots by 12 %. At 517 N the largest finest-mesh value gives 9 % margin on the root.
- **r 0.10:** the finest meshes give 856 and 892 MPa per kN, 4 % apart. That is 726–756 MPa at 517 N against 763.5, so 1–5 % margin inside a 4 % numerical scatter (and 803 on the 0.002 mesh). Not a pass to build on.

That is why the candidate's root band starts at 0.12. The bond-intact root scatters about 10 % between meshes (308–402 MPa per kN) but stays under 45 % of the allowable at every level.

**The tip face governs** at 1.2 % (tip 0.74) and 2.6 % (tip 0.75) under the fatigue allowable at 517 N. It is mesh-stable.

What it depends on:
- `no_wedge`: no 7075 under the tip where it is thinner than 0.35, outboard of s 0;
- the soft deep line;
- the dry μ 0.30.

Oiled (μ 0.15) the drag halves, and the face fibre drops with it (not computed here). This is the released blade's issue too. It is reported to TRIG-09 / TRIG-21 and not hidden here: the margin is thin.

## 6. R5, R11, outline, latch runs

- **R5, 7075 behind the heel:** minimum 2.824 at s −1.007, next to the shoulder (≥ 1.0).
- **7075 under the tip:** below 1.0 from s 0.871 (A6 and released: about 0.94), and 0 at the R8 clip. This was already so as released (TRIG-09). The 0.2 deeper pocket moves the start 0.07 inboard.
- **R11:** 1.5586, unchanged; s_in is capped at 3.4 by it (3.5 gives 1.47).
- **Outline:** blade r_max 8.0499 against 8.0550 for A4 / released (end-back chamfer). 7075 added outside the insert: 1.2e-5 mm².
- **True latch runs on A7** (`audit_out/trig03_A7/r9c_runs_A7.json`) are bit-identical to A4 on current main (`audit_out/r9c_optA4_merged.json`): same frames, same N_ns maxima, every check value equal. The insert depth does not reach the kinematics.

| μ | F | break | pull | push | hold | corner contact | N_ns max |
|---|---|---|---|---|---|---|---|
| 0.05 | 517 | 3.378° | 18.1 N | 26.2° | −4.5° | PASS 0.375 | 749.3 |
| 0.15 | 517 | 3.759° | 27.1 N | 26.2° | −4.5° | PASS 0.318 | 775.3 |
| 0.30 | 517 | 4.311° | 36.7 N | 26.2° | −4.5° | FAIL 0.235 | 817.9 |
| 0.05 | 600 | 3.359° | 20.4 N | 26.2° | −4.5° | PASS 0.378 | 869.6 |
| 0.15 | 600 | 3.738° | 30.9 N | 26.2° | −4.5° | PASS 0.320 | 899.8 |
| 0.30 | 600 | 4.286° | 42.0 N | 26.2° | −4.5° | FAIL 0.239 | 949.2 |

The dry corner-contact failures and the 600 N pull belong to the sear–trigger contact (Gabriel's delegated oil point, review B5) and other tasks. They are identical with or without A7.

Latch audit on the generated spec (`trigger_v31_nut_optA7_spec.json`, μ 0.15, `audit_out/trig03_optA7/`): captured, released, break 3.759°, pull 27.14 N. Render: `trig03_optA7_nut.png`.

## 7. Option (b), a pin through the heel

Not built, for three reasons:
- **It cannot be made.** A hole cannot be ground in bought-hardened steel, and Gabriel has no EDM. A Ø ≥ 1 pin across a 1.2 heel would leave 0.1 walls.
- **It does not unload the root.** It would react the drag in the heel, like the step face does, at least as deep, so the root's moment F × (z_R − t/2) does not drop.
- **A grindable variant has the same problem.** A transverse notch in the heel's back on a cross dowel reacts the drag deeper still.

## 8. Fixed on the way

- The A6 / A7 renders filled only polygon exteriors. The void between the 7075 chamfer and the root radius was therefore drawn as 7075, and the chamfer looked like a round. Holes are now drawn; A6's render was regenerated.
- `trig03_bond_asbuilt.py`'s R5 ray reads 0 next to the reliefs (0.01 search window). A7's R5 comes from the section probe instead.
