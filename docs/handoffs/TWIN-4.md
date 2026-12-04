# TWIN-4 handoff: effort model (utilisation = stress / allowable per part)

Package `px2_twin/effort`: `rows.json` (52 rows, the load contract, the no-model list), `model.py`
(`utilisation(loads)`, `row_value(row, loads)`, `parts_without_model(cad_products)`), `test_effort.py`.
Human table: `docs/twin/effort_model.md`. Frame B, N, MPa. No existing file was edited and no threshold was changed.

## What it does
- A row is `stress = k · |load|^n` (mode `scaled`) or a source's value at a named state (mode `cases`), divided by
  the handoff's own allowable. Fields: part, contract parts, CAD product patterns, check, load name, k, n, allowable
  and its basis, material, source file and key, tag, valid_for, active, note, and the `derive` spec the test uses.
- `utilisation(loads)` returns, per part, the largest `u` of its active rows and the governing row. A row whose load
  is absent (missing, None, NaN, not a number) returns no stress and no `u`, never zero.
- `parts_without_model()` lists 14 grey groups with the reason (midarm, lever, slotted body plates, riser and limb
  pocket with the retainers, Tensioner, trigger plates and pivot pins, sear roller, release block, BoltGuide, grip,
  TPU pads, LimbClampSpacer, general fasteners, bolt). Given the CAD's product names it attaches the products each
  group covers and adds any product that nothing covers; on the 2026-11-15 part map every one of the 85 products is
  either coloured by an active row or listed grey (tested).

## What the test proves (`px2_twin/effort/test_effort.py`, 195 tests)
- Every `k` is re-derived from the row's source file (`hand_checks.json`, `cam_post_fe(_r02).json`,
  `cam_h1_fe(_r02).json`, `plate_slider_notch_round_metrics.json`, `tn_final.json`, `chk1_tables.json`,
  `block_geom.dowel_check()`), from the source pair with the finest rounding, and matches rows.json within that
  rounding; every (load, stress) pair in each source is then reproduced to the source's rounding.
- AS-SIZE table 2, parsed from `docs/handoffs/AS-SIZE.md`: all 27 decided-configuration rows, all five load cases,
  stress and margin to the printed precision; allowables equal column 8. (The table was printed from
  hand_checks.json's 0.1 values with Python's half-to-even rounding: 32.5 → 32, 53.5 → 54; the test reproduces that
  chain.) CAD-A's R0.2 numbers: post root 410 / 1.23, H1 boss root 388 / 1.30 at 154 gr, 518 / 0.97 at EA 300.
