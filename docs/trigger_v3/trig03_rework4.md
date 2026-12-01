# TRIG-03 rework 4: nut catch insert A6, ground from hardened stock (answers to audit TRIG-03.3 and SUP 18:40)

2026-12-01, TRIG lane, Winder. Gabriel's option A stands: insert 1.0, rebate 0.35, tip 0.65 (request SUP-1796120682). His manufacturing answers (request SUP-1796142134) apply:
- the insert is cut from stock bought already hardened and ground to shape;
- nothing in it is milled or heat treated;
- radii and reliefs go in the 7075 where possible;
- the wifi microscope may be used to see, not to measure, unless a reference of known size is in the same view.

Loads are `simulated` (2D latch twin; legacy true runs 823.8 / 956.0 N; TRIG-12 run maximum 847.7 / 983.8 N; TRIG-12 envelope 985.3 N). Every stress is an `assumed` hand calc or an `assumed` 2D FE. The insert steel grade and hardness are `assumed`. Nothing is validated.

**Status: parked.** With the bond lost, the rebate root fails on the 2D FE (section 5). Inside 1.0 / 0.35 / 0.65 no root radius passes both the root and the R9b shoulder flat. The question to Gabriel is in `ops/parked/TRIG-03.md`.

| What | Command | Time on a loaded Winder |
|---|---|---|
| flat, clearance, beam tip/root, R9c | `python docs/trigger_v3/trig03_rework4.py` | 10–15 min |
| 2D FE of the root, A6 at 3 meshes, 4 alternatives | `python docs/trigger_v3/trig03_root_fe.py` | see the report |
| spec, latch audit and render for A6 | `python docs/trigger_v3/trig03_optA_spec_and_render.py optA6` | 3 min |
| tests | `python -m pytest -q px2_twin/sims/latch_contact/test_trig03_rework4.py` | |

A5 (the R 0.10 groove milled before hardening) is superseded by the 18:40 line and is archived: `docs/trigger_v3/_archive/`.

## 1. Variant A6 (`trig03_optA6_params.json`)

| Feature | A6 | Where it is made |
|---|---|---|
| Insert | 1.0 × 6.6 × 4.845, s_in 3.4 (R11 1.5586, as A4) | ground |
| Rebate | 0.35 nominal (ground to the measured step + 0.00..0.02) × 2.4 long; shoulder at s −0.955, 0.94 inboard of the contact path | ground: wheel periphery = tip back, wheel side = shoulder face |
| Rebate root | radius = dressed wheel corner, drawn 0.05, required ≥ 0.03 | ground |
| Insert shoulder-bottom edge | as ground; burr stoned off the faces, not the edge; e ≤ 0.02 | ground |
| Step top inboard edge | 45° chamfer, 0.02–0.05, drawn 0.05; clears the root radius when c ≥ r − g | 7075, filed |
| Floor reliefs | 0.04 (0.02–0.05) below the milled floor, 0.8 in front of the step face and 1.05 in front of the inboard wall, where the Ø2 profile pass cannot reach (audit F3c) | 7075, filed |
| Step | top 0.35–0.37 above the deep floor (DTI reading), clipped to the R8 periphery | 7075, milled |
| Unchanged vs A4 | outline outside the insert (max 0.0016), contact features (test), latch audit: captured, released, break 3.759°, pull 27.14 N (μ 0.15, `audit_out/trig03_optA6/`) | |

The old shoulder breaks of 0.04 ± 0.01 are gone. No feature needs a ±0.01 inspection.

## 2. Shoulder bearing flat with the heel bond line (F1)

The insert floats on the bond line b (D12 0.05 ± 0.03): the heel b above the deep floor, the tip g = b + d above the step top, with d = rebate − step, 0..0.02. Seen from the step face:
- the 7075 face runs from below the floor (relief) up to h − c;
- the insert's flat face runs from b + e up to b + rebate − r.

So:

> flat = min(h − c − b − e, h + d − r − e)

