# TWIN-8 handoff: effort in the twin answer, and the sims -> API consistency test

Built: `px2_twin/twin/effort_timeline.py` (the name map and `effort_block`), the `effort` option of
`POST /api/twin/timeline` (`px2_twin/twin/service.py`, `px2_twin/api/server.py`), `tests/test_twin_consistency.py`
(16 tests) and `px2_twin/twin/test_effort_timeline.py` (3 fast tests). No stress, allowable or factor is set here: the
rows are TWIN-4's `rows.json` and TWIN-12's `rows_hand.json`, read as they are. No existing test was edited.

## What the answer carries
`POST /api/twin/timeline {..., "effort": true}` adds one `effort` block, computed from that answer's own samples and
point results (so the effort is always the effort of the numbers sent):

- `samples[i][part] = {u, row, stress, allowable, tag, unit, load, load_value, load_basis, load_provenance}` for
  every modelled part at every sample. No value: `u = null` with `why` = `phase` (no row valid in this phase) or
  `load` (the driving load is absent there, e.g. a latch contact the sim did not evaluate). Never zero.
- `rows`: both effort tables, each row with the phases where it is evaluated (`phases`, `point_result`, `placement`).
- `points`: the shot's run maxima (shot_dynamics ShotRow: Tp, Ts, axle and clamp peaks over every integration step)
  and slider_beam's evaluated pose, with every row's value there, reference rows (AS-SIZE R0.25) included.
- `peaks[part]` = the largest `u` over the samples and the points, with where (`sample` index, u, phase, segment; or
  the point result); `governing` = the largest of those.
- `no_model`: `parts_without_model(include_hand_rows=True)`, the same list `utilisation` matches.
- `name_map`, `point_map`, `phase_map`: the one table of names (sample field -> load name) and where rows apply.
  `axle_N` / `clamp_N` are the left `pin_load` / `tip_on_limb` forces (the sim's side; the right is its mirror).
- `rows_without_load`: active rows nothing in the answer feeds: `limb_root_crown_pressure` and
  `r9a_nut_sear_1p3mrad` (cases rows: no sample is a named source state) and `rear_pin` (the rear_pin result is not in
  the cycle answer).

Cost: 0.1 s for 241 samples (about 0.85 MB of JSON before gzip), 0.4 s for every native sample (about 5 MB); cached in
memory with the answer (measured on the MSI).

## What the test proves (`tests/test_twin_consistency.py`, on `p2_pick` and `p2_pick_strbal`)
- (a) Every scalar, force and contact force with basis `sim` in the answer equals the output of the sim its `source`
  names, read from that sim's own output: run_build's sims, and for a shot setting other than the run's own,
  `shot_dynamics.sim.rerun_shot` called in the test. Exact at native samples, the contract's linear interpolation
  between them (1e-9 relative). Mirrored values equal the sim's side. Settings: 250 gr (the run's own), 154 gr, dry fire
  at EA 1200 (every native sample, about 45 000 values each) and 400 gr at 241 samples. A `sim` value the test cannot
  place fails it. The shot row, E_shot, the latched x and both point results equal the sim's.
- (b), (c) At the shot's run maxima on `p2_pick_strbal` (the frozen cam: BAL-04's run, whose loads AS-SIZE used), all
  27 AS-SIZE table-2 rows print as the table in all five cases (154 / 250 / 400 gr, dry fire EA 300 and 1200): stress
  and margin to the printed precision. The cam colours are CAD-A's R0.2 figures (410 / 1.23, 388 / 1.30 at 154 gr; 518 /
  0.97 at EA 300). The loads the effort is fed there are AS-SIZE's (0.1 N; EA 1200 within its 4 printed figures).
- (d) Every effort value comes from an active row of that part, valid in the sample's phase, fed that sample's own
  load through the answer's name map, and is that row's stress. Every part without a value says why. No `no_model`
  group is an effort part. Rows placed nowhere on the timeline never colour a sample. The peaks are the maxima of
  what was sent.
- `effort` is opt-in: without it the answer is TWIN-6's, unchanged; with it the rest of the answer is identical.

## Governing part and peak utilisation
Shot peak = the effort at the shot's run maxima. All loads `simulated` (EA 300 kN unless stated, EA `assumed`); rows
`assumed` models and allowables from the handoffs. u = stress / allowable.

