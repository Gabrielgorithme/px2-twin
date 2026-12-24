Written by `parts.py`. u in one dry fire; over 1 = yields (cords: breaks). Simulated on assumed inputs.

| Part | Spot | 3585 N (12-24) | low 4620 | **settled 5050** | high 5350 | 2 g on the string | How |
|---|---|---|---|---|---|---|---|
| Cam, CAM-TRACKS (t5) | string post neck | 0.93 | 1.17 | 1.38 | 1.37 | 0.77 | solved at 2500 / 2000 N, scaled with the string |
| Cam, CAM-TRACKS (t5) | round by the cable groove | 0.93 | 1.19 | 1.30 | 1.38 | 1.02 | solved at 150 / 5050 N, scaled |
| Cable knob | lip, rope wrap | 0.79 | 0.99 | 1.07 | 1.12 | 0.86 | linear solve, clamp part constant |
| Cable knob | lip, cos law (upper band) | 0.97 | 1.23 | 1.33 | 1.40 | 1.07 | linear solve, clamp part constant; not converged |
| Limb clamp | wall by the limb slot | 0.98 | 0.91 | 0.99 | 1.00 | 0.97 | contact solve, scaled: estimate |
| Limb clamp | slot face over the bore | 1.13 | 1.05 | 1.15 | 1.15 | 1.12 | contact solve, scaled: estimate; see clamp_ep.json |
| Tensioner | knob slot edge | 0.91 | 1.18 | 1.28 | 1.36 | 1.01 | contact solve, scaled: estimate |
| Tensioner | rear corner | 0.82 | 1.06 | 1.15 | 1.22 | 0.91 | linear solve, scaled |
| Rear limb holder | inner corner | 0.81 | 0.75 | 0.83 | 0.87 | 0.79 | linear solve, scaled |
| Riser | window end | 0.77 | 0.71 | 0.78 | 0.83 | 0.75 | linear solve, scaled |
| Cam axle | bending, ASP23 | 0.56 | 0.51 | 0.56 | 0.57 | 0.55 | contact solve, scaled: estimate |
| Knob screw, 12.9 | bends through (1 / factor) | 0.78 | 1.01 | 1.10 | 1.17 | 0.87 | hand, assumed |
| Tensioner screws, M4 | shear | 0.49 | 0.63 | 0.68 | 0.72 | 0.54 | hand, assumed |
| Cable | at the knob eye, on 4777 N | 0.75 | 0.97 | 1.06 | 1.12 | 0.83 | assumed strength (STR-SIZE) |
| Cable | on 7200 N | 0.50 | 0.64 | 0.70 | 0.74 | 0.55 | assumed strength |
| String | at the cam post, on 3091 N | 0.57 | 0.72 | 0.85 | 0.84 | 0.47 | assumed strength (STR-SIZE) |
