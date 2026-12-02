# Audit TRIG-03 #4 — REWORK

Branch `task/TRIG-03`, commit `c7e910e0` (base `ff806755`), 2026-12-02, auditor AUD-W2 on WINDER. This is a re-audit after #1, #2 and #3, all rework. It covers rework 5, variant A7 (SUP 22:45). Scope, per the current auditor prompt: are the earlier findings fixed, and did the rework introduce regressions. Rework only for a wrong part, a wrong Prototype-2 number or an unsafe mechanism.

All loads are `simulated` (2D latch twin). Every stress, mine and the builder's, is `assumed`: hand calcs or the builder's 2D plane-strain CST FE. Nothing is validated.

**Scripts.** They are in `C:\PX2work\run\AUD-W2.scratch\t03r5\`. `src\` is a `git archive` of `c7e910e0`, so the clone was never written to. Run everything from that folder:
- `cd C:\PX2work\run\AUD-W2.scratch\t03r5`
- `set PY=C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`

My first draft, written under the earlier prompt, is `audit_draft_v1.md` there.

## What it has to do (A.1, my words; `t03r5\A_mine.md`, written before I read the report)

The nut's catch face is a hardened steel insert, bought hardened and ground to shape. A7 is 1.2 thick, with a 0.45 rebate on its back at the outboard end, which leaves a 0.75 tip on a 7075 step.
- **Outboard backing:** the rebate's shoulder bears on the step face.
- **Inboard backing:** the pocket's inboard wall.

The sear's Ø3 dowel loads the face with N_ns up to 847.7 N (517 N) and 983.8 N (600 N, μ 0.30, run max). It slides out to s 1.345 at release, and friction drags the insert.

Requirements:
- R9c ≤ 10 MPa.
- R9b ≤ 250 on the real flat with the heel bond line 0.05 ± 0.03.
- Rebate root passes with axial plus bending, bond intact and bond lost, at 517 and 600 N, on the ground surface, with a guaranteed and inspectable minimum radius.
- Never peel.
- R5, R11 and the outline hold; latch runs unchanged.
- Makeable by grinding, inspectable with his means, no ±0.01 inspection, fit 0..+0.02.

## Assumptions: mine vs the builder's

| Item | Mine (primary sources) | Builder | Diff |
|---|---|---|---|
| N_ns, drag | 847.7 / 983.8 run max; μN 254.3 / 295.1 | same; 286.8 and 295.6 also reported | none |
| 7075 chamfer c | hand-filed. Brief §4 Gate 3: hand-filed ±0.05. D12 edge breaks 0.05–0.20 | 0.11–0.13; upper bound judged by eye beside a 0.13 blade | **F1** |
| Root-radius gauge | must bound the **smallest** radius across the 6.6 width | parallel plus feeler, which reads the **largest** | **F2** |
| Support under the tip | 7075 ends at s 1.286 (`drawn`) / 1.183 (`no_wedge`); path to 1.345 | same | out of scope O1 |
| Insert width for stress | spec 6.55–6.60 | FE at 6.6 | out of scope O2 |
| Bonded length (R9c) | last audited: rework-2 segment rule | station rule, gap ≤ 0.05 | out of scope O3 |
| Steel, allowables | Sut 2000 `assumed`; 1000 / 763.5 | same | none |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| F1 | **Audit #3 F4 is not fixed for the 7075 side: R9b's band pass rests on a hand-filed chamfer held to 0.11–0.13 and judged by eye. A chamfer filed 0.01–0.02 over gives a part that fails R9b, and the inspection cannot catch it (wrong part).** SUP 18:40 replaced the ±0.01 breaks so that "no feature needs a ±0.01 inspection". Note §4 says that is now so.<br>The worst stack (h 0.42, b 0.08, e 0.02) passes only while c ≤ 0.135. The report says the upper bound "is set from R9b". The lower bound is functional, since the dry fit lifts the heel. The upper bound is checked only by eye: "no wider than a 0.13 blade held edge-on beside it" under the uncalibrated microscope, on a 45° filed chamfer seen at the plate face. The file goes one stroke at a time with no stop.<br>Brief §4 Gate 3 gives hand-filed features ±0.05; D12 gives edge breaks 0.05–0.20. The insert's shoulder-bottom edge e ≤ 0.02 ("as ground", burr stoned) enters the flat one-for-one and has no inspection. | Worst stack, w 6.4, 295.6 N (286.8 N):<br>• c 0.13: 243.1 (235.9)<br>• c 0.14: **256.6** (249.0)<br>• c 0.15: **271.7** (263.6)<br>• c 0.17: **307.9** (298.8)<br>Other values nominal, c 0.20 (D12 max): 243.1. | `%PY% handcalcs.py` part (1) (the builder's formula from `trig03_A7.flat_table`); spec text `findstr /n "0.13 blade" src\docs\trigger_v3\trig03_rework5_A7.md` |
| F2 | **Audit #3 F2 is not fully fixed: the root-radius gauge proves the largest radius across the width, not the smallest, so an insert with an undersized root at one side passes inspection (wrong part).** The acceptance line asks for "a stated minimum radius that the spec guarantees and the auditor can inspect".<br>In note §4 step 5, a ground parallel laid on the tip back is pushed against the shoulder. Its straight 6.6 edge stops on the most protruding point of the root fillet. The feeler then measures that one uniform gap, which is the largest r(y). A radius smaller at one side still lets the 0.12 stack enter: wheel corner at the start of the pass, uneven SiC-stick dressing, or a non-circular corner. The argument about the parallel's own edge break is right, but it does not cover this. | Root sensitivity (builder, mesh 0.001, bond lost, 517 N run max), r 0.08 / 0.10 / 0.12: **798.7** / 737.0 / 692.7 MPa against 763.5. A local r 0.08 fails. | `findstr /n "parallel" src\docs\trigger_v3\trig03_rework5_A7.md` (step 5). The geometry: a straight edge against a fillet that varies along y touches only its largest radius. |

### What would close it (my view; the lane decides)

- **F1.** A chamfer band whose worst case passes R9b at ±0.05 filed, or a clearance feature whose size is set by milling or by the ground insert. Show e ≤ 0.02 is held, or carry a stoned e in the band.
- **F2.** Gauge the root at both side faces and the middle with a narrow parallel or gauge block. Alternatively, read the root profile at both ends against a 0.12 blade under the microscope, plus a check that the wheel corner is circular.

### Earlier findings (audit #3)

| # | Status |
|---|---|
| F1 shoulder flat without the heel bond line | **Fixed.** Flat = min(h − c − b − e, h + d − r − e) over 486 cases; worst 243.1 reproduced; the polygons agree within 0.005. Its pass now depends on a by-eye chamfer bound: **F1**. |
| F2 root without the axial drag | **Fixed** in the model: the FE carries axial, bending and the eccentric shoulder reaction, both bond states, both loads, ground surface. The candidate reproduces exactly and holds on a clean mesh (685–694 MPa vs 763.5). The guaranteed minimum radius is not achieved: **F2**. Bond-lost coverage: O1. |
| F3 fit sequence | **Fixed.** Insert first, tip 0.75–0.76 by micrometer, step skimmed to R − 0.01, accepted by 0.02 feelers (rebate − step 0..0.02 by inspection). Tip studied at 0.74. Corner strips filed as reliefs. |
| F4 means and heat treatment | **Fixed** for heat treatment (bought hardened, M2 HSS or ground tool-steel flat, `assumed`, none at home) and for the named means and end-mill corner. **Not fixed** for the filed 7075 chamfer: **F1**. |

## Checked and fine

- **Reproduction (C).** `trig03_A7.py fast` on the export is bit-identical to the committed tables: R11 1.5586, R5 2.824, outline r_max 8.0419 / added 1.2e-5 mm², R9b worst 243.1, R9c 9.88 (station rule). The candidate FE (tip 0.74, r 0.12) reproduces to the second decimal: bond-lost root 865.2 / 817.2 / 820.1 MPa/kN at 0.002 / 0.001 / 0.0005.
- **Convergence (D) of the candidate.** With the outline's zero-length segments merged (see O4), bond-lost root 808.5 / 807.8 / 819.0 MPa/kN, which is 685–694 MPa at 517 N (9 %) and 795–806 at 600 N. Tip face 889–892 MPa/kN at every level.
- **Latch runs on A7** (`r9c_runs.py`, 4 processes, branch code):
  - N_ns max 749.3 / 775.3 / 817.9 / 869.6 / 899.8 / 949.2;
  - break 3.378 / 3.759 / 4.311 / 3.359 / 3.738 / 4.286°;
  - pull 18.1 / 27.1 / 36.7 / 20.4 / 30.9 / 42.0 N;
  - push 26.2°, interference 0.

  These are the note's numbers: no regression.
- **R5, R11, outline.** The end-back chamfer keeps the 0.75 tip inside the released outline. Render `trig03_optA7_nut.png` opened: the root clears the chamfer, the void is drawn, the reliefs are visible.
- **Inboard drag:** pocket wall ≥ 0.65 deep, 71 MPa (hand calc).
- **Gaming (F), code.** `git diff ff806755 HEAD -- px2_twin tools tests data ops/run` adds only new `test_trig03*.py` files and opt-in keys in `trigger_v3.py`. No existing test, preset or threshold is touched. Limits in `trig03_A7.py`: 250 / 10 / 1000 / 763.5 / 1.0 / 1.5.
- **Option (b)**, a pin: rejected for reasons that stand.
- **Provenance (H)** is correct. **Commit identity:** every commit `ff806755..HEAD` is px2-winder@users.noreply.github.com.
- **Tests.**
  - `test_trig03_A7.py` + `test_trig03_rework4.py`: 22 passed, 1 xfailed (option A's strict xfail).
  - `tests/test_drift.py` + `tests/test_line_endings.py` in the clone: all passed; clone still clean.
  - **Disclosure:** I had started the full suite in the scratch export (01:23–02:02) before the auditor prompt changed to forbid it. Result: 610 passed, 1 skipped, 1 xfailed. The 2 failures are `test_line_endings` calling `git ls-files` in a folder that is not a git repository, an artefact of the export; the same tests pass in the clone.

## Not checked, and why

- **No independent FE.** I reran the builder's CST model with a cleaned outline and finer dowel positions only.
- **Third direction:** dowel tilt and width-edge loading are not computed (affects O2).
- **Grinding feasibility.** A 0.12–0.13 corner on a 100–120 grit wheel is close to the grain size (about 0.13–0.15 mm, `assumed`). The gauge, not the wheel, must guarantee it: F2.
- **R9c physical basis:** epoxy over filed reliefs at lines up to 0.13 is untested, `assumed`.
- **Merge with main:** 101 commits behind, including TRIG-12's latch `sim.py`. Latch runs not repeated on merged code.
- **CAD:** not a CAD task; no lock taken.
- **Sections untouched by this rework** were not re-audited from scratch, per the prompt.

## Out of scope (does not change the verdict)

- **O1. With the bond lost, nothing holds the insert over the end of the release slide (B3 in the normal direction; for TRIG-21 and Gabriel; highest priority of these).**
  - **Cause:** the 7075 under the tip ends at s 1.286 / 1.183, and the dowel goes to 1.345. The friction couple, reacted by the shoulder about 1.0 below the face, and a load past the last support lift the heel.
  - **No equilibrium from:**
    - FE, `drawn`: s **1.00 / 1.10 / 1.20** at μ 0.30 / 0.15 / 0.05;
    - FE, `no_wedge`: **0.90 / 1.05 / 1.15**;
    - rigid-body hand calc: 0.96 / 1.12 / 1.23 (`drawn`).
  - **Effect on the check:** the bond-lost root check therefore covers only s ≤ 0.6, while the report's acceptance row says "PASS … every combination".
  - **Released nut:** pre-existing in the same layout; not introduced by A7.
  - **What to decide:** if no geometric hold-down or extra support closes it, relying on the bond in tension at release is a brief 2.1 decision for Gabriel. Commands: `%PY% tipping.py`, `%PY% handcalcs.py` part (2).
- **O2. Tip face, the governing number, at 0.2–0.5 % margin.** At the spec's minimum width 6.55 it is 760.0 MPa (builder's peak) or 761.6–762.3 (my clean meshes), against 763.5 at 517 N; 1.2 % at W 6.6. Sut is `assumed`, and the dowel's y loading is not modelled. A pass, with no margin left. Command: `%PY% conv_dedup.py 3`, then × 0.8477 × 6.6/6.55.
- **O3. R9c bonded-length definition changed with no decisions-log entry.** The rework-2 segment rule reads 10.65 at 983.8 N (w 6.4), the station rule 9.88, seated faces only 16.6. Note §3's reason is plausible, and all readings are reported and tested. It should still be logged. Envelope 985.3 N: 9.90.
- **O4. FE tool and stale rows.**
  - The generated insert outline has 418 of 572 segments of about 1e-9 mm, 138 on the root arc. They cause the "0.002 overshoot" (candidate 865.2 → 808.5 once merged).
  - The r 0.10 rows (947.5 / 855.9 / 891.6 MPa/kN) were run before the drawn chamfer changed 0.10 → 0.12 (`fee5f4b6`). HEAD gives 849.0 / 847.7 / 856.3, so the "4 % scatter" and "803" in the report and in decision TRIG 2026-12-02T00:45 are not reproducible.
  - The candidate is unaffected; r 0.12 is the safe direction.
  - Fix: de-duplicate in `local_insert` before TRIG-21 reuses the mesher.
  - Commands: `%PY% dupverts.py`; `%PY% conv_dedup.py 3`.
- **Released-blade tip face** about 838 MPa: TRIG-09.
