# TRIG-03 rework 6: milled root clearance (F1), root gauge (F2), R9c on the segment rule

2026-12-02, TRIG lane, Winder. Scope from SUP 02:14 (audit TRIG-03.4). A7 geometry (1.2 / 0.45 / 0.75, root r 0.12–0.13) and its FE are kept as audited. This round fixes only:
- F1, the hand-filed chamfer under R9b;
- F2, the root-radius gauge;
- R9c judged on the rework-2 segment rule;
- the O1 scope statement.

Loads are `simulated`: TRIG-12 run maximum N_ns 983.8 / 847.7 N, envelope 985.3, legacy 956.0, all at μ 0.30. Every stress is `assumed`. Nothing is validated.

| What | Command |
|---|---|
| R9b for each clearance option; R9c station length with each | `python docs/trigger_v3/trig03_rework6.py flat` (6 s) |
| A7 candidate FE (tip 0.74, r 0.12) on the foundation of options c and d, mesh 0.001, every combination | `python docs/trigger_v3/trig03_rework6.py fe 2` |

Tables: `trig03_rework6_tables.json`.

## 1. F1: the root clearance cannot be filed

The insert's root radius r needs the 7075 at the step's top inboard corner cut away. The shoulder bearing flat is

flat = min(rebate − b − (c + d) − e, rebate − r − e)

where c + d is the vertical distance from the dry-seated tip back down to the top of the 7075 bearing face.
- **Clearance at the thinnest bond line:** c + d ≥ r − b_min, that is ≥ 0.11 (r 0.13, b 0.02).
- **R9b at the worst stack** (295.6 N, w 6.4, rebate 0.44, b 0.08, e 0.02): the flat must be ≥ 0.1848, so c + d ≤ 0.155.

The window for c + d is therefore 0.045 wide. Every option below is held to it with the brief's bands:
- filed ±0.05 (brief §4 Gate 3);
- milled ±0.02 (D12).

| Option | How c + d is set | c + d band | Worst flat | R9b 295.6 N (286.8) | Root can foul? |
|---|---|---|---|---|---|
| a. 45° chamfer filed (rework 5) | file, ±0.05 | 0.07–0.17 (+ d 0–0.02) | 0.150 | **307.9** (298.8) | yes (c 0.07) |
| a1. filed, stopped by the dry fit | heel feeler gives c + d > r − 0.013; last strokes +0.05 | ≤ 0.174 | 0.167 | **277.4** (269.1) | no |
| b. 45° chamfer milled in the profile setup | its leg on the **filed** step face moves 1:1 with the face (±0.05), plus ±0.02 milled | 0.06–0.23 | 0.112 | **413.4** (401.1) | yes |
| **c / d. land, height read by the DTI** | DTI land vs deep floor = R − (c + d), accepted 0.11–0.13 | **0.11–0.13** | **0.210** | **219.9** (213.4) | no |

Only a land whose height is measured gives a two-sided band. On a filed face, a chamfer of any angle moves with the filing. The step face cannot be milled in the profile setup (Ø2 axis normal to the plate): an R1.0 tool reaches a vertical face only at its centre height, and that is above the step.

**Margins of option c / d at the worst stack (rebate 0.44, b 0.08, c + d 0.13, e 0.02):**
- 219.9 MPa at 295.6 N: 12 % under 250;
- 189.2 at 517 N;
- with b at its nominal 0.05: 191.6.

**e, the insert's shoulder-bottom edge (audit F1, second half).**
- R9b reaches 250 only at e 0.045. The spec holds e ≤ 0.02, so there is 0.025 of slack before the check fails.
- The edge is left as ground; the burr is stoned with flat strokes on the faces only, never across the edge.
- Inspection: the microscope at both side faces, with a 0.02 blade edge-on in the same view. The break must look smaller than the blade. This is the use SUP 18:40 allows: seeing an edge break against a reference of known size.
- A misjudged e of twice the limit still passes.

### Option c vs option d

