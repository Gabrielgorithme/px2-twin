# TRIG-23: established (audit round 1 passed, 2026-12-02)

- cad_seat string arm = 9.0831 mm about the z 16.0 bore and 8.0831 mm about z 17 (groove z 25.0831 - outline pivot z; pivot play does not change it), simulated, px2_twin/sims/latch_contact/sim.py cad_seat_arm_mm / _nut_outline_pivot_z_b
- v3b16 mu 0.30 break step dependence <= 0.0039 deg is caused by the latching-phase string height (step-dependent, ~TOL) plus _hold_string_mode switching flat<->contact at the 9.0831 +- 0.05 mm seat band; with the hold forced flat the break is step-identical; no rule status depends on it, simulated, docs/trigger_v3/break_step_trace.py
- v3c17 517 N governing pull 31.96 N at mu 0.15 (statics now governs) and 55.23 N at mu 0.30; R8 still fails at mu 0.15, simulated, px2_twin/sims/latch_contact/sim.py (rerun via docs/trigger_v3/nut_pivot_cases.py)

## Superseded: do not use any more

- Constant cad_seat arm 9.0831 mm for every design -> 25.0831 - outline pivot z (8.0831 mm on z17 designs)
- TRIG-14 v3c17 517 N mu 0.15 cad_seat pull 34.32 N (governing) -> 30.96 N; governing pull now statics 31.96 N
- 'cause not traced' for the v3b16 break step dependence (nut_pivot.md section 8) -> traced: latching-phase sy x pose-by-pose hold string mode switch
