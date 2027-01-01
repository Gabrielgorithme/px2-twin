# Arm tip, Fusion's outcomes (1 January 2027)
Study in Fusion `PX2_tensioner_tip` (project AGENT-PRACTICE), bodies and loads of `../README.md`, Aluminum 7075, least mass, safety factor 1.37 on Fusion's yield of 503 MPa. Meshes as they came, mm, frame B, +y hand, from 25 behind the knob's axis.
Simulated by Fusion only, on assumed loads; not checked in our own solver.

| File | Limits | Volume mm3 | Mass g | Highest stress MPa | Factor | Ahead of the axis |
|---|---|---|---|---|---|---|
| `tip_01_unrestricted_7075_it18` | none | 3752 | 10.5 | 367 | 1.37 | 10.2 |
| `tip_02_3axis_7075_it18` | 3-axis, above and below, cutter 4 | 4220 | 11.9 | 367 | 1.37 | 10.0 |
| `tip_03_25axis_7075_it40` | 2.5-axis, above and below, cutter 4, wall 2 | 4875 | 13.7 | 349 | 1.44 | 9.6 |

Width square to the pull at -15, -10, -5, 0, 5, 9 from the axis: 01: 22.0, 25.7, 26.0, 22.3, 14.6, 6.5; 02: 21.5, 25.0, 25.2, 21.7, 14.5, 6.5; 03: 20.7, 27.2, 26.9, 22.3, 14.5, 6.4.
Gabriel picked **02, cleaned up**, from `docs/cards/TENS-TOPO_tips_on_bow.png` (drawn by `../bow_picture.py`).
