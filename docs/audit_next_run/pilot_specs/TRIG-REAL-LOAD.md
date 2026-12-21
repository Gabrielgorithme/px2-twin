# TRIG-REAL-LOAD: trigger pull, self-hold, creep and jar-off are known at the bow's real latched force, on both latch models

## Why
The pull floor and self-hold were judged at 517 N, the 11-29 target bow; the built bow latches at 331-408 N (lead's
rules-ledger decision 12-21, ledger #1, #3, #4, #18). TRIG-REVIEW-CHK (12-14) found the held trigger self-opening at
331 N mu 0.30 with the old springs. Gabriel decides the floor value once this number exists (G2).

## Inputs to use, not re-derive
- Twin build latch: `px2_twin/sims/latch_contact/` with TRIG-INSERT's CAD contact outlines in
  `data/twin/builds/p2_pick_latch_spec.json` (`cad_contact` block, GLB hash = CAD read-back; TRIG-INSERT handoff §2-3:
  pull 12.51 N at 368.9 N, break 4.091 / 3.431 / 3.274 deg at 331 / 517 / 600 N).
- SEAR-CAD's latch: `docs/sear_cad/latch_cad.py`, `latch_rows.json`, `rest_per_draw.json` (pull rows at 517 N:
  `docs/handoffs/SEAR-CAD.md:1327,1486`).
- Real band: 331-408 N (TRIG-REVIEW-CHK), 368.9 N on p2_sized. Springs: the pair on the shopping list.
- Rest bushes: eccentric, +-1.585 deg; bench rest limit -1.0 deg (`docs/trigger_hw/bench_sheet.md` §3).

## Lock lines
`run2/lock/3_trigger.md` (pull window, R6, R7; 12-03, 12-14); DESIGN_LOCK "Precision".

## Files
- Read: above.
- Change: `docs/trig_real_load/` (script, JSON, picture); `docs/handoffs/TRIG-REAL-LOAD.md`.
- Must not change: `sim.py` thresholds, `test_sim.py` bounds (PULL-CHECK-ALIGN after his answer), CAD, frozen files.

## Steps
1. Grid: F = 331 / 369 / 408 / 517 N x mu = 0.05 / 0.15 / 0.30, both models, nominal rest. Solver identical at step
   and half step (ledger #13). Output: JSON.
2. Table: peak pull (R8), hold angle within 50 % of break (R6), break angle (R7), jar-off g (reported), 3 significant
   figures, each model, and the gap between models in %.
3. Rest-bush setting that brings pull to 15 N at 331 N mu 0.05 while R7 >= 1.5 deg and R6 <= 0 deg hold at 331 N
   mu 0.30. Output: setting in deg and bush marks, or "none exists".
4. One bar chart: pull at 331 / 369 / 408 / 517 N (mu 0.05), lines at 10 and 15 N.

## Done when
Judged as the ledger says: floor at 331 N mu 0.05 (reported against 15 N target and 10 N), R6 at 331 N mu 0.30
(<= 0 deg), R7 >= 1.5 deg on the band, 4 deg end reported. The card for G2 carries the chart and the table.

## Size and budget
- Size: 1 agent-hour (1.5 at most).
- Test budget: 15 min: `px2_twin/sims/latch_contact/test_cad_contact.py` and the latch tests you touch.
- Memory class: medium
- needs_sw: none
- Audit tier hint: full

## Depends on
- TRIG-INSERT: its CAD contact outlines are the geometry this task judges.

## Out of scope; stop and park if
R6 self-opens (> 0 deg) at 331 N mu 0.30 at every rest setting: needs_human with the hold-angle plot. No threshold,
test or CAD change. Over-travel stop margin is TRIG-STOP-TRIM's.
