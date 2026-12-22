# PULL-CHECK-ALIGN: the twin judges the trigger pull at 331 N, mu 0.05, r 38 mm: 10 N minimum, 15 N target; the current build reads 10.3 N (WARN)

## Result (session 1, 2026-12-22)
Status: ready.
- New scorecard row `latch_trigger_pull_min`: FAIL under 10 N, WARN from 10 to 15 N, PASS from 15 N (Gabriel 12-21,
  ledger #1). It is judged at 331 N latched, nut-sear mu 0.05, finger at r 38 mm, bench rest -0.80 deg, and its note
  names all four, plus the springs and roller friction used.
- Current build (`p2_sized`): **10.3 N, WARN, 0.3 N over the minimum** (simulated; springs, friction and rest assumed).
  With the rest 0.1 deg light it is 10.0 N (TRIG-REAL-LOAD, simulated): no margin left there. No current build is under 10 N.
- `latch_trigger_pull` stays as the pull at the run's own load (12.4 N at 363 N, mu 0.15) and is now held only
  against the 45 N cap (ledger #2, guideline). Its value and 45 N limit are unchanged.
- The `5 < pull < 45` bound is gone. The latch physics, pull model and sim outputs are unchanged.
- **For the coordinator to approve:** one expected-FAIL id added in `tests/test_golden.py` (Decisions, third line).

Auditor, check first: `pull_from_latched` and `_pull_min_check` in `px2_twin/sims/latch_contact/sim.py`, and the golden edit.

## Numbers
All pulls simulated (2D latch twin). Old = the 12-21 rule, 15-45 N at the run's own load.

| Build / preset | Own load | Pull at own load | Old status | Cap row now | Pull at 331 N, mu 0.05 | Minimum row now |
|---|---|---|---|---|---|---|
| p2_sized (current) | 363 N | 12.4 N | WARN | PASS | 10.3 N | WARN |
| p2_pick, p2_pick_strbal | 363 N | 12.5 N | WARN | PASS | 10.3 N | WARN |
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
- The second pull equals a full latch run at the same load exactly: 10.3379 N, break 3.6392 deg, both ways, and
  matches `docs/trig_real_load/real_load.json` (331 N, mu 0.05). It adds about 3 s to a `p2_sized` run.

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

## Mutation check (deliberate breaks of `sim.py`, `test_sim.py -k pull_minimum`)
| Mutation | Tests |
|---|---|
| minimum 10 -> 5 N | 3 failed |
| minimum 10 -> 11 N | 2 failed |
| judged trigger spring 134.4 -> 114.4 N mm | 1 failed |
| judged force 331 -> 517 N | no result: stopped by the time limit; the test asserts 331.0 directly |

`sim.py` was restored from its copy after the last one (byte compare).
