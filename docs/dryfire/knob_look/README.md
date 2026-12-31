# KNOB-LOOK: cable knobs without the big screw heads

Two shapes on his CAD's bar of 12-30 (`docs/cad/TENSIONER-EDGE-CAD/Tensioner_drawn.step`, same box and volume as the twin's part of 12-30: 14.0 mm, 28 527 mm3). Nothing here is in his CAD.
Frame B, mm. Arm z 9 to 19, plate top z 23, cable z 21: the cable's height and the post's axis stay, so the twist of the bar, the cam timing and the limb strain stay.

| File | What |
|---|---|
| `model.py`, `results.json` | both shapes and their solves at 5050 N (half bar, mirror plane; hold and rope load of `docs/dryfire/parts`) |
| `ring.py`, `ring.json` | dry fires with ringing, today's bar as control |
| `shotcount.py`, `shot.json` | normal shots, fatigue at the low rear edge |
| `edges.py`, `edges.json` | B's contact edges, both meshes |
| `takeup.py`, `takeup.json` | cable take-up, room for the cutter |
| `export.py`, `export.json`, `*.step` | STEP drafts and grams |
| `picture.py` | `docs/cards/KNOB-LOOK_shapes.png` |

## Shapes
**A, one piece.** Post on the arm, groove floor D16.6 (up to 19.0 for a longer cable), rim 3 wider, top z 23.5, R0.5 at its foot, no hole in the arm. Whole height 14.5, bar in 15 mm stock with 0.25 to skim on each side.
**B, separate knob.** Same groove and top. Spigot D13 x 5.8 in a D13 hole 6 deep (0.02 play on the diameter), foot D17.6. From below an M6 x 12 countersunk screw (ISO 10642, class 10.9 or 12.9, not 8.8), its head 0.4 inside the arm. The knob is bored D6.4 up to z 15.5 and threaded above it, so the screw is free over 3 mm.

## What was tried on the way (one density, 5050 N, MPa of 460)
| Version | Worst spot | Verdict |
|---|---|---|
| A, floor D15.0, top 23.5 | groove 418 | u 0.91, over the target |
| A, floor D15.0, top 23.0, flush with the plate | rim 605 | yields: 0.5 mm of rim is too thin |
| A, floor D16.2, top 23.0 | rim 554 | yields |
| A, cable 0.5 lower, sunk in the arm | rim 604, low rear edge 337 (266 at today's height) | sinking the cable hurts the known weak edge |
| A, cable 1.0 lower | low rear edge 415 | worse again |
| **A, floor D16.6** | **groove 381, finer 385** | **u 0.84** |
| A, floor D18.6 | bar 333 | bigger posts are stronger |
| B, spigot D10 x 5, thread right under the foot | screw 891, seat 856 | fails; its load also leaned 244 N up (model fault, mended after it) |
| B, spigot D12 x 5 | seat's edge 570, screw 531 | fails at the seat |
| B, spigot D13 x 6 | seat's edge 511, screw 590 | fails at the seat |
| **B, same with a free length for the screw and the seat's edge broken** | hole's top edge 279, finer 365 at one contact node (element average 256 / 269); knob 297 / 326; screw 510 / 638 of 940 | u 0.79, holds |

The post's groove depends on how the cable is taken to press. The table uses pressure over the whole groove, which lifts the rim most. Pressed as in the solves of today's knob (only the band both sides of the groove share), D16.6 reads 290 and D15.0 319: u 0.63 and 0.69.

## How he cuts them
T-cutter D6 R1.5, shaft 2.7: one pass round the post gives today's groove (3.0 wide in his CAD; `data/string_spec.json` still says 4.0). Its shaft clears the rim by 0.15, its head clears the arm by 0.5 below and the plate's flank by 2.3 at the largest post. It reaches 4 mm down.

**A:** the bar's two set-ups of today, no hole. The post is left as a D22 stub; the cables are made, bedded and measured; then the rim and groove are cut to size, last. A groove cut too deep cannot be undone: a layer of Halo .017 thread under the eye gives about 1.0 mm of cable back (computed, not tried), otherwise it costs the bar.
**B:** the bar's two set-ups (hole from above, seat from below); each knob two set-ups: spigot, bore and thread first, then turned over for rim and groove. A wrong cut costs a knob.

## Cable
Same way as today: cables first, then the post or knob to the cable. Because the smallest floor is D16.6 and not D15.0, each cable is made 1.8 mm longer on the same D15 pin, its eye closed at 23.5 in place of 22. D16.6 to 19.0 then takes up 0 to 2.8 mm (computed, 2.7 needed). The eye still slips over the largest rim with 3.4 mm of slack.
**When the cables grow later:** B gets a bigger knob. A cannot: the thread layer, or a new pair of cables.

## C
No third way was better. A dowel pin with a plain knob needs a screw as well; a screw from above needs its head inside the knob, which is the lip that bent before 25 December.
