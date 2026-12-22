Written by `parts.py`.

| Part | Spot | Load | u today | u, free tip | u, top of range | Target u | Load at target, N | Passes | Label | Source |
|---|---|---|---|---|---|---|---|---|---|---|
| Cam, today's CAD | worst spot | Ts | 1.02 | **0.93** | 1.03 | 0.77 | 1065 | **no** | simulated | docs/cam_stronger/fe_balanced.json |
| Cam, stronger shape s13 | worst spot | Ts | 0.76 | **0.69** | 0.77 | 0.77 | 1431 | yes | simulated | docs/cam_stronger/fe_balanced.json |
| Cable knob | lip, worst clamp | Ts | 0.79 | **0.77** | 0.80 | 0.85 | 1621 | yes | simulated, clamp assumed | docs/as_size_fe/report.json |
| Cable knob | groove | Ts | 0.20 | **0.18** | 0.20 | 0.85 | 6148 | yes | simulated | docs/handoffs/FE-KNOB.md |
| Knob screw M6x20 12.9 | one shot, on yield | Ts | 0.74 | **0.70** | 0.75 | 0.85 | 1757 | yes | assumed (hand, upper bound) | docs/dryfire/rejudge/rejudge.py |
| Knob screw M6x20 12.9 | fatigue, bending | Ts | 0.91 | **0.83** | 0.92 | 0.85 | 1327 | at the value, not at the top | assumed (hand, upper bound) | docs/reviews/LOADPATH_2026-12-22.md item 4 |
| Tensioner | knob slot edge | Ts | 0.53 | **0.48** | 0.53 | 0.85 | 2289 | yes | simulated | docs/dryfire/rejudge/rejudge.py |
| Tensioner | rear corner R3 | Ts | 0.48 | **0.44** | 0.48 | 0.85 | 2509 | yes | simulated | docs/tens_resolve/corner/final.json |
| Limb clamp | axle bore end | pin | 0.51 | **0.45** | 0.47 | 0.85 | 3011 | yes | simulated | docs/dryfire/rejudge/rejudge.py |
| Limb clamp | wall beside the limb slot | pin | 0.42 | **0.37** | 0.39 | 0.85 | 3632 | yes | simulated | docs/dryfire/rejudge/rejudge.py |
| Axle pin 6x25 | bending, on yield | pin | 0.21 | **0.19** | 0.20 | 0.85 | 7209 | yes | assumed (hand) | docs/as_size/hand_checks.json |
| Bearing HK0608 (Koyo, his choice) | static rating 1950 N | pin | 0.93 | **0.81** | 0.85 | 0.85 | 1657 | at the value, not at the top | simulated load, maker's rating | docs/reviews/CAM_BEARING_2026-12-14.md |
| Bearing HK0608 (SKF, not the chosen make) | static rating 1730 N | pin | 1.05 | **0.91** | 0.96 | 0.85 | 1470 | **no** | simulated load, maker's rating | docs/reviews/CAM_BEARING_2026-12-14.md |
| Tensioner M4x12 12.9 | shear, cable pull only | Ts | 0.19 | **0.17** | 0.19 | 0.85 | 6288 | yes | assumed (hand) | docs/dryfire/rejudge/rejudge.py |
| Tensioner M4x12 12.9 | with twist, 4 M4x18 per half | Ts | 0.46 | **0.44** | 0.46 | 0.85 | 4306 | yes | assumed (hand, upper bound) | docs/reviews/LOADPATH_CHECK_2026-12-22.md item 1 |
| Tensioner M4x12 12.9 | with twist, inner 2 M4x18 only | Ts | 0.58 | **0.56** | 0.58 | 0.85 | 3407 | yes | assumed (hand, upper bound) | docs/reviews/LOADPATH_CHECK_2026-12-22.md item 1 |
