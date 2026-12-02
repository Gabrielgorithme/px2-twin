# TRIG-22 Rear carriage pin: bending from the midarm pull, and slider_beam over the cocking path to the rear stop

Branch `task/TRIG-22`, 8 commits ahead of origin/main (7 before this fix-up), 2026-12-02. State: **re-parked** on the row/test question,
which is for Gabriel (SUP 03:05). Everything that edits no existing test is done.

## Result

The rear pin (3x33 Dowel-2, Ø3) is over the twin's 500 MPa pin limit at 517 N, at both support bounds the CAD
allows, on both levers, at every mu tested. Simulated loads; E, mu, the plate fixity and the pin material are assumed.

Rear pin, resultant bending (x and z planes). Maximum over the cocking path on the hooks to the rear stop. The
maximum is at the rear stop in every case. Values scaled to the string force at full draw:

| lever | mu | stiff @517 | loose @517 | stiff @600 | loose @600 | full draw on `points` @517 stiff / loose |
|---|---|---|---|---|---|---|
| as-built | 0.1 | 559 | 1174 | 649 | 1363 | 471 / 988 |
| as-built | 0.2 | **630** | **1330** | 731 | 1543 | 527 / 1110 |
| as-built | 0.3 | 704 | 1492 | 817 | 1732 | 586 / 1238 |
| frozen | 0.1 | 565 | 1188 | 655 | 1379 | 474 / 996 |
| frozen | 0.2 | **644** | **1367** | 748 | 1587 | 535 / 1131 |
| frozen | 0.3 | 728 | 1553 | 845 | 1802 | 599 / 1272 |

All in MPa. Limit 500. E 35 gives exactly 517.0 N at full draw. E 30 gives 443.2 N and E 40 gives 590.9 N, and
their unscaled values scale by F: as-built E 40 mu 0.3 reaches 805 / 1706. The x plane carries almost all of it:
614 of 630 MPa (as-built stiff). The z plane alone is 191-310 MPa.

Location: stiff peaks at the plate inner face (y 8.1), loose at the midarm centre (y 0.375). The two intermediate
cases at nominal are pinned at 8.1, 1068 / 1103 MPa (as-built / frozen), and pinned at 9.05, 1199 / 1235 MPa.

- **The audit's hand estimate is confirmed.** STR-12.2 O1 gave 575-1169 MPa (assumed). This model gives 630-1330
  at nominal as-built. The difference is mostly slot friction on the pin, which the estimate left out (mu 0.1 gives
  559-1174).
- **The pin already needs resizing at 517 N, not only above 600 N.**
- **End caps add load.** Past the stop, with the hand at the 150 N limit, the end caps add load
  (`rear_pin.sigma_cap_*`, from session 1). They never relieve the string path.

slider_beam's own quantities at every point of each path. This is the request: "reproduce STR's figures first",
`docs/strings/carriage_rear_stop_metrics.json`. All 18 E/mu cases reproduce exactly on `points` and on the hook
path:

- as-built E35 mu0.2: flank 31.28 / dowel 191.7 on `points` (at -173.052 / -176.461); hooks 34.94 / 214.4.
- frozen E35 mu0.3: 30.42 / 34.0 (hooks).

**Correction to SUP's figures.** The "worst study case as-built E 40 mu 0.3, 40.6 MPa flank, 254 MPa dowel" is the
unedited sim at its single worst-|N| point of the hook path. The path maximum is 44.32 MPa flank (WARN) and
269.2 MPa dowel (PASS).

Existing rows whose status changes under the path maximum. Only `beam_flank_peak` changes, PASS -> WARN.
`beam_dowel_bending` never changes: max 269.2 < 500.

| preset | case | row (one point) | path max on `points` | path max on hook path |
|---|---|---|---|---|
| as-built | E30 mu0.3 | 27.78 PASS | 29.75 PASS | 33.24 WARN |
| as-built | E35 mu0.1 | 26.98 PASS | 27.99 PASS | 31.25 WARN |
| as-built | **E35 mu0.2** | 28.91 PASS | 31.28 **WARN** | 34.94 **WARN** |
| frozen | **E35 mu0.2** | 27.44 PASS | 27.44 PASS | 31.36 **WARN** |
| frozen | E35 mu0.3 | 29.44 PASS | 30.42 WARN | 33.96 WARN |
| frozen | E40 mu0.1 | 29.26 PASS | 29.26 PASS | 33.64 WARN |

