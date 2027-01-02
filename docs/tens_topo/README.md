# Tensioner for a shape optimiser: bodies, loads, holds, today's figures

An experiment (Gabriel, 1 January 2027); nothing here is in his CAD. Frame B, mm, N: x forward, y left, z up. The STEP files in `step/` share it, `setup.json` names each one. All stresses are simulated on assumed loads.

## Today's bar, to compare with
Mass **78.8 g** without knobs and screws (computed from the STEP, 7075 at 2.81 g/cm3).
Sink at the knob in a 5050 N dry fire, pulled slowly: **0.42 mm** (contact solve); 0.41 with the plain loads below; 0.53 with the arm swinging down.

| Spot | Dry fire at once, MPa | u | Dry fire, ringing, u | Shots, ringing, u | Source |
|---|---|---|---|---|---|
| Low rear edge | 259 to 270 | 0.59 | **0.88**; 1.02 if it rings 3 % faster | 0.59; 0.67 cable 0.5 deg down | `ring.json`, `shot.json` |
| Rear corner, top | 322 | 0.70 | 0.72; 0.75 cable down | not counted; 0.38 on the bar before knob B | `results.json`, `ring.json`, TENSIONER-EDGE-CAD |
| Corner, middle height | 297 | 0.65 | 0.72 | | `ring.json` |
| Arm's root | 277 | 0.60 | 0.66 | | `results.json`, `ring.json` |
| Middle | 190 | 0.41 | 0.55 | | `results.json`, `ring.json` |
| Knob hole's upper edge | 263 | 0.57 | not counted alone | 0.26 | `knob_mesh/` |
| Hole at the screw's seat | 279 | 0.61 | not counted alone | 0.58 | `results.json`, `knob_mesh/judge.json` |

u is of 460 MPa (yield) in a dry fire, of 338 in shots. Target 0.85: only the low rear edge misses it. Files are in `docs/dryfire/knob_b/` unless named.

## Do the plain loads tell the truth?
His bar, half of it, linear, two meshes (`simple.py`, `simple.json`). Knob and screw become a solid post; the cable is one plain force on its wall.

| 5050 N, level, fine mesh | Known | Post, side faces fixed | Post, top face fixed | Real hole, side faces fixed |
|---|---|---|---|---|
| Rear corner, top | 322 | 322 (0 %) | 324 (+1 %) | 349 (+8 %) |
| Low rear edge | 270 | 268 (-1 %) | 269 (0 %) | 263 (-3 %) |
| Arm's root | 277 | 281 (+1 %) | 281 (+1 %) | 293 (+6 %) |
| Middle | 190 | 190 (0 %) | 197 (+4 %) | 207 (+9 %) |
| Hole's upper edge | 263 | not there: filled | not there | 261 (-1 %) |

All within 10 %. **Use the post with the side faces fixed.** It cannot show the hole's edge: the seat is a keep body, so that spot stays near its u 0.57; check it again on the final shape.
Ringing: 160 N up beside the pull gives the low edge 418 MPa (ringing study: 405); 60 N down gives the corner's top 355 (346). These pushes belong to today's bar. A lighter or softer arm rings differently: **judge the result with `docs/dryfire/knob_b/ring.py`, not with Fusion.**

## Room
The box is 85.7 x 124 x 14.0 mm (z 9 to 23). Free for the shape: 82 500 mm3, today's bar fills 28 000. It may grow past today's bar:
- 11 mm forward of the nose, 9.6 mm outboard, and 22 mm forward of the arm's front edge at y 24. These are where the box stops, not where a part is: the limb is 8 mm further out, the cable runs above;
- 5 to 10 mm back from the arm's rear edge, to the side handle's nose (x -220.8) and to x -224 past it;
- upward from z 19 to 23 on the arm, except 15 mm round the knob and under the cable;
- hardly at all in the middle: plates below, sear and nut in front.

Gaps: 1.0 mm to moving parts, 0.3 to fixed ones, 0.5 under the cable as today. Checked against every part of the twin over 502 moments of its dry-fire cycle, lever folded and Preload's rest included (`check.json`).
Today's bar breaks the 0.3 in places, 50 mm3 in all and 0.55 mm deep at most: its rib overlaps the two middle body plates by about 4 mm3 each round (-224.7, +-6.4, 14.2). That is old and known (CAD-A3, CAD-D5: 4.06 mm3). The keep body carries it as it is.

