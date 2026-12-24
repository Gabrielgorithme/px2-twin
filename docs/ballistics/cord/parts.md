Written by `parts.py`. Loads N per side (cable / string / axle / limb end): old 1376 / 627 / 1764 / 1489; best cord 209 kN 1252 / 637 / 1441 / 1342; **set, 313 kN 1520 / 880 / 2020 / 1720**.

| Part | Spot | u old | u best cord | **u new set** | Target | Holds | Label | Source |
|---|---|---|---|---|---|---|---|---|
| Cam in his CAD (d13) | worst spot | 0.50 | 0.51 | **0.71** | 0.77 | yes | simulated | cam_dryproof/fe.json cad_shot_fine |
| Next cam (CAM-TRACKS t5) | round by the cable groove | 0.49 | 0.50 | **0.69** | 0.77 | yes | simulated | cam_tracks/fe.json t5_shot_fine |
| Next cam (CAM-TRACKS t5) | string post neck | 0.45 | 0.46 | **0.63** | 0.77 | yes | simulated | dryfire/settle/parts_fe.json |
| Cable knob | lip, highest clamp | 0.77 | 0.76 | **0.78** | 0.85 | yes | simulated, clamp assumed | dryfire/gains/knob.json |
| Knob screw M6x20 12.9 | bending, hand upper bound (all the pull on the screw) | 0.88 | 0.80 | **0.97** | 0.85 | **no** | assumed (hand) | free_tip/parts.py |
| Knob screw M6x20 12.9 | bending, read from the contact solves | 0.31 | 0.28 | **0.34** | 0.85 | yes | simulated, one density | screw.json |
| Knob screw M6x20 12.9 | same, screw finger loose, no friction | 0.59 | 0.54 | **0.65** | 0.85 | yes | simulated, one density | screw.json |
| Knob screw M6x20 12.9 | one shot, on yield | 0.75 | 0.71 | **0.79** | 0.85 | yes | assumed (hand, upper bound) | dryfire/rejudge/rejudge.py |
| Tensioner | knob slot edge | 0.51 | 0.46 | **0.56** | 0.85 | yes | simulated (shape of 12-22; 12-23 edit within 5 %) | tens_resolve/slot_nose/results.json |
| Tensioner | rear corner | 0.43 | 0.39 | **0.47** | 0.85 | yes | simulated | dryfire/gains/results.json |
| Tensioner screws M4x12 | shear with twist | 0.45 | 0.44 | **0.47** | 0.85 | yes | assumed (hand, upper bound) | free_tip/parts.py |
| Limb clamp | slot face over the bore | 0.59 | 0.48 | **0.67** | 0.85 | yes | simulated, scaled: estimate | dryfire/settle/README.md 7 |
| Limb clamp | wall by the limb slot | 0.50 | 0.41 | **0.58** | 0.85 | yes | simulated, scaled: estimate | dryfire/gains/results.json |
| Limb clamp cap | mouth of the bore | 0.61 | 0.50 | **0.70** | 0.85 | yes | simulated, scaled: estimate | dryfire/settle/README.md 7 |
| Cam axle, ASP23 | bending | 0.54 | 0.44 | **0.62** | 0.85 | yes | simulated; limit of a sister steel | axle_bend/results.json |
| Rear limb holder, 6061 | inner corner | 0.31 | 0.28 | **0.36** | 0.85 | yes | simulated; yield governs (hand) | dryfire/gains/results.json |
| Riser | window end | 0.40 | 0.36 | **0.47** | 0.85 | yes | simulated | effort/rows.json riser_window_end_fatigue |
| Cam bearing HK0608 (Koyo) | static rating, a guideline he closed 12-20 | 0.90 | 0.74 | **1.04** | 0.85 | **no** | maker's rating | reviews/CAM_BEARING_2026-12-14.md |
| Cable | at the knob eye, one pull | 0.29 | 0.26 | **0.32** | 0.85 | yes | assumed strength; no fatigue data | STR-SIZE |
| String | at the cam post, one pull | 0.20 | 0.21 | **0.28** | 0.85 | yes | assumed strength; no fatigue data | STR-SIZE |
