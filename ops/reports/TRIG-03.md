# TRIG-03 Nut insert pocket closed at the outboard end (B3)

Branch `task/TRIG-03`, rework 2 after audit TRIG-03.1 and Gabriel's option A decision, 2026-12-01, Winder. Loads are
`simulated` (2D latch twin, TRIG-01 solver). Stresses are `assumed` hand calcs. Nothing is validated. Full note:
`docs/trigger_v3/trig03_optionA.md`. The earlier submission and wip note are in `ops/reports/_archive/`.

## Result

Option A is in the generator. Two new opt-in parameters, both off by default, so every released spec regenerates
bit-identically:
- `ns_blade_t_mm`: thickness of the nut insert alone. `blade_t_mm` is shared with the trigger insert.
- `ns_land_relief`: a filed land over the inboard end of a long blade.

With `ns_blade_end_step {1.0, 0.35}`, the nut catch insert is 1.0 thick with a 0.65 tip. The face, catch edge, sear,
trigger, pivots and contact features are unchanged (tested).

7075 backs the insert in both drag directions:
- **outboard**, the step face: 0.35 high, 0.25 flat;
- **inboard**, the pocket end wall: 0.85 high.

Chosen variant **A2, s_in 3.2** (`trig03_optA2_params.json`). Gabriel's figure was s_in 2.88; it is kept as `trig03_optA_params.json` with full numbers.

