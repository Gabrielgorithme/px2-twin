# BAL-11 wip (third session, rework after audit BAL-11.2), 2026-12-02, WINDER

## Audit BAL-11.2 F1: what is done (code committed and pushed on task/BAL-11)
- `model.build_wrap_table(..., keep_mask=False)`: new keyword. With True the table carries `computed` (where the
  wrap routine gave the length). Default off, so BAL-03's default table and outputs are unchanged.
- `losses.simulate_losses`: if the table has `computed`, a state in a grid cell with any corner not computed is
  flagged (`flags["extrapolated_t_ms"]`, `flags["extrapolated_at"]` = (s, beta)) and the run stops there past
  BAL-03's end (`stop_outside_tables`).
- `losses_study`: ring-down table is `s_min=-150, band=None, keep_mask=True` (2116 no-tangent cells remain,
  flagged if visited; about 25-35 s to build).
- **Residual creep found and fixed.** On the band-free table the nominal ring-down runs hit the 19.6 mJ residual
  guard (154 gr 82 ms, 250 gr 88 ms), as the audit found. Diagnostic (scratch `r3/diag1.log`): 154 gr without
  string segments: residual 0.015 mJ, rung down at 92 ms; without modes: residual guard at 62 ms. Hence the
  string grid is the source: B(beta) and mu_add linear, their derivatives np.gradient (not the interpolant's
  derivative). New option `LossOptions.seg_hermite` (default False; study RING sets it True): B and mu_add as
  cubic Hermites with the centred slopes, derivatives from the same cubic.
  Tried and dropped: plain cell slopes (dry fire residual 14.7 / 25.2 / 3.6 mJ over dt 0.5/0.25/0.125), PCHIP
  B(beta) (dry fire 1.3 / 21.4 mJ at dt 0.5 / 0.25).
- `strain_summary` adds `last_above_half_ms` and `tail10ms_reversed_pct` (how the count closes).
- Tests: `test_ringdown_on_the_extended_table` now uses the band-free masked table and asserts no extrapolated
  cell; new `test_ringdown_stops_on_extrapolated_geometry` asserts the guard trips on the banded -400 table.
  NOT YET RUN.

## Scratch results (all nominal, band-free table s_min -150, dt 0.5 us unless said)
| run | peak rev % | count | end | residual after stop |
|---|---|---|---|---|
| 154 gr, old grid | 0.0967 | 67 | residual guard 82 ms | 19.8 mJ |
| 250 gr, old grid | 0.0863 | 26 | residual guard 88 ms | 19.8 |
| 400 gr, old grid | 0.0332 | 39 | rung down 104 ms | 17.5 |
| dry fire, old grid | 0.3065 | 27 | extrapolated cell 14.3 ms at s -51, beta 69 | 2.3 |
| 154 gr, Hermite | 0.0980 | 49 | rung down 104 ms | 0.40 |
| dry fire, Hermite | 0.3080 | 26 | extrapolated cell 14.4 ms | 16.5 (dt 0.25: 1.06) |
| dry fire 16 seg, Hermite | 0.283 | 1 | residual guard 7.9 ms | 22.9 |
| cell slopes (dropped): 154 / 250 / 400 gr | 0.0970 / 0.0838 / 0.0410 | 63 / 34 / 25 | all rung down | 2.2 / 1.6 / 0.2 |

Count depends on the string-grid scheme (49-67 at 154 gr): report it as such.
Dry fire: the re-drawn bow (beta 69, nock 51 mm forward) reaches cells where the wrap has no tangent at 14.3 ms;
count is a lower bound, peak 0.307 % holds. Nock swing with exact table: 154 gr -8 to -18 mm, 250/400 gr -38 mm,
dry -51 mm (the doc's 58 / 316 / 220-400 mm statements are artefacts, withdraw them).

## Next
1. Study regenerated to `C:\PX2work\run\BAL.scratch\r3\study_r3.txt` (+ .json). If missing, rerun:
   `python -m px2_twin.sims.shot_dynamics.losses_study <out> --workers 4 --json <out.json>` from the clone root.
   Check §1-4 identical to `docs/ballistics/losses_study_frozen_2026_11_29.txt` (they should be: default grid);
   copy the new file over the committed one (archive the old to `docs/ballistics/_archive/`).
2. Rewrite doc §7 and §8 strain tables and the nock-swing sentences, BAL-04 handoff in the report, answer table
   for audit 2 F1 and observations 1-3 (re-draw: beta to 69 mm in dry fire deserves a sentence).
3. Package tests, then full suite once, then submit.