The root radius clears the chamfer only if c ≥ r − g. This is exact: the radius reaches r below the tip back along the shoulder face, so the 7075 face must start below it.
- The generator's polygons give the same penetration depth as the circle within 0.003, over 11 (r, c, g) cases (`clearance_on_polygons`).
- An earlier form, c ≥ (2 − √2) r − g, tested only the 45° point and was wrong. The polygons caught it.

When the root radius clears the chamfer, flat = h − c − b − e.

Bands searched:
- h true 0.34–0.38 (DTI reading 0.35–0.37, one graduation either way);
- b 0.02 / 0.05 / 0.08;
- d 0 / 0.02;
- c 0.02 / 0.035 / 0.05;
- e 0 / 0.01 / 0.02;
- r 0.03–0.10.

Of 3240 cases, 1083 foul. A fouling case cannot be built: dry, the heel lifts by r − c − d, so a 0.02 feeler goes in under it.

| | flat | R9b at 286.8 N (600 N μ 0.30) | at 295.1 N (TRIG-12 run max) | at 295.6 N (envelope) | 517 N, 254.3 N |
|---|---|---|---|---|---|
| worst admissible: h 0.34, b 0.08, c 0.05, e 0.02 | 0.19 | w 6.4: **235.9**; w 6.6: 228.7 | 242.7 | 243.1 | 209.1 |
| nominal as drawn: h 0.35, b 0.05, c 0.05, e 0.01 | 0.24 | ≈ 187 | | | |
| generator polygons, as drawn, b 0.08 | 0.2154 (analytic 0.21, the probe 0.001 inside the 0.01 edge round) | | | | |

R9b ≤ 250 everywhere. The margin at the worst stack is 3–6 %. With b at its nominal 0.05 it is 25 %.

## 3. R9c, both N_ns

R9c counts the bonded length: the surfaces parallel to the face with 7075 within 0.25 under the back.
- milled floor, step top and the filed reliefs (line b + 0.02..0.05): 4.749 mm;
- seated surfaces only: 2.947 mm;
- segment rule of rework 2: 4.4895 mm. It drops the reliefs because the insert outline there does not lie on the 7075.

| N_ns (600 N μ 0.30) | w 6.6 | w 6.5 | w 6.4 |
|---|---|---|---|
| 956.0 legacy | 9.15 | 9.29 | 9.44 |
| 983.8 TRIG-12 run max | 9.42 | 9.56 | **9.71** |
| 985.3 TRIG-12 envelope | 9.43 | 9.58 | 9.73 |
| 823.8 / 847.7 (517 N) | 7.88 / 8.11 | | 8.13 / 8.37 |

On the segment rule (no relief credited), 956.0 N, w 6.4 reads **9.98**; the run maximum reads 10.27, which fails.

The reliefs are bonded surfaces: the floor is buttered, and the line there is 0.06–0.13. A4 counted its filed floors in the same way. The auditor should know which reading carries the pass.

## 4. Tip with the axial drag (beam, `trig03_rework4.py`)

Unnotched back fibre plus drag/(W t_min) everywhere, as the audit computed it:

| Tip | 600 N run max | 517 N run max |
|---|---|---|
| 0.61 | 741.7 | 639.1 |
| 0.60 | 745.5 | 642.4 |

Limits: 1000 static and 763.5 fatigue (ground, Sut 2000).

**The friction couple was missing from every earlier tip model:**
- the drag acts at the face, and its reaction is at the shoulder line (bond lost) or at the back (bond intact);
- `bend_friction` adds it to the beam;
- the face fibre then reaches 1108.7 at 600 N (tip 0.65) and 983.1 at 517 N.

The beam spreads a couple applied at a point badly, so the 2D FE settles it (section 5).

## 5. Rebate root: the finding that parks the task

With the bond lost, all of the drag goes through the root into the heel's end face. The bearing band is 0.72–0.99 below the face, so the reaction sits 0.5–0.6 below the tip's axis (0.325). The root is loaded like a bolt-head fillet: tension plus a local moment F × (z_R − t/2).

