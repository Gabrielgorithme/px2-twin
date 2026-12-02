# TRIG-03 Nut insert pocket closed at the outboard end (B3): rework 6 (parked on R9c), variant A7

## Rework 6 (SUP 02:14, audit TRIG-03.4): status

Parked for Gabriel on R9c. Note: `docs/trigger_v3/trig03_rework6.md`. Tables: `trig03_rework6_tables.json`. Work in progress: `ops/reports/TRIG-03.wip.md`.

| Item | Result | Command |
|---|---|---|
| F1: hand-filed chamfer under R9b | Every chamfer that follows filing fails R9b at its brief band (295.6 N, w 6.4): filed ±0.05 **307.9**; filed and stopped by the dry fit **277.4**; milled 45° on the filed face **413.4**. **Pick: a notch milled in a second setup**, its land read by the DTI against the deep floor (c + d 0.11–0.13). Worst flat 0.21, so **219.9 MPa** (12 % margin); never fouls. Step face, inboard wall and floor strips milled in the same setup, so no pocket feature is filed | `python docs/trigger_v3/trig03_rework6.py flat` |
| F1: e | R9b reaches 250 only at e 0.045; e ≤ 0.02 as ground, seen against a 0.02 blade | same |
| A7n geometry rows | R5 behind the heel 2.864 (≥ 1.0); R11 1.5586; outline r_max 8.0419, added 1.2e-5 mm², as A7 | `trig03_rework4.sections`, `trig03_bond_asbuilt.rows` on `trig03_optA7n_params.json` |
| F1: FE on the notch foundation | A7 tip 0.74, r 0.12, mesh 0.001, every combination. Bond-lost root 692.7 / 804.0 MPa at 517 / 600 N (A7 692.7 / 804.0). Tip face 754.2 / 875.3, unchanged; it governs at 1.2 %. Bond-intact root 269.6 / 312.8. Variant A7n generated, render opened, latch audit identical to A7 on the same code | `python docs/trigger_v3/trig03_rework6.py fe 2` |
| F2: root gauge reads the largest radius | Narrow ground gauge key (1.0 wide) at three stations across the width: a 0.12 stack must enter at each. Full-width parallel as the upper bound (0.13 must not enter); the dry fit confirms clearance | note §2 |
| R9c, segment rule (as judged) | **FAIL** at 600 N μ 0.30, w 6.4. A7: segment 10.65, station 9.88. **A7n (notch, floors milled to the walls): segment 10.32, station 10.07** at 983.8 N (envelope 10.33 / 10.08; legacy 956.0: 10.02 / 9.78). 517 N passes (8.89 / 8.68). Bonded length needed 4.611; A7n has 4.471 (segment) / 4.580 (station). s_in is capped by R11, the outboard end by the outline, the width by the plate (w 6.6: segment 10.00). Parked for Gabriel | `python docs/trigger_v3/trig03_A7.py fast`; `trig03_rework6.py flat` |
| O1 | The bond-lost root check covers s ≤ 0.6 only. Past s 0.90–1.23 the insert tips (bond lost). A brief 2.1 question for Gabriel | note §4 |

Tests: `test_trig03_rework6.py` passed (3), with `tests/test_line_endings.py`.

Everything below is rework 5. Its R9b row rests on the filed chamfer, which F1 replaces. Its R9c row is the station rule, which SUP 02:14 does not accept as the judged reading.

---

Branch `task/TRIG-03`. Rework 5, after SUP 22:45. Winder, 2026-12-01/02. Design note: `docs/trigger_v3/trig03_rework5_A7.md`. Tables: `docs/trigger_v3/trig03_A7_tables.json`.

Provenance:
- loads are `simulated` (2D latch twin, μ 0.30 dry);
- stresses are `assumed` (hand calcs and a 2D plane-strain FE);
- the steel grade and hardness are `assumed`;
- nothing is validated.

## Result

**A7 (insert 1.2 / rebate 0.45 / tip 0.75, ground from bought-hardened stock, insert ground first) passes every acceptance line with a rebate-root radius of 0.12–0.13.** SUP's 0.10 is marginal: 1–5 % margin on the bond-lost root, inside a 4 % mesh scatter. The root band therefore starts at 0.12, held by a feeler gauge on the insert itself.