**Audit STR-12.2 is confirmed.** It reported PASS -> WARN at the rear stop on both shipped presets at the nominal
case. On as-built it already happens on `points`.

What now exists:

- `px2_twin/sims/slider_beam/rear_pin.py`: the pin in both planes, four support cases, and the per-slider friction
  split.
- `pathmax.py`: an exact maximum over every (point, y) by bounded search.
- `path.py`: the old D1/D2 at any point.
- `trig22.py`: new output fields `path_max`, `rear_pin`, `rear_pin_points` and `proposed_rows`. The rows are
  **not** in the scorecard until the parked choice is made.
- `rear_pin_study.py` -> `docs/carriage/rear_pin_metrics.json`.
- `docs/carriage/slider_beam.md`: the whole sim, its inputs, sources and what it does not model.

One thing changed this session: slot friction on the rear pin is now split between the four sliders by each
slider's net z load (mu × the normal force that slider passes) and spread over its flank. Before, it was spread in
proportion to the local flank pressure. That made the rows nonlinear and too slow (0.8 s) for the engine's existing
100 ms test. Effect: nominal as-built goes from 625.5 / 1317.7 to 629.7 / 1329.9 MPa, and frozen from 636.1 / 1341.5
to 644.2 / 1367.4. slider_beam now takes about 45 ms on a loaded Winder; the full engine measured 96 ms before the
basis caching.

## Acceptance

| line | status | number | command |
|---|---|---|---|
| O1 rear-pin bending model (517/600, full draw and rear stop, both levers, E 30/35/40, mu 0.1/0.2/0.3) | PASS (model); pin FAILs 500 | table above | `python -m px2_twin.sims.slider_beam.rear_pin_study` |
| bounds stiff/loose + stronger alternatives | PASS (bounds and alternatives); fix choice goes to CAD by request | see Alternatives | same, key `alternatives` |
| finding 1: path rows beside the old ones; old row not redefined; confirm PASS -> WARN | values done and confirmed. Rows are in `proposed_rows`, not the scorecard: **parked** | table above | `pytest px2_twin/sims/slider_beam` |
| independent check + convergence | PASS | x plane vs closed-form statics / fixed-fixed Green's function within 0.2 %. Draw step, carriage samples and beam dy halved twice: rear pin ≤ 0.023 %, flank ≤ 0.48 %, dowel ≤ 0.27 % | `test_x_plane_against_closed_form`, json `convergence` |
| docs/carriage states the whole sim | PASS | `docs/carriage/slider_beam.md` | |
| old outputs bit-identical; no threshold/check/test edited; new tests fail under mutations; provenance; suite | bit-identical on all 7 presets (output and checks, vs origin/main `sim.py`). Tests: slider_beam 16 + golden/drift/line_endings 135 pass. 8 of 8 mutations caught. Full suite **not run** (lane.md: left to merge-audited on MSI) | | scratch `bitid.py`, `mut.py` |
| SUP 18:40 path maxima, reproduce STR first | PASS | 18 of 18 cases exact | `test_path_rows_reproduce_str12_metrics` |
| SUP 18:40 supports read, not guessed; 517 N verdict | dowel material: none in any snapshot, carried as assumed bounds (freeze, SUP 03:05). Bores: Ø3.0 on Ø3.0, PlateSliderV3 1.9 thick (CAD-09). End caps share no string load. Resizing is already needed at 517 N | | |

Mutations caught by `test_rear_pin.py`:

1. friction dropped;
2. twin mirrored midarm bands;
3. loose support at the plate centre;
4. rear-pin path = `points` only;
5. x plane dropped;
6. path max without the bound search;
7. path max = single worst-|N| point;
8. stiff clamp released.

## Assumptions

