Written by `parts.py`. u in one dry fire; over 1 = yields (cords: breaks). Simulated on assumed inputs.

| Part | Spot | Old 3481 N | **New 3585 N** | Stiff cord 3760 N | Free tip 4900 N | How |
|---|---|---|---|---|---|---|
| Cam, saved (d13) | string post neck | 1.01 | **1.04** | 1.09 | 1.34 | linear solve, scaled |
| Cam, saved (d13) | round by the cable groove | 0.90 | **0.93** | 0.97 | 1.28 | linear solve, scaled |
| Cam, CAM-TRACKS (t5) | hub foot | 0.90 | **0.93** | 0.98 | 1.29 | linear solve, scaled |
| Cam, CAM-TRACKS (t5) | string post neck | 0.90 | **0.93** | 0.97 | 1.20 | linear solve, scaled |
| Cam, CAM-TRACKS (t5) | foot by the cable boss | 0.87 | **0.90** | 0.94 | 1.24 | linear solve, scaled |
| Cable knob | lip, rope wrap | 0.77 | **0.79** | 0.82 | 1.04 | linear solve, clamp part constant |
| Cable knob | lip, cos law (upper band) | 0.95 | **0.97** | 1.02 | 1.29 | linear solve, clamp part constant; not converged |
| Limb clamp | wall by the limb slot | 0.95 | **0.98** | 1.03 | 0.99 | contact solve, scaled: estimate |
| Limb clamp | slot face over the bore | 1.10 | **1.13** | 1.18 | 1.14 | contact solve, scaled: estimate; see clamp_ep.json |
| Tensioner | knob slot edge | 0.88 | **0.91** | 0.96 | 1.25 | contact solve, scaled: estimate |
| Tensioner | rear corner | 0.80 | **0.82** | 0.86 | 1.12 | linear solve, scaled |
| Rear limb holder | inner corner | 0.79 | **0.81** | 0.85 | 0.87 | linear solve, scaled |
| Riser | window end | 0.75 | **0.77** | 0.81 | 0.82 | linear solve, scaled |
| Cam axle | bending, ASP23 | 0.54 | **0.56** | 0.58 | 0.56 | contact solve, scaled: estimate |
| Knob screw, 12.9 | bends through (1 / factor) | 0.76 | **0.78** | 0.82 | 1.07 | hand, assumed |
| Tensioner screws, M4 | shear | 0.47 | **0.49** | 0.51 | 0.66 | hand, assumed |
| Cable | at the knob eye, on 4777 N | 0.73 | **0.75** | 0.79 | 1.03 | assumed strength (STR-SIZE) |
| Cable | on 7200 N | 0.48 | **0.50** | 0.52 | 0.68 | assumed strength |
| String | at the cam post, on 3091 N | 0.55 | **0.57** | 0.60 | 0.72 | assumed strength (STR-SIZE) |