| Case | `p2_pick` (cam D) at the shot peak | `p2_pick_strbal` (AS-SIZE's loads) at the shot peak | AS-SIZE figure it reproduces |
|---|---|---|---|
| 154 gr | cams, post root R0.2: 403.1 MPa, **u 0.801** | cams, post root: 409.5 MPa, u 0.814 | CAD-A R0.2 410 / 1.23 (AS-SIZE R0.25 378 / 1.33, u 0.751, also reproduced) |
| 250 gr | cams, post root: 264.1 MPa, **u 0.525** | 269.6 MPa, u 0.536 | CAD-A margin 1.87 (R0.25: 249 / 2.02) |
| 400 gr | cams, **H1 boss root**: 160.6 MPa, **u 0.319** | cams, post root: 163.0 MPa, u 0.324 | CAD-A margin 3.09 (R0.25: 151 / 3.34) |
| dry fire EA 300 | cams, post root: 519.8 MPa, **u 1.033** | 517.7 MPa, u 1.029 | CAD-A 518 / 0.97 (R0.25: 478 / 1.05) |
| dry fire EA 1200 | cams, post root: 1166.4 MPa, **u 2.319**; axle pin (CAD alloy steel, 620) u 1.230; M6 no-preload bound u 1.077 | 1163.3 MPa, u 2.313; axle pin u 1.182; M6 u 1.050 | AS-SIZE R0.25 1075 / 0.47; axle pin 733 / 0.85; M6 bound 987 / 0.95 (all reproduced on strbal) |

Second at the 154 gr peak on `p2_pick`: axle pin 266.8 MPa (u 0.430), M6 no-preload bound u 0.376, LimbClamp half-bore
u 0.261. Cam D moves the shot loads against AS-SIZE's by Tp -1.6 %, Ts +0.8 %, axle +2.3 %, clamp +3.0 % at 154 gr,
and by +0.4 / +2.9 / +3.9 / +4.7 % in the EA 300 dry fire (simulated; TWIN-1C's figures).

Over the whole timeline (loading included), the governing part for each bolt shot is **the limbs, u 0.991** (strain
0.763 % against 0.77 %, `assumed` limit) in the latch pull-away near the rear stop. In dry fire it is the cam post root
(above). Next, from the loading: lever crank pin u 0.717 (445 MPa, latch close), nut riser fatigue u 0.536 (409 MPa at
the latched N_ns), trigger cheek shear-out bound u 0.443 (trigger pull), carriage SliderSpacer u 0.316.

## Limits, stated
- The timeline's cocking uses carriage_statics' `points` (to full draw). Its rear-stop overtravel points are not
  samples, so TWIN-12's rear-stop figures (crank pin 508 MPa, u 0.820 at E 35) are not reached on the timeline: the
  lever peaks at u 0.717 there.
- The trigger rows (N_st) are evaluated only in the trigger pull and release, as their `valid_for` says. N_st also
  exists while latched (stow), at about the same value as at the start of the pull.
- The R9a 1.3 mrad row and STR-08's crown pressure need a named source state, which no sample is: they never give a
  value. The rear pin (189.7 MPa, TWIN-1B) is not in the cycle answer, so it gets no value either.
- A 50 µs timeline sample can sit below the run maxima, so the shot peaks are evaluated at the point result, not at
  the nearest sample.

## Decisions
1. **`effort` is a request option, off by default.** Alternatives: always on, or a separate endpoint. Always on
   changes TWIN-6's answer, and `tests/test_twin_api.py` compares whole answers, so it would fail. TWIN-PLAN 3.2 rule 5
   also says new arguments default to today's behaviour. A separate endpoint would split one sample's numbers across
   two answers. The viewer (TWIN-10) asks with `"effort": true`.
2. **One top-level `effort` block with `samples[i]` aligned to the answer's samples**, not a field inside each contract
   sample. The cycle contract (schema 1.2.0, its tests and its schema file) stays untouched; the viewer reads
   `effort.samples[i][part]`.
3. **The AS-SIZE checks (b, c) run on `p2_pick_strbal`, not on `p2_pick`.** TWIN-PLAN says "pass on p2_pick", but it was
   written before TWIN-1C moved `p2_pick` to cam D. AS-SIZE's table is on BAL-04's frozen-cam loads, and `p2_pick` is
   now up to 4.7 % away from them, so its table cannot be reproduced to the printed precision. `p2_pick_strbal` is that
   run (TWIN-1C kept it for this), and its shot loads equal AS-SIZE's to 0.1 N. `p2_pick`'s figures sit next to them
   above. Test (a) runs on `p2_pick`. Alternative: hold `p2_pick` to AS-SIZE with a few-percent tolerance. Rejected:
   that is a looser check, not the table.
4. **Shot peaks come from the ShotRow run maxima (a point result), not from the samples.** At 241 samples the shot has
   about 10 samples, and even at 50 µs a sample can miss the peak. AS-SIZE's loads are the run maxima.
5. **Phase placement follows each row's `valid_for` text** (table `PHASE_MAP`, first match; an unplaced row raises).
   AS-SIZE's shot rows are placed in every phase, since their `valid_for` covers static draw by the same linear
   scaling. Nut and trigger-pin rows go in latch, stow, trigger pull and release. Carriage, midarm, lever and
   body-plate rows go in draw and latch. Trigger (N_st) rows go only in trigger pull and release, as written: widening
   that would redefine a row's validity, which is TWIN-4's call. The `cases` rows are never fed `design_case`, because
   no sample is exactly a source state.
6. **The test's shot reference is `rerun_shot` on fields solved in the test from the service's static family.** The
   family is not solved twice (about 25 s per build). TWIN-6's test already proves that path equals a direct
   `simulate()` on a family solved independently.

## For the next tasks
- TWIN-10: `POST /api/twin/timeline` with `"effort": true`. Colour = `effort.samples[i][part].u`, grey when `null`
  (`why` says which grey) and for every `effort.no_model` group. The part's CAD products are in `effort.rows[*].cad_products`.
  Peaks and the governing part are ready-made.
- If the rear pin or slider_beam's path maxima should colour, the cycle contract's slider_beam point result has to
  carry them first (they are in `run_build`'s sims, not in the answer).
