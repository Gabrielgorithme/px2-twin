# SHOT-RING: do the parts ring in a normal shot, and what does it do to their fatigue?

All **simulated on assumed inputs** (limb E 37 GPa, weight, damping, the bow's body held still); no shot has been measured. 190 gr, stiff cord, 30 shots of 50 ms, nine in ten. Likely damping 2 %; 5 % is the kind value. Work stopped early on the coordinator's word (12-30): what was not looked at is at the end.

**Answer.** The riser and the rear holder do not ring up in a shot. The cable's side does: the Tensioner's arm rings at 471 Hz for the whole shot, and the low edge of its rear corner, which has no Effort row, comes to **u 0.88 at 2 % damping, 0.62 at 5 %**; brought up to the design shot's cable load, **1.01 and 0.71**. The target is 0.85.

## The push at the limbs' root
| Per limb, N, nine in ten | 190 gr, stiff cord | 190 gr, cord drawn | 250 gr |
|---|---|---|---|
| Limb end | 726 | 682 | 568 |
| **Root, held still** | **800** | 695 | 620 |
| Root, on the riser's spring, 2 % / 5 % | 680 / 670 | not run | four runs only, not used |

The root gets 1.10 times the limb end (1.02 and 1.09 in the other two crowds; the highest is used). The still runs give SHOT-SWING's peaks back within 4 % (string, cord drawn: 9 %). In a dry fire the give makes the riser's load grow; in a shot it makes it smaller.

## The fatigue rows
u at the page's design shot (limb end 1720 N, cable 1520, axle 2020, string 940), which no run here reaches: safe side. "Counted": every swing of a shot (rainflow, mean stress by Smith-Watson-Topper, Miner on slope 0.143), against 338 MPa for 25 000 pulls (5000 shots x 5). From `results.json`.

| Row or spot | u, one pull a shot | Counted, following at once | Counted, ringing, 2 % / 5 % |
|---|---|---|---|
| Riser, window corner, R3 as the twin shows it (row) | 0.47 -> **0.48** | 0.65 | 0.55 / 0.53 |
| same, R6 as in his CAD | 0.36 | 0.48 | 0.41 / 0.39 |
| Riser, neighbour window's corner, R3 / R6 | 0.46 / 0.37 | 0.61 / 0.49 | 0.52 / 0.42 at 2 % |
| Riser, front 5 mm pin's hole (no row; the post's push, one density) | 0.52 | 0.53 | 0.53 / 0.53 |
| **Rear holder** (row) | 0.66 -> **0.73** | **0.86** | 0.75 / 0.73 |
| **Tensioner, low edge (no row)**, at the runs' own 1327 N | 0.19 | 0.20 | **0.88** / 0.62 |
| **same, brought up to 1520 N** | 0.22 | 0.23 | **1.01** / 0.71 |
| same edge, at the ledge, 1327 / 1520 N | 0.20 / 0.23 | 0.22 / 0.25 | 0.83 / 0.95 at 2 %, 0.63 / 0.72 at 5 % |
| Tensioner, rear corner's top | 0.32 | 0.34 | 0.45 / 0.39 |
| Tensioner, knob hole's edge | 0.44 | 0.44 | 0.48 / 0.46 |
| Cable knob; its screw | 0.56; 0.08 | 0.57; 0.09 | 0.61 / 0.59; 0.22 / 0.16 |
| Cam, cable post's foot | 0.55 | 0.58 | 0.65 / 0.62 |
| **Cam, string post** | 0.68 | 0.74 | **0.85 / 0.80, not settled** |
| Axle; limb clamp's round (at most) | 0.71; 0.66 | -; 0.68 | 0.74 / 0.73; 0.77 / 0.75 |

- **Rear holder.** The 0.86 is a riser that does not give at all, at the design load; at the runs' own load it is 0.74, and 0.65 ringing at 2 %. The design-load numbers carry the 1608 N solve on in a straight line; no solve was made at the higher load.
- **Tensioner's low edge.** Slowly loaded, the cable's stretch and bend cancel there; swinging, they don't, and one pull leaves some twenty swings. With 250 gr: 0.74 / 0.56 at the runs' own load. One mesh, today's shape, held on the riser's lip, not on its sides.
- **Cam, string post.** 0.85 / 0.80 is a margin of 1.18 / 1.25, under Gabriel's 1.3; without ringing 1.35. PARTS-RING already could not tell whether the string's short spikes are real or the bow model's own cord pieces, and neither can this. Neither a pass nor a proven breach.
- **Dry fire, rear holder's 10 mm pin hole with contact,** at the ringing load (5378 N a side, 2 %): 367 MPa, **u 0.80**, no yield; scaling had said 0.85. One density: under the project's own two-mesh rule for u over 0.6. The riser's side of the same hole: 307 MPa, 0.67.

## Not looked at
The pin hole on a second mesh and at a shot's load, a softer, stiffer or lighter riser, the bow's body free to move, finer cord pieces for the string post, the Tensioner's new shape (TENSIONER-EDGE-CAD).

## Files
`push.py` shots, root push -> `push.json`, histories in `scratch/settle/shot_ring` (git-ignored). `count.py` counting, riser -> `root.json`. `holder.py`, `arm.py`, `cam.py`, `hole.py` -> their json. `result.py` -> `effort_src.json` (the two rows), `results.json`. `riser_keys.json`: solves of the R6 shape. `loads.json`: a shot case that was not run.
