# CAD-RESYNC-NEXT: established (audit round 1 passed, 2026-12-23)

- Trigger over-travel margin on px2_2026-12-22: 1.77 deg = 0.57 mm at the roller (simulated, rigid), docs/cad/CAD-RESYNC-NEXT/overtravel.json
- Trigger pull at 331 / 408 N latched, mu 0.15: 15.59 / 18.35 N, creep 3.84 / 3.60 deg (simulated, assumed friction), docs/cad/CAD-RESYNC-NEXT/latch_old_new.json
- Trigger inertia about its pivot from the 12-22 CAD: 9.307e-6 kg m2 (CAD volume, assumed densities), px2_twin/toy/toy_trigger.py trigger_inertia

## Superseded: do not use any more

- Over-travel margin 0.74 deg (0.71 deg by this task's script) on the 12-21 set
- Trigger pull 11.62 / 13.44 N and creep 4.09 / 3.74 deg at 331 / 408 N (R6 release block)
- Trigger inertia 9.405e-6 kg m2 (12-12 mesh set)
