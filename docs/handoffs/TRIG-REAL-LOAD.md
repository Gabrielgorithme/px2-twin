# TRIG-REAL-LOAD: at the real 331 N latch the pull floor is 11.2 N (15 N not reachable by the rest), R6 holds by 0.03°

## Result (session 1, 2026-12-21)
Status: ready.
Decided: judge on the twin that runs TRIG-INSERT's CAD contact outlines (p2_sized latch_contact, nothing edited), with
SEAR-CAD's latch model beside it, and read the floor as every R8 verdict since TRIG-CHK1 does (smallest statics model,
finger at the groove's far end, arm 34.24 mm). Grid 331 / 368.9 / 408 / 517 N x mu 0.05 / 0.15 / 0.30, nominal rest
(bench -0.80°), springs at the shopping-list ends that are worst for each column. Twin rows identical at step and half
step (ledger #13: pull ≤ 0.46 %, break ≤ 0.0007°, R6 ≤ 0.001°). SEAR-CAD's model reproduces its own 517 N rows exactly
(18.01 N, 3.561°).
- **Floor, 331 N mu 0.05 (ledger #1):** 11.2 N twin / 12.9 N SEAR-CAD (simulated). Against 15 N: short by 3.8 / 2.1 N.
  Against 10 N: margin 1.2 N (u 0.90) / 2.9 N. Rest set 0.1° light: 10.8 N (`rest_sweep`, twin +0.10).
- **R6, 331 N mu 0.30 (ledger #3, real limit ≤ 0°):** twin -0.03° (passes by 0.03°), SEAR-CAD -0.77°. Twin with the rest
  0.1° light (bench -0.70°, inside the bench reading): **+0.07°, self-opening**; -0.90°: -0.13°; -1.0°: -0.24°. R6 holds for
  bench rest ≤ -0.77°. The CAD outlines took most of the margin the bench sheet quotes (-0.53°, older outline).
- **R7 (ledger #4):** smallest break on the band 3.36° (408 N mu 0.05), ≥ 1.5° by 1.86°. 4° end (guideline): 4.36° at
  331 N mu 0.30, 4.13° at 369 N mu 0.30 (twin); SEAR-CAD 4.11°.
- **Step 3: no rest setting exists** that gives 15 N at 331 N mu 0.05: twin 11.8 N at the bench limit -1.0°, 13.5 N at the
  bush end -1.585°. SEAR-CAD would reach 15 N at about -1.33°, past the -1.0° limit and past -1.2° where the sear lands
  on another trigger surface (TRIG-HW §6), and into TRIG-INSERT's 0.74° over-travel margin.
- Jar-off (ledger #18, reported): 110 g trigger alone / 76 g with the hook at 331 N mu 0.05 (hand on simulated torque).
Session 2 (rework): table() now writes the ±0.10° rest rows into `rest_sweep` and the R6 spring/friction rows into
`sensitivity_R6_331N_mu030`; grid and earlier rest rows unchanged. Auditor: check `real_load.json` grid rows 331 N, the R6 interpolation (`_twin_once`), and the springs per column.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Pull floor 331 N mu 0.05, twin | 11.2 N | 15 N target; 10 N proposed min (ledger #1, his value) | -3.8 N; +1.2 N (u 0.90) | simulated, step = half step | docs/trig_real_load/real_load.json |
| same, SEAR-CAD model | 12.9 N | same | -2.1 N; +2.9 N | simulated | same |
| same at groove centre (29.77 mm) / build's r 38 governing | 12.8 / 10.3 N | - | - | simulated | same |
| Floor 369 / 408 / 517 N mu 0.05, twin | 12.0 / 12.9 / 15.3 N | 15 N | - | simulated | same |
| R6 held 331 N mu 0.30, twin, bench rest -0.80° | -0.03° | ≤ 0° (ledger #3, real limit) | 0.03° | simulated | same |
| R6 same, rest -0.70 / -0.90 / -1.00° | +0.07 / -0.13 / -0.24° | ≤ 0° | fails / 0.13 / 0.24° | simulated | real_load.json `rest_sweep` (twin, rest_twin_deg +0.10 / -0.10 / -0.20) |
| R6 same, P02 43.1 / mu_st 0.001 / S1 134.4 N mm | -0.03 / -0.15 / -0.17° | ≤ 0° | all hold | simulated, one at a time | real_load.json `sensitivity_R6_331N_mu030` |
| R6 331 N mu 0.30, SEAR-CAD model | -0.77° | ≤ 0° | 0.77° | simulated | real_load.json |
| Break, band min (408 N mu 0.05) | 3.36° | ≥ 1.5° (ledger #4, real) | 1.86° | simulated | same |
| Break, 331 N mu 0.30 twin / SEAR-CAD | 4.36 / 4.11° | ≤ 4° (ledger #4, guideline) | over by 0.36 / 0.11°, reported | simulated | same |
| Break 517 N mu 0.30 (bench test 5 rule ≤ 4°) | 3.59° | 4° | 0.41° | simulated | same |
| Floor at bench rest -1.0° / bush end -1.585°, twin | 11.8 / 13.5 N | 15 N | none reaches it | simulated | same, `rest_sweep` |
| Gap SEAR-CAD vs twin (12 cells) | floor +14 to +18 %; break -5.7 to +2.9 %; R6 0.36-0.74° more held | - | - | simulated | same, `gap_pct` |
| Jar-off 331 N mu 0.05, twin | 110 g / 76 g with hook | none (ledger #18) | - | hand on simulated torque | same |

## Decisions
- 2026-12-21 Decided: the judged model is the twin on TRIG-INSERT's CAD outlines (the spec's input); SEAR-CAD's model is
  run unchanged beside it as the comparison, at its own nominal rest (-0.95° in its outline frame).
- 2026-12-21 Decided: floor read as TRIG-CHK1's R8 lower (smallest statics model, finger at the groove's far end, 34.24
  mm) for both models, so the two compare and match SEAR-CAD's earlier 15.81-18.50 N rows; the twin's own r 38 number
  is listed beside it. Groove arms come from the 12-01 blade edge; the 12-21 CAD outline lies 0.2-0.6 mm from it (about
  2 % on the arm, below what matters here).
- 2026-12-21 Decided: springs per friction column at the accepted ends worst for that column (mu 0.05: S1 134.4, P02
  43.1; mu 0.30: S1 143.7, P02 40.5; mu 0.15 middle), as hold_twin's LOADS do. SEAR-CAD keeps its own springs.
- 2026-12-21 Decided: R6 read at exactly 50 % of break, interpolated on the held curve. The sampled max moved by up to
  0.13° between step and half step only because a sample enters or leaves the window edge; the curve itself agrees to 0.001°.
- 2026-12-21 Decided: jar-off from the latch torque (floor x 34.24 mm) with SEAR-CAD A7's g per N mm (hand_a7.json).
  hand_a7 multiplied the far-end pull by the 29.1 mm arm, about 15 % low; its 151 g at 517 N reads 178 g here.
- 2026-12-21 Decided: status ready, not needs_human. R6 holds at the set point (the spec's park condition is "self-opens
  at every rest"), and the floor value is G2, which the coordinator takes to Gabriel with this card.

## Next steps
- Coordinator: G2 card (below). With 10 N the twin passes at u 0.90; with 15 N no rest setting fixes it, it would need
  geometry (block face angle or roller) or stiffer springs, a new CAD change.
- Bench sheet §3 (not this task's file): the R6 window at the real load is bench rest -0.77° to -1.0°. A set point of
  -0.90° gives R6 -0.13° and keeps the 517 N break at about 3.7°, but takes 0.1° more over-travel margin (TRIG-STOP-TRIM).

## Open for Gabriel
Are you okay with a trigger-pull floor of 10 N instead of 15 N, measured at the lightest real latch (331 N, oiled)?
It is for keeping the trigger as built: the twin gives 11.2 N there, and no rest-bush setting reaches 15 N.
Picture: `docs/cards/TRIG-REAL-LOAD_pull.png` (bars and table).