**c, land in the profile setup.** The tool axis stays normal to the plate. The land is a Z-level cut by the Ø2 periphery and read with the DTI, like the step top. Outboard of the land, the R1.0 tool leaves a ramp up to the step top, about 0.47 long. Under the tip near the root, the bond line is therefore 0.11–0.13 thicker over about 0.6.

**d, notch in a second setup.** The plate stands on edge, with the Ø2 axis normal to the deep floor. The tool end cuts the land (height read by the DTI); the tool side cuts a square riser 0.10 ± 0.04 from the step face. In the same setup, the tool side finishes the step face and the inboard wall, and the tool end cleans the R1.0 floor strips that the profile pass leaves. **No 7075 feature of the pocket is filed any more.** That closes F1 for the floor reliefs too, which are filed ±0.05 features under the same Gate 3 line.
- Riser distance L: 0.06–0.14 from the face.
  - Lower end: the fillet clears the riser corner when sqrt(2rL − L²) ≥ r − g, which needs L ≥ 0.056 at r 0.13 and g 0.02.
  - Upper end: 0.10 nominal plus the riser and the face each milled ±0.02.
- End-mill corner: the face–floor corner is the tool's corner. A sharp Ø2 carbide end mill with a corner break ≤ 0.02 lifts a sharp insert edge by at most 0.02. The thinnest bond line (0.02) absorbs that, and the dry fit checks it. Inspection: the tool corner is seen under the microscope beside a 0.02 blade, and that check is also the clearance test.

| | Station-rule bonded length | R9c station, 983.8 N, w 6.4 | Root bond lost 517 / 600 (FE) | Tip face intact 517 / 600 (FE) |
|---|---|---|---|---|
| rework 5, filed chamfer (drawn) | 4.666 | 9.88 | 692.7 / 804.0 | 754.2 / 875.3 |
| c, land + R1 ramp, L 0.12 | 4.152 | **11.11** | 692.2 / 803.3 | 754.0 / 875.1 |
| d, notch L 0.06 | 4.606 | **10.01** | | |
| d, notch L 0.14 | 4.523 | **10.19** | 692.7 / 804.0 | 754.2 / 875.3 |

**Pick: d.** It is the only option that passes R9b with every 7075 feature at its brief band, and it loses the least bond length. FE on its foundation (land 0.13 over 0.14, mesh 0.001, every combination, drawn reliefs kept, which is softer than the milled floor): bond-lost root 692.7 / 804.0, the same as A7; bond-intact root 269.6 / 312.8; tip face 754.2 / 875.3, unchanged and still governing at 1.2 %. The land is too short to reach the bending at the root or at the tip.

Generated as variant **A7n**: `trig03_optA7n_params.json`, `trigger_v31_nut_optA7n_spec.json`, render `trig03_optA7n_nut.png` (opened: the notch clears the root at b 0.02, and the flat is visible at b 0.08). Latch audit on the A7n spec, μ 0.15, on this branch's merged code: captured, released, break 3.759°, pull 35.48 N, identical to A7 on the same code. The pull differs from rework 5's 27.14 because the branch now carries TRIG-12's `sim.py` from main, not because of the notch.

**Its effect on R9c.** The notch costs station-rule length under the tip (patched estimate, reliefs kept: 10.01–10.19). Milling the floors to the walls gives most of it back. Generated A7n reads 10.07 on the station rule and 10.32 on the segment rule, against A7's 9.88 / 10.65 (section 3).

## 2. F2: the root-radius gauge reads the smallest radius

Audit F2 is right. A ground parallel laid across the full width stops on the most protruding point of the root, so the feeler measures the largest r(y). The new gauge uses a **narrow ground gauge key**:
- 1.0 wide × about 1.2 thick × 10 long;
- ground from an offcut of the same hardened stock, in the insert's setup;
- one end ground square, its corner as ground.