| Run-max N_ns 847.7 / 983.8 N, μ 0.30, w 6.4 | Option A (A6) | A7 r 0.10 | **A7 r 0.12–0.13** | Limit |
|---|---|---|---|---|
| Rebate root, bond lost, 517 / 600 N (FE) | **973.8** / **1130.1** | 737.0 / 855.3 (finest mesh up to 755.8) | **692.7 / 804.0** | 763.5 / 1000 |
| Rebate root, bond intact, 517 / 600 | 493.2 / 572.4 | 304.2 / 353.0 | 267.5 / 310.4 | 763.5 / 1000 |
| Tip face, bond intact, 517 / 600 (FE) | **836.1** / 970.3 | 752.4 / 873.1 | **754.2** / 875.3 | 763.5 / 1000 |
| R9b shoulder flat, worst band stack | 242.7 | 243.1 | 243.1 | 250 |
| R9c bond alone, run max | 9.71 | 9.88 | 9.88 | 10 |
| R11 / R5 behind the heel | 1.5586 / ≥ 2.98 | 1.5586 / 2.824 | 1.5586 / 2.824 | 1.5 / 1.0 |

A7 values are at the thinnest tip the fit sequence allows (0.74). The latch runs (break, hold, pull, closing push, 3 μ × 517 / 600 N) are bit-identical to A4 on this branch's code. That code predates TRIG-12's latch `sim.py` changes, now on main; the merge is clean (`git merge-tree`) and the merge step reruns the runs.

**The tip face governs, at 1.2 % margin** (754.2 vs 763.5 at 517 N). It is the released blade's mechanism too (about 838 there): no 7075 under the last 0.3 of the tip, friction plus hogging. Passed to TRIG-09 / TRIG-21.

Found and fixed on the way:
1. **End-back chamfer.** A tip thicker than 0.65 puts the insert's outboard back corner 0.033 outside the released outline (8.088 vs 8.055 from the nut pivot). A ground 0.20–0.25 chamfer brings it back inside (8.050).
2. **FE root peaks are mesh-sensitive.** The 0.002 mesh overshoots the root by 12 %; for r 0.12 at tip 0.75 it reads 766.6, 0.4 % over. A7 is judged on the 0.001 mesh, with a four-level check whose two finest levels agree within 0.4 %.
3. **Tipping cases in the FE.** Bond-lost load positions with no equilibrium could be counted as stress results when the contact iteration did not settle. They are now excluded and listed as tipping.
4. **Renders.** The A6 / A7 renders drew the chamfer-to-root void as 7075. Holes are now drawn.
5. **The rework-2 R9c "segment rule"** is a midpoint test and not a consistent bonded length (section 3 of the note).

## Acceptance

