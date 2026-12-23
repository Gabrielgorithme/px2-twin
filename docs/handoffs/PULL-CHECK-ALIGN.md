# PULL-CHECK-ALIGN: the twin judges the trigger pull at 331 N, mu 0.05, r 38 mm: 10 N minimum, 15 N target; the current build reads 14.2 N (WARN)

## Result (session 3, 2026-12-23, main merged in with CAD-RESYNC-NEXT)
Status: ready; **the merge check needs one coordinator step first**. `A. Slider.SLDASM` was saved at 03:58 by SLIDER-STOP-MATE
(still running in w4), after the 12-22 read, so `cad_stale.merge_problems` names `data/meshes/px2_2026-12-22` again. That
task's read-back (690abd79, `px2_after.json`) shows no component of PX2 moved by more than 0.004 mm and it changes no part
file, so the pull is not affected. Its new hash has to be re-stamped once that task is final; not done here.
- Scorecard row `latch_trigger_pull_min`: FAIL under 10 N, WARN from 10 to 15 N, PASS from 15 N (Gabriel 12-21, ledger #1), judged at
  331 N latched, nut-sear mu 0.05, finger at r 38 mm, bench rest -0.80 deg; its note names all four.
- **Current build (`p2_sized`, CAD of 12-22): 14.2 N, WARN, 4.2 N over the minimum, 0.8 N under the target** (simulated;
  springs, friction and rest assumed). Recomputed on merged main; same as the trial merge of session 2.
- CAD-RESYNC-NEXT's 15.6 N at 331 N is the same latch at mu 0.15 with the build's own springs, not the judged case. This
  code gives 15.6 N there too; mu 0.05 alone makes it 15.0 N, the springs' lightest ends and oiled roller 14.2 N.
- `latch_trigger_pull` stays as the pull at the run's own load, held only against the 45 N cap (ledger #2, guideline).
- The `5 < pull < 45` bound is gone. The latch physics, pull model and sim outputs are unchanged.
- One expected-FAIL id added in `tests/test_golden.py` for the frozen 11-29 preset: confirmed by the coordinator (12-23).

Auditor, check first: the two changed tests in `test_sim.py` (Decisions, session 2), then the golden edit.

## Numbers
All pulls simulated (2D latch twin). Old = the 12-21 rule, 15-45 N at the run's own load.

p2 rows: CAD of 12-22, in brackets the old block (session 1). At 368.9 N (the trigger pack's load) p2_sized's own pull is 16.9 N. The other presets do not read the CAD contact.

| Build / preset | Own load | Pull at own load | Old status | Cap row now | Pull at 331 N, mu 0.05 | Minimum row now |
|---|---|---|---|---|---|---|
| p2_sized (current) | 363 N | 16.7 N (12.4) | PASS (WARN) | PASS | 14.2 N (10.3) | WARN |
| p2_pick, p2_pick_strbal | 363 N | 16.9 N (12.5) | PASS (WARN) | PASS | 14.2 N (10.3) | WARN |
| trigger_v3_candidate | 517 N | 35.5 N | PASS | PASS | 13.9 N | WARN |
| frozen_2026_11_29 | 517 N | 18.7 N | PASS | PASS | 2.3 N | FAIL |
| asbuilt_2026_11_30, asbuilt_2026_12_01, ..._gabriel_limits | 517 N | 18.7 N | PASS | PASS | 2.3 N | FAIL |
| cad_baseline | 1054 N | 37.3 N | PASS | PASS | 2.3 N | FAIL |
| frozen_cad_nut_z16 | 517 N | 12.1 N | WARN | PASS | 1.8 N | FAIL |
| str03_fallback_camD_25x5 | 235 N | 8.9 N | WARN | PASS | 2.3 N | FAIL |
| str03_pick_camD_30x5 | 286 N | 10.7 N | WARN | PASS | 2.3 N | FAIL |

- The failing presets are all Run 1 latches with placeholder springs (trigger 30, sear 15 N mm). Nobody builds from them.
- The three p2 builds were run with 363 N given as the latched force (TWIN-REVIEW-FIX's figure), not through a full
  `run_build`. The minimum row does not depend on that force.
- The second pull equals a full latch run at the judged case to 1e-6 (14.1719 N, break 3.5408 deg; half the trigger step
  gives the same), every pose on the exact roller contact. It adds about 3 s to a `p2_sized` run.
- Cross-check, TRIG-SELFHOLD (`docs/trig_selfhold/selfhold.json`, new block, same case, simulated): governing pull
  13.7 / 14.1 / 14.6 N at rest -0.70 / -0.80 / -0.90 deg. So 0.1 deg of rest is about 0.45 N, and the drawn rest is still -0.80.
- Its 13.6 N at -0.80 is the lightest of the string models, not the governing one the spec asks for: WARN either way.
- With no trigger spring torque at all the solve still gives 10.6 N (simulated).

## Decisions
- 2026-12-22 Decided: a separate row for the minimum; alternative: change the one row's thresholds and leave it at the
  run's own load. At 363 N and mu 0.15 that would show 12.4 N, 2 N better than the case Gabriel's minimum is judged at.
  The old row keeps its value and 45 N limit because `test_trig12.py` and the workstation's finger limit line read them.
- 2026-12-22 Decided: the judged case also takes the bought springs' lightest-pull ends (trigger 134.4, sear 43.1 N mm)
  and sear-trigger mu 0.001, as TRIG-REAL-LOAD did for its 10.3 N. With the build's own 150 N mm trigger spring value
  the pull would read higher than that study. A design whose own values already give a lighter pull keeps them.
- 2026-12-22 Decided: `tests/test_golden.py` expects one more FAIL on `frozen_2026_11_29`, `latch_trigger_pull_min`
  (5 ids -> 6): the direct result of the 10 N minimum Gabriel set, on a frozen preset at 2.3 N. No check was weakened.
- 2026-12-22 Decided: `test_sim.py`'s old bound on the frozen preset becomes >= 10 N at its own 517 N, plus the
  minimum row's FAIL at the judged case.
- 2026-12-22 Decided (session 2): the current build's test no longer pins 10.338 N (a pin this branch had added, never on
  main); it asks that the row equal a full run at the judged case, be >= 10 N and WARN. Why: every approved trigger edit
  moved the pin, while the full run checks the same thing on any shape.
- 2026-12-22 Decided (session 2): the "too light" test uses a 9.5 N trigger (same solve, finger further out) in place of a
  spring 20 N mm softer, which leaves the new block at 13.6 N; the spring's effect is checked on its own (0.53 N).

## Mutation check (deliberate breaks of `sim.py`, `test_sim.py -k pull_minimum`, on the CAD of 12-22)
| Mutation | Tests |
|---|---|
| minimum 10 -> 9 N | 3 failed |
| judged force 331 -> 408 N | 1 failed |
| second pull solved at mu 0.15 instead of 0.05 | 1 failed |

## Next steps
- Coordinator: when SLIDER-STOP-MATE is final, re-stamp `A. Slider.SLDASM` in `derived.json` (as for the 00:37 save), then merge.
- If the pull should reach the 15 N target: 0.8 N short, geometry first; not part of this task.
- SEAR-ROUNDS-CAD and CAD-RESYNC-LAST already carry the note to re-judge this row if the rest moves (`CAD_BENCH_REST_DEG`).