- E limb 30/35/40 GPa: assumed.
- mu 0.1/0.2/0.3: assumed.
- Pin E 210 GPa: assumed.
- E_slider 3500 MPa: assumed (preset).
- Plate fixity: bracketed by clamped at 8.1 and pinned at 10.0, both assumed bounds. There is no fit tolerance in
  the CAD.
- Friction split per slider by net z load: assumed.
- Overshoot at the rear stop to 150 N hand force: assumed.
- Pin material, for the hardened alternative only (`rear_pin_study.MATERIALS`, from the standards as I recall
  them, not checked this session):
  - 1.4305 annealed: Rp0.2 ≥ 190 MPa;
  - 1.4305 cold drawn: about 350 MPa;
  - ISO 8734 type A hardened dowel: 550-650 HV, taken as 1500 MPa bending yield.

## Alternatives considered

E 35, mu 0.2, hook path to the rear stop. Each cell is stiff / loose, in MPa:

| alternative | as-built @517 | as-built @600 | frozen @517 | frozen @600 | what it takes |
|---|---|---|---|---|---|
| A0 Ø3 today | 630 / 1330 | 731 / 1543 | 644 / 1367 | 748 / 1587 | |
| A1 Ø3.5 | 395 / 843 | 459 / 978 | 405 / 865 | 470 / 1004 | buy Ø3.5; all sliders, 4 slotted plates, carriage and midarm bores (CAD) |
| A2 Ø4 | 264 / 569 | 306 / 661 | 271 / 583 | 314 / 676 | same; slot 5.2 |
| **A3 Ø5** | 134 / 299 | 156 / 347 | 137 / 300 | 159 / 348 | same; slot 6.2. Only single change passing both bounds at 600 N, about 390 at mu 0.3 |
| A4 carriage-fixed support reaching y 3.2 | 260 / 420 | 302 / 488 | 238 / 439 | 276 / 509 | the 4.3x0 slider remade in Al/brass and tied to the carriage plate in x (milled, Ø2 end mill) |
| A5 bushed midarm eye (load over -3.2..3.2) | 587 / 1278 | 682 / 1483 | 601 / 1315 | 698 / 1526 | almost no gain |
| A6 = A4 + A5 | 236 / 372 | 273 / 432 | 215 / 391 | 250 / 453 | passes at mu 0.2; about 484-508 at mu 0.3 / 600 N (scaled 1.12), marginal |
| hardened Ø3 (ISO 8734 A) | stress as A0 | | | | purchase only, but A0 fails the twin's 500 MPa. Passing needs the limit set per material: a rule change for Gabriel, not done |

Pick: **A3 (Ø5 pin)**, if the CAD lane can widen the slots. It is the only option with margin at both bounds,
600 N and mu 0.3. If a Ø5 pin cannot fit the plates, A6 keeps Ø3 but is marginal at the loose bound. The cheapest
route is a hardened Ø3 dowel with a material-based limit, and that is Gabriel's call. No CAD edit was made; the
options went to CAD by request.

## What I did not do or check

- Did not put the new rows in the scorecard. Each option (a/b/c in `ops/parked/TRIG-22.md`) edits an existing test.
- Did not run the full suite (lane.md CPU rule).
- Did not read the dowel material or the bore tolerance in the CAD (freeze). Did not model:
  - bore contact in the clearance;
  - plate yaw stiffness between the bounds;
  - shear deformation (L/d about 2.7);
  - stress concentration at the plate edge;
  - fatigue;
  - x bending of the front pin D1 from mu·N1.
- The material yields are recalled from the standards, not checked against a source in this session.
- A4/A6 geometry is idealised: a rigid support at |y| 3.2. No part was designed.

## For the next lane

- `SliderBeamOutput` gains `path_max`, `rear_pin`, `rear_pin_points` and `proposed_rows`, all with defaults.
- Sim version 1.1.0. Old fields and the three rows are unchanged.
- `RearPinModel(design, supports=..., support_y=..., midarm_bands=...)` evaluates alternatives.
- CAD: the request with options A1-A6 is filed. The pin is a prototype-2 risk at 517 N.