1. Insert face down on the surface plate. Lay the key on the tip back, with its 1.0 width along the root line, at y 0.5, at 3.3 (middle) and at 6.1 from one side face.
2. Push the key toward the shoulder until its bottom corner stops on the root fillet. The gap between its square end and the shoulder face is the local radius at that y, over 1 mm of width. Any break on the key's corner lets it go closer, so the gap only reads smaller.
3. **At each of the three stations, a 0.12 stack (0.05 + 0.07) must enter.** That proves r ≥ 0.12 at each station.
4. **Upper bound, full width:** the existing ground parallel across the whole tip. A 0.13 blade must not enter, which bounds the largest radius. The dry fit then confirms that the land clears it (a 0.02 feeler does not enter under the heel), so no gauge error can hide a fouling root.

**Why three stations are enough.** The root is the dressed wheel corner, swept along the root line by the table traverse. r(y) changes along y only if the corner changes during the pass. Corner wear only rounds the corner, so r grows from the start of the pass to its end. Its smallest value is therefore at the side face where the pass starts. Gauging at both ends catches it whichever way the table ran; the middle station catches a non-monotone corner.

**Corner circularity.** The FE basis is a circular arc. Before the insert is ground, the dressed corner is copied onto an offcut and seen at the offcut's side face under the microscope, beside the 0.12 and 0.13 blades laid edge-on. The profile must be a smooth arc with no flat or step, and both its tangent points must sit inside the blade pair. This is a "see" check, permitted with references in view. The dimension itself comes from the key and the feelers.

Root sensitivity behind this (rework 5, 0.001 mesh, bond lost, 517 N run max): r 0.08 / 0.10 / 0.12 → 798.7 / 737.0 / 692.7 MPa against 763.5. A local radius below about 0.095 would fail. The key's 0.12 go reading at three stations excludes it.

## 3. R9c on the segment rule (SUP 02:14): FAIL, no geometry inside the A7 nut closes it

| N_ns (μ 0.30), w 6.4 | A7 segment rule (judged) | A7 station rule | **A7n segment rule** | **A7n station rule** |
|---|---|---|---|---|
| 983.8 run max, 600 N | **10.65** | 9.88 | **10.32** (w 6.6: 10.00) | **10.07** |
| 985.3 envelope | **10.67** | 9.90 | **10.33** (w 6.6: 10.02) | **10.08** |
| 956.0 legacy | **10.35** | 9.60 | **10.02** | 9.78 |
| 847.7 run max, 517 N | 9.18 | 8.52 | 8.89 | 8.68 |

A7n is the generated notch variant. Its floors are milled to the step face and the inboard wall, with no reliefs, so the segment rule credits 4.471 mm (A7: 4.328) and the station rule 4.580. The patched-foundation estimate in section 1 (10.01–10.19) kept the reliefs. Commands: `trig03_bond_asbuilt.rows` and `trig03_rework4.sections` on `trig03_optA7n_params.json`.

Limit 10 MPa, bond alone, no wall credited.

- A pass at 983.8 N and w 6.4 needs a bonded length of 4.611. A7n has 4.471 on the segment rule (0.14 short) and 4.580 on the station rule (0.03 short).
- **Inboard:** s_in is capped at 3.4 by R11 (bore wall 1.5586; at 3.5 it is 1.47).
- **Outboard:** the end is set by the released outline, and the end-back chamfer is needed there for the outline.
- **Width:** at most the plate's 6.6. The 6.4 basis is brief 2.1's stoned edges. At w 6.6, A7n's segment rule reads 10.00 at 983.8 N and 10.02 at the envelope, a pass only by rounding, and only if the edges are left as ground.

So neither reading passes at 600 N μ 0.30 on the A7 nut, with or without the milled notch. The question goes to Gabriel (park), with the options in the report.

## 4. Scope of the bond-lost root check (audit O1)

The bond-lost root check covers dowel positions s ≤ 0.6 only, not "every combination" as rework 5 said.
- With the bond lost, the insert has no equilibrium beyond s 0.90–1.23 (FE, `drawn` and `no_wedge`, μ 0.30–0.05): the heel lifts and the insert tips.
- The dowel travels to s 1.345 at release.

So with the bond lost, nothing holds the insert over the end of the release slide. This is a brief 2.1 question for Gabriel (the bond in tension at release, or a geometric hold-down). It is present in the released layout as well. TRIG-21 owns the normal direction.
