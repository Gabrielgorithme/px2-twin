# SEAR-BUSH: established (audit round 1 passed, 2026-12-16)

- Sear roller = DIN 179 A 4x7x8 drill bush cut to 6.0 +-0.1 on 9 x Ø1 x 5.8 needles as bought, Ø2 x 10.3 axle in the sear cheeks (gap 7.0, one M2 washer each side), trigger rest -0.80 deg (bushes 22.8 deg in the CAD): worst-build creep 3.795 deg at 517 N mu 0.30 (margin 0.205 deg to 4 deg), worst-build pull floor 15.21 N; simulated; docs/sear_bush/mc_summary.json, docs/handoffs/SEAR-BUSH.md
- Bench rest rule for the Ø7 bush: set point rest -0.80 deg, never past -1.0 deg of rest or 45 deg of eccentric-bush turn (end of the 40 deg notch; detent wire touches the rim at ~47 deg for any bore offset 0.17-0.23); turns per offset from TRIG-HW's formula (assumed) and the CAD notch geometry; docs/trigger_hw/bench_sheet.md section 3, docs/sear_bush/notch_sweep.json
- Shopping lines: P36 = DIN 179 A 4x7x8 bush (2, norelem.fr, order E, price not read), K21 = 2 M2 washers from the kits, P23 = Ø1 x 5.8 needles used as bought (needle grinding, old S9, removed); docs/procurement/shopping_list.csv, screws_from_kits.csv

## Superseded: do not use any more

- Ø6 x 5.0 sear tire on 9 x Ø1 x 4.8 needles ground from 5.8 (old S9) -> DIN 179 A 4x7 bush cut to 6.0 on 5.8 needles as bought (docs/handoffs/SEAR-BUSH.md)
- Bench set point rest -0.33 deg (marks 12 deg down), never past -0.67 deg (25 deg) from TRIG-HOLD, and PINS-SIMPLE's mark table for them -> rest -0.80 deg, never past -1.0 deg or 45 deg of bush turn, table recomputed (docs/trigger_hw/bench_sheet.md section 3)
- Worst-build creep 4.14 deg (margin -0.14 deg, Ø6 tire design) -> 3.795 deg (margin 0.205 deg), simulated (docs/sear_bush/mc_summary.json)