## Recipe for Fusion
Written without opening Fusion (out of scope here): menu names may differ.
1. New document in `AGENT-PRACTICE`, units mm. Insert the STEP files of `step/` except `outer_box`; do not move them.
2. Generative study. **Preserve:** `keep_mount`, `keep_knob_left`, `keep_knob_right`. **Obstacle:** the 11 `nogo_*`. They touch the keep bodies face to face, on purpose. Fusion has no "fill only this box": `nogo_frame` is the box.
3. **Starting shape**, if wanted: `bar_today`.
4. **Hold:** the two flat side faces of `keep_mount` (y 10.5 and -10.6), Fixed. On today's bar the top edge of these held faces reads higher than the rear corner, over the allowed stress in some load cases: a mark of the hold, not of the shape. Do not judge the safety factor there.
5. **Loads:** one load case for each of `load_cases` in `setup.json`, both hands in each: force by components on the post's round wall (z 20 to 22). `ring_up` and `ring_down` govern. Too many? Keep `ring_up`, `ring_down`, `dry_level`. Gravity off.
6. **Material:** 7075-T6, yield set to 460 MPa, E 71 700, 2.81 g/cm3. Fusion's own 7075 is stronger: do not use it unchanged.
7. **Objectives:** (a) least mass, safety factor 1.25; (b) most stiffness at a mass of 79 g, then 65 g, same factor.
8. **Making:** unrestricted, and beside it 3-axis milling, tool directions +z and -z, 4 mm cutter, thinnest wall 2 mm.
9. Afterwards: put the knob's real hole and seat back (`knob_b/README.md`), take the post off, weigh that (the filled seat and post add 2 x about 5 g), then our own solves: joint, ringing, shots.

Make the files again: `python -m docs.tens_topo.room`, `.build`, `.setup`, `.check`.

## TENS-TOPO: what came out
- `fusion/`: five of Fusion's shapes (STL), `settings.json` (what was set, Fusion's own figures, cost window), `judge.json` (the same shapes in our solver: `fusion.py`).
- `tie.py`: Gabriel's choice (outcome 02: slim arms, thin tie) drawn so that it can be milled. Two versions in `result/`: `Tensioner_open.step` (slim arms, open window) and `Tensioner_tie.step` (fuller arms).
- `slim.py`, `result/Tensioner_slim.step`: the 65 g bar without a tie, dropped by him on looks, kept as the fallback.
- `judge.py` -> `judge.json`: plain pull, contact, ringing and shots on any of them; `fit.py` -> `fit.json`: room over the cycle; `mill.py` -> `mill.json`: reach from above and below; `picture.py`: the card.
- Ringing is read off a model with the knob glued on. The seat's edge at z 19 is the edge of that glue, so its figure there moves 10 % with the mesh: judge the seat in `contact`.
- `tie.py` also draws three ends that are not round (`result/Tensioner_drop`, `_facet`, `_horn`; picture `ends.py`); `tip.py`, `tip/`: bodies and loads for the arm tip alone; `tipopt.py`: our own coarse density run on them, `tip/density.png`.
- **Not chosen** (Gabriel, 1 January: "I don't like the blending it takes away too much from the topological optimization, do a whole optimisation again"): `blend.py`, `result/Tensioner_blend.step`: Fusion's tip B and the arm as one body (Gabriel, 1 January, about 14:00); `blend_picture.py`: his two views, raw B beside it.
- `whole/`: bodies, loads and settings for one Fusion study of the whole bar with open sleeves, ready to run.
- `smooth.py`: a Fusion mesh for 3-axis milling as one clean solid that keeps its ribs and hollows; `stripes.py`: reflection stripes, look and distance to the mesh; `smooth_trial.png`: tried on `fusion/outcome_02` (one arm shown).

## The knob's hole at the strongest dry fire (BAR-TOP-LOAD, 2 January 2027)
Hole's upper edge on `result/Tensioner_final.step`, highest node, MPa and u of 460; `topload.py` -> `topload.json`. Simulated on assumed loads, friction 0.2, without ringing (x 1.01 there). Screw pull = with the cable slack; 4 N·m gives 2.8 to 4.2 kN (K 0.24 to 0.16, assumed).

| Cable, N | Knob floor | Play on D, mm | Screw pull, kN | 0.15 mm mesh | 0.075 mm mesh | u |
|---|---|---|---|---|---|---|
| 5050 | 16.6 | 0.02 | 4.2 | 406 | 418 | 0.91 (the fit used so far) |
| 5350 | 16.6 | 0.02 | 4.2 | 435 | 445 | 0.97 |
| 5350 | 16.6 | 0.002 | 4.2 | 441 | | 0.96 |
| 5350 | 16.6 | 0.02 | 2.8 | 446 | | 0.97 |
| **5350** | **16.6** | **0.002** | **2.8** | **453** | **456** | **0.99, the worst his make allows** |
| 5350 | 19.0 | 0.02 / 0.002 | 4.2 | 415 / 421 | | 0.90 / 0.91 |
| 5350 | 16.6 | 0.02 / 0.002 | 1.5, out of his band | 465 / 467 | - / 470 | 1.01 / 1.02 |
| 5350 | 19.0 | 0.02 / 0.002 | 1.5, out of his band | 453 / 459 | | 0.99 / 1.00 |
| Same as the worst, friction 0.1 | | | | 444 | | 0.96 |
| **Worst, with a longer flare: R10 over 3.5 mm, not R6 over 2.5** | 16.6 | 0.002 | 2.8 | **429** | **431** | **0.94** |
| **The finished STEP with that flare (`Tensioner_flare.step`), fit so far, 5050 N** | 16.6 | 0.02 | 4.2 | **388** | **388** | **0.84** |
| **Same STEP, worst fit, 5350 N** | 16.6 | 0.002 | 2.8 | **438 and 441** | **434** | **0.94 to 0.96** |
| Same flare, 1.5 kN | 16.6 | 0.002 | 1.5 | 443 | 443 | 0.96 |

