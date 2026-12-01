# TRIG-03 Nut insert pocket closed at the outboard end (B3)

Branch `task/TRIG-03`, 3 commits ahead of `origin/main`, 2026-12-01, PC Winder. Loads are `simulated` (2D latch twin,
TRIG-01 solver). Bond and bearing stresses are `assumed` hand calcs. Full note with tables and render:
`docs/trigger_v3/nut_blade_retention.md`.

## Result

The generator has a new opt-in parameter, `ns_blade_end_step = {"len_mm": 1.0, "h_mm": 0.25}`. The nut pocket floor
steps up 0.25 over the last 1.0 mm of the catch blade, and the blade gets the matching rebate on its back (tip
0.40 thick). The 7075 step lies entirely under the blade tip, inside the old blade footprint and ≥ 0.40 below the
face. It bears on the blade's rebate shoulder, so 7075 now backs the blade in the outboard direction it is dragged at
release; the inboard pocket wall (0.50) still backs it inward.

The catch edge, the face, R1, the contact features, sear and trigger are unchanged. Sim results with the step are
identical in break angle, every latch check and every N_ns at μ 0.05 / 0.15 / 0.30 × 517 / 600 N; the nut angle
differs by 0.001° at 2 of 126 frames, from a 0.094 mm V in the outline at the tip's back corner. With the parameter
off, every shipped spec regenerates bit-identically.

The dowel slides on the blade **both ways while loaded**: in the creep, inward 0.015 mm and then outward up to
0.018 mm (μ 0.30); at release, outward 1.475–1.491 mm over the catch edge. Peak drag is μ N_ns = 286.8 N (600 N,
μ 0.30, N 956.0 N).

| R9c, worst corner of the assumed ranges | 517 N μ 0.30 | 600 N μ 0.30 |
|---|---|---|
| bond alone, open pocket (as released, review B3) | 12.30 MPa | **14.27 MPa** (latched N: 13.77; review 13.8) |
| outward, with the step, blade seated on it | 7.45 MPa | **8.65 MPa** |
| inward, end wall, blade-length fit gap ≤ 0.01 | 7.59 MPa | **8.81 MPa** |
| 7075 under the 0.40 tip during the release slide (R9b) | — | 161.3 MPa (≤ 250) |
| step face if it takes all the drag (R9b) | 149.8 MPa | 173.8 MPa (≤ 250) |

Noticed and included:
- The inward direction depends on the fit too. With the existing end wall and a 0.05 adhesive-filled gap, the bond
  shear reaches 11.4 MPa at 600 N, μ 0.30, in the same model. The build condition below therefore covers both ends.
- The 600 N loads come from true runs (hook force scaled at `auto_test`). My first driver reused pool workers, so the
  scaling patch stacked: one run was at 696 N. The driver now uses one process per job. Every number here is from the
  fixed runs.

## Acceptance

| line | result | number | command |
|---|---|---|---|
| bond shear ≤ 10 MPa during creep and at release | **PASS under a stated build condition** (hand calc, `assumed` constants): the blade is pushed outboard against the step while the bond cures, and its length is fitted so the inboard gap is ≤ 0.01 mm. **FAIL without it**: an unseated 0.01 gap at the step gives 10.43, a 0.05 gap inboard gives 11.40. Both directions, 517 and 600 N, μ 0.05 / 0.15 / 0.30 | worst 8.65 MPa outward, 8.81 MPa inward (600 N, μ 0.30); μ ≤ 0.15 ≤ 6.0 MPa in every case | `python docs/trigger_v3/r9c_runs.py audit_out/trig03/step_runs.json 4 docs/trigger_v3/trig03_step_params.json` then `python docs/trigger_v3/r9c_bond.py audit_out/trig03/step_runs.json audit_out/trig03/r9c_step.json docs/trigger_v3/trig03_step_params.json` |
| a 7075 wall backs the insert in the direction it is dragged | PASS, geometry | outward: step 0.25 high × 1.0 long, face 0.445 outboard of the latched contact; inward: pocket end wall 0.50 high. Tested at insert face −0.08 / 0 / +0.08; the test fails on the open pocket | `python -m pytest -q px2_twin/sims/latch_contact/test_trig03.py` (7 passed) |
| output: generator change | done | `trigger_v3.py`: `ns_blade_end_step`, default None | `git diff origin/main -- px2_twin/sims/latch_contact/trigger_v3.py` |
| output: R9c both sliding directions | done | table above; per-(μ, F) JSON | `r9c_bond.py` as above |
| no check, threshold or test changed | PASS | only new files plus the generator; no existing test touched | `git diff origin/main --stat` |
| pytest green | PASS | 309 passed, 0 failed, 34 min 45 s on Winder (other lanes running), log `audit_out/trig03/pytest_full.log` | `python -m pytest -q` |

Is the build condition a "passes only if"? It is a drawing and assembly requirement, of the same kind as H7/h6 on the
pivots, not an operating condition. But the bond-shear number depends on it. Without the wall the bond-alone figure is
14.27 MPa, so the wall is what keeps the blade in place in the end: if the bond yields, the blade bears on 7075 both
ways, pressed into the pocket by N_ns.

## Assumptions

