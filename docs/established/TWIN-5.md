# TWIN-5: established (audit round 1 passed, 2026-12-04)

- Cycle contract 1.2.0: launch/after_shot are shot_dynamics timeline samples (50 us) re-indexed by time_s, never recomputed (simulated; px2_twin/core/cycle_adapters.py, docs/core/cycle_contract.md)
- p2_pick 250 gr: the BAL-04 Tp peak (447.08 N at 8.159 ms) falls in after_shot; the nearest timeline sample (8.150 ms) holds 446.91 N, -0.04 % (simulated; docs/handoffs/TWIN-5.md)
- Release-to-launch seam: a 14.6 mm jump in string x between latch_contact's fire frames and the shot start, reported as a Seam, not smoothed (simulated; docs/handoffs/TWIN-5.md)

## Superseded: do not use any more

- CONTRACT_VERSION 1.1.0 -> 1.2.0 (additive); CORE-05 check now >= 1.1.0 per coordinator decision 02:00
