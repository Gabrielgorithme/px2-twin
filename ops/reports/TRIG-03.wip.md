# TRIG-03 wip (rework after audit TRIG-03.1), parked for a design decision

2026-12-01, Winder, branch `task/TRIG-03`.

## State
- All five audit findings were reproduced with the auditor's scripts and are accepted (answers in
  `docs/trigger_v3/trig03_rework.md`). F5 (CRLF) is fixed in commit f6ee5fa.
- The tip step (`ns_blade_end_step`) is dropped as a build proposal. No step height h passes both the shoulder flat
  (F1: h ≥ 0.274) and R9b under the thinned tip at the end of the release slide (F2: h ≤ 0.22).
  `python docs/trigger_v3/trig03_options.py`.
- Room in the current nut: the blade can run inboard to s_in 2.881 (side-milled land, R11 = 1.5 by construction).
  Bond alone, μ 0.30: 8.66 MPa at 517 N and 10.04 MPa at 600 N. A keyed blade needs s_in ≥ 3.55. With 0.65 knife
  blades in this layout, no geometry meets both acceptance lines.
- Parked with the question: options A (thicker hardened insert ≥ 1.0 + tip step h 0.35 + blade to s_in 2.88),
  B (nut layout change for a keyed blade), C (nose roller, which needs a layout change), D (coupon test).
  Recommendation: A.

## Next, once answered
- If A: add an `insert_t_mm` for the nut blade, or reuse `blade_t_mm` per part (check that the sear and trigger
  inserts do not share it). Pocket deeper by 0.35 inboard of the step. Step h 0.35 × len 1.0. `ns_blade_len_in_mm`
  2.85–2.88 with a land relief that the generator cuts as a Ø2 side-setup pass. Check R5 backing (≥ 1.0) behind the
  deep floor and R11 at the relief. Then rerun `r9c_runs.py` and `r9c_bond.py` with a new params file. Add the tip
  R9b check at the end of the slide, truncated at the blade end, as in `trig03_options.py`. Add tests that fail on
  the current geometry. Run `latch_audit` renders and look at them. Run the full pytest once (about 35 min on
  Winder).
- `test_trig03.py` tests the step parameter's mechanics. Keep it.