- STR-16 notch 238.3 MPa, SF 2.11, and the SliderSpacer 338.4 MPa, SF 1.486; TRIG-NUT riser 776.5 / 669.1, with
  tolerance 793.6 / 681.1, margins 21 % / 10.8 %, blend, catch face and tip; R9a Hertz 1994.2 at N_ns 1039.6 and
  2883.0 at 1.3 mrad (3.9 %); TRIG-MFG cheek shear-out 256.6 vs 290.4 (12 %), cheek bearing, dowel shear and
  bending; STR-08 crown 42.7 / 43.5 / 65.8 MPa; limb 1.00 at 0.770 % (0.953 at STR-08's 0.7340 %); strings 6000 /
  7200 N; pass-through limits equal the pick preset's.

## Numbers a reader may want (all `simulated` loads, `assumed` models and allowables)
- 154 gr shot (AS-SIZE loads): the cams govern at u 0.814 (post root R0.2, 409.5 MPa vs 503); EA 300 dry fire:
  u 1.029 (517.7 MPa), the post root yields locally, as CAD-A states.
- Latch: nut riser fillet u 0.876 at the 517 N case (fatigue 763.5); R9a at 1.3 mrad u 0.961 at 600 N; trigger
  halves cheek shear-out u 0.884 at N_st 385.4 N (a bound: the dowel carries 0 N in service).

## Decisions
1. **Cam rows use CAD-A's R0.2 FE (`cam_*_fe_r02.json`); AS-SIZE's R0.25 rows are kept as reference rows.** The CAD
   has R0.2 roots (CAD-A, audited); AS-SIZE's rows describe a root that was not drawn and read 8 % low at the post
   root (378 vs 410 MPa at 154 gr). Alternatives: R0.25 rows only (wrong part), R0.2 only (loses the acceptance's
   table-2 check). Reference rows are evaluated, returned as `reference_rows` and never colour.
2. **Tensioner: grey, listed in `parts_without_model`; its three AS-SIZE hand rows kept as reference rows.**
   TENS-OPT §10 / Decision 12 showed the S-shaped root, which the hand model does not contain, governs (3D FE about
   4× the hand value, not converged) and TENS-ROOT owns it. Alternatives: colour it with the hand rows (shows a part
   that fails as green, u 0.45), or with TENS-OPT's unconverged FE (not a trustworthy number). CableKnob and the M6
   keep their AS-SIZE rows (TENS-OPT moved the knob, not their load path: Ts comes from the sim).
3. **Only the decided configuration is a row.** AS-SIZE table 2's rejected alternatives (proposal lug, sintered
   sleeve, LimbClamp 6061/2.0, 7075/2.0, 6061/3.0-3.5) have no row. Both axle-pin rows stay active (CAD library steel
   620 governs; the hardened dowel is AS-SIZE's recommendation, not yet a confirmed BOM line), which adds margin.
4. **Rows that do not scale are `cases` rows keyed by a named state (`design_case`), not by a load value.** STR-08's
   crown pressure (one shape, no power law) and R9a at 1.3 mrad (the tilted-contact model gives an apparent exponent
   about 0.28, not the source's formula). Matching a load value would silently return them at nearby loads; a named
   state answers only when the caller says the sample is that state. The crown row has no allowable in STR-08
   (§6: none exists), so it shows the pressure and no utilisation; R9a keeps the aligned Hertz row (n 0.5) for
   every latched sample.
5. **Nut rows are driven by N_ns (the FE's own load), and the fatigue limit 763.5 is applied at every load.** The
   two TRIG-NUT allowables belong to two load levels (1000 static at 600 N, 763.5 fatigue at 517 N); the riser has
   both rows, the other regions carry the fatigue one only, which governs at equal k. Conservative at 600 N.
   Note: tn_final's own tolerance factor (×1.0182) gives 681.3 MPa where the handoff printed 681.1 with ×1.018; the
   test checks both (0.03 %).
6. **PlateSliderV3 notch scaled by the hook force.** STR-16 scales by the in-plane resultant; with the rear-stop
   direction the two agree exactly, at full draw hook scaling reads 1.0 % high (tested as a bound). Chosen because
   `hook_N` is in the contract and the error is on the safe side.
7. **Trigger-half and dowel rows from `block_geom.dowel_check()` are bounds** (full N_st on the dowel, which carries
   0 N with the block seated). TRIG-MFG states them that way; the row's `valid_for` says so. The sear-trigger roller
   contact and the release block's floor bearing have no scalable source and are listed grey with the reason.
8. **No generator script committed.** rows.json was assembled once from the sources with a scratch script; the test
   re-derives every k and case value from the sources, so rows.json cannot drift without failing. TWIN-PLAN's file
   list for TWIN-4 has no generator.

## For the next tasks
- TWIN-5 / TWIN-8 fill the loads named in `rows.json` `loads`; `midarm_N`, `hand_N` and `nut_string_N` drive no row
  yet (TWIN-12). `design_case` is set only when a sample is exactly one of the named source states.
- TENS-ROOT replaces the Tensioner reference rows (and its grey entry); CAD-D4 / TRIG-HW geometry lets TWIN-12 add
  the trigger plates and pivot pins.
