# TRIG-REVIEW-CHK: established (audit round 2 passed, 2026-12-14)

- At the real 331 N latched load, mu 0.30, nominal rest, the held trigger is self-opening (R6) with trigger spring >= 151 N mm at 3 deg (+0.01 deg; +0.14 deg with 158.7/28.1) and passes at <= 143.7 N mm (-0.05 to -0.27 deg); the margin is inside the twin's ~0.15 deg scatter (simulated, docs/trig_review_chk/review_twin.json)
- S1 trigger spring accepted at 1.90-2.00 kg (18.6-19.6 N) at L 24.66 and <= 2.68 kg at L 22.76 (assumed from twin, docs/procurement/SHOPPING_LIST.md S1)
- Bench fallback if self-return fails at 331 N: rest -0.2 deg (bush marks down 7 deg): held -0.16 deg, hold -4.96 deg, all rules at 517 N, break 4.26 deg at 331 N mu 0.30 (simulated, docs/trigger_hw/bench_sheet.md section 3)

## Superseded: do not use any more

- S1 acceptance 1.90-2.09 kg at L 24.66 (this task's first attempt) -> 1.90-2.00 kg (R6 self-opening at 331 N)
- 'Real-load twin rows are information on floor/creep only' -> the self-opening part of R6 is judged at the real load (bench test 2b, test 9)