| Line | Verdict | Number | Command |
|---|---|---|---|
| Bond shear ≤ 10 MPa during creep and at release | PASS, with a stated basis | 9.88 MPa at 983.8 N, w 6.4 (9.60 at 956.0; 8.52 at 847.7). Bond alone, no wall credited, same both directions. **Rests on the filed reliefs carrying shear** (lines 0.04–0.13): seated-only reads 16.6, the segment rule 10.65 | `python docs/trigger_v3/trig03_A7.py fast` |
| A 7075 wall backs the insert in the direction it is dragged | PASS | Outboard: step face, worst flat 0.19 → R9b 243.1. Inboard (creep in): pocket wall ≥ 0.65 deep → ≤ 71 MPa (hand calc) | same |
| R9b ≤ 250 on the shoulder flat with the heel bond line 0.05 ± 0.03, whole step band, all 286.8 N at 600 N μ 0.30, and 517 N | PASS | Worst of 486 cases (h 0.42, b 0.08, c 0.13, e 0.02): flat 0.19 → 235.9 (286.8 N) / 242.7 (295.1) / 243.1 (295.6) / 209.1 (517 N). Polygons agree within 0.005 | same |
| Root check with the axial drag plus bending at the same row, bond intact and lost, 517 and 600 N, ground surface, stated inspectable minimum radius | PASS at r ≥ 0.12 | 2D FE (axial, bending and the eccentric shoulder reaction together), every combination, mesh 0.001: lost 692.7 / 804.0, intact 267.5 / 310.4. Two finest meshes within 0.4 %. Minimum radius 0.12 by gauge: parallel on the tip back, 0.05 + 0.07 stack enters, 0.13 does not | `python docs/trigger_v3/trig03_A7.py fe_fine "A7 tip 0.74, r 0.12" 3`; `... conv "A7 tip 0.74, r 0.12" 3` |
| Every insert feature grindable, grinding means named; reliefs in the 7075; no ±0.01 inspection; tip rechecked at any groove or relief with the axial term | PASS | No groove. Root = dressed wheel corner. End-back chamfer ground. Chamfer and reliefs in the 7075. Tip face with axial and friction terms on the FE: 754.2 / 875.3 | note §4, §5 |
| Fit sequence gives rebate − step 0.00..+0.02 over the whole step band with a ground insert; tip study at the thinnest tip; corner strips as reliefs | PASS | Insert first (tip 0.75–0.76 by micrometer); step skimmed to R − 0.01 and accepted by 0.02 feelers. FE at tip 0.74. Floor reliefs 0.02–0.05 over 0.8 / 1.05 | note §4 |
| Steel bought hardened, grade `assumed`, no heat treatment; inspection means for every toleranced feature; microscope only to see, with a reference; end-mill corner requirement | PASS | M2 HSS preferred (HRC 62–65 `assumed`). Every feature checked by micrometer, feelers or microscope with a blade in view. Any Ø2 end-mill corner works (the corner never forms a surface) | note §4 |
| SUP 22:45: carry A7 through R9b, R9c run max, R5, R11, latch runs, fit, spec; A's numbers beside; root margin with sensitivity to root radius and bond line; (b) if A7 fails | PASS, with r 0.12–0.13 | Table above. Sensitivity at 517 N, tip 0.74: r 0.08 / 0.10 / 0.12 → 798.7 (fails) / 737.0 / 692.7. Deep bond line 0.02 / 0.08: ±0.7 %. Tip gap 0.02 / 0.10: 657.1 / 692.7. (b) not makeable in ground hardened steel and does not unload the root (note §7). No band widened | `python docs/trigger_v3/trig03_A7.py fe_fine ...` |
| Tests | PASS | `test_trig03_A7.py` 12 passed (with `test_trig03_rework4.py`: 22 passed, 1 strict xfail = option A's bond-lost root). Full suite (00:21-01:05, about 44 min on a loaded Winder): 602 tests, 601 passed, 1 xfailed (option A's strict xfail), 0 failed, error or skipped. Run with `test_trig03_A7.py` excluded while its tables were still being written; that file then ran on its own, 12 passed. My extra `-q` on top of the project's `-q` suppressed the count line, so the counts are read from the progress lines in `audit_out/trig03_A7/full_suite.log` | `python -m pytest -q` |

## Assumptions

| Input | Value | Provenance |
|---|---|---|
| N_ns, 600 N μ 0.30 | 956.0 legacy; 983.8 TRIG-12 run max; 985.3 envelope | `simulated` |
| N_ns, 517 N μ 0.30 | 823.8; 847.7 run max | `simulated` |
| Insert steel | Sut 2000 (HRC ≥ 56); M2 HSS or hardened tool-steel flat | `assumed` |
| Allowables | 1000 static at 600 N; 763.5 fatigue at 517 N (ground ka, Goodman, R = 0) | `assumed` |
| Bond line | Deep 0.02 / 0.08 (E_a 3 / 2 GPa); heel b 0.02–0.08 (D12); relief lines up to 0.13 bonded at the R9c basis | `assumed` |
| Shoulder film | 3 GPa / 0.05 or rigid | `assumed` |
| Width | 6.4 for R9b and R9c (edges stoned); FE at 6.6, scaled 1.031 where it matters | `assumed` |
| Means | Surface grinder, 0–25 micrometer, DTI, 32-blade metric feelers, ground parallel, wifi microscope | `assumed` until Gabriel confirms |
| Ø2 uncut strip | 0.835 at a 0.45 step, 1.0 at the inboard wall (tool radius 1.0, axis along y) | `assumed` (geometry of the stated setup) |

## Alternatives considered