- **Cause:** the cable (+7 %), then a screw at the weak end of its torque scatter and a tight spigot (+2.5 %). The screw presses the knob's foot on the arm; what friction carries there, the hole does not. Knob size helps when larger.
- **The longer flare** opens the mouth from D14.22 to D14.29 on the arm's top, hidden under the knob's foot (D17.6 at the least). It loads both flanks alike. Agreed by the coordinator on 2 January; `result/Tensioner_flare.step` (his part's frame) and `flare_frame_B.step`, made by `python -m docs.tens_topo.whole.holeround docs/tens_topo/result/Tensioner_final.step 10 3.5 flare`. Same ball end mill, same set-up. Not in his CAD yet (BAR-FLARE-CAD).
- **Only the flares changed** (`flarecheck.py` -> `flarecheck.json`): 0.0004 mm at most anywhere else, 0.12 mm in the flares; 18 357 -> 18 333 mm3, 12 mm3 a side.
- **Ringing with it, two meshes:** corner at the mount 0.852 / 0.843 (was 0.831 / 0.861), 0.90 with frequencies 3 % off (was 0.89 / 0.90); corner's top 0.81 / 0.82, middle 0.74 / 0.72. Shots: 0.50 / 0.48 (was 0.48 / 0.49), 3 % off 0.58 / 0.64 (was 0.55 / 0.57). `judge.json`, `flare`, `flare_fine`.
- **How sure:** the same flare at the worst fit was meshed five times with this flank fine (two cut in the model, three on the finished STEP): 429 to 441 MPa. That 3 % is the mesh's scatter, with a spigot that has almost no play; the two finest read 431 and 434. Count on 0.94, 0.96 at most, against 0.99 before.
- **Tried at 1.5 kN, little gain:** R8 over 3.2 mm (462), spigot and hole D12 (460).
- **Trap:** the screw's pull must be read with the cable slack. In a dry fire the arm adds 0.6 kN at 4.2 and 2.0 at 1.5, so a loose screw looks tight.

Knob's screw, KNOB-B-MESH's method on both bars (cut-out at 0.0375 mm): shots with ringing u 0.12 -> 0.13 (floor 16.6), 0.11 -> 0.14 (19.0); dry fire 5050 N with twist 0.39 -> 0.38, 0.41 -> 0.39. On the 0.075 mm cut-out the shots read higher: 0.16 -> 0.16 and 0.13 -> 0.19. So no change on the smallest knob, a small real rise on the largest, all under 0.2; the dry fire is no worse. Ringing at the joint on this bar: at most x 1.32 (old 1.36).

## The knob on the longer flare (KNOB-ON-FLARE, 2 January 2027)
Knob and hole's edge in the same tip solves, 5350 N; `knobflare.py` -> `knobflare.json`. Simulated on assumed loads. Worst fit for the knob: play 0.02, 4.2 kN, floor 19.0 (the hole's worst is the opposite: no play, 2.8 kN, floor 16.6).

| Spigot's root, where it meets the foot | Old flare | Longer flare, R10 over 3.5 |
|---|---|---|
| R0.4, as in his CAD | 457 to 465 MPa, u 1.01 | 491 to 498, **u 1.08** |
| R0.5: too small, over the hole's 0.96 | | 443 to 445, u 0.97 |
| R0.55, the smallest his tolerance allows (0 / -0.05) | | 427, u 0.93 |
| R0.6 | 0.01 a side of room (mouth D14.22): not buildable | 411 to 414, **u 0.90** |

- The knob's weakest place is this round, in tension on the side the cable pulls to. A mesh of 0.8 mm there reads 396 and hides it; 0.15 mm is enough (0.08 and 0.05 agree within 2 %).
- The longer flare stays and the knob's round goes to R0.6: worst of hole and knob u 0.96. The hole does not change with the round.
- `knobflare.py ring` cuts that round out of a finished solve, in seconds. It ranks shapes under one driver. It gives a strength figure only when its driver was solved with the same round: then 0 to 2 % off the full solve (491 / 492, 465 / 457, 407 / 411 MPa). With a driver of another round it is 5 to 9 % off, either way (R0.6 from R0.4's: 446 against 411; R0.5 from R0.6's: 422 against 444.5).