Why A2: the 2.88 bound came from a Ø2 relief pass. Rechecked, that pass either:
- leaves a 0.05 mm 7075 lip over the blade face (the park note's bound), or
- once it clears the face, cuts the pivot bore wall to 1.38–1.43, below R11's 1.5.

A filed relief keeps the bore wall at the released 1.703 up to s_in 3.2. At that length the bond alone passes R9c, with no dependence on the wall stiffness model (audit F3). The decision is logged and reversible: one parameter.

| 600 N, μ 0.30 (worst corner) | A2 (s_in 3.2) | A (2.88) | as released | Limit |
|---|---|---|---|---|
| R9c bond alone (drag 286.8 N) | **9.35** | 10.05 | 14.27 | 10 |
| R9c with the outboard step / inboard wall, gaps 0–0.05 | ≤ 8.65 / ≤ 7.95 | ≤ 9.24 / ≤ 8.44 | no wall outboard | 10 |
| R9b shoulder flat, all drag, h 0.35 / 0.33, breaks 0.05 | 173.8 / 188.9 | same | — | 250 |
| R9b under the tip at the end of the release slide | 181.3 | 181.3 | 181.3 | 250 |
| R9b under the latched contact | 69.0 | 69.0 | 103.6 | 250 |
| R11 nut bore wall | 1.703 | 1.703 | 1.703 | ≥ 1.5 |
| R5 7075 behind the deep section | ≥ 1.53 | ≥ 1.53 | — | ≥ 1.0 |

The latch is unchanged: runs on both specs give N_ns, break, creep and release slides identical to the released
geometry. N_max 956.0 N; break 3.358–4.307°; creep inward 0.0146–0.0148, outward up to 0.0181; release slide 1.475–1.491.
`tools.latch_audit` on the A and A2 specs: captured, released, break 3.757°, pull 27.51 N at μ 0.15. Contact metrics are identical in the latched and pre-break frames.

Noticed and fixed within the task:
- **The relief the park note assumed was wrong.** At s_in 2.88, the Ø2 relief pass left the 0.05 lip described above. With no relief at all, the blade's inboard end sits in a closed slot under the notch fillet that neither the cutter nor a file can reach. The fix is the filed land; a test fails if the relief is off.
- **The seating floor is now specified (audit F4).** The rebate is ground 0.03 deeper than the milled step (0.38 ± 0.01 against 0.35 ± 0.02). The blade therefore seats on the 3.645 deep floor only and cannot rock. The tip sits on the step through a bond line of 0.03–0.14.
- **`r9c_bond.py` now counts walls tighter.** The wall area is the flat between the edge breaks, not the full height (audit F1). The inboard wall height follows the insert thickness.

## Acceptance

| Line | Verdict | Number | Command |
|---|---|---|---|
| bond shear ≤ 10 MPa during creep and at release | PASS (A2), on the average bond shear as R9c is written and as the review computed it | bond alone 9.35 MPa at 600 N μ 0.30 and 8.06 at 517 N, with no wall credit. Both directions: creep moves the contact inward then outward, release moves it outward. With walls: ≤ 8.65 outward, ≤ 7.95 inward. | `python docs/trigger_v3/r9c_runs.py audit_out/r9c_optA2.json 4 docs/trigger_v3/trig03_optA2_params.json`, then `python docs/trigger_v3/r9c_bond.py audit_out/r9c_optA2.json audit_out/r9c_optA2_bond.json docs/trigger_v3/trig03_optA2_params.json`; `python docs/trigger_v3/trig03_optA.py`; test `test_chosen_variant_bond_alone_within_R9c` |
| a 7075 wall backs the insert in the direction it is dragged | PASS | Outboard: step face 0.35, flat 0.25 → 173.8 MPa with all the drag (188.9 at h 0.33). Inboard: end wall 0.85 → 57.9 MPa. Checked at face tolerance ±0.08. | `python -m pytest -q px2_twin/sims/latch_contact/test_trig03_optA.py` (22 passed together with `test_trig03.py`) |

Variant A (s_in 2.88) passes acceptance line 1 only through the wall share. Its bond alone is 10.05; the wall must provide ≥ 7.2e3 N/mm, against a softest credible estimate of 3.7e4 N/mm.

## Assumptions

- **Loads (`simulated`):** N_ns from true latch runs at 517 and 600 N (`r9c_runs.py`).
- **Adhesive (`assumed`):** E_a 2–3 GPa, ν 0.38, bond line 0.05 ± 0.03 (D12).
- **Wall-share model (`assumed`):** adhesive-filled gaps 0–0.05. The softest-wall estimate is a 0.10 adhesive gap in series with the audit's 1.05e5 N/mm strip contact.
- **Hertz half-width (`assumed`):** 0.049. The 45° spread is truncated at the blade end for the tip check.
- **Build spec (`assumed`; the numbers rely on it):**
  - step 0.35 ± 0.02;
  - rebate 0.38 ± 0.01;
  - shoulder-corner breaks ≤ 0.07 each (≤ 0.078 is needed at h 0.33);
  - pocket root and rebate inside corner ≤ 0.04;
  - buttered walls, blade pushed outboard during cure.
- **Insert stock:** hardened ground flat stock, 1.0 thick, ~Rc 58. This is Gabriel's decision, a departure from brief §2.1.

## Alternatives considered

| | s_in | bond alone 600 / 517 N | R11 bore wall | depends on wall stiffness | pick |
|---|---|---|---|---|---|
| A, Ø2 relief pass | 2.88 | 10.05 / 8.66 | 1.50, but leaves a 0.05 lip; 1.38–1.43 if it clears the face | yes | no |
| A, filed relief | 2.88 | 10.05 / 8.66 | 1.703 | yes (≥ 7.2e3 N/mm) | kept as the decided figure |
| **A2, filed relief** | **3.2** | **9.35 / 8.06** | **1.703** | **no** | **yes** |
| A3, filed relief | 3.4 | 8.97 / 7.73 | 1.559 | no | no: the bore-wall margin starts to go |

## What I did not do or check

- **Shear-lag peak.** With the bond alone, the peak bond shear under the load is 1.2–1.9 × the average: 11.2–17.7 MPa at 600 N μ 0.30 for A2 (`trig03_optA.py`, 1D shear lag). R9c compares the average with lap shear / 3, and the lap-shear coupon (D1002 class) has its own peak/average of about 3–4. On that basis, the average is the consistent measure, and the peak is reported, not a pass condition. Only a coupon test (option D) would make this `measured`.
- **Tip on its bond line.** At the end of the slide the tip rests on a 0.03–0.14 bond line over the step. If the epoxy alone carried it: 472–611 MPa nominal bending, before the Kt of the rebate corner. Not computed with FE; no fracture check of the hardened rebate corner.
- **7075 under the tip (pre-existing, TRIG-09).** The R8 periphery thins the 7075 under the tip to 0.33–0.35 at s ≈ 1.3–1.4, as on the released nut. Option A does not change it. R5 (≥ 1.0) is not met there on either geometry. This is TRIG-09's item.
- **Tolerance, convergence and CAD.** No gate-3 tolerance sweep on the A2 spec, and no tilt term. Convergence is not redone (TRIG-01 step, N_ns identical to the converged runs). No CAD check.
- **Third direction.** The y direction (dowel tilt loading one end of the shoulder) was not computed.
- **Full test suite.** `python -m pytest -q` on commit 1feeb37 exited with code 0 and no failures. It took about 50 min on the loaded Winder (logged as an event). After it started, only feature text in the generator changed (seating and assembly notes). The TRIG test files were rerun after that change: 22 passed.

## For the next lane

- **TRIG-10 handoff:**
  - generator parameters: `docs/trigger_v3/trig03_optA2_params.json`;
  - generated spec: `docs/trigger_v3/trigger_v31_nut_optA2_spec.json`;
  - build spec: `trig03_optionA.md`, section "Build spec". It covers insert stock 1.0, rebate 0.38 deeper than the 0.35 step, filed land relief (ENGRAVE + FILE), seating on the deep floor, and the break limits on the shoulder corners.
- **CAD-05:** the nut pocket is 1.0 deep below the face (0.85 below the land) over 3.645, with a 0.35 step under the 1.0 tip length. The land is filed 0.05 past the blade's inboard end, with a square shoulder about 0.6 high into the notch fillet.
- **TRIG-09:** the tip support issue above stands.