| input | value | label |
|---|---|---|
| N_ns per frame, nominal geometry, 517 N and 600 N | from latch runs | simulated |
| Release slide under the full latched load | kinematic bound; the twin stops at the break | assumed |
| Friction drag = μ N_ns in either direction (static or kinetic) | μ 0.05 / 0.15 / 0.30 | assumed |
| Adhesive E 2.0–3.0 GPa, ν 0.38 (DP460 / EA 9492 class) | not from a datasheet in the repo | assumed |
| Bond line 0.02–0.08 mm (D12 0.05 ± 0.03) | | assumed |
| Wall stiffness: 7075 block sheared on its base, plus an adhesive-filled gap at its confined modulus; bond in plain shear; no shear lag, no blade compliance, no half-space compliance under the step | | assumed (an order-of-magnitude model) |
| R9b: 45° spread through the steel, Hertz width from Ø3 on flat steel | | assumed |
| Blade width 6.6 = nut thickness, uniform load along y | D2 | assumed (no tilt) |

## Alternatives considered

| | fix | outcome |
|---|---|---|
| a | open pocket, bond alone | 14.27 MPa > 10, no wall: fails both lines |
| b | end wall beyond the blade end, inside R8 | the wall stands where the dowel rolls off onto the periphery. Shortening the blade by w moves the catch edge inboard: R1 1.445 → 0.445 mm contact-to-edge for w = 1.0 (limit 1.0). The dowel must climb w over a 7075 corner after the edge |
| c | R8 → R9 periphery, notch 1 mm deeper (layout unchanged) | the periphery overlaps the sear boss by 0.635 mm at latch (\|S − N\| 11.415 − R3.05 − R9) |
| d | contact moved inboard (deeper notch, R8 kept) | the sear pivot is re-derived about 1 mm closer to the nut, the boss overlaps the periphery by about 0.5 mm, and every TRIG-01 result changes: a redesign |
| e | 7075 ears in notches cut in the blade's y edges (face-on pocket) | not millable with Ø2: the channel under the blade's end tab is 0.6 wide |
| f | **step under the blade tip (rebated blade)** | **chosen**: no change to any contact surface or to the dowel path; machinable (two engrave + file corners, or an edge setup with a flat end mill); costs grinding a 0.25 × 1.0 rebate in the hardened blade |

Step height scan, seated worst bond shear / 7075 bearing under the tip, 600 N μ 0.30: h 0.25 → 8.65 / 161; 0.30 →
9.26 / 182; 0.35 → 9.74 / 207 MPa. h 0.25 was picked because it is best on both counts, not because it sits at a
limit. These were paper and hand-calc alternatives; no `alt/` branches were built, because none of b–e gets past its
geometric conflict.

## What I did not do or check

- The candidate preset and spec in `data/` are not changed (those are other lanes' paths). The stepped candidate is
  `docs/trigger_v3/trigger_v31_nut_step_spec.json`; adopting it is for TRIG-10, through CAD and CORE.
- No step or lattice convergence study on these numbers. N_ns comes from the TRIG-01 solver at the preset step; peak
  held N is the first latched pull_away frame.
- The release slide is not simulated (the frames stop at the break). Roll-off over the catch edge under load, and R9a
  on the nut blade's edge break, belong to TRIG-02 and TRIG-11.
- The bond and wall load-sharing model is a hand model with assumed constants. No FE, no datasheet values in the
  repo, no test. The 8.65 / 8.81 MPa results have about 12 % margin to 10.
- Third direction: dowel tilt (R9a misalignment, 2–5.6 mrad) puts the drag toward one y end. Average bond shear is
  unchanged, local shear is higher. Not computed.
- Part sanity (TRIG-09), pre-existing and not changed here: near the catch edge the R8 periphery cuts diagonally under
  the blade's outboard end, so the 7075 under the last approximately 0.3 mm of the tip thins to zero, and the blade's
  back outboard corner sits on the R8 line. That 7075 corner (now the step's corner) is touched by the dowel riding
  the periphery when the nut is open.
- Tolerance runs of the 900-run set: not rerun (the outline change is 0.094 mm, away from contacts).
- `latch_audit` renders: not run for the step. The preset does not carry it; my own render of the part is
  `docs/trigger_v3/trig03_nut_step.png`.
- Possible robustness gain, not done: lengthening the blade inboard (1.6 → 2.6 mm) raises the bond area to 26.7 mm²
  (bond alone 10.7 MPa at 600 N, μ 0.30) and lowers the gap sensitivity.

## For the next lane

- Generator: `ns_blade_end_step: {"len_mm", "h_mm"}`. `L["_nut_step"]` has the shoulder point, the dimensions and the
  7075 step polygon. The feature list gains `catch_blade_outboard_step`, with the pocket, blade and assembly notes for
  the handoff.
- TRIG-10 handoff must state:
  - Nut pocket: floor 0.50 deep, stepping up 0.25 over the last 1.0 at the outboard end.
  - Blade: rebate 0.25 × 1.0 ground on its back.
  - Assembly: blade pushed outboard against the step while the bond cures; blade length fitted to the pocket, inboard
    gap ≤ 0.01.
- `r9c_runs.py` / `r9c_bond.py` take any parameter override file, for later geometry changes. Use 4 processes at
  most; the driver uses one process per job.
