# TRIG-22 wip (session 1, CORE on WINDER, 2026-12-02)

Branch `task/TRIG-22`, 3 commits so far (b85dc378, a8e6d6db, this note). Parked on one question (below); the rest continues
from here.

## Done

- `px2_twin/sims/slider_beam/rear_pin.py`: rear pin D2 as an Euler-Bernoulli beam along y, x and z planes, banded Cholesky
  factorised once per design, exact nodal moments from element end forces at both ends of every element.
  x: midarm -C*u_x uniform over the CAD bands (-2.0..0.5, 0.5..3.0; `2026-12-01_asbuilt.json` y_extents), slot friction
  mu*|N2| on the slider flanks with the shape of the z flank load, plates the only x supports. Support cases `SUPPORTS`:
  stiff = clamped at |y| 8.1 (plate inner faces), loose = pinned at |y| 10.0 (outer faces, where the string bears),
  pin_inner (8.1), pin_centre (9.05, the audit's hand estimate). z: slider_beam's Winkler model with the CAD midarm bands.
  Resultant sqrt(Mx^2+Mz^2). End-cap load case `cap_load(R, 'mid'|'out')`.
- `path.py`: slider_beam's existing D1/D2 quantities at every point by superposition of unit solves (same assembly as
  `_solve_beam_on_springs`, which is not edited). Equal to the unedited solver to 1e-12 (test).
- `trig22.py` (called at the end of `SliderBeamSim.run`, version 1.1.0): fields `path_max`, `rear_pin` (hook path to the
  rear stop), `rear_pin_points` (517 N `points` curve); rows `beam_flank_peak_path`, `beam_dowel_bending_path` (over
  `points`), `beam_flank_peak_hooks`, `beam_dowel_bending_hooks` (over hook_points + overtravel_points),
  `rear_pin_bending_stiff`, `rear_pin_bending_loose`. The three old rows and all old fields are computed before and not
  touched. slider_beam now takes ~0.8 s per run (was ~0.02 s).
- `test_rear_pin.py`: 16 tests pass (`python -m pytest -q px2_twin/sims/slider_beam/test_rear_pin.py`).

## Numbers so far (simulated; E, mu, fixity bounds, pin material assumed)

STR's figures reproduce exactly from `docs/strings/carriage_rear_stop_metrics.json`: as-built E35 mu0.2 path max on
`points` flank 31.2783 MPa at rear pin -173.052, dowel 191.7484 at -176.461; hooks 34.9385 / 214.3772; frozen E35 mu0.3
30.4165 / 33.9603 (script `C:\PX2work\run\CORE.scratch\t22\repro.py`).

Engine, shipped presets (nominal E 35, mu 0.2), new rows:

| row | as-built | frozen |
|---|---|---|
| beam_flank_peak (old, unchanged) | 28.91 PASS | 27.44 PASS |
| beam_flank_peak_path | 31.28 WARN | 27.44 PASS |
| beam_dowel_bending_path | 191.7 PASS | 162.9 PASS |
| beam_flank_peak_hooks | 34.94 WARN | 31.36 WARN |
| beam_dowel_bending_hooks | 214.4 PASS | 182.0 PASS |
| rear_pin_bending_stiff | 625.5 FAIL (rear stop, y 8.1) | 636.1 FAIL |
| rear_pin_bending_loose | 1317.7 FAIL (rear stop, y 0.375) | 1341.5 FAIL |

Rear pin at 517 N full draw on `points`: as-built 524.2 (stiff) / 1103.7 (loose) MPa, frozen 530.9 / 1118.6: **already over
500 at 517 N, even at the stiffest support**. Full draw on the hooks (579 N): as-built 586.8 / 1235.6. x plane dominates
(stiff 609.6 of 625.5). z alone 246.4 (CAD bands). End caps: past the stop, hand at the 150 N fail limit gives a cap
reaction of 612 N (as-built) / 1138 N (frozen) along x; on the 4.3x0 caps the pin goes to 856-1800 / 1067-2244 MPa, on the
2x2 caps 1096-2489 / 1515-3529. So the end caps add load, they never relieve the string path.

Independent checks in the tests: pinned bounds by statics, clamped by the fixed-fixed Green's function (no FE), within
0.2 %; x loads balance carriage_statics' F + mu*s1*N1 to 1e-9; grid dy, dy/2, dy/4 within 0.2 %.

## The parked question

New rows WARN/FAIL on `frozen_2026_11_29`. Two existing tests then fail, and the acceptance says no existing test is
edited: `px2_twin/sims/slider_beam/test_sim.py::test_slider_beam_baseline_vs_frozen` asserts every slider_beam row PASS
on frozen; `tests/test_golden.py::test_end_to_end_golden_presets` pins frozen's exact FAIL set (would gain
rear_pin_bending_stiff and rear_pin_bending_loose). Options put to SUP in the park message. Until answered, those two tests
fail on this branch; nothing else does (only the slider_beam package and test_line_endings were run).

## Next

1. Apply SUP's answer on the two tests (and log the decision).
2. Study script `px2_twin/sims/slider_beam/rear_pin_study.py` -> `docs/carriage/rear_pin_metrics.json`: levers frozen /
   as-built x E 30/35/40 x mu 0.1/0.2/0.3 x 517 / 600 N (600 = every force of the path scaled by 600 / F at full draw on
   `points`; statics are linear at fixed friction signs), full draw, rear stop, path max, both bounds, plus pin_inner /
   pin_centre and the midarm-edge load variant. One process, no pool. Pattern: `rear_stop_study.beam_presets`.
3. Alternatives with numbers, rerun through `RearPinModel` with a modified design: Ø3.5 / Ø4 / Ø5 pin (slot and slider
   change: slot 4.2 holds sliders of 4.1 across flats with 0.55 wall, so Ø4 needs 5.1 sliders in 5.2 slots = CAD change
   of all four body plates), hardened Ø3 (stress unchanged, allowable assumed with source), support closer to the midarm
   (steel stadium sleeve fixed in the plate bore replacing the 4.3x0 slider, reaction at y 3.2), bushed midarm eye
   (band -3.2..3.2). Needed diameter at the loose bound for 500 MPa: 3*(1318/500)^(1/3) = 4.15 mm; stiff 3.23 mm.
   The chosen fix goes to CAD by request (no CAD edit here).
4. File a request to CAD: the dowel's material and hardness (no material in any snapshot; CAD-02 materials.assigned lists
   13 parts, no dowel; fix list #12 "Dowel hardness" open).
5. `docs/carriage/slider_beam.md`: what the whole sim computes (D1/D2 Winkler, flank, bore, bending, clash, path rows,
   rear pin), inputs with sources, what it does not model (front pin x bending from mu*N1, Timoshenko shear on a short
   span L/d ~ 2.7, bore clearance contact, plate yaw stiffness between the bounds, y tilt, carriage-frame yaw).
6. Mutation runs (M1 friction dropped, M2 twin mirrored midarm bands, M3 loose support at 9.05, M4 rear-pin path =
   points only, M5 x plane dropped) against test_rear_pin.py; bit identity of all old outputs on all 7 presets against
   origin/main (engine dump, compare, ignoring the added fields and rows).
7. Report `ops/reports/TRIG-22.md`, slider_beam package + test_drift + test_line_endings + golden, submit.