The audit's model (axial + bending from N_ns at the same row, stepped-bar Kt) has no such moment. On that model r 0.03 passes by two to one: 340 MPa at 600 N against 1000, 294 at 517 N against 763.5. Read literally, that pass is not real.

2D plane-strain FE (`trig03_root_fe.py`, CST, graded Delaunay mesh of the generator's insert):
- back Winkler springs, compression only when the bond is lost;
- compression-only shoulder springs on the bearing band;
- Hertz-width load with μ 0.30 friction.

Equilibrium closes: the shoulder takes 286.8 N of 286.8. Results and convergence are in `trig03_root_fe_tables.json`; the report gives the numbers.

A hand check agrees. With F/W = 43.45 N/mm, t 0.65 and z_R 0.895:
- nominal = 66.8 + 6 × 43.45 × 0.57 / 0.65² = 418 MPa;
- × Kt 2.79 (r 0.05) = 1168 MPa;
- the FE gives about 1100 (part of the couple goes into the tip's support).

So the root peak with the bond lost is about 2.5–3 × the bond-intact one. Every lever inside Gabriel's 1.0 / 0.35 / 0.65 runs into another rule:
- **Larger root radius** (≥ 0.10, Kt ≤ 2.2): needs c ≥ r − 0.02 = 0.08, and the worst flat drops to 0.13 (R9b 345 > 250).
- **Lower or higher bearing:** the band is already all of the 0.35 shoulder less b, c and e.
- **Thinner bond line under the heel:** D12 is a rule (0.05 ± 0.03).


### FE results (`trig03_root_fe_tables.json`)

**A6, convergence.** Root peak, bond lost, per kN of N_ns; it sits on the root radius:

| h_root | nodes | MPa per kN |
|---|---|---|
| 0.004 | 3826 | 1111.2 |
| 0.002 | 5045 | 1142.1 |
| 0.001 | 7187 | 1148.7 (+0.6 %) |

The worst case: dowel at s −0.015 (nearest the root), soft shoulder film, bearing band starting 0.80 below the face (g 0.10).

**Variants** (mesh 0.002, run-maximum N_ns 847.7 / 983.8 N):

| Variant | Root, bond lost, 517 / 600 | Root, bond intact, 517 / 600 | Tip face, intact, 517 | Worst flat → R9b at 295.1 N, w 6.4 | R11 |
|---|---|---|---|---|---|
| A6 1.0 / 0.35 / 0.65, r 0.05 | **968 / 1124** | 485 / 563 | 838 | 0.19 → 242.7 (spec bands; the coarser alternative rule with c ≤ 0.06 gives 256) | 1.5586 |
| A6 with r 0.10, c 0.10 | 787 / 913 | 354 / 410 | 834 | **0.13 → 355** | 1.5586 |
| A7 1.2 / 0.45 / 0.75, r 0.10, c 0.10 | **742 / 861** | 295 / 342 | 746 | 0.23 → 200.5 | 1.5586 |
| A8 1.2 / 0.55 / 0.65, r 0.10, c 0.10 | 844 / 980 | 320 / 371 | 834 | 0.33 → 140 | 1.5586 |

Limits: 763.5 fatigue at 517 N, 1000 static at 600 N (ground, Sut 2000 `assumed`).

**A7 passes every line computed here.** Its margin at 517 N is thin: 2.8 % on the root, 2.3 % on the tip face.

A7 has not been checked for:
- R9c on its floors: the segment rule reads 10.09 at 956 N, w 6.4; with the reliefs counted it should read about 9.5 (not computed);
- R5 behind the heel: the pocket is 0.2 deeper; estimate 2.7 ≥ 1.0;
- its latch audit and true runs.

A8 shows that depth alone does not help: the reaction moves further below the tip axis.

Without the bond (lost case), the insert has no equilibrium with the dowel at s 0.94–1.345 on the `no_wedge` foundation, nor at 1.2–1.345 on the drawn one: the heel lifts. Those load positions give no stress result. They are a peel and retention case for TRIG-21.


### Not in TRIG-03 but found here

On the FE, with the bond intact and the load at the catch edge (`no_wedge` foundation), the face fibre of the tip about 0.5 inboard of the contact reaches about 940 MPa at 600 N (friction plus hogging). That is about 810 MPa at 517 N, against 763.5. The tip is the released blade's section on the same support, so this concerns the released design too. It goes to TRIG-09 / TRIG-21.

With the bond lost and the dowel at the end of the release slide (s 1.345; on the `no_wedge` foundation already from s 0.94), the load is 0.008 outboard of the last 7075 under the tip, which is clipped to R8. The insert has no equilibrium without the bond: the heel lifts. This is a peel case for TRIG-21.

## 6. Build and inspection spec (A6), with Gabriel's means

Means are `assumed` until Gabriel confirms them:
- a surface grinder (school workshop);
- a 0–25 micrometer (0.01);
- a DTI (0.01) on the mill;
- feeler gauges 0.02 / 0.05 / 0.10;
- the wifi microscope, used with a reference in view.

**Insert steel (`assumed`).** Bought hardened, HRC 56–64. No heat treatment.
- **Candidates:** M2 HSS rectangular tool-bit or cut-off blank (HRC 62–65); hardened and tempered ground flat tool steel (HRC 56–60).
- **Spring-steel strip or feeler stock** (HRC 44–52): only with the Sut 1700 allowables (850 static, 746.7 fatigue). Not recommended.
- **Hardness check:** a new file skates.

**Grinding.**
- Surface grinder, white Al₂O₃ vitrified wheel, 100–120 grit (CBN for HSS), magnetic chuck, blank against a fence, coolant.
- Faces to 1.00 (micrometer), width 6.6 (−0.05), length 4.85.
- The rebate is ground with the periphery (tip back) and the side (shoulder face) in 0.01 passes.

**Root radius.**
- Dress the periphery and the side with a single-point diamond. Then round the corner with 3–5 light passes of a fine SiC dressing stick held at 45°.
- Check on a witness before the insert: grind a 0.2 step in an offcut of the same stock and view its end in profile at the microscope, with a 0.10 feeler edge-on beside it.
- The arc must be visibly wider than a third of the feeler (r ≥ 0.03) and not wider than the feeler (r ≤ 0.10).
- Redress until it is.

**Pocket (7075).**
- Ø2 flat end mill, profile cut through the full 6.6 plate width with the tool tip 0.2 below the far face. The tool's corner (sharp, chamfered or radiused up to 0.1) never forms a pocket surface, so no corner requirement follows from it.
- Deep floor and step top in the same setup with the same tool, the step programmed 0.38 high. Sweep the floor and the step top with the DTI, and skim the step top until it reads 0.35–0.37.
- File the reliefs 0.02–0.05 below the floor, and file the step face and the inboard wall square down into them.
- Step-top chamfer: 1–2 strokes of a fine needle file at 45°. It must be visible beside a 0.05 feeler held edge-on, and no wider than the feeler.

**Fit.**
1. Grind the rebate to the DTI reading − 0.01.
2. Dry-fit and press on the tip. If a 0.02 feeler enters under the heel at the shoulder end, grind 0.01 deeper and repeat.
3. If the heel lifts while the tip already has a gap, the root radius is fouling the chamfer: file the chamfer one stroke more (≤ 0.05).
4. Accept when:
   - the insert does not rock;
   - a 0.02 feeler enters neither under the heel nor under the tip;
   - a 0.02 feeler enters the relief under the heel at the plate side, and a 0.05 does not;
   - tip ≥ 0.61 at the tip end (micrometer).

**Bond.** Degrease, butter the floors, the reliefs and the walls, seat the insert, and push it outboard against the step face while the bond cures (clamp). Squeeze-out at both ends.