| Variant | Bond-lost root 517 N | Tip face 517 N | R9b worst | Buildable with his means | Verdict |
|---|---|---|---|---|---|
| A6 (option A, 1.0 / 0.35 / 0.65) | 973.8 | 836.1 | 242.7 | yes | fails root and tip |
| A7 r 0.10 (SUP) | 737.0 (0.001); 755.8 (0.0005); 803 (0.002) | 752.4 | 243.1 | yes | marginal: 1–5 % inside 4 % mesh scatter |
| **A7 r 0.12–0.13** | **692.7** (9 %) | **754.2** (1.2 %) | 243.1 | yes; root band by feeler gauge | **pick** |
| A7 r 0.08 | 798.7 | 754.9 | | | fails root: sensitivity only |
| (b) pin through the heel | not computed | | | no (hole in hardened stock) | rejected |

**Why r 0.12–0.13 and not more.** The 7075 chamfer must clear the root, c ≥ r − 0.02. The R9b worst stack allows c ≤ 0.135. So r ≤ 0.13 keeps a filing window of c 0.11–0.13.

**Margins sized by construction (audit F).**
- The chamfer's upper bound 0.13 is set from R9b. The worst stack (h 0.42, b 0.08, c 0.13, e 0.02, all at once) therefore sits 2.8 % under 250 by design; with b at its nominal 0.05 the margin is 16 %.
- The tip-face margin (1.2 %) is not tuned: no parameter was chosen against it. The tip is the supervisor's 0.75, read at its thinnest (0.74).
- The root band's lower bound 0.12 was chosen for margin (9 %) over the marginal 0.10, not as the smallest value that passes.

This is a reversible design decision, logged with the helper.

## What I did not do or check

- **Margins are thin.** The tip face sits 1.2 % under the allowable at tip 0.74, with Sut `assumed`. Spring-steel stock (Sut 1700) would fail it (746.7). Oil (μ 0.15) roughly halves the drag; not computed.
- **R9c rests on the reliefs.** The pass assumes the filed relief zones bond at lines up to 0.13. No lap-shear test exists.
- **Mesh scatter.** The bond-intact root scatters about 10 % between meshes (308–402 MPa per kN). It stays under 45 % of the allowable at every level, but it is not converged in the strict sense.
- **No 3D.** The y direction (width edges, tilt between plates) is not modelled. The FE is 2D at W 6.6.
- **The grinding sequence is not tried.** The 0.12–0.13 wheel-corner window may take several dress-and-check cycles. That is not proven makeable on the school grinder; it is a plausible procedure.
- **Inboard-wall R9b** is a hand calc only.
- **Tipping cases are not checked here.** Bond lost with the dowel at s ≥ 0.94 has no equilibrium (peel). That is TRIG-21's question.
- **The CAD is not touched**, and no envelope or neighbour clearance was checked for the 0.2 deeper pocket. The pocket is inside the released outline: 7075 added outside the insert 1.2e-5 mm².
- **No merge of main.** `origin/main` gained 101 commits since this branch's last merge, including TRIG-12's latch `sim.py` changes. `git merge-tree` is clean; not merged here, so the suite and the latch runs are on the branch's code.

## For the next lane

- **TRIG-10 / CAD-05.** `docs/trigger_v3/trig03_optA7_params.json` and `trigger_v31_nut_optA7_spec.json` (generated, not released). The build and inspection sequence is in note §4.
  - Insert first: tip 0.75–0.76, thickness 1.20–1.21, root radius 0.12–0.13, end-back chamfer 0.20–0.25.
  - 7075: chamfer 0.11–0.13, reliefs 0.04 × 0.8 / 1.05.
  - Pocket deep floor = T − 0.15 below the land.
- **TRIG-09 / TRIG-21.**
  - Tip face 754.2 MPa at 517 N, 1.2 % margin (released blade about 838). The cause is no 7075 under the tip outboard of about s 1.15, plus friction.
  - 7075 under the tip is below 1.0 from s 0.871.
  - Bond lost with the dowel at s ≥ 0.94: no equilibrium (heel lifts).
- **Generator keys** (opt-in): `fit: insert_first`, `tip_read_mm`, `root_r_band_mm`, `chamfer_band_mm`, `end_back_chamfer_mm`.
- **R5 probe.** `trig03_bond_asbuilt.py`'s R5 ray reads 0 next to reliefs. Use the section probe (`trig03_A7.geometry`).
- **Ops.** One event logged: the permission system denied stopping three orphaned FE workers from a superseded run. They exited by themselves within about 10 minutes.
